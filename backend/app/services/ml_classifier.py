import numpy as np
from typing import List, Dict, Any, Tuple
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression, SGDClassifier
from sklearn.naive_bayes import MultinomialNB
from sklearn.multiclass import OneVsRestClassifier
from sklearn.model_selection import train_test_split
from sklearn.metrics import accuracy_score, precision_recall_fscore_support, confusion_matrix

UNLABELED_TARGETS = {"", "none", "unknown", "unspecified", "other/unknown", "other/unspecified"}


class MLClassifierService:
    def __init__(self):
        self.vectorizer = TfidfVectorizer(
            max_features=3000,
            stop_words="english",
            ngram_range=(1, 2),
            sublinear_tf=True,
        )

        # Multinomial Logistic Regression (proposed model in IEEE TCSS Dec 2025 paper)
        self.multinomial_model = LogisticRegression(
            solver="lbfgs",
            max_iter=500,
            class_weight="balanced",
            random_state=42,
        )
        # OVR Baseline
        self.ovr_model = OneVsRestClassifier(
            LogisticRegression(
                solver="liblinear",
                max_iter=500,
                class_weight="balanced",
                random_state=42,
            )
        )
        # Naive Bayes Baseline
        self.nb_model = MultinomialNB(alpha=0.5)
        # SGD Linear Baseline
        self.sgd_model = SGDClassifier(loss="log_loss", max_iter=500, random_state=42)

        self.is_trained = False
        self.benchmark_metrics: Dict[str, Any] = {}
        self.class_labels: List[str] = []
        self._train_feature_mean: np.ndarray | None = None

    def prepare_data(self, articles: List[Dict[str, Any]]) -> Tuple[List[str], np.ndarray, List[str], List[str]]:
        """Extracts leakage-free text inputs and supervised attack-type targets.

        Source outlet and affected industry are intentionally excluded from input
        features so classification relies purely on article text.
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

        unique_labels = sorted(list(set(labels)))
        return texts, np.array(labels), unique_labels, quarters

    def _evaluate_predictions(
        self,
        y_true: np.ndarray,
        y_pred: np.ndarray,
        unique_labels: List[str],
    ) -> Dict[str, Any]:
        acc = float(accuracy_score(y_true, y_pred))
        prec, rec, f1, _ = precision_recall_fscore_support(y_true, y_pred, average="macro", zero_division=0)
        _, _, weighted_f1, _ = precision_recall_fscore_support(y_true, y_pred, average="weighted", zero_division=0)
        _, _, f1_c, _ = precision_recall_fscore_support(
            y_true, y_pred, average=None, labels=unique_labels, zero_division=0
        )
        per_class_f1 = {lbl: round(float(f), 3) for lbl, f in zip(unique_labels, f1_c)}

        return {
            "accuracy": round(acc, 3),
            "precision_macro": round(float(prec), 3),
            "recall_macro": round(float(rec), 3),
            "f1_macro": round(float(f1), 3),
            "f1_weighted": round(float(weighted_f1), 3),
            "support": {lbl: int((y_true == lbl).sum()) for lbl in unique_labels},
            "confusion_matrix": confusion_matrix(y_true, y_pred, labels=unique_labels).tolist(),
            "per_class_f1": per_class_f1,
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

        X_tr_texts = [texts[i] for i in train_idx]
        X_te_texts = [texts[i] for i in test_idx]
        y_tr = y[train_idx]
        y_te = y[test_idx]

        vec = TfidfVectorizer(max_features=3000, stop_words="english", ngram_range=(1, 2), sublinear_tf=True)
        X_tr = vec.fit_transform(X_tr_texts)
        X_te = vec.transform(X_te_texts)

        model = LogisticRegression(solver="lbfgs", max_iter=500, class_weight="balanced", random_state=42)
        model.fit(X_tr, y_tr)
        y_pred = model.predict(X_te)

        acc = float(accuracy_score(y_te, y_pred))
        _, _, f1_macro, _ = precision_recall_fscore_support(y_te, y_pred, average="macro", zero_division=0)
        _, _, f1_weighted, _ = precision_recall_fscore_support(y_te, y_pred, average="weighted", zero_division=0)
        return {
            "holdout_quarter": holdout_quarter,
            "train_samples": len(train_idx),
            "test_samples": len(test_idx),
            "accuracy": round(acc, 3),
            "f1_macro": round(float(f1_macro), 3),
            "f1_weighted": round(float(f1_weighted), 3),
        }

    def train_and_benchmark(self, articles: List[Dict[str, Any]]) -> Dict[str, Any]:
        """
        Trains Multinomial Logistic Regression and baseline models using only article text.
        Fits TF-IDF strictly inside the training split and reports stratified and temporal metrics.
        """
        texts, y, unique_labels, quarters = self.prepare_data(articles)
        if len(texts) < 20 or len(unique_labels) < 2:
            return {"status": "error", "message": "Need at least 20 labeled articles across 2+ classes to train"}

        self.class_labels = unique_labels

        try:
            text_train, text_test, y_train, y_test = train_test_split(
                texts, y, test_size=0.25, random_state=42, stratify=y
            )
        except ValueError:
            text_train, text_test, y_train, y_test = train_test_split(
                texts, y, test_size=0.25, random_state=42
            )

        # Fit TF-IDF only on training text to prevent IDF leakage into held-out evaluation.
        X_train = self.vectorizer.fit_transform(text_train)
        X_test = self.vectorizer.transform(text_test)
        self._train_feature_mean = np.asarray(X_train.mean(axis=0)).ravel()
        feature_names = self.vectorizer.get_feature_names_out()

        models = {
            "Multinomial Logistic Regression (Proposed)": self.multinomial_model,
            "Standard Logistic Regression (OVR Baseline)": self.ovr_model,
            "Multinomial Naive Bayes (Probabilistic Baseline)": self.nb_model,
            "Stochastic Gradient Classifier (Linear Baseline)": self.sgd_model,
        }

        results = {}
        for name, model in models.items():
            model.fit(X_train, y_train)
            y_pred = model.predict(X_test)
            results[name] = self._evaluate_predictions(y_test, y_pred, unique_labels)

        self.is_trained = True

        top_features = {}
        if hasattr(self.multinomial_model, "coef_"):
            classes = list(self.multinomial_model.classes_)
            for i, cls_name in enumerate(classes):
                coefs = self.multinomial_model.coef_[i]
                top_idx = np.argsort(coefs)[-6:][::-1]
                top_features[cls_name] = [
                    {"word": str(feature_names[idx]), "weight": round(float(coefs[idx]), 3)}
                    for idx in top_idx
                ]

        has_summaries = any(
            str(a.get("summary") or "").strip() and str(a.get("summary") or "").strip() != str(a.get("title") or "").strip()
            for a in articles
        )
        temporal_eval = self._evaluate_temporal_holdout(texts, y, quarters)

        self.benchmark_metrics = {
            "target_variable": "attack_type",
            "test_set_size": int(X_test.shape[0]),
            "corpus_size": len(articles),
            "labeled_samples": len(texts),
            "feature_scope": "title_and_summary" if has_summaries else "title_only",
            "leakage_checks": {
                "split_before_tfidf": True,
                "source_excluded_from_features": True,
                "industry_excluded_from_features": True,
                "unlabeled_targets_excluded": True,
            },
            "temporal_eval": temporal_eval,
            "models": results,
            "top_features_per_class": top_features,
        }
        return self.benchmark_metrics

    def explain_prediction(self, text: str, predicted_label: str) -> List[Dict[str, Any]]:
        """
        Returns linear model-feature contributions for the trained TF-IDF logistic model.

        Uses exact interventional linear attribution w_j * (x_j - E[x_j]) over the
        training distribution rather than the external `shap` library, and must be
        labelled honestly as linear feature contributions in UI surfaces.
        """
        if not self.is_trained:
            words = text.lower().split()
            attributions = []
            seen = set()
            for w in words:
                if len(w) > 3 and w not in seen:
                    seen.add(w)
                    if any(c in w for c in ["ransom", "encrypt", "extort"]):
                        attributions.append({"feature": w, "weight": 0.85, "direction": "push_attack", "category": "Ransomware Cue"})
                    elif any(c in w for c in ["cve-", "patch", "rce", "flaw"]):
                        attributions.append({"feature": w, "weight": 0.78, "direction": "push_technical", "category": "Technical Substance"})
                    elif any(c in w for c in ["catastrophic", "crippling", "devastat"]):
                        attributions.append({"feature": w, "weight": 0.82, "direction": "push_sensational", "category": "Alarmist Framing"})
            return attributions[:10]

        try:
            X_vec = self.vectorizer.transform([text]).toarray()[0]
            feature_names = self.vectorizer.get_feature_names_out()
            classes = list(self.multinomial_model.classes_)

            if predicted_label in classes:
                cls_idx = classes.index(predicted_label)
                coefs = self.multinomial_model.coef_[cls_idx]
                baseline = self._train_feature_mean if self._train_feature_mean is not None else np.zeros_like(X_vec)

                attributions = []
                for idx, val in enumerate(X_vec):
                    if val > 0:
                        weight = coefs[idx] * (val - baseline[idx])
                        word = feature_names[idx]
                        direction = "push_target" if weight > 0 else "counter_target"
                        cat = "Linguistic Feature"
                        if any(kw in word for kw in ["cve", "patch", "exploit", "firmware", "driver"]):
                            cat = "Technical Detail"
                        elif any(kw in word for kw in ["crippl", "catastroph", "apocalyp", "horror", "massive"]):
                            cat = "Sensational Cue"

                        attributions.append({
                            "feature": str(word),
                            "weight": round(float(weight), 3),
                            "direction": direction,
                            "category": cat,
                        })
                attributions.sort(key=lambda x: abs(x["weight"]), reverse=True)
                return attributions[:10]
        except Exception:
            pass
        return []


ml_service = MLClassifierService()
