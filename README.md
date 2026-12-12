# Hospital Readmission: Preprocessing, EDA, Clustering and Classification

A three-part Python and Jupyter project on 30-day hospital readmission (`readmitted_30d`). The patients are synthetic.

| Part | Brief | Notebooks | Report |
|---|---|---|---|
| 1. Preprocessing | `instructions/assignment1.pdf` | 01–04 | `reports/preprocessing/main.pdf` |
| 2. Exploratory analysis | `instructions/assignment2.pdf` | 05 | `reports/eda/hospital_readmissions_eda_report.pdf` |
| 3. Clustering and classification | `instructions/assignment3.pdf` | 06–08 | `reports/assignment3/main.pdf` |

## Layout

```text
data/                 raw extracts (patients.csv, admissions.csv, labs.csv, medications.json, data_dictionary.md)
instructions/         assignment briefs
notebooks/            01–08, run in order
outputs/              generated datasets and decision tables
outputs/assignment3/  Part 3 summary tables (tracked)
models/assignment3/   Part 3 fitted pipelines (tracked)
reports/              Part 1–3 reports, figures and stage reports
```

## Setup

Python 3.15 and the packages in `requirements.txt`. LaTeX with `latexmk` is only needed to rebuild the PDFs.

```bash
python -m venv .venv
source .venv/bin/activate        # Windows: .\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
```

Keep the raw files in `data/` under their original names. Run each notebook top to bottom, in numerical order. Every notebook reads the previous one's outputs from `outputs/`.

## Part 1: Preprocessing (notebooks 01–04)

| Notebook | Stage | Main output |
|---|---|---|
| `01_data_integration` | Integrates the four sources into one row per admission | `stage1_integrated.csv` |
| `02_data_cleaning` | Standardises, deduplicates and validates the data, removes 792 expired or hospice stays, handles missing values and outliers | `stage2_clean.csv` |
| `03_data_transformation` | Feature engineering, skew transforms, scaling and encoding | `stage3_transformed.csv` |
| `04_data_discretization` | Binning and concept hierarchies (Stage 4), then feature reduction (Stage 5) | `stage5_reduced.csv` |

The final dataset, `outputs/stage5_reduced.csv`, has 19,348 admissions and 82 columns. 12.23% of admissions were readmitted within 30 days. `reports/stage1_*` to `stage4_*` and `reports/change_log.md` record the decisions.

## Part 2: Exploratory analysis (notebook 05)

`05_eda_data_overview` describes how readmitted patients differ, with figures in `outputs/figures/`. Readmission rises most clearly with age and prior admissions.

## Part 3: Clustering and classification (notebooks 06–08)

`06_data_split` splits by patient, 80:20, so no patient is in both sets: 15,504 training admissions (12.31% readmitted) and 3,844 test admissions (11.94%). It writes `outputs/stage6_train.csv` and `outputs/stage6_test.csv`. Missing values are left for the model pipelines to handle.

`07_clustering` clusters the training set on eight numeric features, using K-means for k = 2–10 and an 18-setting DBSCAN grid.

| Method | Settings | Clusters | Noise | Silhouette | Davies–Bouldin |
|---|---|---:|---:|---:|---:|
| K-means | k=4, n_init=10 | 4 | 0% | 0.127 | 2.024 |
| DBSCAN | eps=1.4, min_samples=32 | 2 | 10.8% | 0.156 | 2.279 |

The K-means segments have readmission rates from 5.4% to 19.9%. DBSCAN's noise points have the highest rate, 23.2%.

`08_classification` compares logistic regression and a random forest on 74 features. Both use the same patient-grouped 5-fold CV, are tuned on average precision, and take an out-of-fold F1-optimal threshold. Test results are the mean of 10 runs:

| Model | Precision | Recall | F1 | Accuracy |
|---|---:|---:|---:|---:|
| Majority baseline | 0.000 | 0.000 | 0.000 | 0.881 |
| Rule: age ≥ 65 and ≥ 2 prior admissions | 0.328 | 0.277 | 0.300 | 0.846 |
| Logistic regression (L1, C=0.1) | 0.316 | 0.435 | 0.364 | 0.818 |
| Random forest (500 trees, min leaf 25) | 0.295 | 0.462 | 0.358 | 0.802 |

A paired patient bootstrap puts the F1 difference (RF − LR) at −0.007, 95% CI [−0.028, 0.015], so neither model is meaningfully better. Notebook 08 takes about 7 minutes on 10 CPU cores.

The fitted pipelines in `models/assignment3/` include their preprocessing: `kmeans_pipeline.joblib`, `dbscan_pipeline.joblib`, `logistic_regression_pipeline.joblib` and `random_forest_pipeline.joblib`. `clustering_features.joblib` and `classification_metadata.joblib` hold the feature lists and decision thresholds. Only load Joblib files from a trusted source.

## Rebuilding the reports

```bash
cd reports/preprocessing && latexmk -pdf main.tex
```

The Part 3 report's tables come from `outputs/assignment3/*.csv`. Regenerate them after re-running notebooks 07 and 08:

```bash
python reports/assignment3/make_tables.py
cd reports/assignment3 && latexmk -pdf main.tex
```

## Git and data

`.gitignore` excludes the virtual environment, caches, LaTeX build files, the raw data and most generated CSVs (`outputs/*.csv`). A few small decision tables, `outputs/assignment3/` and `models/assignment3/` are tracked. Check that sharing is permitted before publishing raw data or patient-level outputs.
