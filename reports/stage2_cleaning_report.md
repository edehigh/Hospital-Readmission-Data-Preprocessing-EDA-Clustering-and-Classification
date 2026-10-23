# Part 2: Data Cleaning and Validation Report

## 1. Introduction

This report describes the data cleaning, validation, missing-data analysis, imputation, and outlier treatment performed on the integrated hospital admissions dataset produced in Part 1.

The integrated dataset contained **20,140 admission records and 48 original columns**. The accompanying raw laboratory dataset contained **190,303 records**. The objective of Part 2 was to improve data quality and consistency while preserving the original observations and documenting the decisions made during cleaning.

The cleaning process addressed duplicate records, missing and inconsistent identifiers, date and length-of-stay errors, categorical inconsistencies, mixed measurement units, missing values, numerical outliers, laboratory results, and diagnosis-code formatting.

The final outputs include a cleaned admission-level dataset with **20,140 rows and 48 selected columns**, a complete audit dataset with **117 columns**, a cleaned laboratory dataset, and separate validation, missingness, and outlier-decision reports.

## 2. Data Cleaning and Standardization

### 2.1 Duplicate Records and Patient Identifiers

The integrated admission dataset contained 20,140 unique admission identifiers and no duplicate admission IDs. During integration, the raw admissions data had contained 300 duplicated admission identifiers, which were resolved before Part 2.

The laboratory dataset contained 1,884 exact duplicate records. These were removed, reducing the laboratory dataset from 190,303 to **188,419 records**.

Fifty-nine missing patient identifiers were recovered from the original admissions data, leaving no missing values in the cleaned patient identifier column.

Repeated patient identifiers across different admissions were retained because a patient may legitimately have multiple hospital admissions.

### 2.2 Date and Age Cleaning

Admission dates, discharge dates, and dates of birth were standardized into datetime formats.

Date-of-birth validation identified 98 sentinel dates recorded as `1900-01-01` and 30 dates occurring in the future. These were invalidated because they could not reliably represent patient birth dates.

The initial dataset contained **133 records where the discharge date preceded the admission date**. Of these, 102 were corrected using supporting length-of-stay information, and 29 were corrected after identifying a seven-year admission-date discrepancy supported by the recorded durations. Two chronology inconsistencies remained unresolved and were flagged.

A cleaned age variable was produced for all admissions using the following sources:

| Age source | Records |
|---|---:|
| Calculated from date of birth | 19,738 |
| Recorded numeric age | 372 |
| Midpoint of recorded age interval | 26 |
| Estimated from patient history | 4 |
| **Total** | **20,140** |

The four history-based age estimates remain unverified.

### 2.3 Length-of-Stay Validation

Hospital stay was examined using recorded days, recorded hours, admission dates, and discharge dates.

Initially, 78 admissions had recorded stays exceeding 30 days, while 263 admissions had a difference of at least 24 hours between the day-based and hour-based durations.

Using supporting date and duration evidence, 76 recorded day values and 184 recorded hour values were corrected. Three records retained duration-review flags because the available information did not fully resolve their inconsistencies.

The final cleaned hospital stay ranged from 1 to 30 days, with a mean of approximately **5.16 days** and a median of **4 days**.

Some corrected hour values represent calendar-day-based estimates rather than independently measured elapsed hours.

### 2.4 Categorical Data Standardization

Categorical variables were standardized to improve consistency while avoiding unsupported category assignments.

Gender variants such as `M`, `m`, and `male` were standardized to `Male`, while corresponding female variants were standardized to `Female`. Fourteen missing gender values were recovered from consistent patient histories, leaving one unresolved value.

Sex and gender were retained as separate variables because they should not be assumed to be interchangeable.

Race, ward, payer, medical specialty, readmission status, and HbA1c categories were also standardized. Category labels were merged only when their equivalence was sufficiently supported.

The readmission variable was standardized into three categories:

| Readmission category | Records |
|---|---:|
| `NO` | 12,221 |
| `<30` | 2,367 |
| `>30` | 5,552 |

Missing or unknown categories were retained as missing where no reliable replacement was available.

### 2.5 Weight and Height Standardization

Weight measurements were standardized to kilograms, including conversion of values recorded in pounds.

Twenty-five nonpositive weight values were invalidated. An additional 33 unusually low or extreme positive values were excluded from the analysis-specific weight column pending verification.

The cleaned weight data were also examined using the interquartile range (IQR). Although 108 values fell outside the calculated IQR fences, not all were treated as errors because statistical outlier status alone does not establish invalidity.

Height measurements were standardized to centimetres using conversions inferred from the observed value scales. This addressed 952 measurements initially outside the 100–220 cm screening range.

After standardization, 782 height values remained missing. Forty-six measurements outside the calculated IQR fences were retained as potentially plausible observations.

The inferred conversions were documented because the original unit labels were not independently verified for every record.

### 2.6 Laboratory Data Cleaning

Laboratory test names were standardized into eight groups: BUN, creatinine, glucose, HbA1c, hemoglobin, potassium, sodium, and white blood cell count.

Laboratory results were standardized to consistent units. A total of **13,234 records** received conversions based on their recorded units.

Further investigation identified apparent unit-label inconsistencies affecting 452 creatinine and 969 glucose measurements. These 1,421 values received inferred unit corrections supported by comparisons with measurements explicitly recorded in the alternative units.

For sodium, 16 apparent decimal-placement errors were provisionally corrected, while 11 zero measurements were invalidated.

Results outside supplied laboratory reference intervals were flagged rather than automatically removed. The investigation identified 16,481 results below and 30,935 above those intervals. These observations may reflect genuine clinical measurements rather than data-entry errors.

Among admissions with numeric HbA1c measurements, 128 discrepancies were identified between recorded HbA1c categories and a provisional category rule. These occurred near apparent category boundaries and were retained with review flags.

### 2.7 Diagnosis-Code Cleaning

The three diagnosis variables, `diag_1`, `diag_2`, and `diag_3`, were treated as strings because ICD-9-CM codes may contain decimal points, leading zeros, and alphabetic prefixes.

V-series and E-series codes were retained because these are recognized ICD-9-CM code families.

The cleaning identified 555 question-mark placeholders in `diag_2` and 1,434 in `diag_3`. These were converted to missing values in the cleaned columns.

Five additional values failed the expected ICD-9-CM diagnosis-code format check:

| Admission ID | Field | Recorded value |
|---|---|---|
| 500147 | `diag_2` | `31.0` |
| 518392 | `diag_2` | `34.8` |
| 518971 | `diag_1` | `81.1` |
| 515319 | `diag_1` | `38` |
| 505358 | `diag_1` | `44` |

These values were invalidated in the cleaned diagnosis fields and flagged for review. The original values were preserved in the audit dataset.

The final diagnosis missingness was:

| Cleaned field | Missing values |
|---|---:|
| `diag_1_clean` | 3 |
| `diag_2_clean` | 557 |
| `diag_3_clean` | 1,434 |

This validation checked expected diagnosis-code formatting but did not verify every code against an authoritative ICD-9-CM code list.

## 3. Data Validation

A total of **19 validation rules** were documented in `validation_rules.csv`. These covered admission identifier uniqueness, patient identifier completeness, date chronology, hospital-stay consistency, measurement validity, laboratory corrections, outlier flags, HbA1c discrepancies, and diagnosis-code formatting.

Some issues were corrected or invalidated, while others were retained with review flags. Flagging a value does not necessarily mean that the observation is erroneous.

### 3.1 Before-and-After Comparisons

| Data quality measure | Before cleaning | After cleaning |
|---|---:|---:|
| Missing patient identifiers | 59 | 0 |
| Invalid admission/discharge chronology | 133 | 2 |
| Hospital stays exceeding 30 days | 78 | 0 |
| Missing laboratory record counts | 138 | 0 |
| Nonpositive weights in validated measurements | 25 | 0 |
| Heights outside 100–220 cm screening range | 952 | 0 |
| Exact duplicate laboratory records | 1,884 | 0 |
| Invalid sodium values in validated measurements | 27 | 0 |

The improvements represent different types of cleaning actions. Some values were corrected using supporting evidence, while others were invalidated and recorded as missing rather than replaced with an assumed true value.

For example, the 11 invalid sodium zeros were excluded from validated measurements, while the other 16 sodium anomalies received provisional corrections.

## 4. Missing-Data Assessment

Missingness was assessed using descriptive statistics, source-data availability, categorical association tests, and comparisons of numerical distributions.

The analysis considered three missing-data mechanisms:

- **Missing Completely At Random (MCAR):** Missingness is independent of both observed and unobserved values.
- **Missing At Random (MAR):** Missingness may depend on observed variables.
- **Missing Not At Random (MNAR):** Missingness depends on information not adequately explained by observed variables, potentially including the missing values themselves.

Statistical associations with observed variables can provide evidence against MCAR and may support MAR as a plausible explanation. However, nonsignificant tests do not prove MCAR, and MNAR generally cannot be established from observed data alone.

### 4.1 Missingness Findings

The cleaning identified several important missingness patterns.

`A1C_result_clean` had 15,504 missing values, representing 76.98% of admissions. These were associated with the absence of recorded HbA1c tests rather than necessarily indicating a data-entry failure.

`days_to_next_encounter` had 12,221 missing values, corresponding to admissions without a subsequent encounter. This was treated as structural missingness.

`medical_specialty_clean` had 9,200 missing values (45.68%). Missingness was associated with admission type, with a chi-square test producing p < 0.001 and Cramér's V = 0.234. This provided evidence against MCAR and was compatible with MAR as a possible mechanism.

`payer_code_clean` had 6,633 missing values (32.93%). Missingness was also associated with admission type (p < 0.001, Cramér's V = 0.168).

Missing medication counts were associated with length of stay (Mann–Whitney test, p < 0.001), providing further evidence that missingness may depend on observed information.

Other investigated variables showed weaker or nonsignificant associations with the tested predictors. These findings were considered insufficient to establish a specific missingness mechanism.

The complete assessment of **25 variables**, including the three cleaned diagnosis fields, is documented in `missingness_report.csv`.

### 4.2 Missing Values Retained in the Final Dataset

The final 48-column admission dataset contains 32 columns without missing values and 16 columns with some missing values.

Missingness was retained where reliable replacement information was unavailable or where the absence of a value had a meaningful structural explanation.

This avoids introducing unsupported clinical, demographic, or administrative information.

## 5. Missing-Data Treatment (Task 2.5)

Task 2.5 required the selection and imputation of two numeric variables—one approximately symmetric and one skewed—and one categorical variable with substantial missingness.

Three variables were selected, and candidate imputation methods were evaluated using held-out observed values.

### 5.1 Approximately Symmetric Numeric Variable: Prescription Count

The `prescription_count` variable contained **3,115 missing values**.

Its observed distribution was approximately symmetric, with skewness of 0.150. Mean and median imputation were evaluated using a 20% holdout sample of observed values.

| Method | Mean absolute error |
|---|---:|
| Mean imputation | 3.3216 |
| Median imputation | 3.3201 |

Median imputation performed marginally better and was selected. Missing values were replaced with the observed median of **13**.

The resulting `prescription_count_imputed` column had no missing values.

The standard deviation decreased from approximately 4.36 among observed values to 4.01 after imputation, illustrating the reduction in variability associated with filling missing observations using a single value.

### 5.2 Skewed Numeric Variable: Laboratory Procedure Count

The `num_lab_procedures_clean` variable contained **1,046 missing or invalid sentinel values**.

The analysis distribution was positively skewed, with skewness of approximately 1.695.

Mean and median imputation were compared using a 20% holdout sample.

| Method | Mean absolute error |
|---|---:|
| Mean imputation | 11.9589 |
| Median imputation | 11.5500 |

Median imputation performed better and was selected. Missing values were replaced with the analysis median of **33**.

The resulting `num_lab_procedures_imputed` column had no missing values.

The 102 previously flagged extreme values were retained in this imputed column. A separate analysis-specific column excludes these observations for analyses where their influence is considered inappropriate.

### 5.3 Categorical Variable: Medical Specialty

The `medical_specialty_clean` variable contained **9,200 missing values**, representing 45.68% of admissions.

Mode imputation was compared against a Random Forest classifier using a stratified holdout evaluation.

| Method | Accuracy |
|---|---:|
| Mode imputation | 23.77% |
| Random Forest | 20.93% |

Mode imputation performed better in this comparison. Missing values were therefore replaced with the most frequent observed category, `InternalMedicine`.

The resulting `medical_specialty_imputed` column had no missing values.

However, the overall proportion assigned to `InternalMedicine` increased from approximately **12.91% to 58.59%**.

This substantial distributional change is an important limitation. Imputed specialties should not be interpreted as verified clinical classifications, and analyses sensitive to specialty distribution should consider using the non-imputed cleaned column.

### 5.4 Imputation Limitations

Single-value imputation can reduce variability, alter category proportions, and distort relationships among variables.

The imputed variables were therefore created as separate columns rather than overwriting the original observations.

The complete audit dataset retains the original and cleaned values together with imputation flags, allowing imputed observations to be identified during subsequent analysis.

## 6. Outlier Detection and Treatment

Outlier investigation covered more than the required five numeric variables, including weight, height, hospital stay, laboratory procedure count, medication count, procedure count, sodium, creatinine, and glucose.

Methods included domain-oriented validity checks, IQR screening, inspection of observed distributions, and comparison with related measurements.

Outliers were not automatically deleted. Decisions were based on the available evidence and the intended use of each variable.

### 6.1 Summary of Outlier Decisions

| Variable | Screening method | Affected records | Decision |
|---|---|---:|---|
| Weight | Nonpositive values | 25 | Invalidated |
| Weight | Below 20 kg or above 300 kg | 33 | Excluded from analysis-specific column |
| Weight | IQR fences | 108 | Reviewed; not all excluded |
| Height | IQR fences | 46 | Retained as potentially plausible |
| Hospital stay | Recorded duration above 30 days | 78 | Reconciled using supporting evidence |
| Laboratory procedure count | Count above 200 | 102 | Excluded from analysis-specific column |
| Medication count | Count above 25 | 57 | Excluded from analysis-specific column |
| Procedure count | Outside integer range 0–6 | 0 | Retained |
| Sodium | Values 0, 14, or 1400 | 27 | Corrected or invalidated |
| Creatinine | Recorded mg/dL values above 20 | 452 | Inferred unit correction |
| Glucose | Recorded mg/dL values below 20 | 969 | Inferred unit correction |

These categories are not necessarily mutually exclusive. For example, some weight observations appear in both the IQR screening results and the extreme-value review.

The full screening rules, affected counts, decisions, and justifications are documented in `outlier_decisions.csv`.

## 7. Final Data Quality Assessment

Following cleaning, the admission dataset contained **20,140 unique admissions** with no duplicate admission identifiers or missing cleaned patient identifiers.

The cleaned laboratory dataset contained **188,419 records** with no exact duplicates.

The three selected imputed variables had no missing values. However, other variables retained missing observations when imputation was unsupported or inappropriate.

The final 48-column admission dataset was designed for subsequent analysis, while the 117-column audit dataset preserves original fields, alternative cleaned and analysis-specific values, correction sources, and quality indicators.

The final files are:

| File | Purpose |
|---|---|
| `stage2_clean.csv` | Main cleaned admission-level dataset |
| `stage2_clean_audit.csv` | Complete cleaning and audit history |
| `validation_rules.csv` | Validation checks, violations, and actions |
| `missingness_report.csv` | Missingness rates, evidence, classifications, and treatment |
| `outlier_decisions.csv` | Numeric outlier screening and treatment decisions |
| `labs_stage2_clean.csv` | Cleaned laboratory observations |

## 8. Limitations

The following limitations remain:

1. **Unresolved chronology:** Two admissions retain invalid admission/discharge chronology, and three duration records require further review.
2. **Estimated ages:** Four ages were estimated from patient histories rather than verified birth dates.
3. **Inferred unit corrections:** Some weight, height, and laboratory conversions were inferred from observed value patterns and could not be independently verified.
4. **Outlier uncertainty:** Some unusual measurements may be genuine observations. Analysis-specific exclusions should not be interpreted as proof that the original values were incorrect.
5. **Missingness mechanisms:** The statistical tests cannot conclusively establish MCAR, MAR, or MNAR for every variable.
6. **Imputation uncertainty:** Median and mode imputation can distort distributions and relationships. Medical specialty imputation is particularly uncertain because of the high missingness rate.
7. **Diagnosis validation:** ICD-9-CM codes were checked for expected formatting, but not exhaustively validated against an authoritative code list.
8. **HbA1c categories:** The 128 boundary discrepancies were flagged rather than overwritten because the source classification rule was not fully verified.
9. **Duration estimation:** Some corrected hospital-stay hours were estimated from calendar-day information rather than independently observed elapsed time.
10. **Remaining missing values:** Some fields remain incomplete because the available data do not support reliable recovery or imputation.

## 9. Conclusion

Part 2 improved the quality of the integrated hospital admissions dataset through duplicate removal, identifier recovery, date and duration reconciliation, categorical standardization, measurement-unit harmonization, diagnosis-code validation, missing-data treatment, and outlier investigation.

The final cleaned dataset contains 20,140 admissions and 48 selected variables. The complete 117-column audit dataset and supplementary reports preserve the original observations, cleaning decisions, and unresolved uncertainties.

The cleaning approach prioritized consistency, traceability, and evidence-based correction rather than automatically deleting unusual observations or replacing all missing values.

The resulting datasets provide a more reliable and documented foundation for subsequent analysis while retaining the information needed to assess the effects and limitations of the cleaning decisions.