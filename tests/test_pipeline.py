"""Offline tests for feature isolation, grouping and deterministic shapes."""
import numpy as np
import pandas as pd
import pytest

from src.data import FEATURES, grouped_split, load_data, partition, validate
import src.predict as predict


def sample() -> pd.DataFrame:
    """Create repeated stars and deliberately tempting leakage columns."""
    n = 120
    frame = pd.DataFrame({col: np.arange(n, dtype=float) + 1 for col in FEATURES})
    frame["kepid"] = np.repeat(np.arange(1, 41), 3)
    frame["kepoi_name"] = [f"K{i:05d}.01" for i in range(n)]
    frame["koi_disposition"] = np.resize(["CONFIRMED", "FALSE POSITIVE", "CANDIDATE"], n)
    frame["koi_score"] = 1.0
    frame["koi_fpflag_nt"] = 0
    return frame


def test_features_and_labels() -> None:
    X, y, groups, candidates = partition(validate(sample()))
    assert list(X.columns) == FEATURES
    assert set(y) == {0, 1}
    assert X.shape == (80, 9) and len(groups) == 80 and len(candidates) == 40
    assert not {"koi_score", "koi_fpflag_nt", "koi_disposition", "kepid"} & set(X.columns)


def test_group_split_is_disjoint_and_repeatable() -> None:
    X, y, groups, _ = partition(validate(sample()))
    train, test = grouped_split(X, y, groups)
    again = grouped_split(X, y, groups)
    assert not set(groups.iloc[train]) & set(groups.iloc[test])
    assert len(train) + len(test) == len(X)
    np.testing.assert_array_equal(train, again[0])
    np.testing.assert_array_equal(test, again[1])


def test_validation_and_missing_values() -> None:
    frame = sample()
    frame["koi_period"] = frame["koi_period"].astype(object)
    frame.loc[0, "koi_period"] = "bad"
    assert pd.isna(validate(frame).loc[0, "koi_period"])
    with pytest.raises(ValueError, match="missing columns"):
        validate(frame.drop(columns="koi_depth"))
    frame.loc[0, "kepid"] = None
    with pytest.raises(ValueError, match="kepid"):
        validate(frame)


def test_no_fetch_requires_cache(tmp_path) -> None:
    with pytest.raises(RuntimeError, match="existing cache"):
        load_data(path=tmp_path / "missing.csv", allow_fetch=False)


def test_candidate_exports_are_ranked_and_bounded(tmp_path, monkeypatch) -> None:
    class StubModel:
        classes_ = np.array([0, 1])

        def predict_proba(self, X: pd.DataFrame) -> np.ndarray:
            assert list(X.columns) == FEATURES
            scores = np.linspace(0.1, 0.9, len(X))
            return np.column_stack([1 - scores, scores])

    monkeypatch.setattr(predict, "ARTIFACTS", tmp_path)
    monkeypatch.setattr(predict.joblib, "load", lambda _: StubModel())
    _, _, _, candidates = partition(validate(sample()))
    ranked = predict.score_candidates(candidates, top_k=5)
    assert ranked.shape == (40, 3)
    assert ranked.probability_confirmed.is_monotonic_decreasing
    assert len(pd.read_csv(tmp_path / "top_candidates.csv")) == 5
    assert len(pd.read_json(tmp_path / "top_candidates.json")) == 5
