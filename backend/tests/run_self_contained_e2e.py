"""Self-contained end-to-end test runner.

Starts FastAPI (uvicorn) on 127.0.0.1:8000 and Vite dev server on 127.0.0.1:5173,
waits for readiness, executes pytest backend/tests/test_e2e_full.py and
backend/tests/test_frontend_e2e.py, and terminates both servers cleanly.
"""
from __future__ import annotations

import os
import subprocess
import sys
import tempfile
import time
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]


def wait_for_http(url: str, timeout_s: float = 45.0) -> None:
    deadline = time.time() + timeout_s
    last_err = None
    while time.time() < deadline:
        try:
            with urllib.request.urlopen(url, timeout=3.0) as resp:
                if resp.status == 200:
                    return
        except Exception as exc:
            last_err = exc
            time.sleep(0.7)
    raise RuntimeError(f"Service at {url} did not become ready within {timeout_s}s: {last_err}")


def main() -> int:
    env = os.environ.copy()
    env["PYTHONPATH"] = str(ROOT)
    env["OFFLINE_MODE"] = "true"
    env["ENABLE_LOCAL_LLM"] = "true"

    tmp_dir = Path(tempfile.gettempdir())
    backend_log = open(tmp_dir / "cyberbias_e2e_backend.log", "w", encoding="utf-8")
    frontend_log = open(tmp_dir / "cyberbias_e2e_frontend.log", "w", encoding="utf-8")

    backend_proc = subprocess.Popen(
        [sys.executable, "-m", "uvicorn", "backend.app.main:app", "--host", "127.0.0.1", "--port", "8000"],
        cwd=str(ROOT),
        env=env,
        stdout=backend_log,
        stderr=subprocess.STDOUT,
    )
    frontend_proc = subprocess.Popen(
        ["cmd", "/c", "npm --prefix frontend run dev -- --port 5173 --host 127.0.0.1"],
        cwd=str(ROOT),
        env=env,
        stdout=frontend_log,
        stderr=subprocess.STDOUT,
    )

    try:
        wait_for_http("http://127.0.0.1:8000/api/health", timeout_s=60.0)
        wait_for_http("http://127.0.0.1:5173", timeout_s=30.0)

        api_res = subprocess.run(
            [sys.executable, "-m", "pytest", "backend/tests/test_e2e_full.py", "-v"],
            cwd=str(ROOT),
            env=env,
        )
        fe_res = subprocess.run(
            [sys.executable, "backend/tests/test_frontend_e2e.py"],
            cwd=str(ROOT),
            env=env,
        )
        cdp_res = subprocess.run(
            [sys.executable, "backend/tests/test_browser_interactive.py"],
            cwd=str(ROOT),
            env=env,
        )
        return 0 if (api_res.returncode == 0 and fe_res.returncode == 0 and cdp_res.returncode == 0) else 1
    finally:
        for proc in (frontend_proc, backend_proc):
            if proc.poll() is None:
                proc.terminate()
                try:
                    proc.wait(timeout=5)
                except subprocess.TimeoutExpired:
                    proc.kill()
        backend_log.close()
        frontend_log.close()


if __name__ == "__main__":
    raise SystemExit(main())
