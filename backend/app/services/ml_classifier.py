"""Genuine classical ML training, artifact persistence, and SHAP explainability."""
from __future__ import annotations

import json
import logging
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple, cast

import joblib
import numpy as np
import shap
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression, SGDClassifier
from sklearn.metrics import (
    accuracy_score,
    confusion_matrix,
    precision_recall_fscore_support,
)
from sklearn.model_selection import train_test_split
from sklearn.multiclass import OneVsRestClassifier
from sklearn.naive_bayes import MultinomialNB
from sklearn.pipeline import Pipeline

from backend.app.config import settings

logger = logging.getLogger("cyberbiaslens.ml")

UNLABELED_TARGETS = {"", "none", "unknown", "unspecified", "other/unknown", "other/unspecified"}
RANDOM_SEED = 42


class MLClassifierService:
    def __init__(self) -> None:
        self.vectorizer = TfidfVectorizer(
            max_features=3000,
            stop_words="english",
            ngram_range=(1, 2),
            sublinear_tf=True,
        )
        self.multinomial_model = LogisticRegression(
            solver="lbfgs",
            max_iter=500,
            class_weight="balanced",
            random_state=RANDOM_SEED,
        )
        self.ovr_model = OneVsRestClassifier(
            LogisticRegression(
                solver="liblinear",
                max_iter=500,
                class_weight="balanced",
                random_state=RANDOM_SEED,
            )
        )
        self.nb_model = MultinomialNB(alpha=0.5)
        self.sgd_model = SGDClassifier(loss="log_loss", max_iter=500, random_state=RANDOM_SEED)

        self.is_trained = False
        self.benchmark_metrics: Dict[str, Any] = {}
        self.class_labels: List[str] = []
        self._shap_explainer: Optional[shap.LinearExplainer] = None
        self._X_background_sample: Optional[np.ndarray] = None

        self.industry_vectorizer = TfidfVectorizer(
            max_features=3000,
            stop_words="english",
            ngram_range=(1, 2),
            sublinear_tf=True,
        )
        self.industry_model = LogisticRegression(
            solver="lbfgs",
            max_iter=500,
            class_weight="balanced",
            random_state=RANDOM_SEED,
        )
        self.is_industry_trained = False
        self.industry_benchmark_metrics: Dict[str, Any] = {}

    def prepare_data(self, articles: List[Dict[str, Any]]) -> Tuple[List[str], np.ndarray, List[str], List[str]]:
        """Extracts leakage-free text inputs and supervised attack-type targets.

        Source outlet and affected industry are excluded from input features.
        """
        texts: List[str] = []
        labels: List[str] = []
        quarters: List[str] = []

        for a in articles:
            raw_label = str(a.get("attack_type") or "").strip()
            if raw_label.lower() in UNLABELED_TARGETS:
                continue
            title = str(a.get("title") or "").strip()
            summary = str(a.get("summary") or "").strip()
            text = title if not summary or summary == title else f"{title} {summary}"
            if not text:
                continue
            texts.append(text)
            labels.append(raw_label)
            quarters.append(str(a.get("quarter") or "").strip())

        return texts, np.array(labels), sorted(set(labels)), quarters

    def _evaluate_predictions(
        self,
        y_true: np.ndarray,
        y_pred: np.ndarray,
        unique_labels: List[str],
    ) -> Dict[str, Any]:
        acc = float(accuracy_score(y_true, y_pred))
        prec, rec, f1, _ = precision_recall_fscore_support(y_true, y_pred, average="macro", zero_division=cast(Any, 0))
        _, _, weighted_f1, _ = precision_recall_fscore_support(y_true, y_pred, average="weighted", zero_division=cast(Any, 0))
        p_raw, r_raw, f1_raw, _ = precision_recall_fscore_support(
            y_true, y_pred, average=None, labels=unique_labels, zero_division=cast(Any, 0)
        )
        p_c: List[float] = np.asarray(p_raw, dtype=float).tolist()
        r_c: List[float] = np.asarray(r_raw, dtype=float).tolist()
        f1_c: List[float] = np.asarray(f1_raw, dtype=float).tolist()
        return {
            "accuracy": round(acc, 3),
            "precision_macro": round(float(prec), 3),
            "recall_macro": round(float(rec), 3),
            "f1_macro": round(float(f1), 3),
            "f1_weighted": round(float(weighted_f1), 3),
            "support": {lbl: int((y_true == lbl).sum()) for lbl in unique_labels},
            "confusion_matrix": confusion_matrix(y_true, y_pred, labels=unique_labels).tolist(),
            "per_class_precision": {lbl: round(float(p), 3) for lbl, p in zip(unique_labels, p_c, strict=True)},
            "per_class_recall": {lbl: round(float(r), 3) for lbl, r in zip(unique_labels, r_c, strict=True)},
            "per_class_f1": {lbl: round(float(f), 3) for lbl, f in zip(unique_labels, f1_c, strict=True)},
        }

    def _evaluate_temporal_holdout(
        self,
        texts: List[str],
        y: np.ndarray,
        quarters: List[str],
    ) -> Dict[str, Any] | None:
        valid_quarters = sorted({q for q in quarters if q and q != "Unknown"})
        if len(valid_quarters) < 2:
            return None

        holdout_quarter = valid_quarters[-1]
        train_idx = [i for i, q in enumerate(quarters) if q and q != holdout_quarter]
        test_idx = [i for i, q in enumerate(quarters) if q == holdout_quarter]
        if len(train_idx) < 20 or len(test_idx) < 10:
            return None

        pipe = Pipeline([
            ("tfidf", TfidfVectorizer(max_features=3000, stop_words="english", ngram_range=(1, 2), sublinear_tf=True)),
            ("clf", LogisticRegression(solver="lbfgs", max_iter=500, class_weight="balanced", random_state=RANDOM_SEED)),
        ])
        pipe.fit([texts[i] for i in train_idx], y[train_idx])
        y_pred = pipe.predict([texts[i] for i in test_idx])
        y_te = y[test_idx]

        acc = float(accuracy_score(y_te, y_pred))
        _, _, f1_macro, _ = precision_recall_fscore_support(y_te, y_pred, average="macro", zero_division=cast(Any, 0))
        _, _, f1_weighted, _ = precision_recall_fscore_support(y_te, y_pred, average="weighted", zero_division=cast(Any, 0))
        return {
            "holdout_quarter": holdout_quarter,
            "train_samples": len(train_idx),
            "test_samples": len(test_idx),
            "accuracy": round(acc, 3),
            "f1_macro": round(float(f1_macro), 3),
            "f1_weighted": round(float(f1_weighted), 3),
        }

    def _build_shap_explainer(self, X_train_dense_sample: np.ndarray) -> None:
        self._X_background_sample = X_train_dense_sample
        shap_mod = cast(Any, shap)
        masker = shap_mod.maskers.Independent(X_train_dense_sample, max_samples=min(200, len(X_train_dense_sample)))
        self._shap_explainer = shap_mod.LinearExplainer(self.multinomial_model, masker)

    def _compute_global_shap_importance(self, X_eval_sample: np.ndarray) -> Dict[str, List[Dict[str, Any]]]:
        if self._shap_explainer is None or X_eval_sample.shape[0] == 0:
            return {}
        shap_vals = self._shap_explainer.shap_values(X_eval_sample)
        feature_names = self.vectorizer.get_feature_names_out()
        classes = list(self.multinomial_model.classes_)

        arr = np.asarray(shap_vals)
        # shap >= 0.45 returns (n_samples, n_features, n_classes) for multiclass LinearExplainer
        global_imp: Dict[str, List[Dict[str, Any]]] = {}
        for cls_idx, cls_name in enumerate(classes):
            if arr.ndim == 3:
                mean_abs = np.mean(np.abs(arr[:, :, cls_idx]), axis=0)
            elif isinstance(shap_vals, list):
                mean_abs = np.mean(np.abs(shap_vals[cls_idx]), axis=0)
            else:
                mean_abs = np.mean(np.abs(arr), axis=0)
            top_idx = np.argsort(mean_abs)[-8:][::-1]
            global_imp[str(cls_name)] = [
                {"feature": str(feature_names[i]), "mean_abs_shap": round(float(mean_abs[i]), 5)}
                for i in top_idx
                if mean_abs[i] > 0
            ]
        return global_imp

    def train_and_benchmark(
        self,
        articles: List[Dict[str, Any]],
        save_artifacts: bool = True,
        artifact_dir: Optional[Path] = None,
    ) -> Dict[str, Any]:
        """Trains Multinomial Logistic Regression and baselines on train split, evaluates on val/test."""
        texts, y, unique_labels, quarters = self.prepare_data(articles)
        if len(texts) < 20 or len(unique_labels) < 2:
            return {"status": "error", "message": "Need at least 20 labeled articles across 2+ classes to train"}

        self.class_labels = unique_labels

        # 70% train, 15% validation, 15% held-out test
        try:
            text_train, text_tmp, y_train, y_tmp = cast(
                Tuple[List[str], List[str], np.ndarray, np.ndarray],
                train_test_split(texts, y, test_size=0.30, random_state=RANDOM_SEED, stratify=y),
            )
            text_val, text_test, y_val, y_test = cast(
                Tuple[List[str], List[str], np.ndarray, np.ndarray],
                train_test_split(text_tmp, y_tmp, test_size=0.50, random_state=RANDOM_SEED, stratify=y_tmp),
            )
        except ValueError:
            text_train, text_tmp, y_train, y_tmp = cast(
                Tuple[List[str], List[str], np.ndarray, np.ndarray],
                train_test_split(texts, y, test_size=0.30, random_state=RANDOM_SEED),
            )
            text_val, text_test, y_val, y_test = cast(
                Tuple[List[str], List[str], np.ndarray, np.ndarray],
                train_test_split(text_tmp, y_tmp, test_size=0.50, random_state=RANDOM_SEED),
            )

        X_train: Any = self.vectorizer.fit_transform(text_train)
        X_val: Any = self.vectorizer.transform(text_val)
        X_test: Any = self.vectorizer.transform(text_test)
        feature_names = self.vectorizer.get_feature_names_out()

        models = {
            "Multinomial Logistic Regression (Proposed)": self.multinomial_model,
            "Standard Logistic Regression (OVR Baseline)": self.ovr_model,
            "Multinomial Naive Bayes (Probabilistic Baseline)": self.nb_model,
            "Stochastic Gradient Classifier (Linear Baseline)": self.sgd_model,
        }

        results: Dict[str, Any] = {}
        for name, model in models.items():
            model.fit(X_train, y_train)
            val_pred = model.predict(X_val)
            test_pred = model.predict(X_test)
            val_acc = float(accuracy_score(y_val, val_pred))
            _, _, val_f1, _ = precision_recall_fscore_support(y_val, val_pred, average="macro", zero_division=cast(Any, 0))
            metrics = self._evaluate_predictions(y_test, test_pred, unique_labels)
            metrics["validation_accuracy"] = round(val_acc, 3)
            metrics["validation_f1_macro"] = round(float(val_f1), 3)
            results[name] = metrics

        self.is_trained = True

        # Genuine SHAP explainer on subsample of training distribution
        rng = np.random.RandomState(RANDOM_SEED)
        bg_count = min(200, X_train.shape[0])
        bg_idx = rng.choice(X_train.shape[0], size=bg_count, replace=False)
        X_bg_dense = X_train[bg_idx].toarray()
        self._build_shap_explainer(X_bg_dense)

        eval_count = min(120, X_test.shape[0])
        X_eval_dense = X_test[:eval_count].toarray()
        global_shap = self._compute_global_shap_importance(X_eval_dense)

        top_features: Dict[str, List[Dict[str, Any]]] = {}
        if hasattr(self.multinomial_model, "coef_"):
            for i, cls_name in enumerate(self.multinomial_model.classes_):
                coefs = self.multinomial_model.coef_[i]
                top_idx = np.argsort(coefs)[-6:][::-1]
                top_features[str(cls_name)] = [
                    {"word": str(feature_names[idx]), "weight": round(float(coefs[idx]), 3)}
                    for idx in top_idx
                ]

        has_summaries = any(
            str(a.get("summary") or "").strip() and str(a.get("summary") or "").strip() != str(a.get("title") or "").strip()
            for a in articles
        )
        temporal_eval = self._evaluate_temporal_holdout(texts, y, quarters)

        out_dir = artifact_dir or settings.MODEL_ARTIFACT_DIR
        saved_path_str: Optional[str] = None
        if save_artifacts and len(articles) >= 500:
            out_dir.mkdir(parents=True, exist_ok=True)
            model_file = out_dir / "attack_type_ml_bundle.joblib"
            saved_path_str = str(model_file)

        self.benchmark_metrics = {
            "target_variable": "attack_type",
            "train_set_size": int(X_train.shape[0]),
            "validation_set_size": int(X_val.shape[0]),
            "test_set_size": int(X_test.shape[0]),
            "corpus_size": len(articles),
            "labeled_samples": len(texts),
            "feature_scope": "title_and_summary" if has_summaries else "title_only",
            "random_seed": RANDOM_SEED,
            "artifact_path": saved_path_str,
            "class_labels": unique_labels,
            "leakage_checks": {
                "split_before_tfidf": True,
                "source_excluded_from_features": True,
                "industry_excluded_from_features": True,
                "unlabeled_targets_excluded": True,
                "train_val_test_split": True,
            },
            "temporal_eval": temporal_eval,
            "models": results,
            "top_features_per_class": top_features,
            "global_shap_importance": global_shap,
            "limitations": (
                "Trained strictly on article headlines (title_only) from CyberNewsDataURLs.xlsx because full article body text is absent. "
                "Metrics reflect headline-only generalization and cannot be directly equated with the IEEE paper's full-article GPT pipeline."
            ),
        }

        if save_artifacts and len(articles) >= 500:
            joblib.dump(
                {
                    "vectorizer": self.vectorizer,
                    "multinomial_model": self.multinomial_model,
                    "ovr_model": self.ovr_model,
                    "nb_model": self.nb_model,
                    "sgd_model": self.sgd_model,
                    "class_labels": self.class_labels,
                    "background_sample": self._X_background_sample,
                    "benchmark_metrics": self.benchmark_metrics,
                },
                out_dir / "attack_type_ml_bundle.joblib",
                compress=3,
            )
            (out_dir / "ml_benchmark_manifest.json").write_text(
                json.dumps(self.benchmark_metrics, indent=2), encoding="utf-8"
            )
            logger.info("Persisted trained ML bundle and manifest to %s", out_dir)

        return self.benchmark_metrics

    def load_or_train(self, articles: List[Dict[str, Any]], artifact_dir: Optional[Path] = None) -> Dict[str, Any]:
        out_dir = artifact_dir or settings.MODEL_ARTIFACT_DIR
        bundle_path = out_dir / "attack_type_ml_bundle.joblib"
        if bundle_path.exists():
            try:
                bundle = joblib.load(bundle_path)
                if bundle.get("benchmark_metrics", {}).get("corpus_size") == len(articles):
                    self.vectorizer = bundle["vectorizer"]
                    self.multinomial_model = bundle["multinomial_model"]
                    self.ovr_model = bundle["ovr_model"]
                    self.nb_model = bundle["nb_model"]
                    self.sgd_model = bundle["sgd_model"]
                    self.class_labels = bundle["class_labels"]
                    self.benchmark_metrics = bundle["benchmark_metrics"]
                    self._build_shap_explainer(bundle["background_sample"])
                    self.is_trained = True
                    logger.info("Loaded persisted ML bundle from %s", bundle_path)
                    return self.benchmark_metrics
            except Exception as exc:
                logger.warning("Could not load saved ML bundle (%s); retraining.", exc)
        return self.train_and_benchmark(articles, save_artifacts=True, artifact_dir=out_dir)

    def predict_attack_type(self, text: str) -> Dict[str, Any]:
        if not self.is_trained:
            raise RuntimeError("MLClassifierService must be trained before predicting.")
        X = self.vectorizer.transform([text])
        probs = self.multinomial_model.predict_proba(X)[0]
        classes = [str(c) for c in self.multinomial_model.classes_]
        top_idx = int(np.argmax(probs))
        return {
            "predicted_attack_type": classes[top_idx],
            "confidence": round(float(probs[top_idx]), 4),
            "class_probabilities": {c: round(float(p), 4) for c, p in zip(classes, probs, strict=True)},
        }

    def train_industry_model(
        self,
        articles: List[Dict[str, Any]],
        save_artifacts: bool = True,
        artifact_dir: Optional[Path] = None,
    ) -> Dict[str, Any]:
        """Trains a leakage-free companion Multinomial LogReg classifier for affected_industry."""
        texts: List[str] = []
        labels: List[str] = []
        for a in articles:
            ind = str(a.get("affected_industry") or "").strip()
            if not ind:
                continue
            title = str(a.get("title") or "").strip()
            summary = str(a.get("summary") or "").strip()
            text = title if not summary or summary == title else f"{title} {summary}"
            if text:
                texts.append(text)
                labels.append(ind)

        y = np.array(labels)
        unique_labels = sorted(set(labels))
        if len(texts) < 20 or len(unique_labels) < 2:
            return {"status": "error", "message": "Need at least 20 labeled articles for industry classification"}

        try:
            text_train, text_tmp, y_train, y_tmp = cast(
                Tuple[List[str], List[str], np.ndarray, np.ndarray],
                train_test_split(texts, y, test_size=0.30, random_state=RANDOM_SEED, stratify=y),
            )
            text_val, text_test, y_val, y_test = cast(
                Tuple[List[str], List[str], np.ndarray, np.ndarray],
                train_test_split(text_tmp, y_tmp, test_size=0.50, random_state=RANDOM_SEED, stratify=y_tmp),
            )
        except ValueError:
            text_train, text_tmp, y_train, y_tmp = cast(
                Tuple[List[str], List[str], np.ndarray, np.ndarray],
                train_test_split(texts, y, test_size=0.30, random_state=RANDOM_SEED),
            )
            text_val, text_test, y_val, y_test = cast(
                Tuple[List[str], List[str], np.ndarray, np.ndarray],
                train_test_split(text_tmp, y_tmp, test_size=0.50, random_state=RANDOM_SEED),
            )

        X_tr: Any = self.industry_vectorizer.fit_transform(text_train)
        X_va: Any = self.industry_vectorizer.transform(text_val)
        X_te: Any = self.industry_vectorizer.transform(text_test)

        self.industry_model.fit(X_tr, y_train)
        val_pred = self.industry_model.predict(X_va)
        test_pred = self.industry_model.predict(X_te)
        val_metrics = self._evaluate_predictions(y_val, val_pred, unique_labels)
        test_metrics = self._evaluate_predictions(y_test, test_pred, unique_labels)
        self.is_industry_trained = True

        self.industry_benchmark_metrics = {
            "target_variable": "affected_industry",
            "corpus_size": len(articles),
            "labeled_samples": len(texts),
            "train_set_size": len(text_train),
            "validation_set_size": len(text_val),
            "test_set_size": len(text_test),
            "random_seed": RANDOM_SEED,
            "validation": {k: val_metrics[k] for k in ("accuracy", "f1_macro", "f1_weighted")},
            "test": test_metrics,
        }

        if save_artifacts and len(articles) >= 500:
            out_dir = artifact_dir or settings.MODEL_ARTIFACT_DIR
            out_dir.mkdir(parents=True, exist_ok=True)
            joblib.dump(
                {
                    "vectorizer": self.industry_vectorizer,
                    "model": self.industry_model,
                    "benchmark_metrics": self.industry_benchmark_metrics,
                },
                out_dir / "industry_ml_bundle.joblib",
                compress=3,
            )
            (out_dir / "industry_ml_manifest.json").write_text(
                json.dumps(self.industry_benchmark_metrics, indent=2), encoding="utf-8"
            )
        return self.industry_benchmark_metrics

    def load_or_train_industry(self, articles: List[Dict[str, Any]], artifact_dir: Optional[Path] = None) -> Dict[str, Any]:
        out_dir = artifact_dir or settings.MODEL_ARTIFACT_DIR
        bundle_path = out_dir / "industry_ml_bundle.joblib"
        if bundle_path.exists():
            try:
                bundle = joblib.load(bundle_path)
                if bundle.get("benchmark_metrics", {}).get("corpus_size") == len(articles):
                    self.industry_vectorizer = bundle["vectorizer"]
                    self.industry_model = bundle["model"]
                    self.industry_benchmark_metrics = bundle["benchmark_metrics"]
                    self.is_industry_trained = True
                    return self.industry_benchmark_metrics
            except Exception as exc:
                logger.warning("Could not load saved industry bundle (%s); retraining.", exc)
        return self.train_industry_model(articles, save_artifacts=True, artifact_dir=out_dir)

    def predict_industry(self, text: str) -> Dict[str, Any]:
        if not self.is_industry_trained:
            raise RuntimeError("Industry ML model must be trained before predicting.")
        X = self.industry_vectorizer.transform([text])
        probs = self.industry_model.predict_proba(X)[0]
        classes = [str(c) for c in self.industry_model.classes_]
        top_idx = int(np.argmax(probs))
        return {
            "predicted_industry": classes[top_idx],
            "confidence": round(float(probs[top_idx]), 4),
        }

    def explain_prediction(self, text: str, predicted_label: str) -> List[Dict[str, Any]]:
        """Computes genuine local SHAP attributions via shap.LinearExplainer for the trained model."""
        if not self.is_trained or self._shap_explainer is None:
            return []

        X_dense = cast(Any, self.vectorizer.transform([text])).toarray()
        feature_names = self.vectorizer.get_feature_names_out()
        classes = [str(c) for c in self.multinomial_model.classes_]

        target_label = predicted_label if predicted_label in classes else classes[int(np.argmax(self.multinomial_model.predict_proba(X_dense)[0]))]
        cls_idx = classes.index(target_label)

        shap_vals = self._shap_explainer.shap_values(X_dense)
        arr = np.asarray(shap_vals)
        if arr.ndim == 3:
            class_shap = arr[0, :, cls_idx]
        elif isinstance(shap_vals, list):
            class_shap = np.asarray(shap_vals[cls_idx])[0]
        else:
            class_shap = arr[0]

        nonzero_indices = np.where(X_dense[0] > 0)[0]
        if len(nonzero_indices) == 0:
            # Even when no token overlaps vocabulary, return top SHAP background deviations
            candidate_indices = np.argsort(np.abs(class_shap))[-8:][::-1]
        else:
            candidate_indices = nonzero_indices

        attributions = []
        for idx in candidate_indices:
            weight = float(class_shap[idx])
            word = str(feature_names[idx])
            direction = "push_target" if weight >= 0 else "counter_target"
            cat = "SHAP Positive Contribution" if weight >= 0 else "SHAP Negative Contribution"
            if any(kw in word for kw in ["cve", "patch", "exploit", "firmware", "driver"]):
                cat = "Technical Detail (SHAP)"
            elif any(kw in word for kw in ["crippl", "catastroph", "apocalyp", "horror", "massive"]):
                cat = "Sensational Cue (SHAP)"

            attributions.append({
                "feature": word,
                "weight": round(weight, 4),
                "direction": direction,
                "category": cat,
            })

        attributions.sort(key=lambda x: abs(x["weight"]), reverse=True)
        return attributions[:10]


ml_service = MLClassifierService()
