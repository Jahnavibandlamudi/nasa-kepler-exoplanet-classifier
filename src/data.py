"""NASA KOI data acquisition, validation and star-grouped splitting."""
from __future__ import annotations

import io
import os
from pathlib import Path

import numpy as np
import pandas as pd
import requests
from dotenv import load_dotenv
from sklearn.model_selection import GroupShuffleSplit

FEATURES = ["koi_period", "koi_duration", "koi_depth", "koi_prad", "koi_teq",
            "koi_insol", "koi_model_snr", "koi_steff", "koi_srad"]
REQUIRED = ["kepid", "kepoi_name", "koi_disposition", *FEATURES]
RAW_PATH = Path("data/raw/koi_cumulative.csv")
TAP_URL = "https://exoplanetarchive.ipac.caltech.edu/TAP/sync"


def validate(frame: pd.DataFrame) -> pd.DataFrame:
    """Validate required columns and coerce invalid feature values to missing."""
    missing = set(REQUIRED) - set(frame.columns)
    if missing or frame.empty:
        raise ValueError(f"Empty KOI data or missing columns: {sorted(missing)}")
    frame = frame.loc[:, REQUIRED].copy()
    ids = pd.to_numeric(frame["kepid"], errors="coerce")
    if ids.isna().any() or (~np.isfinite(ids)).any() or (ids <= 0).any() or (ids % 1 != 0).any():
        raise ValueError("Invalid kepid values; every row needs a positive integer star ID")
    frame["kepid"] = ids.astype("int64")
    frame["koi_disposition"] = frame["koi_disposition"].astype("string").str.strip().str.upper()
    for col in FEATURES:
        frame[col] = pd.to_numeric(frame[col], errors="coerce").replace([np.inf, -np.inf], np.nan)
    return frame


def load_data(refresh: bool = False, path: Path = RAW_PATH, allow_fetch: bool = True) -> pd.DataFrame:
    """Read the cache or fetch the selected cumulative table columns as CSV."""
    load_dotenv()
    try:
        if not allow_fetch and (refresh or not path.exists()):
            raise ValueError("--no-fetch requires an existing cache and cannot be combined with --refresh")
        if refresh or not path.exists():
            query = f"SELECT {', '.join(REQUIRED)} FROM cumulative"
            response = requests.get(TAP_URL, params={"query": query, "format": "csv"},
                                    timeout=float(os.getenv("NASA_TAP_TIMEOUT", "180")))
            response.raise_for_status()
            frame = validate(pd.read_csv(io.StringIO(response.text)))
            path.parent.mkdir(parents=True, exist_ok=True)
            temporary = path.with_suffix(".tmp")
            temporary.write_bytes(response.content)
            temporary.replace(path)
            from datetime import datetime, timezone
            path.with_suffix(".date").write_text(datetime.now(timezone.utc).isoformat(), encoding="utf-8")
            return frame
        return validate(pd.read_csv(path))
    except (requests.RequestException, OSError, ValueError, pd.errors.ParserError) as exc:
        raise RuntimeError(f"Could not fetch or read KOI CSV ({path}): {exc}") from exc


def partition(frame: pd.DataFrame) -> tuple[pd.DataFrame, pd.Series, pd.Series, pd.DataFrame]:
    """Separate labeled features, targets, star groups and candidate records."""
    labeled = frame[frame.koi_disposition.isin(["CONFIRMED", "FALSE POSITIVE"])].copy()
    candidates = frame[frame.koi_disposition.eq("CANDIDATE")].copy()
    y = labeled.koi_disposition.map({"CONFIRMED": 1, "FALSE POSITIVE": 0}).astype(int)
    return labeled[FEATURES], y, labeled.kepid, candidates


def grouped_split(X: pd.DataFrame, y: pd.Series, groups: pd.Series) -> tuple[np.ndarray, np.ndarray]:
    """Return deterministic row indices with disjoint star groups."""
    train, test = next(GroupShuffleSplit(n_splits=1, test_size=0.2, random_state=42).split(X, y, groups))
    overlap = set(groups.iloc[train]) & set(groups.iloc[test])
    assert not overlap, f"Star leakage detected: {len(overlap)} overlapping kepid values"
    return train, test
