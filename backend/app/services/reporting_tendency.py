"""Paper-aligned reporting-tendency model (IEEE base paper, Eq. 13-14).

Predicts the reported attack type A_i from X = (news source S_src, location L, significance S),
exactly as the base paper formulates its Multinomial Logistic Regression. Two legitimate
baselines are trained on the SAME features and split:

* Logistic Regression (one-vs-rest binary logistic models, the "standard" LR baseline)
* Naive Bayes (Categorical NB, the natural NB for categorical predictors)

Evaluation is article-grouped (events from one article never cross train/test), seeded,
and reported overall, per quarter (paper Fig. 10), with confusion matrices and a McNemar
test to check whether MLR and LR are genuinely distinguishable.

SHAP (``shap.LinearExplainer``) explains the MLR's predicted reporting tendency in terms of
the three predictor groups. SHAP shows what drives the *model*, it is not proof of bias.
"""
from __future__ import annotations

import json
import logging
from pathlib import Path
from typing import Any, Dict, List, Optional

import joblib
import numpy as np
import shap
from scipy.stats import binomtest
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import accuracy_score, confusion_matrix, precision_recall_fscore_support
from sklearn.model_selection import GroupKFold
from sklearn.multiclass import OneVsRestClassifier
from sklearn.naive_bayes import CategoricalNB
from sklearn.preprocessing import OneHotEncoder, OrdinalEncoder

from backend.app.config import settings
from backend.app.services.ml_classifier import RANDOM_SEED, article_group_split

logger = logging.getLogger("cyberbiaslens.reporting_tendency")

PREDICTORS = ["source_domain", "location", "significance_score"]
PREDICTOR_LABELS = {"source_domain": "News source", "location": "Geographic location", "significance_score": "Event significance"}
EXCLUDED_TARGETS = {"", "unspecified", "unknown", "none"}
BUNDLE_NAME = "reporting_tendency_bundle.joblib"
MANIFEST_NAME = "reporting_tendency_manifest.json"
MODEL_NAMES = {
    "mlr": "Multinomial Logistic Regression (paper-proposed)",
    "lr": "Logistic Regression (one-vs-rest baseline)",
    "nb": "Naive Bayes (categorical baseline)",
}


def _rows(articles: List[Dict[str, Any]]):
    X, y, q, g = [], [], [], []
    for a in articles:
        target = str(a.get("attack_type") or "").strip()
        if target.lower() in EXCLUDED_TARGETS:
            continue
        X.append([str(a.get("source_domain") or "unknown"), str(a.get("location") or "Global"), str(a.get("significance_score", 0))])
        y.append(target)
        q.append(str(a.get("quarter") or "Unknown"))
        g.append(str(a.get("article_key") or a.get("url") or a.get("id") or ""))
    return np.array(X, dtype=object), np.array(y), np.array(q), g


def _metrics(y_true: np.ndarray, y_pred: np.ndarray, labels: List[str]) -> Dict[str, Any]:
    out: Dict[str, Any] = {"n": int(len(y_true)), "accuracy": round(float(accuracy_score(y_true, y_pred)), 4)}
    for avg in ("weighted", "macro"):
        p, r, f, _ = precision_recall_fscore_support(y_true, y_pred, average=avg, labels=labels, zero_division=0)
        out[f"precision_{avg}"] = round(float(p), 4)
        out[f"recall_{avg}"] = round(float(r), 4)
        out[f"f1_{avg}"] = round(float(f), 4)
    return out


class ReportingTendencyService:
    def __init__(self) -> None:
        self.is_trained = False
        self.manifest: Dict[str, Any] = {}
        self.onehot: Optional[OneHotEncoder] = None
        self.ordinal: Optional[OrdinalEncoder] = None
        self.models: Dict[str, Any] = {}
        self.class_labels: List[str] = []
        self._explainer: Optional[shap.LinearExplainer] = None
        self._background: Optional[np.ndarray] = None

    # ------------------------------------------------------------------ training
    def _new_models(self) -> Dict[str, Any]:
        # Identical regularisation (C=1.0) and no class weighting for both LR variants: a fair comparison.
        return {
            "mlr": LogisticRegression(solver="lbfgs", C=1.0, max_iter=3000, random_state=RANDOM_SEED),
            "lr": OneVsRestClassifier(LogisticRegression(solver="liblinear", C=1.0, max_iter=3000, random_state=RANDOM_SEED)),
            "nb": CategoricalNB(alpha=1.0),
        }

    def _fit_encoders(self, X_train: np.ndarray, X_all: np.ndarray) -> None:
        self.onehot = OneHotEncoder(handle_unknown="infrequent_if_exist", min_frequency=5, sparse_output=False).fit(X_train)
        # Ordinal categories are learned from all rows (category inventory only, no labels used).
        self.ordinal = OrdinalEncoder(handle_unknown="use_encoded_value", unknown_value=-1).fit(X_all)

    def _nb_input(self, X: np.ndarray) -> np.ndarray:
        assert self.ordinal is not None
        enc = self.ordinal.transform(X)
        enc[enc < 0] = 0
        return enc.astype(int)

    def _fit_all(self, models: Dict[str, Any], X: np.ndarray, y: np.ndarray) -> None:
        assert self.onehot is not None and self.ordinal is not None
        Xo = self.onehot.transform(X)
        models["mlr"].fit(Xo, y)
        models["lr"].fit(Xo, y)
        models["nb"].set_params(min_categories=[len(c) for c in self.ordinal.categories_])
        models["nb"].fit(self._nb_input(X), y)

    def _predict(self, models: Dict[str, Any], key: str, X: np.ndarray) -> np.ndarray:
        assert self.onehot is not None
        if key == "nb":
            return models[key].predict(self._nb_input(X))
        return models[key].predict(self.onehot.transform(X))

    def train(self, articles: List[Dict[str, Any]], save: bool = True, artifact_dir: Optional[Path] = None) -> Dict[str, Any]:
        X, y, q, groups = _rows(articles)
        labels = sorted(set(y.tolist()))
        tr, va, te = article_group_split(groups, RANDOM_SEED)
        train_idx = np.concatenate([tr, va])  # validation not needed (no tuning); use it for training

        self._fit_encoders(X[train_idx], X)
        models = self._new_models()
        self._fit_all(models, X[train_idx], y[train_idx])

        results: Dict[str, Any] = {}
        preds: Dict[str, np.ndarray] = {}
        for key, name in MODEL_NAMES.items():
            yp = self._predict(models, key, X[te])
            preds[key] = yp
            per_quarter = {}
            for qq in sorted(set(q[te].tolist())):
                m = q[te] == qq
                per_quarter[qq] = _metrics(y[te][m], yp[m], labels)
            peak_q = max(per_quarter, key=lambda k: per_quarter[k]["f1_weighted"]) if per_quarter else None
            results[name] = {
                "test": _metrics(y[te], yp, labels),
                "per_quarter_test": per_quarter,
                "peak_quarter_by_weighted_f1": peak_q,
                "confusion_matrix": confusion_matrix(y[te], yp, labels=labels).tolist(),
            }

        # McNemar exact test: are MLR and OVR-LR predictions genuinely different in correctness?
        mlr_ok = preds["mlr"] == y[te]
        lr_ok = preds["lr"] == y[te]
        b = int(np.sum(mlr_ok & ~lr_ok))
        c = int(np.sum(~mlr_ok & lr_ok))
        mcnemar_p = float(binomtest(b, b + c, 0.5).pvalue) if (b + c) > 0 else 1.0

        # 5-fold article-grouped cross-validation for variance estimates.
        cv: Dict[str, List[float]] = {k: [] for k in MODEL_NAMES}
        for f_tr, f_te in GroupKFold(n_splits=5).split(X, y, groups=np.asarray(groups)):
            fold_svc = ReportingTendencyService()
            fold_svc._fit_encoders(X[f_tr], X)
            fm = fold_svc._new_models()
            fold_svc._fit_all(fm, X[f_tr], y[f_tr])
            for key in MODEL_NAMES:
                cv[key].append(float(accuracy_score(y[f_te], fold_svc._predict(fm, key, X[f_te]))))

        majority = max(set(y[train_idx].tolist()), key=y[train_idx].tolist().count)
        self.manifest = {
            "formulation": "P(attack_type | news_source, location, significance) -- base paper Eq. 13",
            "predictors": PREDICTORS,
            "target": "attack_type (events labelled 'Unspecified' excluded)",
            "corpus_size": len(articles),
            "labelled_events": int(len(y)),
            "class_labels": labels,
            "split": "article-grouped (GroupShuffleSplit 70/15/15, train+val used for fitting, no tuning)",
            "train_size": int(len(train_idx)),
            "test_size": int(len(te)),
            "test_articles_overlapping_train": int(len({groups[i] for i in te} & {groups[i] for i in train_idx})),
            "random_seed": RANDOM_SEED,
            "majority_class_baseline_accuracy": round(float(np.mean(y[te] == majority)), 4),
            "models": results,
            "mlr_vs_lr_mcnemar": {
                "mlr_correct_lr_wrong": b,
                "lr_correct_mlr_wrong": c,
                "p_value": round(mcnemar_p, 4),
                "distinguishable_at_0.05": bool(mcnemar_p < 0.05),
            },
            "grouped_5fold_cv_accuracy": {
                MODEL_NAMES[k]: {"mean": round(float(np.mean(v)), 4), "std": round(float(np.std(v)), 4)} for k, v in cv.items()
            },
            "base_paper_reference": {"accuracy": 0.812, "peak_precision": 0.835, "peak_recall": 0.814, "peak_f1": 0.822,
                                     "note": "Reported by the base paper; not reproduced here (see README section 13)."},
        }

        self.models = models
        self.class_labels = labels
        self._build_explainer(X[train_idx])
        self.is_trained = True

        if save:
            out_dir = artifact_dir or settings.MODEL_ARTIFACT_DIR
            out_dir.mkdir(parents=True, exist_ok=True)
            joblib.dump({"onehot": self.onehot, "ordinal": self.ordinal, "models": models, "class_labels": labels,
                         "background": self._background, "manifest": self.manifest}, out_dir / BUNDLE_NAME)
            (out_dir / MANIFEST_NAME).write_text(json.dumps(self.manifest, indent=2), encoding="utf-8")
        return self.manifest

    def load_or_train(self, articles: List[Dict[str, Any]], artifact_dir: Optional[Path] = None) -> Dict[str, Any]:
        out_dir = artifact_dir or settings.MODEL_ARTIFACT_DIR
        path = out_dir / BUNDLE_NAME
        if path.exists():
            try:
                b = joblib.load(path)
                if b.get("manifest", {}).get("corpus_size") == len(articles):
                    self.onehot, self.ordinal, self.models = b["onehot"], b["ordinal"], b["models"]
                    self.class_labels, self.manifest = b["class_labels"], b["manifest"]
                    self._background = b["background"]
                    self._explainer = shap.LinearExplainer(self.models["mlr"], self._background)
                    self.is_trained = True
                    return self.manifest
            except Exception as exc:  # pragma: no cover - corrupted bundle
                logger.warning("Could not load reporting-tendency bundle (%s); retraining.", exc)
        return self.train(articles, save=True, artifact_dir=out_dir)

    # ------------------------------------------------------------------ SHAP
    def _build_explainer(self, X_train: np.ndarray) -> None:
        assert self.onehot is not None
        rng = np.random.default_rng(RANDOM_SEED)
        idx = rng.choice(len(X_train), size=min(300, len(X_train)), replace=False)
        self._background = self.onehot.transform(X_train[idx])
        self._explainer = shap.LinearExplainer(self.models["mlr"], self._background)

    def _feature_groups(self) -> List[str]:
        assert self.onehot is not None
        groups: List[str] = []
        for col, cats in zip(PREDICTORS, self.onehot.categories_, strict=True):
            n = len(cats)
            info = getattr(self.onehot, "_infrequent_indices", None)
            if info is not None:
                pos = PREDICTORS.index(col)
                if info[pos] is not None:
                    n = n - len(info[pos]) + 1
            groups.extend([col] * n)
        return groups

    def explain(self, source_domain: str, location: str, significance: int, target_class: Optional[str] = None) -> Dict[str, Any]:
        if not self.is_trained or self._explainer is None or self.onehot is None:
            raise RuntimeError("Reporting-tendency model is not trained.")
        x_raw = np.array([[source_domain, location, str(int(significance))]], dtype=object)
        x = self.onehot.transform(x_raw)
        mlr = self.models["mlr"]
        proba = mlr.predict_proba(x)[0]
        classes = list(mlr.classes_)
        cls = target_class if target_class in classes else classes[int(np.argmax(proba))]
        ci = classes.index(cls)
        sv = np.asarray(self._explainer.shap_values(x))
        vals = sv[0, :, ci] if sv.ndim == 3 else (sv[ci][0] if isinstance(sv, list) else sv[0])
        names = self.onehot.get_feature_names_out(PREDICTORS)
        groups = self._feature_groups()
        if len(groups) != len(names):  # defensive: derive group from feature name prefix
            groups = [next(p for p in PREDICTORS if n.startswith(p)) for n in names]
        grouped = {p: 0.0 for p in PREDICTORS}
        for g, v in zip(groups, vals, strict=True):
            grouped[g] += float(v)
        active = [
            {"feature": str(n), "predictor": PREDICTOR_LABELS[g], "shap_value": round(float(v), 4)}
            for n, g, v, xv in zip(names, groups, vals, x[0], strict=True) if xv > 0
        ]
        known_source = source_domain in set(self.onehot.categories_[0].tolist())
        return {
            "model": MODEL_NAMES["mlr"],
            "inputs": {"source_domain": source_domain, "location": location, "significance_score": int(significance)},
            "source_seen_in_training": bool(known_source),
            "predicted_class": classes[int(np.argmax(proba))],
            "explained_class": cls,
            "class_probabilities": {c: round(float(p), 4) for c, p in sorted(zip(classes, proba, strict=True), key=lambda t: -t[1])},
            "base_value": round(float(np.atleast_1d(self._explainer.expected_value)[ci]), 4),
            "shap_by_predictor": {PREDICTOR_LABELS[k]: round(v, 4) for k, v in grouped.items()},
            "active_feature_shap": active,
            "method": "shap.LinearExplainer on the paper-aligned MLR (log-odds space)",
            "disclaimer": "SHAP shows which predictors drive the model's predicted reporting tendency. It is not proof that an outlet is biased.",
        }

    def source_tendencies(self, articles: List[Dict[str, Any]], top_n: int = 12) -> List[Dict[str, Any]]:
        """For the top-N sources: modal location/significance, predicted class and SHAP share of the source itself."""
        from collections import Counter

        counts = Counter(str(a.get("source_domain")) for a in articles)
        out = []
        for dom, n in counts.most_common(top_n):
            rows = [a for a in articles if str(a.get("source_domain")) == dom]
            loc = Counter(str(r.get("location")) for r in rows).most_common(1)[0][0]
            sig = Counter(int(r.get("significance_score", 3)) for r in rows).most_common(1)[0][0]
            ex = self.explain(dom, loc, sig)
            total = sum(abs(v) for v in ex["shap_by_predictor"].values()) or 1.0
            out.append({
                "source_domain": dom,
                "events": n,
                "typical_location": loc,
                "typical_significance": sig,
                "predicted_tendency": ex["predicted_class"],
                "predicted_probability": ex["class_probabilities"][ex["predicted_class"]],
                "shap_by_predictor": ex["shap_by_predictor"],
                "source_share_of_attribution": round(abs(ex["shap_by_predictor"]["News source"]) / total, 3),
            })
        return out

    def top_coefficients(self, per_class: int = 3) -> Dict[str, List[Dict[str, Any]]]:
        """Largest positive MLR coefficients per attack type (paper Fig. 5 analogue)."""
        assert self.onehot is not None
        mlr = self.models["mlr"]
        names = self.onehot.get_feature_names_out(PREDICTORS)
        out: Dict[str, List[Dict[str, Any]]] = {}
        for i, cls in enumerate(mlr.classes_):
            order = np.argsort(mlr.coef_[i])[::-1][:per_class]
            out[str(cls)] = [{"feature": str(names[j]), "beta": round(float(mlr.coef_[i][j]), 3)} for j in order]
        return out


reporting_tendency_service = ReportingTendencyService()
