"""Create consistent, high-resolution report charts."""
from __future__ import annotations

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from sklearn.metrics import ConfusionMatrixDisplay

from .train import ARTIFACTS


def save_plots(metrics: dict, predictions: pd.DataFrame) -> None:
    """Write confusion matrix, learning curve, importances and score distribution."""
    plt.style.use("seaborn-v0_8-whitegrid")
    def save(fig: plt.Figure, name: str) -> None:
        fig.tight_layout()
        fig.savefig(ARTIFACTS / name, dpi=180, bbox_inches="tight")
        plt.close(fig)

    fig, ax = plt.subplots(figsize=(6, 5))
    ConfusionMatrixDisplay(np.array(metrics["models"]["random_forest"]["confusion_matrix"]),
                           display_labels=["False positive", "Confirmed"]).plot(ax=ax, cmap="Blues", colorbar=False)
    ax.grid(False)
    ax.set_title("Random forest · held-out stars")
    save(fig, "confusion_matrix_rf.png")

    curve = pd.DataFrame(metrics["learning_curve"])
    fig, ax = plt.subplots(figsize=(7, 4))
    ax.plot(curve.fraction * 100, curve.f1, marker="o", color="#176b87")
    ax.set(xlabel="Training stars used (%)", ylabel="Held-out F1", ylim=(0, 1), title="Random forest learning curve")
    save(fig, "learning_curve_f1.png")

    imp = pd.read_csv(ARTIFACTS / "feature_importances.csv").sort_values("importance")
    fig, ax = plt.subplots(figsize=(7, 5))
    ax.barh(imp.feature, imp.importance, color="#176b87")
    ax.set(xlabel="Impurity-based importance", title="Random forest feature importances")
    save(fig, "feature_importances.png")

    fig, ax = plt.subplots(figsize=(7, 4))
    ax.hist(predictions.probability_confirmed, bins=np.linspace(0, 1, 21), color="#176b87", edgecolor="white")
    ax.set(xlabel="Estimated probability of confirmed class", ylabel="Candidates", title="Candidate scores")
    save(fig, "candidate_prob_dist.png")
