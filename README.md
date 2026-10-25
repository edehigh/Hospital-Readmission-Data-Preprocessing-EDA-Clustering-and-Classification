# Data Assignment

## Hospital Readmission Data Preprocessing

This repository contains a hospital readmission data preprocessing project implemented using Python and Jupyter Notebook. The project processes hospital datasets through four sequential stages: data integration, data cleaning, data transformation, and data discretization.

The notebooks generate processed datasets, validation records, summary reports, and visualizations.

## 1. Project Directory Structure

The project uses the following directory structure:

```text
Data_Assignment/
│
├── data/
│   └── raw/
│       ├── admissions.csv
│       ├── patients.csv
│       ├── labs.csv
│       ├── medications.json
│       └── data_dictionary.md
│
├── notebooks/
│   ├── 01_data_integration.ipynb
│   ├── 02_data_cleaning.ipynb
│   ├── 03_data_transformation.ipynb
│   └── 04_data_discretization.ipynb
│
├── outputs/
│
├── reports/
│   └── figures/
│
├── figures/
├── test_environment.ipynb
├── requirements.txt
├── README.md
└── .gitignore
```

The `data/raw/` directory contains the original datasets. The `outputs/` directory stores processed datasets and supporting CSV files. The `reports/` directory stores stage-specific Markdown reports, while `reports/figures/` stores generated visualizations.

## 2. Requirements

The project requires:

- Python and pip
- Jupyter Notebook or Visual Studio Code with the Jupyter extension
- Git for cloning the repository
- The Python packages listed in `requirements.txt`

The principal libraries include Pandas, NumPy, Matplotlib, Seaborn, Scikit-learn, SciPy, and OpenPyXL.

## 3. Download the Repository

Clone the repository using Git:

```bash
git clone https://github.com/Edehigh/Data-Assignment.git
```

Navigate to the project directory:

```bash
cd Data-Assignment
```

## 4. Set Up the Python Environment

Create a virtual environment:

```powershell
python -m venv .venv
```

Activate the environment in Windows PowerShell:

```powershell
.\.venv\Scripts\Activate.ps1
```

Install the required packages:

```powershell
python -m pip install -r requirements.txt
```

The dependencies are version-pinned in `requirements.txt` to support reproducibility.

## 5. Create the Required Directories

From the project root, create the directories using PowerShell:

```powershell
New-Item -ItemType Directory -Force -Path data/raw, outputs, reports, reports/figures, figures
```

This command creates missing directories without deleting existing ones.

The directory structure must be established before running the notebooks.

## 6. Place the Raw Datasets

Copy the original hospital datasets into the `data/raw/` directory.

The following filenames are required:

| Filename | Description |
|---|---|
| `admissions.csv` | Hospital admission and encounter records |
| `patients.csv` | Patient demographic information |
| `labs.csv` | Laboratory records |
| `medications.json` | Medication information |
| `data_dictionary.md` | Dataset field descriptions |

Do not rename these files, as the notebooks may reference their filenames directly.

**Important:** The raw CSV and JSON files are excluded from Git version control through `.gitignore`. They must be obtained separately and placed in the specified directory before executing the notebooks.

## 7. Run the Jupyter Notebooks

Open the project in Visual Studio Code or launch Jupyter Notebook.

Select the Python interpreter associated with the `.venv` virtual environment.

Run the notebooks in the following order:

### Stage 1: Data Integration

**Notebook:** `notebooks/01_data_integration.ipynb`

Integrates the hospital data sources, performs schema matching, and documents integration conflicts.

Principal output:

```text
outputs/stage1_integrated.csv
```

Report:

```text
reports/stage1_integration_report.md
```

### Stage 2: Data Cleaning

**Notebook:** `notebooks/02_data_cleaning.ipynb`

Performs data quality assessment, missing-value handling, duplicate management, and other cleaning operations.

Principal output:

```text
outputs/stage2_clean.csv
```

Report:

```text
reports/stage2_cleaning_report.md
```

### Stage 3: Data Transformation

**Notebook:** `notebooks/03_data_transformation.ipynb`

Performs feature engineering, encoding, numerical transformations, and related data preparation operations.

Principal output:

```text
outputs/stage3_transformed.csv
```

Report:

```text
reports/stage3_transformation_report.md
```

### Stage 4: Data Discretization

**Notebook:** `notebooks/04_data_discretization.ipynb`

Applies discretization methods and creates hierarchical representations for selected variables.

Principal output:

```text
outputs/stage4_discretized.csv
```

Report:

```text
reports/stage4_discretization_report.md
```

**Execution order is important.** Each subsequent stage uses results produced by an earlier stage. Execute all cells in each notebook sequentially before proceeding to the next notebook.

## 8. Generated Outputs

The project generates the following principal datasets:

| Stage | Generated dataset |
|---|---|
| Integration | `outputs/stage1_integrated.csv` |
| Cleaning | `outputs/stage2_clean.csv` |
| Transformation | `outputs/stage3_transformed.csv` |
| Discretization | `outputs/stage4_discretized.csv` |

Additional files in `outputs/` include missingness reports, audit records, validation rules, feature dictionaries, transformation decisions, encoding summaries, and discretization comparisons.

Stage-specific Markdown reports are stored in `reports/`.

Generated visualizations are stored in `reports/figures/`. The project also contains a top-level `figures/` directory.

## 9. Git Version Control

The `.gitignore` file excludes the virtual environment, Python cache files, notebook checkpoints, raw CSV/JSON datasets, and most generated CSV files.

Selected summary CSV files are permitted in Git, including:

- `feature_dictionary.csv`
- `transformation_decisions.csv`
- `skewness_comparison.csv`
- `stage3_onehot_encoding_summary.csv`

The original datasets should not be committed to the repository.

## 10. Reproducing the Preprocessing Pipeline

To reproduce the project results:

1. Clone the repository.
2. Create and activate the Python virtual environment.
3. Install the packages from `requirements.txt`.
4. Create the required project directories.
5. Place the original datasets in `data/raw/`.
6. Open the project in Jupyter Notebook or Visual Studio Code.
7. Execute the four preprocessing notebooks in numerical order.
8. Examine the generated datasets in `outputs/`, the reports in `reports/`, and the visualizations in `reports/figures/`.

The resulting files document the preprocessing operations and provide the processed hospital readmission dataset.


## Data Privacy and Availability

The original hospital datasets are not included in this GitHub repository as a precaution to protect data privacy and prevent the unintended distribution of potentially sensitive healthcare information.

The raw datasets are excluded from version control through the `.gitignore` configuration. Users wishing to reproduce the preprocessing pipeline must obtain the datasets from an authorized source and place them in the `data/raw/` directory using the filenames specified above.

The repository provides the preprocessing notebooks, documentation, and selected summary outputs to demonstrate the methodology without distributing the original datasets.