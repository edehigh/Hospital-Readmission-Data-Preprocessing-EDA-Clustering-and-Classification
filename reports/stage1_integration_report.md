# Part 1: Data Integration Report

**Project:** From Raw Records to Analysis-Ready Data - Hospital Readmission Data

## 1. Introduction

The objective of this stage was to integrate patient, admission, laboratory, and medication records into a single dataset suitable for subsequent data cleaning and analysis. The four source files were `patients.csv`, `admissions.csv`, `labs.csv`, and `medications.json`.

The integration used admission records as the primary dataset, with one row representing one hospital admission. Patient records were linked using patient identifiers, while laboratory and medication records were matched using admission identifiers.

The process involved standardizing identifiers, resolving duplicate and conflicting records, matching schemas, and aggregating laboratory and medication information. The resulting dataset contains **20,140 admission records and 48 columns**, with no duplicate admission identifiers.

The output of this stage is `stage1_integrated.csv`, supported by a conflict-resolution log and a schema-matching table.

## 2. Data Sources and Schema Matching

The integration involved four datasets containing different types of hospital information.

| Data Source | Description | Matching Field |
|---|---|---|
| `admissions.csv` | Hospital admission records | `admission_id`, `pat_id` |
| `patients.csv` | Patient demographic information | `patient_id` |
| `labs.csv` | Laboratory test records | `admission_id` |
| `medications.json` | Medication and prescription records | `admission_id` |

### 2.1 Schema Matching

The admission dataset served as the primary dataset. Patient records were matched by linking `pat_id` in `admissions.csv` to `patient_id` in `patients.csv`. Laboratory and medication records were linked using `admission_id`.

Before matching patient records, inconsistent patient identifiers were standardized by removing whitespace and hyphens, converting letters to uppercase, and formatting numeric-only identifiers. This improved matching for 1,708 admission records.

Laboratory records were aggregated by admission to produce the total number of laboratory records and counts for eight standardized laboratory test categories. Similarly, medication records were processed to calculate prescription counts. Both `prescriptions` and `meds` were recognized as valid JSON field names.

Some fields represented related information but were retained separately. For example, `gender` and `sex` came from different datasets, while `num_medications` and `prescription_count` were not assumed to be equivalent.

A complete field-level schema-matching table covering all 48 columns of the integrated dataset is provided in `stage1_schema_matching.csv`.

## 3. Data Integration Procedure

The datasets were integrated using Python and pandas. The process involved the following steps.

### 3.1 Patient Identifier Standardization

Patient identifiers in the admission dataset contained inconsistent formats, including differences in capitalization, whitespace, hyphens, and numeric-only identifiers. These identifiers were standardized before matching them with the patient dataset.

The standardization improved patient matching for 1,708 admission records. A left join was then performed to preserve all admissions, including 59 admissions without matching patient records.

### 3.2 Duplicate and Conflicting Admission Records

The admission dataset contained 210 exact duplicate rows and 90 admission identifiers with conflicting records. Exact duplicates were removed, while conflicting records were examined based on the affected fields.

Conflicting length-of-stay values were resolved using admission and discharge dates. Medication-count conflicts were resolved using JSON prescription counts where appropriate or existing nonmissing values. Six medication-count conflicts remained unresolved and were set to missing. Conflicting discharge-disposition values were also set to missing.

These operations produced 20,140 unique admission records.

### 3.3 Laboratory Data Integration

Exact duplicate laboratory records were removed, and laboratory records without matching admissions were excluded from the integrated dataset.

Laboratory test names were standardized into eight categories. The matched records were then grouped by admission identifier to calculate total laboratory record counts and individual test counts.

The resulting laboratory summaries were merged with the admission dataset using a left join, preserving admissions without laboratory records.

### 3.4 Medication Data Integration

Medication information was extracted from `medications.json`. Because prescription lists appeared under either `prescriptions` or `meds`, both field names were supported during extraction.

The number of prescriptions was calculated for each admission and merged with the integrated dataset using `admission_id`. Admissions without matching medication records were retained with missing prescription counts.

The original `num_medications` field and the derived `prescription_count` field were retained separately because their values did not always agree.

### 3.5 Final Integration

The final integrated dataset contains 20,140 rows and 48 columns, with one row representing one hospital admission. Validation confirmed that every admission identifier was unique.

The integrated dataset was saved as `stage1_integrated.csv` for subsequent cleaning and analysis.

## 4. Integration Conflicts and Resolution

Several data conflicts and inconsistencies were identified during integration. These included duplicate records, inconsistent identifiers, conflicting admission values, unmatched records, and differences between related fields across datasets.

### 4.1 Duplicate and Conflicting Records

The admission dataset contained 210 exact duplicate rows and 90 admission identifiers with conflicting records. The conflicting records involved length of stay (31 admissions), medication counts (35 admissions), and discharge disposition (24 admissions).

Length-of-stay conflicts were resolved using admission and discharge dates. Of the 35 medication-count conflicts, 29 were resolved using supporting information, while six remained unresolved and were assigned missing values. Conflicting discharge-disposition values were set to missing.

Additionally, 1,884 exact duplicate laboratory records were removed.

### 4.2 Identifier and Schema Inconsistencies

Inconsistent patient identifier formats initially prevented some admissions from matching patient records. Standardizing the identifiers improved matching for 1,708 admission records.

The medication JSON file also contained inconsistent field names. Specifically, 978 records used `meds` instead of `prescriptions`. Both structures were supported during extraction.

Laboratory test names were standardized by mapping 32 distinct labels into eight test categories. However, 3,373 matched laboratory records had missing test names. These records contributed to total laboratory counts but were excluded from individual test counts.

### 4.3 Unmatched Records

Some records could not be linked across the datasets. These included:

- 59 admissions without matching patient records.
- 760 laboratory records associated with 723 unmatched admission identifiers.
- Medication records associated with 2,347 unmatched admission identifiers.
- 138 admissions without matching laboratory records.
- 3,115 admissions without matching medication records.

Unmatched laboratory and medication records were excluded from the integrated dataset because they could not be reliably assigned to an existing admission. However, admissions without matching patient, laboratory, or medication information were retained through left joins.

### 4.4 Medication Count Discrepancies

A comparison between admission medication counts and JSON prescription counts identified 4,694 mismatches among the admission records compared.

These differences were documented rather than automatically corrected because the two fields were not confirmed to represent identical measurements. Both were retained in the integrated dataset for further examination.

### 4.5 Conflict Resolution Documentation

All 16 identified integration issues were recorded in `stage1_conflict_log.csv`, including their sources, affected counts, counting units, and resolution decisions.

Where reliable supporting information was unavailable, conflicting values were left missing rather than replaced with unsupported assumptions.

## 5. Integration Results and Validation

The integration produced a single admission-level dataset combining hospital admissions, patient demographics, laboratory summaries, and medication counts.

### 5.1 Final Dataset

The final integrated dataset contains **20,140 rows and 48 columns**, with each row representing one hospital admission.

The 48 columns consist of:

- 28 admission-related fields.
- 10 patient-related fields.
- 9 laboratory summary fields.
- 1 medication prescription-count field.

The dataset was saved as `stage1_integrated.csv`.

### 5.2 Integration Coverage

The integration retained all 20,140 unique admissions after resolving duplicate and conflicting admission records.

Patient matching left 59 admissions without corresponding patient records. Laboratory summaries were available for 20,002 admissions, leaving 138 admissions without laboratory records. Medication records matched 17,025 admissions, leaving 3,115 admissions without medication information.

These unmatched admissions were retained in the integrated dataset, with missing values in the corresponding fields.

### 5.3 Validation Results

The integrated dataset was checked to confirm that:

- It contained 20,140 admission records.
- All 20,140 admission identifiers were unique.
- No duplicate admission identifiers remained.
- Laboratory records were aggregated to the admission level before merging.
- Medication prescription counts were linked using admission identifiers.
- All 48 output columns were documented in the schema-matching table.

The schema-matching table was also validated, confirming 48 mappings, no missing target-field mappings, and no duplicate target fields.

### 5.4 Output Files

Part 1 produced three deliverables:

1. `stage1_integrated.csv` — the integrated admission-level dataset.
2. `stage1_conflict_log.csv` — the documented integration issues and resolution decisions.
3. `stage1_schema_matching.csv` — the complete field-level schema-matching table.

These outputs provide the foundation for the next stage of data cleaning and preprocessing.

## 6. Reflection Questions

### 6.1 Why might a wrong merge be worse than a missed merge here?

A wrong merge can associate one patient's admission with another patient's medical information, such as laboratory results, medications, or demographic details. This introduces inaccurate information into the integrated dataset and may lead to misleading analysis or incorrect hospital readmission predictions.

A missed merge, on the other hand, leaves some information unavailable, but the missing values can be identified and handled during preprocessing. For example, we retained 59 admissions without matching patient records rather than incorrectly assigning them to other patients.

Therefore, a missed merge is generally preferable to a wrong merge because missing information is easier to identify than incorrectly linked patient records.

### 6.2 What would change if you resolved entities after computing prior-visit counts?

Computing prior-visit counts before resolving patient identities could produce inaccurate results because the same patient might appear under different identifier formats.

For example, identifiers such as `P000123`, `p000123`, and `P-000123` could be treated as different patients even though they refer to the same individual. This would cause previous admissions to be counted separately, potentially underestimating the patient's actual number of prior visits.

In our integration, standardizing patient identifiers improved matching for 1,708 admission records. Performing entity resolution before computing prior-visit counts helps ensure that admissions belonging to the same patient are correctly linked.

If entity resolution were performed afterward, the prior-visit counts would need to be recalculated. These counts should also be calculated chronologically so that only admissions occurring before the current admission are included.

## 7. Conclusion

Part 1 successfully integrated patient, admission, laboratory, and medication data into a single dataset containing **20,140 admissions and 48 columns**. The integration involved standardizing patient identifiers, resolving duplicate and conflicting records, harmonizing schemas, and aggregating laboratory and medication information.

Validation confirmed that each admission had a unique identifier and that all 48 output columns were documented in the schema-matching table. The integration conflicts and their resolution decisions were also recorded to ensure transparency and traceability.

Some data-quality issues remain, including missing values, inconsistent categorical labels, mixed date formats, and potentially invalid numerical values. These issues will be examined and addressed during Part 2: Data Cleaning and Preprocessing.

The integrated dataset provides a structured foundation for further analysis of hospital readmissions.