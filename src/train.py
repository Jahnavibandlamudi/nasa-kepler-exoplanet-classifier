"""Train and evaluate baselines using star-aware learning-curve subsets."""
from __future__ import annotations

import json
from pathlib import Path

import joblib
import numpy as np
import pandas as pd
from sklearn.ensemble import RandomForestClassifier
from sklearn.impute import SimpleImputer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import confusion_matrix, precision_recall_fscore_support
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import StandardScaler

from .data import FEATURES, grouped_split, partition

ARTIFACTS = Path("artifacts")


def forest() -> Pipeline:
    """Build a fresh imputed random forest pipeline."""
    return Pipeline([("imputer", SimpleImputer(strategy="median", keep_empty_features=True)),
                     ("model", RandomForestClassifier(n_estimators=300, random_state=42, n_jobs=-1))])


def logistic() -> Pipeline:
    """Build an imputed, scaled logistic regression pipeline."""
    return Pipeline([("imputer", SimpleImputer(strategy="median", keep_empty_features=True)),
                     ("scaler", StandardScaler()),
                     ("model", LogisticRegression(max_iter=2000, random_state=42))])


def evaluate(model: Pipeline, X: pd.DataFrame, y: pd.Series) -> dict:
    """Compute positive-class metrics and a fixed-order confusion matrix."""
    predictions = model.predict(X)
    precision, recall, f1, _ = precision_recall_fscore_support(
        y, predictions, average="binary", zero_division=0)
    return {"precision": float(precision), "recall": float(recall), "f1": float(f1),
            "confusion_matrix": confusion_matrix(y, predictions, labels=[0, 1]).tolist()}


def train(frame: pd.DataFrame) -> dict:
    """Fit models on training stars, evaluate held-out stars, and save artifacts."""
    X, y, groups, _ = partition(frame)
    train_idx, test_idx = grouped_split(X, y, groups)
    Xtr, Xte = X.iloc[train_idx], X.iloc[test_idx]
    ytr, yte = y.iloc[train_idx], y.iloc[test_idx]
    if ytr.nunique() < 2:
        raise ValueError("Training split must contain both classes")
    print(f"Star overlap: {len(set(groups.iloc[train_idx]) & set(groups.iloc[test_idx]))}")
    models = {"logistic_regression": logistic(), "random_forest": forest()}
    metrics = {}
    for name, model in models.items():
        model.fit(Xtr, ytr)
        metrics[name] = evaluate(model, Xte, yte)
        m = metrics[name]
        print(f"{name}: precision={m['precision']:.3f} recall={m['recall']:.3f} F1={m['f1']:.3f}")

    # Nested subsets of complete training stars, evaluated on the same held-out set.
    train_groups = groups.iloc[train_idx].to_numpy()
    unique = np.random.default_rng(42).permutation(np.unique(train_groups))
    curve = []
    for fraction in (0.10, 0.25, 0.50, 0.75, 1.0):
        mask = np.isin(train_groups, unique[:max(1, int(np.ceil(len(unique) * fraction)))])
        if ytr.iloc[np.flatnonzero(mask)].nunique() < 2:
            raise ValueError("Learning-curve subset lacks both classes")
        if fraction == 1.0:
            score = metrics["random_forest"]["f1"]
        else:
            model = forest().fit(Xtr.iloc[np.flatnonzero(mask)], ytr.iloc[np.flatnonzero(mask)])
            score = evaluate(model, Xte, yte)["f1"]
        curve.append({"fraction": fraction, "stars": int(len(set(train_groups[mask]))),
                      "rows": int(mask.sum()), "f1": score})
    importances = pd.DataFrame({"feature": FEATURES, "importance":
        models["random_forest"].named_steps["model"].feature_importances_}).sort_values(
            "importance", ascending=False, ignore_index=True)
    result = {"models": metrics, "learning_curve": curve,
              "train_rows": len(train_idx), "test_rows": len(test_idx)}
    ARTIFACTS.mkdir(parents=True, exist_ok=True)
    joblib.dump(models["random_forest"], ARTIFACTS / "random_forest.joblib")
    (ARTIFACTS / "metrics.json").write_text(json.dumps(result, indent=2), encoding="utf-8")
    importances.to_csv(ARTIFACTS / "feature_importances.csv", index=False)
    print("Learning curve (fraction of training stars):\n", pd.DataFrame(curve).to_string(index=False))
    print("Top feature importances:\n", importances.head(10).to_string(index=False))
    return result
