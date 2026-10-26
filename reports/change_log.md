# Change Log

**Dates:** 25–26 October 2026
**Scope:** notebooks `01`–`04`; the files they regenerate in `outputs/` and `reports/figures/`; and `main.tex`.

Section numbers match the review checklist (fixes 1–10). Two extra fixes found along the way are listed as A and B. Cell numbers refer to the notebooks as they are now. All four notebooks run top to bottom without errors.

Every number below matches `main.tex`. Each `main.tex` figure was checked against the output files after the last rerun.

---

## Summary

| # | Fix | Notebook | Effect on the data |
|---|---|---|---|
| 1 | Tiny-bin definition in equal-width binning | 04 | Equal-width tiny bins 1 → 0 |
| 2 | Remove `days_to_next_encounter` (target leakage) | 03 | Stage 3: 97 → 96 columns; Stage 4: 106 → 105 |
| 3 | Map payer labels to documented codes | 02 | 495 labels recoded; 13 → 8 labels |
| 4 | Standardize pharmacy admission IDs | 01 | Pharmacy coverage 84.53% → 96.19% |
| 5 | Cohort eligibility: remove expired and hospice stays | 02 | 792 stays removed; 20,140 → 19,348 rows |
| 6 | Outlier statistics and skewness before/after | 02 | New `outlier_summary_statistics.csv` |
| 7 | Missingness heatmap | 02 | New `stage2_missingness_heatmap.png` |
| 8 | Classify every categorical column | 03 | New `stage3_categorical_classification.csv` |
| 9 | Scaler per feature group | 03 | New `stage3_scaler_choices.csv`, `stage3_scaling_by_technique.csv` |
| 10 | Data reduction step | 04 | New `stage5_reduced.csv` (19,348 × 82), `reduction_decisions.csv` |
| A | Convert documented missing-value codes | 02 | 5,401 values set to missing |
| B | Merge race synonyms | 02 | 1,767 labels merged; 8 → 5 categories |

Final dataset sizes:

| Stage | Rows | Columns |
|---|---:|---:|
| Stage 1 (integrated) | 20,140 | 48 |
| Stage 2 (cleaned cohort) | 19,348 | 48 |
| Stage 3 (transformed) | 19,348 | 96 |
| Stage 4 (discretized) | 19,348 | 105 |
| Reduced | 19,348 | 82 |

---

## 1. Equal-width binning counted empty bins as tiny bins

**Notebook:** `04_data_discretization.ipynb`, cell 7.

**What was wrong.** The equal-width function counted tiny bins as `(counts < 30)`. The equal-frequency and k-means functions used `((counts > 0) & (counts < 30))`. The report defines a tiny bin as a *non-empty* bin with fewer than 30 records, so a zero-count bin was being counted as both empty and tiny. The only case was procedure count at k = 8, whose fourth bin has 0 records.

**What changed.** All three methods now use the same definition.

**Impact.** Equal-width now shows 1 empty bin and 0 tiny bins (was 1 and 1).

## 2. `days_to_next_encounter` leaked the target into the transformed data

**Notebook:** `03_data_transformation.ipynb`:
- cell 147: the column is removed, with an assertion that checks it's gone;
- cell 141: the decision is recorded in `transformation_decisions.csv`;
- cell 60: a comment was updated.

**What was wrong.** The column was kept in `stage3_transformed.csv` and `stage4_discretized.csv`. It is recorded only after discharge, and it exists exactly when a readmission occurred (Stage 2's missingness report shows this), so its presence reveals the target. Task 3.1 forbids features that use the target.

**What changed.** The column is removed from Stage 3 onwards. It stays in `stage2_clean.csv`, because the missingness analysis describes it.

**Impact.**
- Stage 3: 97 → 96 columns.
- Stage 4: 106 → 105 columns.

## 3. Payer codes were only case-normalized, not mapped to the documented codes

**Notebook:** `02_data_cleaning.ipynb`, new markdown cell 118 and code cell 119, after the data-dictionary lookup in cell 117.

**What was wrong.** Cell 115 only stripped whitespace and uppercased the values, "retaining descriptive labels until their mappings are verified". Cell 117 then read the payer definitions from the dictionary, but the mapping was never applied. Five spelled-out labels stayed separate from their codes:

| Label | Rows | Documented code |
|---|---:|---|
| MEDICARE | 235 | MC |
| BLUECROSS | 87 | BC |
| HMO | 70 | HM |
| MEDICAID | 57 | MD |
| SELFPAY | 46 | SP |

In Stage 3, this gave a `MEDICARE` one-hot indicator separate from the `MC` reference level, and the other four labels were lumped into `Other_Rare`.

**What changed.** The five labels are mapped to their documented codes. An assertion checks that only the eight documented codes (MC, MD, HM, BC, SP, CP, OG, UN) remain. `UN` ("unknown") is a documented code, not a placeholder, so it stays a category.

**Impact.**
- 495 labels recoded; non-missing payer labels drop from 13 to 8.
- Counts across all 20,140 admissions: MC 5,354 → 5,589, BC 2,115 → 2,202, HM 1,709 → 1,779, MD 1,486 → 1,543, SP 944 → 990.
- Missing payer values are unchanged (6,633).
- The Stage 3 one-hot encoding now has 9 levels, all above 1%. That gives 8 indicators (was 10) and no `Other_Rare` group.

## 4. Pharmacy admission IDs were not standardized before the Stage 1 join

**Notebook:** `01_data_integration.ipynb`:
- cells 102–103: the ID repair;
- conflict-log cells 166, 169, 170, 174, 177, 179, 190 and 193: counts that had been typed in by hand are now computed from the data.

**What was wrong.** `medications.json` stores admission IDs in three formats: 17,025 integers, 980 digit strings and 1,367 strings with an `ADM-` prefix. Stage 1 compared the raw values with the integer IDs in `admissions.csv`, so the 2,347 string IDs never matched and were excluded. Stage 3 did strip the prefix, so the stages contradicted each other. Stage 2 then median-imputed 13 prescriptions for all 3,115 apparently unmatched admissions. For 2,347 of them, that replaced a real recorded count.

**What changed.** Every ID is converted to an integer (`strip → upper → remove "ADM-" → int64`); the IDs stay unique. Coverage is now reported before and after the repair, as Task 1.2 asks. The conflict-log entry "Medication records without matching admission" became "Inconsistent medication admission ID format", with status *Resolved*.

**Impact.**

| Measure | Before | After |
|---|---:|---:|
| Pharmacy records matching an admission | 17,025 | 19,372 |
| Pharmacy coverage of 20,140 admissions | 84.53% | 96.19% |
| Admissions without a pharmacy record | 3,115 | 768 |
| Admissions compared on medication count | 15,888 | 18,079 |
| …of which counts differ | 4,694 | 5,350 |
| Duplicate-admission conflicts resolved (JSON / available value) | 29 (26 / 3) | 30 (27 / 3) |
| …left unresolved (set to missing) | 6 | 5 |
| `prescription_count` values imputed in Stage 2 | 3,115 | 768 |
| Mean vs median imputation MAE | 3.3216 vs 3.3201 | 3.3626 vs 3.3596 |

The median is still chosen. The missingness evidence still holds: no association with admission type (p = 0.059), length of stay (p = 0.67) or medication-count missingness (p = 0.41).

## 5. Stays that cannot be readmitted were kept in the cohort

**Notebook:** `02_data_cleaning.ipynb`, new markdown cell 299 and code cell 300, just before the final export.

**What was wrong.** Task 2.3 asks whether every stay is eligible for 30-day readmission, but no rule checked this. Two discharge dispositions mean the patient cannot be readmitted, and none of those stays had a readmission recorded:

| Disposition | Meaning | Stays |
|---|---|---:|
| 11 | Expired | 385 |
| 13 | Hospice / home | 407 |

Keeping these stays lowers the readmission rate, and a model would learn that death "protects" against readmission.

**What changed.** These stays are removed from `stage2_clean.csv` onwards. `stage2_clean_audit.csv` keeps all 20,140 rows with a `cohort_excluded` flag, and the rule is row 21 of `validation_rules.csv`. The rule runs after the missingness diagnosis and imputation, so those still describe the full integrated population. The 1,449 admissions with an unknown disposition are kept: 24 from Stage 1 conflict resolution and 1,425 coded as NULL or not mapped (see fix A).

**Impact.**
- Rows from Stage 2 onwards: 20,140 → 19,348.
- 30-day readmission rate: 11.75% → 12.23% (+0.48 percentage points). This answers the Part 2 reflection question.

## 6. Outlier treatment had no before/after statistics or skewness

**Notebook:** `02_data_cleaning.ipynb`, new markdown cell 282 and code cell 283, after the outlier-decision table.

**What was missing.** Task 2.6 asks for summary statistics and skewness before and after treatment.

**What was added.** For nine variables, the cell compares each column before treatment with the column used afterwards: count, mean, median, standard deviation, min, max and skewness. The variables are weight and height; length of stay, lab procedure, medication and procedure counts; and sodium, creatinine and glucose. Results are in `outputs/outlier_summary_statistics.csv`.

**Result.**
- Medians barely move, while maxima and skewness drop sharply. For example, length-of-stay skewness goes from 28.57 to 2.14, sodium from 44.63 to 0.02, and weight from 18.16 to 0.26.
- Creatinine (8.89 → 11.68) and glucose (0.33 → 0.89) become *more* skewed. Correcting their unit errors moved those values into the normal range, leaving the genuine high tail.
- `main.tex` uses this as the brief's "case where removing outliers would have been harmful".

## 7. No missingness heatmap

**Notebook:** `02_data_cleaning.ipynb`, new markdown cell 297 and code cell 298. They sit after every missingness-report row has been added, so all 27 variables are included.

**What was added.** A two-panel figure, `reports/figures/stage2_missingness_heatmap.png`: missing values for 2,000 sampled admissions (seed 42), and the φ correlation between missingness indicators.

**Result.** Only 9 of 351 variable pairs have |φ| ≥ 0.3. Patient ID and both name fields are always missing together (φ = 1.0), with sex (0.445) and date of birth (0.380) partly following them. All of these trace back to the 59 admissions with no registration record.

## 8. No classification of categorical columns

**Notebook:** `03_data_transformation.ipynb`, new markdown cell 73 and code cell 74.

**What was missing.** Task 3.4 asks for every categorical or identifier-like column to be classified, with its encoding justified.

**What was added.** All 27 such columns now have a type, encoding and rationale, saved to `outputs/stage3_categorical_classification.csv`. The type counts are:
- 2 identifiers and 3 dates
- 2 binary nominal and 1 binary
- 4 nominal and 4 high-cardinality nominal
- 4 numeric-coded nominal and 2 ordinal
- 4 audit flags and 1 target

An assertion fails if any text or boolean column is unclassified. Building this table exposed fixes A and B.

## 9. One scaler for everything, and no statement of which methods need scaling

**Notebook:** `03_data_transformation.ipynb`, new markdown cell 67 and code cell 68. The scaling entry in the decisions table (cell 141) was also updated.

**What was missing.** Task 3.3 asks for a scaler per feature group and a statement of which techniques need scaling.

**What was added.** A rule based on the scaling experiment:
- features already on a 0–1 scale: no scaling;
- maximum |z| above 6: robust scaling;
- everything else: z-score.

**Result.**
- Only `num_lab_procedures_imputed` gets robust scaling: max |z| = 8.15, and its interquartile range is 9% of the min–max range.
- The other seven features use z-score; the largest max |z| among them is 5.61.
- `abnormal_lab_fraction` and the indicator columns are left unscaled.
- The choices are in `outputs/stage3_scaler_choices.csv`. `outputs/stage3_scaling_by_technique.csv` lists nine techniques and whether each needs scaling.

## 10. No data reduction step

**Notebook:** `04_data_discretization.ipynb`, new markdown cell 33 and code cell 34.

**What was missing.** The brief's pipeline ends with "→ Reduction", but no step or report section covered it.

**What was added.** A step that keeps one analysis-ready representation per variable. It writes `outputs/stage5_reduced.csv` (19,348 × 82), and each removal is logged with its evidence in `outputs/reduction_decisions.csv`. It removes 24 columns:

| Removed | Evidence |
|---|---|
| 3 date columns | Represented by age, length of stay and history features |
| `postal_code` | Quasi-identifier, 910 values |
| `sex_clean` | 97.9% agreement with `gender_clean`; 281 vs 1 missing |
| `los_hours_clean` | r = 0.925 with `time_in_hospital_clean` |
| `prescription_count_imputed`, `unique_generic_drugs` | 95.0% equal to / r = 0.994 with `total_prescriptions` |
| `allergy_record_available` | r = 1.000 with `medication_record_available` |
| `diag_1_clean`, `diag_1_category`, `diag_1_chapter`, `dx_group` | Superseded by `diag_1_adaptive`; `dx_group` is 97.3% determined by chapter |
| `age_group`, `age_broad_group` | Detailed age group chosen in Task 4.3 |
| 4 entropy-bin columns | Cut points fitted with the target on all rows |
| 4 audit flags | 98.5–100% one value |
| `readmitted_clean` | Replaced by binary `readmitted_30d` (12.23%) |

Checks after reduction found no near-zero-variance features and no numeric pairs with |r| > 0.95.

---

## A. Documented missing-value codes were treated as real categories

**Notebook:** `02_data_cleaning.ipynb`, new markdown cell 295 and code cell 296.

**What was wrong.** Appendix A.7 defines several codes that mean "no value", but they were kept as ordinary categories. Task 2.1 requires every missing-value encoding to be converted:

| Field | Codes (meaning) | Admissions |
|---|---|---:|
| `admission_type_id` | 5 Not available / 6 NULL / 8 Not mapped | 981 / 798 / 805 |
| `discharge_disposition_id` | 18 NULL / 25 Not mapped | 1,224 / 201 |
| `admission_source_id` | 17 NULL | 1,392 |

**What changed.** These 5,401 values are now missing. The originals are kept in `<column>_original` in the audit file. Each field gets a missingness-report row (27 variables in total) and the conversion is a validation rule (row 20). It runs after the missingness tests and the Random Forest imputation, which use admission type as a grouping variable and model input, so those results are unchanged.

## B. Race synonyms were kept as separate categories

**Notebook:** `02_data_cleaning.ipynb`, cell 140.

**What was wrong.** The race map kept White, Black and Latino separate from Caucasian, AfricanAmerican and Hispanic. The cell comment said this was deliberate, but they are spellings of the same self-reported group.

**What changed.** White → Caucasian (1,373), Black → AfricanAmerican (355), Latino → Hispanic (39). That's 1,767 labels merged, taking race from 8 categories to 5. Missing race values are unchanged.

Neither A nor B changed any Stage 3–5 result: shapes, skewness, encoding correlations, binning, information gain and reduction all came out identical.

---

## Report (`main.tex`) changes

- **Restored from git.** `main.tex` had disappeared from the folder on 26 October. It was restored from the staged git copy (341 lines) and edited from there.
- **Figure paths.** `\graphicspath{{reports/figures/}{figures/}}` is used, and the `figures/` prefix was removed from every `\includegraphics`. The images are now found when compiling from the project root, and from a `figures/` folder on Overleaf.
- **Corrections from the first review.** The patient match rate is 91.36% (was 91.35%). There are 11 sex and 18 race labels plus blanks (was 12 and 19, which counted blanks as a label).
- **Content.** Every figure affected by fixes 1–10, A and B was updated. New text covers:
  - the cohort rule and readmission-rate reflection;
  - the payer, race and missing-code standardization;
  - the heatmap;
  - the outlier table and the creatinine/glucose case;
  - the scaler per group and the categorical classification;
  - the leakage audit of `days_to_next_encounter`;
  - a new Data Reduction section.

  Appendices B–E have new rows, files and tables.
- **Trim to 8 pages.** No evidence was removed:
  - The row waterfall, imputation, skewness, scaling, binning and entropy tables are now single-column.
  - The diagnosis and age hierarchy tables are merged into one.
  - The 2-row leakage table became one sentence (the figure shows the same comparison), and the source-overview table became one sentence.
  - The ten-feature table moved to Appendix D and the reduction table to Appendix E.
  - `num_lab_procedures_imputed` is shortened to `num_lab_procs_imputed` in the skewness table, and the entropy boundaries are rounded to 2–3 decimals.
- **Result.** The main text runs from page 2 to page 9 (8 pages), and the appendices from page 10 to page 18. `pdflatex` compiles cleanly on two passes, with one negligible overfull box (0.5 pt).

## Notebook housekeeping

- **Typed-in counts.** Counts in notebook `01` that had been typed in by hand are now computed, so they can't go stale.
- **Stage 3 assertion.** The check `shape == (20140, 97)` became a check against the actual row count and 96 columns.
- **Markdown with old numbers.** These cells now match the outputs:
  - `03`: cells 41 and 48 (skewness tables), 128 and 132 (admission counts);
  - `04`: cell 22.
- **Notebook outputs.** The committed notebooks had their outputs cleared. They are now saved *with* outputs, which matches the brief's "executed top to bottom". Clearing them doesn't affect `outputs/`.

## Not yet done

- Checklist items 11–17: lab value aggregation, the person-level train/test split, the train/test leakage experiment, train-only entropy bins, train/test information gain, entity resolution, and the final rerun.
- The Part 1 reflection questions in `main.tex`.
- The `stage*_report.md` files, which still have old numbers.
