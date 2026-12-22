"""Run the complete Kepler classifier workflow from the repository root."""
from __future__ import annotations

import argparse
import os
from pathlib import Path

from src.data import load_data, partition
from src.plots import save_plots
from src.predict import score_candidates
from src.train import train


def main() -> None:
    """Parse options and run acquisition, training, reporting and scoring."""
    parser = argparse.ArgumentParser(description=__doc__)
    group = parser.add_mutually_exclusive_group()
    group.add_argument("--refresh", action="store_true", help="Download a fresh NASA CSV")
    group.add_argument("--no-fetch", action="store_true", help="Use existing cache only")
    parser.add_argument("--top-k", type=int, default=25, help="Number of ranked candidates to export")
    args = parser.parse_args()
    if args.top_k < 1:
        parser.error("--top-k must be positive")
    os.chdir(Path(__file__).resolve().parent)
    try:
        frame = load_data(refresh=args.refresh, allow_fetch=not args.no_fetch)
        X, _, _, candidates = partition(frame)
        print(f"Rows: raw={len(frame)}, labeled={len(X)}, candidates={len(candidates)}")
        metrics = train(frame)
        predictions = score_candidates(candidates, args.top_k)
        save_plots(metrics, predictions)
    except (RuntimeError, ValueError, OSError) as exc:
        parser.exit(1, f"Pipeline failed: {exc}\n")
    print("Reports and model saved in artifacts/")


if __name__ == "__main__":
    main()
