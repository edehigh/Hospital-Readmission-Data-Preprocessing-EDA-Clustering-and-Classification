# Hospital Readmission Data Preprocessing and EDA

This repository contains a two-part hospital readmission project, implemented in Python and Jupyter Notebook.

- **Part 1: Preprocessing** (`instructions/assignment1.pdf`) turns four raw hospital extracts into one documented, analysis-ready dataset with one row per admission. It runs through integration, cleaning, transformation, discretization and reduction.
- **Part 2: Exploratory data analysis** (`instructions/assignment2.pdf`) uses the Part 1 output to describe how patients readmitted within 30 days (`readmitted_30d`) differ from those who are not.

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
│   └── 05_eda_data_overview.ipynb     # Part 2 EDA
│
├── outputs/                       # Generated datasets and decision tables
│   └── figures/                   # EDA figures (task2_*.png … task5_*.png)
│
├── reports/
│   ├── preprocessing/             # Part 1 report (main.tex / main.pdf) and its figures
│   ├── eda/                       # Part 2 report (hospital_readmissions_eda_report.tex / .pdf)
│   ├── stage1_integration_report.md
│   ├── stage2_cleaning_report.md
│   ├── stage3_transformation_report.md
│   ├── stage4_discretization_report.md
│   └── change_log.md
│
├── pyproject.toml                 # Pinned dependencies
├── uv.lock
└── README.md
```

## 2. Requirements

- Python 3.15 or later (see `requires-python` in `pyproject.toml`)
- [uv](https://docs.astral.sh/uv/) to manage the environment
- Jupyter Lab/Notebook, or Visual Studio Code with the Jupyter extension
- A LaTeX distribution with `latexmk` (optional, only needed to rebuild the PDF reports)

The main libraries are pandas, NumPy, Matplotlib, Seaborn, scikit-learn, SciPy, statsmodels, RapidFuzz and OpenPyXL. Exact versions are pinned in `pyproject.toml` and `uv.lock`.

## 3. Set Up

Clone the repository:

```bash
git clone https://github.com/edehigh/Hospital-Readmission-Data-Preprocessing-.git
```

```bash
cd Hospital-Readmission-Data-Preprocessing-
```

Create the virtual environment (`.venv/`) and install the locked dependencies:

```bash
uv sync
```

Start Jupyter from that environment:

```bash
uv run jupyter lab
```

In VS Code, select the `.venv` interpreter as the notebook kernel.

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

Run the notebooks in numerical order and execute every cell from top to bottom. Each stage reads the outputs of the previous one from `outputs/`. All paths are relative to `notebooks/`.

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

Explores `outputs/stage5_reduced.csv` with statistics and visualisation only (no predictive models). It covers a data overview, univariate distributions, numeric correlations and categorical associations, readmission patterns and a high-risk segment, and a composite summary with finding cards and recommendations.

- Figures: `outputs/figures/task*.png` (copies used by the report are in `reports/eda/`)
- Report: `reports/eda/hospital_readmissions_eda_report.pdf`

## 6. Dataset Sizes

| Stage | Dataset | Rows | Columns |
|---|---|---:|---:|
| 1 Integration | `outputs/stage1_integrated.csv` | 20,140 | 48 |
| 2 Cleaning (eligible cohort) | `outputs/stage2_clean.csv` | 19,348 | 48 |
| 3 Transformation | `outputs/stage3_transformed.csv` | 19,348 | 96 |
| 4 Discretization | `outputs/stage4_discretized.csv` | 19,348 | 105 |
| 5 Reduction | `outputs/stage5_reduced.csv` | 19,348 | 82 |

`reports/change_log.md` records the review fixes behind these figures.

## 7. Reports

- **Part 1:** `reports/preprocessing/main.tex` (compiled to `main.pdf`). The figures sit next to the `.tex` file. To rebuild:

  ```bash
  cd reports/preprocessing && latexmk -pdf main.tex
  ```

- **Part 2:** `reports/eda/hospital_readmissions_eda_report.tex` (compiled to the `.pdf` beside it).

## 8. Git Version Control

`.gitignore` excludes the virtual environment, Python caches, notebook checkpoints and most generated CSV files (`outputs/*.csv`). These summary tables are allowed into Git:

- `feature_dictionary.csv`
- `transformation_decisions.csv`
- `skewness_comparison.csv`
- `stage3_onehot_encoding_summary.csv`

Other stage outputs, including `stage5_reduced.csv`, are generated locally and aren't committed by default.

## 9. Reproducing the Pipeline

1. Clone the repository and run `uv sync`.
2. Check that the five input files are in `data/`.
3. Run notebooks `01` to `04` in order to regenerate the Stage 1–5 outputs.
4. Run notebook `05` to regenerate the EDA figures.
5. Optionally rebuild the PDF reports with `latexmk`.

The final analysis dataset is `outputs/stage5_reduced.csv` (**19,348 rows × 82 columns**).

## Data Privacy

All patients in this dataset are synthetic (see Appendix A of `instructions/assignment1.pdf`). The raw extracts are currently stored in `data/`. Before publishing this repository, or any generated patient-level output, check that sharing it is permitted.
