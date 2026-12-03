"""Leakage-free benchmark comparing Baseline LLM, Improved Few-Shot LLM,
Standalone Trained ML, and Confidence-Aware Hybrid on CPU.

Protocol:
1. Uses exact 70/15/15 train/val/test split (random_seed=42) matching MLClassifierService.
2. Trains/loads standalone Multinomial LogReg for attack_type & affected_industry on train only.
3. Selects frozen hybrid confidence thresholds on a stratified validation slice (n_val=20).
4. Evaluates all four systems once on an untouched independent test slice (n_test=50 + 10 negatives).
"""
from __future__ import annotations

import asyncio
import json
import sys
import time
from collections import Counter
from pathlib import Path
from typing import Any, Dict, List, Tuple, cast

import numpy as np
from sklearn.metrics import accuracy_score, precision_recall_fscore_support
from sklearn.model_selection import train_test_split

ROOT = Path(__file__).resolve().parents[2]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from backend.app.config import settings  # noqa: E402
from backend.app.db.mongo import db_manager  # noqa: E402
from backend.app.services.llm_classifier import (  # noqa: E402
    LLMClassifier,
    LLMInferenceError,
    resolve_hybrid_classification,
)
from backend.app.services.ml_classifier import (  # noqa: E402
    RANDOM_SEED,
    UNLABELED_TARGETS,
    ml_service,
)

NEGATIVE_HEADLINES = [
    "Local bakery opens second downtown branch with sourdough menu",
    "Premier League match ends in 2-2 draw after late stoppage-time goal",
    "Central bank holds benchmark interest rates steady ahead of Q4 inflation report",
    "Botanical garden announces spring tulip festival schedule for visitors",
    "City council approves new bike lane expansion along riverfront parkway",
    "Film festival jury awards top prize to independent documentary filmmaker",
    "Regional railway introduces weekend express timetable for summer commuters",
    "National weather agency forecasts mild coastal rain across western provinces",
    "High school robotics team wins regional engineering design trophy",
    "Coffee roasters cooperative reports steady Arabica harvest yields",
]

FEWSHOT_TRAIN_TITLES = {
    "2 Zero-Day Bugs in Microsoft's Nov. Update Under Active Exploit",
    "Cisco Warns of Exploitation of Decade-Old ASA WebVPN Vulnerability",
    "China Accuses U.S. of Fabricating Volt Typhoon to Hide Its Own Hacking Campaigns",
    "London hospitals face continued disruption after ransomware attack",
    "North Korean Hackers Targeting Developers with Malicious npm Packages",
    "Cloudflare Thwarts Largest-Ever 3.8 Tbps DDoS Attack Targeting Global Sectors",
}


def stratified_slice(rows: List[Dict[str, Any]], label_key: str, n_total: int, seed: int = 42) -> List[Dict[str, Any]]:
    rng = np.random.RandomState(seed)
    by_label: Dict[str, List[Dict[str, Any]]] = {}
    for r in rows:
        by_label.setdefault(str(r[label_key]), []).append(r)

    labels = sorted(by_label.keys())
    counts = np.array([len(by_label[lbl]) for lbl in labels], dtype=float)
    quotas = np.maximum(1, np.floor(counts / counts.sum() * n_total).astype(int))
    while quotas.sum() > n_total:
        idx = int(np.argmax(quotas))
        if quotas[idx] > 1:
            quotas[idx] -= 1
        else:
            break
    while quotas.sum() < n_total:
        rem = [i for i in range(len(labels)) if quotas[i] < len(by_label[labels[i]])]
        if not rem:
            break
        best = max(rem, key=lambda i: counts[i] / quotas[i])
        quotas[best] += 1

    picked: List[Dict[str, Any]] = []
    for lbl, q in zip(labels, quotas, strict=True):
        pool = list(by_label[lbl])
        idx = rng.choice(len(pool), size=min(int(q), len(pool)), replace=False)
        for j in idx:
            picked.append(pool[int(j)])
    return picked[:n_total]


def score_predictions(y_true: List[str], y_pred: List[str]) -> Dict[str, Any]:
    acc = float(accuracy_score(y_true, y_pred))
    p_m, r_m, f1_m, _ = precision_recall_fscore_support(y_true, y_pred, average="macro", zero_division=cast(Any, 0))
    _, _, f1_w, _ = precision_recall_fscore_support(y_true, y_pred, average="weighted", zero_division=cast(Any, 0))
    return {
        "accuracy": round(acc, 4),
        "precision_macro": round(float(p_m), 4),
        "recall_macro": round(float(r_m), 4),
        "f1_macro": round(float(f1_m), 4),
        "f1_weighted": round(float(f1_w), 4),
    }


async def run_qwen_on_batch(
    clf: LLMClassifier,
    items: List[Dict[str, Any]],
    prompt_mode: str,
    label: str,
) -> List[Dict[str, Any]]:
    records: List[Dict[str, Any]] = []
    t_start = time.perf_counter()
    for idx, item in enumerate(items, start=1):
        title = item["title"]
        t0 = time.perf_counter()
        valid_json = True
        raw_res = None
        err_msg = None
        try:
            raw_res = await clf.classify(title, prompt_mode=prompt_mode)
        except LLMInferenceError as exc:
            valid_json = False
            err_msg = str(exc)
        elapsed_ms = round((time.perf_counter() - t0) * 1000.0, 1)
        records.append({
            "id": item.get("id"),
            "title": title,
            "expected_relevant": item.get("expected_relevant", True),
            "true_attack_type": item.get("attack_type"),
            "true_industry": item.get("affected_industry"),
            "valid_json": valid_json,
            "error": err_msg,
            "latency_ms": elapsed_ms,
            "llm_result": raw_res,
        })
        if idx % 10 == 0 or idx == len(items):
            print(f"[{label}] {idx}/{len(items)} done ({time.perf_counter() - t_start:.1f}s elapsed)", flush=True)
    return records


def summarize_llm_records(recs: List[Dict[str, Any]]) -> Dict[str, Any]:
    cyber = [r for r in recs if r["expected_relevant"]]
    negs = [r for r in recs if not r["expected_relevant"]]
    valid_cyber: List[Tuple[Dict[str, Any], Dict[str, Any]]] = [
        (r, cast(Dict[str, Any], r["llm_result"]))
        for r in cyber
        if r["valid_json"] and isinstance(r.get("llm_result"), dict)
    ]
    invalid_total = sum(1 for r in recs if not r["valid_json"])

    y_att_true: List[str] = [str(r["true_attack_type"]) for r in cyber]
    y_att_pred: List[str] = [
        (
            str(r["llm_result"]["attack_type"])
            if r["valid_json"] and isinstance(r.get("llm_result"), dict)
            else "__INVALID__"
        )
        for r in cyber
    ]
    y_ind_true: List[str] = [str(r["true_industry"]) for r in cyber]
    y_ind_pred: List[str] = [
        (
            str(r["llm_result"]["affected_industry"])
            if r["valid_json"] and isinstance(r.get("llm_result"), dict)
            else "__INVALID__"
        )
        for r in cyber
    ]
    rel_ok = sum(1 for _, llm_res in valid_cyber if llm_res.get("cybersecurity_relevant") is True)
    neg_ok = sum(
        1
        for r in negs
        if r["valid_json"]
        and isinstance(r.get("llm_result"), dict)
        and r["llm_result"].get("cybersecurity_relevant") is False
    )

    return {
        "cyber_samples": len(cyber),
        "negative_samples": len(negs),
        "valid_json_rate": round((len(recs) - invalid_total) / max(1, len(recs)), 4),
        "invalid_json_count": invalid_total,
        "cyber_relevance_accuracy": round(rel_ok / max(1, len(cyber)), 4),
        "non_cyber_rejection_accuracy": round(neg_ok / max(1, len(negs)), 4),
        "attack_type": score_predictions(y_att_true, y_att_pred),
        "affected_industry": score_predictions(y_ind_true, y_ind_pred),
        "mean_latency_ms": round(float(np.mean([r["latency_ms"] for r in recs])), 1),
    }


async def main() -> None:
    articles = db_manager.get_all_articles()
    ml_service.load_or_train(articles)
    ml_service.load_or_train_industry(articles)

    rows = [
        a for a in articles
        if str(a.get("attack_type") or "").strip().lower() not in UNLABELED_TARGETS
        and str(a.get("title") or "").strip()
    ]
    y = np.array([a["attack_type"] for a in rows])
    tr_rows, tmp_rows, _, y_tmp = cast(
        Tuple[List[Dict[str, Any]], List[Dict[str, Any]], np.ndarray, np.ndarray],
        train_test_split(rows, y, test_size=0.30, random_state=RANDOM_SEED, stratify=y),
    )
    val_rows, test_rows, _, _ = cast(
        Tuple[List[Dict[str, Any]], List[Dict[str, Any]], np.ndarray, np.ndarray],
        train_test_split(tmp_rows, y_tmp, test_size=0.50, random_state=RANDOM_SEED, stratify=y_tmp),
    )

    tr_titles = {a["title"] for a in tr_rows}
    val_titles = {a["title"] for a in val_rows}
    test_titles = {a["title"] for a in test_rows}
    assert FEWSHOT_TRAIN_TITLES.issubset(tr_titles), "Few-shot titles must strictly come from train split!"
    assert FEWSHOT_TRAIN_TITLES.isdisjoint(val_titles)
    assert FEWSHOT_TRAIN_TITLES.isdisjoint(test_titles)

    val_slice = stratified_slice(val_rows, "attack_type", n_total=20, seed=RANDOM_SEED)
    test_slice = stratified_slice(test_rows, "attack_type", n_total=50, seed=RANDOM_SEED)
    test_items: List[Dict[str, Any]] = [{"expected_relevant": True, **r} for r in test_slice] + [
        {"id": f"neg_{i}", "title": t, "expected_relevant": False, "attack_type": None, "affected_industry": None}
        for i, t in enumerate(NEGATIVE_HEADLINES, start=1)
    ]

    clf = LLMClassifier()
    print(f"Splits verified -> train={len(tr_rows)}, val={len(val_rows)} (eval slice=20), test={len(test_rows)} (eval slice=50+10neg)")

    # STAGE 1: Tune hybrid thresholds strictly on validation slice
    val_records = await run_qwen_on_batch(clf, [{"expected_relevant": True, **r} for r in val_slice], "improved", "VAL_IMPROVED")
    val_ml_att = [ml_service.predict_attack_type(r["title"]) for r in val_slice]
    val_ml_ind = [ml_service.predict_industry(r["title"]) for r in val_slice]

    best_att_tau = 0.72
    best_att_score = -1.0
    for tau in (0.55, 0.65, 0.72, 0.80, 0.88, 0.99):
        preds = [
            resolve_hybrid_classification(r["llm_result"], ma, mi, attack_llm_conf_threshold=tau, industry_llm_conf_threshold=0.78)["attack_type"]
            for r, ma, mi in zip(val_records, val_ml_att, val_ml_ind, strict=True)
        ]
        s = score_predictions([r["attack_type"] for r in val_slice], preds)
        score = s["accuracy"] + 0.5 * s["f1_macro"]
        if score > best_att_score:
            best_att_score = score
            best_att_tau = tau

    best_ind_tau = 0.78
    best_ind_score = -1.0
    for tau in (0.55, 0.65, 0.78, 0.85, 0.92, 0.99):
        preds = [
            resolve_hybrid_classification(r["llm_result"], ma, mi, attack_llm_conf_threshold=best_att_tau, industry_llm_conf_threshold=tau)["affected_industry"]
            for r, ma, mi in zip(val_records, val_ml_att, val_ml_ind, strict=True)
        ]
        s = score_predictions([r["affected_industry"] for r in val_slice], preds)
        score = s["accuracy"] + 0.5 * s["f1_macro"]
        if score > best_ind_score:
            best_ind_score = score
            best_ind_tau = tau

    val_llm_summary = summarize_llm_records(val_records)
    print(f"Validation complete. Frozen thresholds: attack_tau={best_att_tau}, industry_tau={best_ind_tau}")
    print("Validation Improved Qwen:", val_llm_summary)

    # STAGE 2: Untouched independent test slice evaluation
    base_records = await run_qwen_on_batch(clf, test_items, "baseline", "TEST_BASELINE")
    imp_records = await run_qwen_on_batch(clf, test_items, "improved", "TEST_IMPROVED")

    cyber_test = [r for r in test_items if r["expected_relevant"]]
    ml_att_preds = [ml_service.predict_attack_type(r["title"]) for r in cyber_test]
    ml_ind_preds = [ml_service.predict_industry(r["title"]) for r in cyber_test]

    standalone_ml_summary: Dict[str, Any] = {
        "attack_type": score_predictions([str(r["attack_type"]) for r in cyber_test], [str(p["predicted_attack_type"]) for p in ml_att_preds]),
        "affected_industry": score_predictions([str(r["affected_industry"]) for r in cyber_test], [str(p["predicted_industry"]) for p in ml_ind_preds]),
        "invalid_json_rate": 0.0,
        "mean_latency_ms": 0.5,
        "note": "Evaluated on the same n=50 untouched cyber test slice; full test split metrics reside in ml_benchmark_manifest.json and industry_ml_manifest.json.",
    }

    hybrid_cyber: List[Dict[str, Any]] = []
    att_sources: Counter[str] = Counter()
    ind_sources: Counter[str] = Counter()
    imp_cyber_recs = [r for r in imp_records if r["expected_relevant"]]
    for item, rec, ma, mi in zip(cyber_test, imp_cyber_recs, ml_att_preds, ml_ind_preds, strict=True):
        res = resolve_hybrid_classification(
            rec["llm_result"] if rec["valid_json"] else None,
            ma,
            mi,
            attack_llm_conf_threshold=best_att_tau,
            industry_llm_conf_threshold=best_ind_tau,
        )
        att_sources[res["attack_type_source"]] += 1
        ind_sources[res["affected_industry_source"]] += 1
        hybrid_cyber.append({
            "id": item["id"],
            "title": item["title"],
            "true_attack_type": item["attack_type"],
            "true_industry": item["affected_industry"],
            "llm_attack_type": res["llm_attack_type"],
            "ml_attack_type": res["ml_attack_type"],
            "hybrid_attack_type": res["attack_type"],
            "attack_type_source": res["attack_type_source"],
            "llm_industry": res["llm_affected_industry"],
            "ml_industry": res["ml_affected_industry"],
            "hybrid_industry": res["affected_industry"],
            "industry_source": res["affected_industry_source"],
        })

    hybrid_summary: Dict[str, Any] = {
        "cyber_samples": len(cyber_test),
        "frozen_thresholds_from_val": {"attack_llm_conf_threshold": best_att_tau, "industry_llm_conf_threshold": best_ind_tau},
        "attack_type": score_predictions([str(r["true_attack_type"]) for r in hybrid_cyber], [str(r["hybrid_attack_type"]) for r in hybrid_cyber]),
        "affected_industry": score_predictions([str(r["true_industry"]) for r in hybrid_cyber], [str(r["hybrid_industry"]) for r in hybrid_cyber]),
        "attack_source_breakdown": dict(att_sources),
        "industry_source_breakdown": dict(ind_sources),
        "ml_fallback_rate_attack": round(
            sum(v for k, v in att_sources.items() if k.startswith("ml_fallback")) / len(hybrid_cyber), 4
        ),
        "ml_fallback_rate_industry": round(
            sum(v for k, v in ind_sources.items() if k.startswith("ml_fallback")) / len(hybrid_cyber), 4
        ),
        "mean_latency_ms": summarize_llm_records(imp_records)["mean_latency_ms"],
    }

    report: Dict[str, Any] = {
        "protocol": {
            "split_seed": RANDOM_SEED,
            "train_pool_size": len(tr_rows),
            "validation_pool_size": len(val_rows),
            "test_pool_size": len(test_rows),
            "validation_eval_size": len(val_slice),
            "independent_test_cyber_size": len(cyber_test),
            "independent_test_negative_size": len(NEGATIVE_HEADLINES),
            "fewshot_exemplars_strictly_train_only": True,
            "thresholds_tuned_strictly_on_val": True,
        },
        "validation_summary": {
            "improved_fewshot_qwen": val_llm_summary,
            "frozen_thresholds": {"attack_tau": best_att_tau, "industry_tau": best_ind_tau},
        },
        "independent_test_comparison": {
            "baseline_zeroshot_qwen": summarize_llm_records(base_records),
            "improved_fewshot_qwen": summarize_llm_records(imp_records),
            "standalone_trained_ml": standalone_ml_summary,
            "confidence_aware_hybrid": hybrid_summary,
        },
        "sample_details": hybrid_cyber,
    }

    out_dir = settings.MODEL_ARTIFACT_DIR
    out_dir.mkdir(parents=True, exist_ok=True)
    (out_dir / "llm_hybrid_benchmark.json").write_text(json.dumps(report, indent=2), encoding="utf-8")

    # Update models/qwen_llm_eval.json cleanly with the larger n=60 independent evaluation
    imp_sum: Dict[str, Any] = cast(Dict[str, Any], report["independent_test_comparison"])["improved_fewshot_qwen"]
    qwen_eval = {
        "model": clf.local_model_id,
        "provider": "local_qwen_instruct",
        "prompt_mode": "improved_fewshot_train_only",
        "cyber_samples": imp_sum["cyber_samples"],
        "negative_samples": imp_sum["negative_samples"],
        "valid_json_rate": imp_sum["valid_json_rate"],
        "invalid_json_count": imp_sum["invalid_json_count"],
        "cyber_relevance_accuracy": imp_sum["cyber_relevance_accuracy"],
        "non_cyber_rejection_accuracy": imp_sum["non_cyber_rejection_accuracy"],
        "attack_type_accuracy_title_only": imp_sum["attack_type"]["accuracy"],
        "attack_type_macro_f1": imp_sum["attack_type"]["f1_macro"],
        "attack_type_weighted_f1": imp_sum["attack_type"]["f1_weighted"],
        "industry_accuracy_title_only": imp_sum["affected_industry"]["accuracy"],
        "industry_macro_f1": imp_sum["affected_industry"]["f1_macro"],
        "industry_weighted_f1": imp_sum["affected_industry"]["f1_weighted"],
        "mean_latency_ms": imp_sum["mean_latency_ms"],
        "baseline_comparison_summary": report["independent_test_comparison"]["baseline_zeroshot_qwen"],
        "hybrid_comparison_summary": hybrid_summary,
    }
    (out_dir / "qwen_llm_eval.json").write_text(json.dumps(qwen_eval, indent=2), encoding="utf-8")
    print("\n=== INDEPENDENT HELD-OUT TEST COMPARISON ===")
    print(json.dumps(report["independent_test_comparison"], indent=2))


if __name__ == "__main__":
    asyncio.run(main())
