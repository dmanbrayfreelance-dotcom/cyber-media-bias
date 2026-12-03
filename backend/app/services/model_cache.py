"""Shared singleton cache for local CPU-compatible HuggingFace and spaCy models.

Ensures downloaded models stay on F: (.model_cache/huggingface) while reusing
any complete models already cached in the user's default HuggingFace hub directory
without re-downloading them.
"""
from __future__ import annotations

import logging
import threading
from pathlib import Path
from typing import Any, Dict, Optional

from backend.app.config import settings

logger = logging.getLogger("cyberbiaslens.model_cache")


class ModelCache:
    def __init__(self) -> None:
        self._lock = threading.Lock()
        self._objects: Dict[str, Any] = {}

    @staticmethod
    def _has_weights(snapshot_dir: Path) -> bool:
        return any(snapshot_dir.glob("*.safetensors")) or (snapshot_dir / "pytorch_model.bin").exists()

    @classmethod
    def resolve_hf_source(cls, model_id: str) -> tuple[str, Optional[str], bool]:
        """Returns (model_id_or_path, cache_dir, local_files_only)."""
        repo_dir_name = "models--" + model_id.replace("/", "--")
        workspace_cache = settings.HF_CACHE_DIR
        workspace_repo = workspace_cache / "hub" / repo_dir_name
        if not workspace_repo.exists():
            workspace_repo = workspace_cache / repo_dir_name

        default_hub = Path.home() / ".cache" / "huggingface" / "hub" / repo_dir_name
        for candidate_repo, c_dir in ((workspace_repo, str(workspace_cache)), (default_hub, None)):
            if candidate_repo.exists() and (candidate_repo / "snapshots").exists():
                snaps = sorted((candidate_repo / "snapshots").iterdir())
                for snap in reversed(snaps):
                    if cls._has_weights(snap):
                        return str(snap), c_dir, True

        workspace_cache.mkdir(parents=True, exist_ok=True)
        return model_id, str(workspace_cache), False

    def get_or_load(self, key: str, loader) -> Any:
        if key in self._objects:
            return self._objects[key]
        with self._lock:
            if key not in self._objects:
                self._objects[key] = loader()
            return self._objects[key]


model_cache = ModelCache()
