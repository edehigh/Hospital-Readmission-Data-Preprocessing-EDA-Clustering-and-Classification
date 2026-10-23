# Part 1: Data Integration Report

**Project:** From Raw Records to Analysis-Ready Data — Hospital Readmission

## 1. Introduction

This project focuses on integrating hospital data from four independent information systems into a consistent dataset for analysing factors associated with hospital readmission within 30 days of discharge. The source files contain patient registration information, hospital admissions, laboratory results, and medication records. Because these systems were developed independently, their datasets contain differences in structure, naming conventions, identifiers, formats, and levels of detail.

The integration process involved profiling each source, identifying corresponding attributes, resolving duplicate admission records, standardising linking identifiers, reconciling conflicting information, and combining laboratory and medication information with admission records. The objective was to produce one integrated record per hospital admission while preserving information needed for subsequent data cleaning and transformation.

## 2. Task 1.1: Source Profiling and Schema Matching

### 2.1 Source Profiling

The four datasets were examined independently to understand their structure, data types, missing values, distinct values, duplicate records, and inconsistencies. The profiling process included inspecting column names, data types, frequency distributions, descriptive statistics, and missing value patterns.

Table 1 summarises the datasets and the principal issues identified.

**Table 1: Source Dataset Profiles**

| Dataset | Records | Record Level | Main Issues Identified |
|---|---:|---|---|
| `patients.csv` | 11,935 | Patient registration | Missing demographic values, inconsistent categories, mixed date formats, and unusual measurements |
| `admissions.csv` | 20,440 | Hospital admission | Duplicate admission identifiers, inconsistent patient identifiers, missing values, and conflicting records |
| `labs.csv` | 190,303 | Laboratory result | Duplicate observations, repeated tests, inconsistent test names, and unmatched admission identifiers |
| `medications.json` | 19,372 | Admission pharmacy record | Nested prescription records, alternative field names, unmatched identifiers, and medication-count disagreements |

The patient dataset contained 86 missing sex values, 154 missing dates of birth, 179 missing race values, 1,999 missing weights, 2,157 missing weight units, and 466 missing heights. The categorical fields also contained inconsistent representations, including 12 observed sex labels and 19 race labels.

The admissions dataset contained 20,440 records but only 20,140 unique admission identifiers. Laboratory records included 1,884 exact duplicates, while the medication dataset contained variations in the structure of nested prescription information.

These findings established the need for schema reconciliation, identifier standardisation, duplicate handling, and source-specific integration rules.

### 2.2 Schema Matching

Schema matching was performed to identify corresponding attributes across the datasets and determine how they should be represented in the integrated dataset.

The process identified relationships between patient identifiers, admission identifiers, demographic attributes, laboratory information, and medication counts.

**Table 2: Principal Schema Matches**

| Source Attribute | Corresponding Attribute | Difference Identified | Integration Decision |
|---|---|---|---|
| `patients.patient_id` | `admissions.pat_id` | Different names and identifier representations | Standardise identifiers before matching |
| `admissions.admission_id` | `labs.admission_id` | Same identifier but different record levels | Aggregate laboratory data by admission |
| `admissions.admission_id` | `medications.admission_id` | Same identifier represented in CSV and JSON | Match pharmacy records by admission |
| `patients.sex` | `admissions.gender` | Different names and categorical representations | Preserve and compare demographic information |
| `admissions.num_medications` | Pharmacy prescription count | Administrative count versus nested prescription records | Identify and document disagreements |
| `admissions.num_lab_procedures` | Laboratory observation count | Summary count versus individual test observations | Retain the distinction between the measurements |
| `admissions.time_in_hospital` | `admissions.los_hours` | Length of stay expressed in days and hours | Compare using consistent units |

The complete schema matching results were saved in `stage1_schema_matching.csv`, containing 48 field mappings.

### 2.3 Discrepancies Between the Data Dictionary and Observed Data

The data dictionary described the expected structure and meaning of each field. However, profiling revealed several differences between the documented specifications and the actual contents.

**Table 3: Data Dictionary Discrepancies**

| No. | Attribute | Documented Specification | Observed Discrepancy |
|---|---|---|---|
| 1 | `patient_id` / `pat_id` | Patient identifiers link registration and admission records | Inconsistent representations prevented some records from matching initially |
| 2 | `height` | Height recorded in centimetres | Values ranged from 1.44 to 1913.0, suggesting inconsistent scales or invalid measurements |
| 3 | `postal_code` | Five-digit ZIP code | Both five-digit and ZIP+4 formats were observed |
| 4 | `admission_id` | One record per hospital admission | Duplicate admission identifiers occurred |
| 5 | `test_name` | Laboratory tests represented by the documented test categories | 32 observed labels required harmonisation into eight categories |
| 6 | `prescriptions` | Nested list containing medication prescriptions | Some records used `meds` instead of `prescriptions` |
| 7 | `weight_unit` | Unit associated with patient weight | Different representations of kilograms and pounds were observed |

These discrepancies demonstrated that the documented schema could not be applied without examining the actual values. They also informed the mapping and reconciliation decisions used during integration.

## 3. Task 1.2: Keys and Referential Integrity

### 3.1 Identification of Linking Keys

Three linking relationships were identified:

- `patients.patient_id` and `admissions.pat_id`, connecting patient registration records to hospital admissions.
- `admissions.admission_id` and `labs.admission_id`, connecting hospital admissions to laboratory results.
- `admissions.admission_id` and `medications.admission_id`, connecting hospital admissions to pharmacy records.

The patient-admission relationship was expected to be one-to-many, while the laboratory relationship was one-to-many because several tests could be performed during an admission. Pharmacy records were organised at the admission level, although the prescriptions within each record were nested.

### 3.2 Join Coverage and Identifier Repair

Join coverage was assessed by determining the proportion of records that could be associated with a corresponding record in another dataset.

Initial patient-admission matching was affected by inconsistent patient identifiers. Standardising these identifiers improved the number of matched admission records.

**Table 4: Patient-Admission Join Coverage**

| Measure | Before Identifier Repair | After Identifier Repair |
|---|---:|---:|
| Total admission records | 20,440 | 20,440 |
| Matched admission records | 18,673 | 20,381 |
| Unmatched admission records | 1,767 | 59 |
| Join coverage | 91.35% | 99.71% |

The identifier repair increased patient-admission matching by 1,708 records, representing an improvement of approximately 8.36 percentage points.

Following the removal or reconciliation of duplicate admission records, the integrated admission population contained 20,140 unique admissions.

**Table 5: Final Admission-Level Source Coverage**

| Relationship | Matched Admissions | Total Admissions | Coverage |
|---|---:|---:|---:|
| Admissions to laboratory records | 20,002 | 20,140 | 99.31% |
| Admissions to medication records | 17,025 | 20,140 | 84.53% |

The laboratory and medication figures describe coverage of the final admission population. They do not represent independently measured before-repair coverage.

### 3.3 Consequences of a Naive Join

Joining the datasets directly without addressing their structural differences could have produced inaccurate results.

First, inconsistent patient identifiers would have caused valid patient-admission relationships to remain unmatched. Second, duplicate admission identifiers could have produced repeated admission records. Third, directly joining laboratory results to admissions would have multiplied admission rows because several laboratory measurements could belong to the same hospital stay.

An inner join would also have removed admissions without corresponding laboratory or pharmacy records. This would have reduced the study population and potentially changed the observed distribution of readmission outcomes.

To avoid these problems, the integration process standardised linking identifiers, resolved duplicate admission records, and brought laboratory and pharmacy information to the admission level before combining the sources.

### 3.4 Treatment of Unmatched Records

Admissions without matching patient registration records were retained because they represented hospital stays recorded in the admission system. Patient attributes unavailable through registration were left missing.

Laboratory records that could not be associated with an admission were excluded from the admission-level output. The laboratory source contained 760 unmatched rows involving 723 unique admission identifiers.

Similarly, 2,347 pharmacy admission identifiers did not match the final admission population and were excluded from the integrated output.

Admissions without matching laboratory or pharmacy records were retained. Missing source records were treated as unavailable information rather than evidence of normal laboratory findings or the absence of medication treatment.

## 4. Task 1.3: Patient Entity Resolution

Patient entity resolution is necessary when multiple registration records may refer to the same individual. Identifier standardisation and entity resolution address different problems: identifier standardisation repairs inconsistent representations of known identifiers, whereas entity resolution determines whether distinct registration identifiers represent the same person.

The integration process standardised patient identifiers and improved matching between admission and registration records. However, the available integration results do not establish a separate similarity-based patient entity-resolution procedure.

In particular, the recorded results do not provide a blocking strategy, a similarity-score distribution, evidence-based match thresholds, manual precision estimates from 50 predicted pairs, or a missed-match assessment from 50 near-threshold pairs. They also do not establish that resolved `person_id` values, attribute survivorship rules, or a fixed-seed 70/30 person-level split were generated.

Consequently, the identifier repairs reported in Section 3 should not be interpreted as evidence that distinct patient registrations were resolved into unique individuals.

This distinction is important because an unresolved duplicate patient identity can cause separate admission histories to be attributed to different people. Such errors would affect the calculation of previous hospital visits and could distort subsequent readmission analysis.

## 5. Task 1.4: Integration of Laboratory and Medication Records

### 5.1 Laboratory Data Integration

The laboratory dataset contained 190,303 observations representing individual laboratory results. Because several measurements could be associated with one admission, the source could not be joined directly to the admission dataset without potentially creating multiple rows per admission.

Profiling identified 1,884 exact duplicate laboratory rows and inconsistencies in laboratory test naming. The observed test names were harmonised from 32 labels into eight standard categories.

The eight documented laboratory categories were glucose, HbA1c, creatinine, sodium, potassium, haemoglobin, blood urea nitrogen, and white blood cell count.

The laboratory integration identified 20,002 admissions with associated laboratory records and 138 admissions without a corresponding laboratory record.

The recorded integration results establish laboratory name harmonisation and admission-level matching. They do not independently document the final aggregation rule applied to repeated measurements for each test. Therefore, no specific first, last, mean, maximum, or draw-count rule is attributed to an individual test in this report.

### 5.2 Medication Data Integration

The pharmacy source contained 19,372 admission-level JSON records. Each record could include nested prescriptions, insulin information, allergies, and discharge notes.

The nested structure required extracting information from the pharmacy records into fields suitable for admission-level integration.

During profiling, 978 records were found to use `meds` instead of the documented `prescriptions` field. This structural variation was identified as part of the integration process.

Of the pharmacy admission identifiers, 17,025 matched the final integrated admission population, while 2,347 did not.

A total of 3,115 integrated admissions had no matching pharmacy record.

### 5.3 Handling Missing Laboratory and Pharmacy Records

Admissions without laboratory or pharmacy records were preserved in the integrated dataset.

A missing laboratory record does not establish that a test result was normal. Likewise, the absence of a pharmacy record does not establish that no medication was prescribed or administered.

Preserving these distinctions prevents unavailable source information from being incorrectly interpreted as clinical evidence. Missingness and its treatment are examined further during the data cleaning stage.

## 6. Task 1.5: Redundancy and Cross-Source Conflicts

### 6.1 Duplicate Admission Records

The admissions dataset contained 20,440 rows but only 20,140 unique admission identifiers.

The profiling process identified 210 exact duplicate admission rows and 90 additional duplicate admission identifiers with conflicting information.

The conflicting admission records involved length of stay, medication counts, and discharge disposition. Specifically, 31 conflicts involved length of stay, 35 involved medication counts, and 24 involved discharge disposition.

Resolving these duplicate records reduced the admission population to 20,140 unique admission identifiers.

### 6.2 Redundant and Conflicting Attributes

Several attributes represented related or overlapping information within and across the source systems.

**Table 6: Redundant Attributes and Cross-Source Conflicts**

| Attribute or Relationship | Conflict or Redundancy | Treatment |
|---|---|---|
| `sex` and `gender` | Related demographic information from registration and admission systems | Preserve source information for consistency assessment |
| `time_in_hospital` and `los_hours` | Length of stay represented in days and hours | Compare after accounting for unit differences |
| `num_medications` and pharmacy-derived counts | Disagreements between administrative and pharmacy counts | Document disagreements and apply source-specific reconciliation |
| Duplicate admission identifiers | Multiple records representing the same admission | Resolve duplicates to preserve one admission record |
| Duplicate medication counts | Six unresolved cases involving conflicting counts | Set unresolved medication counts to missing |
| Laboratory test names | Multiple labels representing the same test categories | Harmonise labels into eight standard categories |

Medication count comparisons identified 4,694 disagreements among 15,888 admission rows for which both counts were available.

These disagreements indicate that administrative medication counts and pharmacy-derived prescription counts cannot automatically be treated as interchangeable.

### 6.3 Conflict Logging

The integration process produced `stage1_conflict_log.csv`, containing 16 documented issues.

Each entry records the source, conflict type, affected count, counting unit, and resolution.

The conflict log provides a record of the inconsistencies identified during integration and the corresponding handling decisions. It also supports reproducibility by separating data quality observations from the final integrated dataset.

## 7. Integration Results and Validation

The integration produced three principal deliverables.

**Table 7: Part 1 Deliverables**

| Output File | Description | Result |
|---|---|---|
| `stage1_integrated.csv` | Integrated admission-level dataset | 20,140 rows and 48 columns |
| `stage1_conflict_log.csv` | Record of integration conflicts and resolutions | 16 issues |
| `stage1_schema_matching.csv` | Source-to-target field mappings | 48 mappings |

The final integrated dataset contains 20,140 records, corresponding to the number of unique admission identifiers after duplicate resolution.

The integration also improved patient-admission identifier matching and preserved admissions without matching laboratory or pharmacy records.

The output therefore establishes the required one-row-per-admission structure. Patient-level identity resolution and its associated evaluation remain distinct from this admission-level validation.

## 8. Reflection

### 8.1 Why Might a Wrong Merge Be Worse Than a Missed Merge?

An incorrect merge can combine clinical information belonging to different patients. This may introduce false relationships between hospital stays, laboratory results, medication histories, and readmission outcomes.

For example, combining admissions from two different individuals could create an inaccurate history of previous hospitalisation and lead to incorrect conclusions about readmission risk.

A missed merge can also affect the analysis by separating records belonging to the same patient. However, it does not directly attribute one person's clinical information to another person.

For this reason, patient identity matching should prioritise reliable evidence and avoid merging records solely because they share a few demographic characteristics.

### 8.2 What Would Change if Entity Resolution Were Performed After Computing Prior-Visit Counts?

Computing prior-visit counts before resolving patient identities could underestimate hospital utilisation for individuals represented by multiple registration records.

If admissions belonging to one person were distributed across different patient identifiers, each identifier would have an incomplete admission history.

Resolving patient identities first would allow previous admissions to be associated with the correct individual before historical utilisation features are calculated.

These features would also need to respect admission chronology so that only visits completed before the current admission are included.

## 9. Conclusion

The data integration stage combined information from four independent hospital systems into a consistent admission-level dataset. The process identified differences in source schemas, inconsistent identifiers, duplicate admission records, laboratory naming variations, nested medication structures, unmatched records, and cross-source disagreements.

Identifier standardisation improved patient-admission join coverage from 91.35% to 99.71%. Duplicate admission handling produced 20,140 unique admission records, while laboratory and pharmacy integration achieved final admission coverage of 99.31% and 84.53%, respectively.

The resulting dataset contains 20,140 rows and 48 columns, supported by a schema-matching table and conflict log. It provides a structured foundation for subsequent data cleaning and transformation, while the separate requirements for patient entity resolution, complete before-and-after link coverage, and test-specific laboratory aggregation require additional evidence to establish full completion of Part 1.