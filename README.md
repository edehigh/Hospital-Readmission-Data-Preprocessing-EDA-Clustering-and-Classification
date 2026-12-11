# Hospital Readmission Data Preprocessing, EDA, Clustering and Classification

This repository contains a three-part hospital readmission project, implemented in Python and Jupyter Notebook.

- **Part 1: Preprocessing** (`instructions/assignment1.pdf`) turns four raw hospital extracts into one documented, analysis-ready dataset with one row per admission. It runs through integration, cleaning, transformation, discretization and reduction.
- **Part 2: Exploratory data analysis** (`instructions/assignment2.pdf`) uses the Part 1 output to describe how patients readmitted within 30 days (`readmitted_30d`) differ from those who are not.

- **Part 3: Clustering and classification** identifies admission profiles and evaluates models for predicting 30-day readmission using patient-separated training and test datasets.

## 1. Project Directory Structure

```text
Hospital-Readmission-Data-Preprocessing-/
│
├── data/                          # Raw extracts (inputs to notebook 01)
│   ├── admissions.csv
│   ├── patients.csv
│   ├── labs.csv
│   ├── medications.json
│   └── data_dictionary.md
│
├── instructions/                  # Assignment briefs
│   ├── assignment1.pdf            # Part 1: preprocessing
│   └── assignment2.pdf            # Part 2: EDA
│
├── notebooks/
│   ├── 01_data_integration.ipynb
│   ├── 02_data_cleaning.ipynb
│   ├── 03_data_transformation.ipynb
│   ├── 04_data_discretization.ipynb   # Stage 4 and the final reduction step
│   ├── 05_eda_data_overview.ipynb     # Part 2 EDA
│   ├── 06_model_data_preparation.ipynb
│   ├── 07_clustering.ipynb
│   ├── 08_classification.ipynb
│   ├── 09_assignment3_data_split.ipynb     # Part 3 (Stages 9-11)
│   ├── 10_assignment3_clustering.ipynb
│   └── 11_assignment3_classification.ipynb
│
├── outputs/                       # Generated datasets and decision tables
│   ├── figures/                   # EDA figures (task2_*.png … task5_*.png)
│   └── assignment3/               # Stage 9-11 summary tables used by the Part 3 report (tracked)
│
├── models/                        # Generated fitted models and feature lists
│   └── assignment3/               # Stage 10-11 pipelines (tracked)
│
├── reports/
│   ├── preprocessing/             # Part 1 report (main.tex / main.pdf) and its figures
│   ├── eda/                       # Part 2 report (hospital_readmissions_eda_report.tex / .pdf)
│   ├── figures/assignment3/       # Clustering and classification figures (Stages 7-8)
│   ├── assignment3/               # Part 3 report (main.tex / main.pdf), figures/, tables/
│   ├── stage1_integration_report.md
│   ├── stage2_cleaning_report.md
│   ├── stage3_transformation_report.md
│   ├── stage4_discretization_report.md
│   └── change_log.md
│
├── requirements.txt               # Python dependencies
├── .gitignore
└── README.md
```

## 2. Requirements

- Python 3.14.0 (version used for the latest experiments)
- pip and Python venv
- Jupyter Lab/Notebook, or Visual Studio Code with the Jupyter extension
- A LaTeX distribution with `latexmk` (optional, only needed to rebuild the PDF reports)

The main libraries are pandas, NumPy, Matplotlib, Seaborn, scikit-learn, SciPy, statsmodels, RapidFuzz and OpenPyXL. Joblib and psutil are also used for model persistence and hardware documentation. Install dependencies from `requirements.txt`.

## 3. Set Up

Clone the project repository and open its root directory. In Windows PowerShell, create and activate a virtual environment and install the dependencies:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
```

In VS Code, select the `.venv` interpreter as the notebook kernel. Alternatively, launch JupyterLab if installed:

```powershell
python -m jupyter lab
```

## 4. Input Data

The notebooks read the raw extracts from `data/` using these exact filenames:

| Filename | Source system | Description |
|---|---|---|
| `patients.csv` | Registration | Patient demographic information |
| `admissions.csv` | Hospital information system | Hospital admission and encounter records |
| `labs.csv` | Laboratory | Laboratory results (long format) |
| `medications.json` | Pharmacy | Nested pharmacy records, one per admission |
| `data_dictionary.md` | — | Field descriptions |

Don't rename these files. The notebooks refer to them by name.

## 5. Run the Notebooks

Run the notebooks in numerical order and execute every cell from top to bottom. Each stage reads the outputs of the previous one from `outputs/`. Run the notebooks from the project environment, preserving the directory structure shown above.

### Stage 1: Data Integration

**Notebook:** `notebooks/01_data_integration.ipynb`

Profiles the four sources, matches schemas, repairs linking keys, brings labs and medications to one row per admission, and logs cross-source conflicts.

- Outputs: `outputs/stage1_integrated.csv`, `outputs/stage1_conflict_log.csv`, `outputs/stage1_schema_matching.csv`
- Report: `reports/stage1_integration_report.md`

### Stage 2: Data Cleaning

**Notebook:** `notebooks/02_data_cleaning.ipynb`

Standardises labels, sentinel codes, dates and units. Also resolves duplicates, applies validation rules (including cohort eligibility, which removes 792 expired or hospice stays), diagnoses and treats missing data, and handles outliers.

- Outputs: `outputs/stage2_clean.csv`, `outputs/labs_stage2_clean.csv`, `outputs/validation_rules.csv`, `outputs/missingness_report.csv`, `outputs/outlier_decisions.csv`, `outputs/outlier_summary_statistics.csv`
- Figure: `reports/preprocessing/stage2_missingness_heatmap.png`
- Report: `reports/stage2_cleaning_report.md`

### Stage 3: Data Transformation

**Notebook:** `notebooks/03_data_transformation.ipynb`

Builds point-in-time features, analyses skewness and transformations, compares scalers, encodes categoricals (including the target-encoding leakage experiment), and normalises drug names, allergies and discharge notes.

- Outputs: `outputs/stage3_transformed.csv`, `outputs/feature_dictionary.csv`, `outputs/transformation_decisions.csv`, `outputs/skewness_comparison.csv`, and other `outputs/stage3_*.csv` tables
- Figures: `reports/preprocessing/stage3_*.png`
- Report: `reports/stage3_transformation_report.md`

### Stage 4: Data Discretization

**Notebook:** `notebooks/04_data_discretization.ipynb`

Applies equal-width, equal-frequency, k-means and entropy-based binning, and builds concept hierarchies for diagnosis codes and age.

- Outputs: `outputs/stage4_discretized.csv`, `outputs/stage4_binning_comparison.csv`, `outputs/stage4_diagnosis_hierarchy.csv`, `outputs/stage4_age_hierarchy.csv`
- Report: `reports/stage4_discretization_report.md`

### Stage 5: Data Reduction

**Notebook:** the final section of `notebooks/04_data_discretization.ipynb`

Uses **rule-based feature selection**, supported by statistical checks and domain knowledge, to keep one suitable representation of each variable. Stage 4 keeps alternative raw, transformed, binned and hierarchical representations for comparison. Stage 5 removes unnecessary or problematic columns for the final dataset.

The reduction decisions cover:

- **Dates and quasi-identifiers:** remove dates that derived features already represent, and high-cardinality postal codes.
- **Redundant representations:** compare overlapping fields using agreement rates, correlations, and the diagnosis and age hierarchies.
- **Near-zero variance and audit fields:** remove selected low-information quality flags, and check the remaining features against a 98% dominant-value threshold.
- **Leakage risk:** remove supervised bins whose boundaries were fitted using the target across the complete dataset.
- **Target representation:** replace `readmitted_clean` with the binary `readmitted_30d` target.

`admission_id` and `patient_id_clean` stay in the dataset as record and patient identifiers, **not as predictive features**. The Stage 4 dataset is left unchanged. Each removed column is documented with its reason, evidence, and retained alternative where there is one.

- Outputs: `outputs/stage5_reduced.csv`, `outputs/reduction_decisions.csv`

**Result:** 19,348 admission records and **82 columns**, down from 105 columns after discretization. The code checks that admission IDs remain unique, the row count is unchanged, and no remaining feature violates its near-zero-variance or high-correlation screening thresholds.

### Part 2: Exploratory Data Analysis

**Notebook:** `notebooks/05_eda_data_overview.ipynb`

Explores `outputs/stage5_reduced.csv` using descriptive statistics and visualisation, without fitting predictive models. The five tasks cover:

1. Dataset overview, variable classification, numerical and categorical summaries, and remaining quality issues.
2. Univariate distributions and unusual patterns.
3. Numerical correlations, strongest feature pairs and categorical associations.
4. Readmission rates by age and prior admissions, length of stay by admission type, and a high-risk segment.
5. Readmitted versus non-readmitted comparisons, composite summary, five finding cards and recommendations.

- Figures: `outputs/figures/task*.png` (report copies in `reports/eda/`).
- Report: `reports/eda/hospital_readmissions_eda_report.tex` / `.pdf`.

### Part 3: Clustering and Classification

#### Stage 6: Model Data Preparation

**Notebook:** `notebooks/06_model_data_preparation.ipynb`

Validates the reduced dataset, inventories features, assesses leakage risks and creates an 80:20 patient-level split using `GroupShuffleSplit` (seed 42). No patient appears in both sets. Missing values are retained for model-specific preprocessing.

- Outputs: `outputs/stage6_train.csv`, `outputs/stage6_test.csv`, `outputs/model_feature_inventory.csv`.

#### Stage 7: Clustering

**Notebook:** `notebooks/07_clustering.ipynb`

Uses nine numerical features from the training set, with median imputation and standardisation. Compares K-Means (k=2–10) and DBSCAN (18 parameter combinations) using silhouette and Davies–Bouldin scores, stability or sensitivity checks, and cluster interpretability. PCA is used for visualisation only. Cluster profiles include numerical summaries, categorical modes and readmission rates with patient-level bootstrap 95% confidence intervals.

| Model | Selected configuration | Clusters | Silhouette | Davies–Bouldin | Noise (%) |
|---|---|---:|---:|---:|---:|
| K-Means | k=5, n_init=10 | 5 | 0.1045 | 2.1384 | 0.00 |
| DBSCAN | eps=1.5, min_samples=10 | 6 | 0.0725 | 2.7678 | 14.11 |

DBSCAN scores exclude noise. Both silhouette scores indicate weak separation; K-Means provides broader coverage and more balanced groups.

- Saved artifacts: `models/kmeans_model.joblib`, `models/dbscan_model.joblib`, `models/clustering_preprocessor.joblib`, `models/clustering_features.joblib`.

#### Stage 8: Classification

**Notebook:** `notebooks/08_classification.ipynb`

Compares majority-class and simple rule-based baselines with Logistic Regression and Random Forest using 73 predictors. Model pipelines handle missing values and categorical encoding; Logistic Regression also scales numerical features. Five-fold stratified group cross-validation is used for tuning, with F1-score as the primary metric. Both selected models use balanced class weights and a 0.5 classification threshold.

The selected Logistic Regression uses L2 regularisation with C=0.005; Random Forest uses 200 trees, maximum depth 12, minimum samples per leaf 15 and max_features=0.3. Final evaluation uses ten runs (seeds 42–51) on the same held-out test set.

| Model | Accuracy | Precision | Recall | F1-score |
|---|---:|---:|---:|---:|
| Majority-class baseline | 0.8806 | 0.0000 | 0.0000 | 0.0000 |
| Simple rule-based baseline | 0.8460 | 0.3282 | 0.2767 | 0.3002 |
| Logistic Regression | 0.6948 | 0.2241 | 0.6318 | 0.3309 |
| Random Forest | 0.7529 | 0.2550 | 0.5562 | 0.3497 |

The paired patient-level bootstrap (2,000 resamples) estimates an F1 improvement of 0.0188 for Random Forest, with a 95% confidence interval of [0.0022, 0.0349]. Logistic Regression has higher recall and lower training cost. Earlier full-dataset preprocessing introduces potential leakage, and external validation is still needed.

- Saved artifacts: `models/logistic_regression_model.joblib`, `models/random_forest_model.joblib`, `models/classification_features.joblib`.
- Both saved pipelines contain fitted preprocessing and reproduce the original seed-42 predictions after reloading.
- Part 3 figures: `reports/figures/assignment3/`.

### Part 3 (new implementation): Stages 9–11

A self-contained implementation of `instructions/assignment3.pdf`. It starts again from `outputs/stage5_reduced.csv` and does not use anything from Stages 6–8.

#### Stage 9: Data Split

**Notebook:** `notebooks/09_assignment3_data_split.ipynb`

Splits patients 80:20 with `GroupShuffleSplit` (seed 42): 15,504 training admissions (8,848 patients, 12.31% readmitted) and 3,844 test admissions (2,212 patients, 11.94%). No patient appears in both sets. Missing values are kept for in-pipeline handling.

- Outputs: `outputs/stage9_train.csv`, `outputs/stage9_test.csv` (local), `outputs/assignment3/split_summary.csv`.

#### Stage 10: Clustering (Task A)

**Notebook:** `notebooks/10_assignment3_clustering.ipynb`

Eight numeric features (max VIF 1.19), median imputation, z-scaling (robust scaling for `number_emergency`), all 15,504 training rows. K-means for k = 2–10 with a 10-seed stability check; DBSCAN over 18 (eps, min_samples) settings with a ±20% eps sensitivity check. Profiles are back-transformed, and readmission rates have Wilson and patient-bootstrap 95% CIs.

| Method | Settings | Clusters | Noise (%) | Silhouette | Davies–Bouldin |
|---|---|---:|---:|---:|---:|
| K-means | k=4, n_init=10 | 4 | 0.0 | 0.127 | 2.024 |
| DBSCAN | eps=1.4, min_samples=32 | 2 | 10.8 | 0.156 | 2.279 |

K-means segments range from 5.4% to 19.9% readmitted. DBSCAN noise points have a 23.2% rate.

#### Stage 11: Classification (Task B)

**Notebook:** `notebooks/11_assignment3_classification.ipynb`

Uses 74 features. `num_lab_procedures_imputed` and `medical_specialty_imputed` are excluded because they were imputed before the split; `age_detailed_group`, `weight_kg_analysis` and `medications_per_day` are excluded as redundant. Both models share the same patient-grouped 5-fold CV and are tuned on average precision. Each model's decision threshold is the out-of-fold F1 optimum on the training set. Each model is refitted 10 times (seeds 0–9) and scored on the test set.

| Model | Precision | Recall | F1 | Accuracy |
|---|---:|---:|---:|---:|
| Majority baseline | 0.000 | 0.000 | 0.000 | 0.881 |
| Simple rule (age ≥ 65 and ≥ 2 prior admissions) | 0.328 | 0.277 | 0.300 | 0.846 |
| Logistic regression (L1, C=0.1) | 0.316 | 0.435 | 0.364 | 0.818 |
| Random forest (500 trees, min leaf 25, max_features 0.2) | 0.295 | 0.462 | 0.358 | 0.802 |

A paired patient-level bootstrap (2,000 resamples) gives ΔF1 (RF − LR) = −0.007, 95% CI [−0.028, 0.015], so there is no meaningful difference between the models.

- Saved pipelines in `models/assignment3/`: `kmeans_pipeline.joblib`, `dbscan_pipeline.joblib`, `logistic_regression_pipeline.joblib`, `random_forest_pipeline.joblib`, plus `clustering_features.joblib` and `classification_metadata.joblib` (feature lists and thresholds). Each pipeline contains its preprocessing and is reload-checked in its notebook.
- Report: `reports/assignment3/main.pdf`. Its tables are generated from `outputs/assignment3/*.csv` by `reports/assignment3/make_tables.py`.

## 6. Dataset Sizes

| Stage | Dataset | Rows | Columns |
|---|---|---:|---:|
| 1 Integration | `outputs/stage1_integrated.csv` | 20,140 | 48 |
| 2 Cleaning (eligible cohort) | `outputs/stage2_clean.csv` | 19,348 | 48 |
| 3 Transformation | `outputs/stage3_transformed.csv` | 19,348 | 96 |
| 4 Discretization | `outputs/stage4_discretized.csv` | 19,348 | 105 |
| 5 Reduction | `outputs/stage5_reduced.csv` | 19,348 | 82 |

| 6 Training | `outputs/stage6_train.csv` | 15,504 | 82 |
| 6 Test | `outputs/stage6_test.csv` | 3,844 | 82 |

The training and test sets contain 8,848 and 2,212 unique patients, respectively.

`reports/change_log.md` records the review fixes behind these figures.

## 7. Reports

- **Part 1:** `reports/preprocessing/main.tex` (compiled to `main.pdf`). The figures sit next to the `.tex` file. To rebuild:

  ```bash
  cd reports/preprocessing && latexmk -pdf main.tex
  ```

- **Part 2:** `reports/eda/hospital_readmissions_eda_report.tex` (compiled to the `.pdf` beside it).

- **Part 3:** `reports/assignment3/main.tex` (compiled to `main.pdf`), with figures in `reports/assignment3/figures/`. To rebuild after re-running notebooks 10 and 11:

  ```bash
  python reports/assignment3/make_tables.py
  cd reports/assignment3 && latexmk -pdf main.tex
  ```

## 8. Git Version Control

`.gitignore` excludes the virtual environment, Python caches, notebook checkpoints and most generated CSV files (`outputs/*.csv`). These summary tables are allowed into Git:

- `feature_dictionary.csv`
- `transformation_decisions.csv`
- `skewness_comparison.csv`
- `stage3_onehot_encoding_summary.csv`

Other stage outputs, including `stage5_reduced.csv`, are generated locally and aren't committed by default. The Part 3 summary tables in `outputs/assignment3/` and the fitted pipelines in `models/assignment3/` are committed, so the models can be shared (Task C1).

Keep raw data, patient-level outputs and fitted model artifacts local unless distribution is permitted. Review `.gitignore` before committing. Load Joblib artifacts only from trusted sources.

## 9. Reproducing the Pipeline

1. Clone the repository, create and activate `.venv`, and run `python -m pip install -r requirements.txt`.
2. Check that the five input files are in `data/`.
3. Run notebooks `01` to `04` in order to regenerate the Stage 1–5 outputs.
4. Run notebook `05` to regenerate the EDA figures.
5. Run notebook `06` to create the patient-level training and test datasets.
6. Run notebook `07` to regenerate clustering results, figures and model artifacts.
7. Run notebook `08` to regenerate classification results, figures and validated pipelines.
8. For the new Part 3 implementation, run notebooks `09`, `10` and `11` in order (notebook `11` takes about 7 minutes on 10 CPU cores).
9. Optionally rebuild the available PDF reports with `latexmk`.

The final analysis dataset is `outputs/stage5_reduced.csv` (**19,348 rows × 82 columns**).

## Data Privacy

All patients in this dataset are synthetic (see Appendix A of `instructions/assignment1.pdf`). The raw extracts are currently stored in `data/`. Before publishing this repository, or any generated patient-level output, check that sharing it is permitted.
