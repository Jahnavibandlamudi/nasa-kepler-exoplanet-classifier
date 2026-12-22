"""Score unclassified KOI candidates with the saved random forest."""
from __future__ import annotations

import json

import joblib
import numpy as np
import pandas as pd

from .data import FEATURES
from .train import ARTIFACTS


def score_candidates(candidates: pd.DataFrame, top_k: int = 25) -> pd.DataFrame:
    """Save ranked candidate probabilities and top-K CSV/JSON exports."""
    if top_k < 1:
        raise ValueError("top_k must be positive")
    model = joblib.load(ARTIFACTS / "random_forest.joblib")
    result = candidates[["kepid", "kepoi_name"]].copy()
    positive = list(model.classes_).index(1)
    result["probability_confirmed"] = (model.predict_proba(candidates[FEATURES])[:, positive]
                                        if len(candidates) else np.array([], dtype=float))
    result = result.sort_values(["probability_confirmed", "kepoi_name"], ascending=[False, True],
                                ignore_index=True)
    result.to_csv(ARTIFACTS / "candidate_predictions.csv", index=False)
    result.head(top_k).to_csv(ARTIFACTS / "top_candidates.csv", index=False)
    (ARTIFACTS / "top_candidates.json").write_text(result.head(top_k).to_json(orient="records", indent=2),
                                                  encoding="utf-8")
    print("Top 15 candidates:\n", result.head(15).to_string(index=False))
    return result
