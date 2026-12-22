# Project 4 · Kepler Exoplanet Classifier

Classify Kepler Objects of Interest (KOIs) using NASA archive measurements, compare two models on unseen stars, and rank remaining candidates for follow-up.

<!-- Add a project demo GIF or screenshot here after running the Streamlit viewer. -->
<!-- ![Classifier demo](docs/demo.gif) -->

## Run in VS Code

Use Python 3.10–3.14. Open the repository folder and select its virtual environment as the VS Code interpreter after creating it.

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python main.py
```

Once dependencies are installed, **`python main.py`** runs the entire workflow. On macOS or Linux, activate with `source .venv/bin/activate`.

```powershell
python main.py --refresh           # Fetch a fresh archive snapshot
python main.py --no-fetch --top-k 25 # Require the local cache
python -m pytest
python -m streamlit run app.py
```

Copy `.env.example` to `.env` to customize `NASA_TAP_TIMEOUT` in seconds if needed. The first run needs internet access. Training several 300-tree forests can take a few minutes.

## Data source and pull date

The [NASA Exoplanet Archive TAP service](https://exoplanetarchive.ipac.caltech.edu/TAP/sync) supplies selected columns from the `cumulative` table as CSV. The first run caches the response in `data/raw/koi_cumulative.csv`. The UTC pull timestamp is recorded in `data/raw/koi_cumulative.date` and updated on refresh. Check that file for the snapshot date used in your run. Raw data and generated artifacts are excluded from Git.

## Method and leakage controls

The target is `CONFIRMED` = 1 and `FALSE POSITIVE` = 0. `CANDIDATE` rows are excluded from training and evaluation and scored after fitting. Other dispositions are excluded.

The feature allowlist is exactly `koi_period`, `koi_duration`, `koi_depth`, `koi_prad`, `koi_teq`, `koi_insol`, `koi_model_snr`, `koi_steff`, and `koi_srad`. Dispositions, `koi_score`, `koi_fpflag_*`, identifiers and all other columns stay out of the model inputs. Disposition and vetting flags can encode the outcome directly. Including them would inflate apparent performance. The archive may also contain derived quantities affected by follow-up observations, so this retrospective experiment cannot establish prospective performance.

The split uses `GroupShuffleSplit(n_splits=1, test_size=0.2, random_state=42)` with `kepid` as the group. An assertion verifies that no star appears in both sets. Median imputation is fitted inside each model pipeline using training data only. Logistic regression additionally scales features. The random forest uses 300 trees and seed 42.

Precision, recall and F1 refer to the confirmed class. The learning curve uses nested subsets of training stars and evaluates each on the same held-out stars. Repeated inspection of this set can influence future decisions, so use a separate validation set for tuning. Candidate scores are uncalibrated model estimates and do not establish planetary status.

## Outputs

`artifacts/` contains the saved random forest, `metrics.json`, `feature_importances.csv`, all ranked `candidate_predictions.csv`, and `top_candidates.csv` and `.json`. Charts include `confusion_matrix_rf.png`, `learning_curve_f1.png`, `feature_importances.png`, and `candidate_prob_dist.png`. The viewer reads these files after training.

## Example verified run

The December 22, 2026 archive snapshot contained 9,564 rows, including 7,587 labeled objects and 1,977 candidates. Held-out F1 was 0.744 for logistic regression and 0.897 for the random forest. This verification used the existing environment with scikit-learn 1.8.0, pandas 3.0.2 and NumPy 2.4.1. Retrain with `python main.py --no-fetch` after installing the pinned requirements to produce a model compatible with your environment. Saved scikit-learn models are version-sensitive.

## What I would do differently

I would evaluate on a time-separated snapshot to measure performance on newly observed targets. I would compare permutation importance and calibrated probabilities against the current impurity-based rankings and raw scores. I would add nested, star-grouped validation before tuning model parameters.

## Resume bullet template

Built a reproducible NASA KOI classification pipeline with star-grouped evaluation, achieving held-out F1 of **[F1 from metrics.json]** and ranking **[candidate count]** candidates for review.
