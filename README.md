<div align="center">

# 🪐 Kepler Exoplanet Classifier

### 🌌 Exploring Worlds Beyond Our Solar System with Machine Learning

![Python](https://img.shields.io/badge/Python-3.10+-3776AB?style=for-the-badge&logo=python&logoColor=white)
![Machine Learning](https://img.shields.io/badge/Machine%20Learning-Scikit--learn-F7931E?style=for-the-badge&logo=scikitlearn&logoColor=white)
![Streamlit](https://img.shields.io/badge/Dashboard-Streamlit-FF4B4B?style=for-the-badge&logo=streamlit&logoColor=white)
![NASA](https://img.shields.io/badge/Data-NASA%20Exoplanet%20Archive-0B3D91?style=for-the-badge&logo=nasa&logoColor=white)

**A complete machine learning pipeline that classifies Kepler objects and ranks potential exoplanet candidates using real NASA data.**

</div>

---

## 🌍 Project Overview

The Kepler Space Telescope discovered thousands of objects that could be planets outside our solar system. Some are confirmed exoplanets, while others are false positives.

This project uses machine learning to distinguish between these classes and prioritize remaining candidates for further investigation.

It combines automated NASA data retrieval, data preprocessing, model training, evaluation, candidate prediction, and an interactive space-themed dashboard.

## ✨ Key Features

- 🛰️ **NASA Data Integration** — Fetches Kepler data directly from the NASA Exoplanet Archive.
- 🧹 **Data Preprocessing** — Validates data and handles missing numerical values.
- 🧠 **Machine Learning** — Trains Logistic Regression and Random Forest models.
- 🌟 **Leakage Prevention** — Separates training and testing data by star.
- 📊 **Model Evaluation** — Calculates precision, recall, F1-score and confusion matrices.
- 🔭 **Candidate Ranking** — Predicts scores for unclassified exoplanet candidates.
- 🎨 **Interactive Dashboard** — Explore results through the custom Kepler Observatory interface.
- 📁 **Exportable Results** — Saves predictions, charts, metrics and trained models.

## 🖥️ Dashboard Preview

The **Kepler Observatory** dashboard features a cosmic dark theme, interactive visualizations and three dedicated views.

<!-- Add your dashboard screenshot here after uploading it to docs/dashboard.png -->
<!-- ![Kepler Observatory Dashboard](docs/dashboard.png) -->

| View | Description |
|---|---|
| 🌌 Overview | Explore model performance and the candidate constellation |
| 🔭 Candidate Atlas | Search, filter, sort and inspect candidates |
| 🧪 Model Laboratory | Analyze confusion matrices, learning curves and feature importance |

## 🏆 Model Performance

Results from the December 22, 2026 NASA archive snapshot.

| Metric | Logistic Regression | Random Forest |
|---|---:|---:|
| Precision | 71.5% | **88.5%** |
| Recall | 77.5% | **90.8%** |
| F1-score | 74.4% | **89.7%** |

### 📈 Dataset Statistics

| Dataset | Count |
|---|---:|
| Total KOIs | 9,564 |
| Labeled objects | 7,587 |
| Unclassified candidates | 1,977 |
| Training rows | 6,041 |
| Testing rows | 1,546 |
| Overlapping stars | 0 |

*Results may change as NASA updates its archive.*

## 🛠️ Tech Stack

| Technology | Purpose |
|---|---|
| Python | Main programming language |
| Pandas | Data manipulation |
| NumPy | Numerical operations |
| Scikit-learn | Machine learning and evaluation |
| Matplotlib | Visualization and charts |
| Streamlit | Interactive dashboard |
| Requests | NASA API communication |
| Joblib | Model serialization |
| Python-dotenv | Environment configuration |
| Pytest | Automated testing |
| NASA TAP API | Astronomical data source |

## ⚙️ How It Works

```text
NASA Exoplanet Archive
          ↓
    Fetch and Cache Data
          ↓
    Validate Features
          ↓
    Group by Star ID
          ↓
     Train/Test Split
          ↓
   ┌───────────────┐
   │   Logistic    │
   │  Regression   │
   └───────────────┘
          +
   ┌───────────────┐
   │ Random Forest │
   └───────────────┘
          ↓
    Evaluate Models
          ↓
    Rank Candidates
          ↓
   Kepler Observatory
```

## 🔬 Machine Learning Features

The model uses nine numerical features.

| Feature | Meaning |
|---|---|
| `koi_period` | Orbital period |
| `koi_duration` | Transit duration |
| `koi_depth` | Transit depth |
| `koi_prad` | Estimated planetary radius |
| `koi_teq` | Equilibrium temperature |
| `koi_insol` | Incident stellar flux |
| `koi_model_snr` | Signal-to-noise ratio |
| `koi_steff` | Stellar effective temperature |
| `koi_srad` | Stellar radius |

### Classification Labels

- 🟢 `CONFIRMED` → 1
- 🔴 `FALSE POSITIVE` → 0
- 🟡 `CANDIDATE` → Scored after training

## 🛡️ Data Leakage Prevention

The project uses a strict feature allowlist.

Columns such as `koi_score`, `koi_fpflag_*` and disposition labels are excluded because they can reveal information directly related to the target.

Training and testing are grouped using `kepid` so that objects orbiting the same star cannot appear in both sets. Imputation and scaling are fitted inside the training pipelines.

This makes the evaluation more meaningful for unseen stars.

## 📂 Project Structure

```text
nasa-kepler-exoplanet-classifier/
│
├── app.py
├── main.py
├── README.md
├── requirements.txt
├── .env.example
├── .gitignore
│
├── .streamlit/
│   └── config.toml
│
├── src/
│   ├── __init__.py
│   ├── data.py
│   ├── train.py
│   ├── predict.py
│   └── plots.py
│
├── tests/
│   └── test_pipeline.py
│
├── data/
│   └── raw/
│
└── artifacts/
    ├── metrics.json
    ├── random_forest.joblib
    ├── candidate_predictions.csv
    ├── top_candidates.csv
    ├── top_candidates.json
    ├── feature_importances.csv
    ├── confusion_matrix_rf.png
    ├── learning_curve_f1.png
    ├── feature_importances.png
    └── candidate_prob_dist.png
```

Raw data and generated artifacts are created locally when the pipeline runs.

## 🚀 Getting Started

### 1. Clone the Repository

```powershell
git clone https://github.com/Jahnavibandlamudi/nasa-kepler-exoplanet-classifier.git
cd nasa-kepler-exoplanet-classifier
```

### 2. Create a Virtual Environment

```powershell
python -m venv .venv
```

Activate it on Windows.

```powershell
.\.venv\Scripts\Activate.ps1
```

On macOS or Linux.

```bash
source .venv/bin/activate
```

### 3. Install Dependencies

```powershell
python -m pip install -r requirements.txt
```

### 4. Run the Pipeline

```powershell
python main.py
```

This automatically fetches NASA data, trains the models, evaluates performance and exports predictions.

### 5. Launch the Dashboard

```powershell
python -m streamlit run app.py
```

Open the local URL displayed in your terminal.

## 🎛️ Additional Commands

Refresh the NASA dataset.

```powershell
python main.py --refresh
```

Use cached data and export the top 25 candidates.

```powershell
python main.py --no-fetch --top-k 25
```

Run automated tests.

```powershell
python -m pytest
```

## 📊 Generated Visualizations

The pipeline generates four publication-ready charts.

- **Confusion Matrix** — Shows correct and incorrect classifications.
- **Learning Curve** — Shows F1-score as training data increases.
- **Feature Importance** — Highlights influential model features.
- **Candidate Score Distribution** — Shows the distribution of candidate scores.

## 🌟 Example Predictions

| KOI | Model Score |
|---|---:|
| K01145.01 | 100.0% |
| K02217.01 | 99.3% |
| K01861.01 | 99.0% |
| K00935.04 | 98.7% |
| K01331.01 | 98.7% |

These are model estimates from the verified run. Independent astronomical confirmation is required to establish planetary status.

## 🧪 Testing

The project includes automated tests covering

- Feature isolation and label mapping
- Star-grouped train/test splitting
- Missing-value handling
- Cached data requirements
- Ranked candidate exports

**Latest test result — 5 passed.**

## 🌐 Data Source

Data is retrieved from the [NASA Exoplanet Archive](https://exoplanetarchive.ipac.caltech.edu/) through its [TAP service](https://exoplanetarchive.ipac.caltech.edu/TAP/sync).

The pipeline queries the `cumulative` table and stores a local CSV cache. The UTC pull timestamp is recorded alongside the cache.

## 🔮 Future Improvements

- Evaluate models using time-separated data snapshots.
- Calibrate candidate probabilities and compare feature importance methods.
- Add star-grouped cross-validation for model tuning.
- Explore classification using raw Kepler light curves.

## 👩‍💻 Author

**Jahnavi Bandlamudi**

[![GitHub](https://img.shields.io/badge/GitHub-Jahnavibandlamudi-181717?style=for-the-badge&logo=github&logoColor=white)](https://github.com/Jahnavibandlamudi)

---

<div align="center">

### ⭐ If you found this project interesting, consider giving it a star!

**Built with Python, Machine Learning and a curiosity for the universe.**

</div>
