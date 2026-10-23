# Part 3: Data Transformation Report

## 1. Introduction

This stage focused on transforming the cleaned hospital readmission dataset into a more informative and consistent representation for subsequent analysis and predictive modeling. The work involved feature engineering, numerical transformations, feature scaling comparisons, categorical encoding, medication and allergy normalization, and an audit of discharge notes for potential data leakage.

The input was the cleaned Stage 2 dataset containing **20,140 admission records and 48 columns**. Ten derived features were constructed in Task 3.1, increasing the dataset to 58 columns. Additional medication and allergy features were incorporated in Task 3.5. After removing redundant drug-class multi-hot features, the final transformed dataset contained **20,140 admission records and 97 columns**.

The transformation process preserved all admission records, retained missing values where source information was unavailable, and documented the decisions made throughout the analysis.

## 2. Task 3.1: Feature Engineering

Ten new features were constructed using patient demographics, laboratory results, admission history, diagnosis information, medication counts, and hospital utilization.

| Derived feature | Definition | Expected association with readmission |
|---|---|---|
| `mean_glucose` | Mean validated glucose result within the eligible laboratory observation window | Potentially positive |
| `abnormal_lab_fraction` | Proportion of assessed laboratory results outside their reference ranges | Positive |
| `bmi` | Patient weight in kilograms divided by squared height in metres | Uncertain or nonlinear |
| `age_group` | Patient age categorized into five age groups | Varies by age group |
| `prior_admission_count` | Number of previously completed hospital admissions for the patient | Positive |
| `days_since_last_discharge` | Number of days since the patient's most recent completed discharge | Potentially negative |
| `unique_diagnosis_count` | Number of distinct diagnoses recorded for an admission | Potentially positive |
| `diabetes_diagnosis_flag` | Indicator identifying admissions with a diabetes-related diagnosis | Potentially positive |
| `medications_per_day` | Number of medications relative to hospital stay duration | Potentially positive |
| `procedures_per_day` | Number of procedures relative to hospital stay duration | Uncertain |

These features were intended to represent factors associated with patient complexity, clinical condition, previous hospital utilization, and treatment intensity.

Historical utilization features were constructed using previous admissions, with only admissions completed before the index admission considered eligible. This was intended to prevent future admissions from influencing historical features.

Laboratory features were calculated using eligible collection-time windows. However, collection-time filtering alone does not guarantee that all results were available at the intended prediction time.

The `days_since_last_discharge` feature retained **11,426 structurally missing values**, primarily because a previous discharge could not be established for those admissions. These values were preserved rather than replaced with arbitrary values.

Definitions, source columns, expected associations, missing-value counts, and leakage considerations were documented in `feature_dictionary.csv`.

## 3. Task 3.2: Skewness Analysis and Numerical Transformations

Eight numerical features were examined to determine whether their distributions required transformation.

The analysis considered the shape of each distribution, including right skewness, extreme values, and the effect of transformation on the spread of observations. Histograms and Q–Q plots were used to examine the distributions, while skewness coefficients were calculated before and after transformation.

Three transformation decisions were considered: logarithmic transformation using `log1p`, cube-root transformation, and leaving approximately symmetric variables unchanged.

### 3.1 Transformation results

| Feature | Transformation | Skewness before | Skewness after |
|---|---|---:|---:|
| `mean_glucose` | Log1p | 0.8754 | -0.0286 |
| `bmi` | None | 0.0887 | 0.0887 |
| `prior_admission_count` | Cube root | 2.2317 | 0.4611 |
| `days_since_last_discharge` | Cube root | 1.3652 | 0.3301 |
| `medications_per_day` | Log1p | 1.9504 | 0.6434 |
| `procedures_per_day` | Cube root | 3.1380 | -0.0895 |
| `num_lab_procedures_imputed` | Log1p | 13.3796 | 1.1022 |
| `time_in_hospital_clean` | Log1p | 2.1365 | 0.2594 |

### 3.2 Interpretation

The transformations generally reduced positive skewness and produced more balanced distributions.

The `log1p` transformation was selected for `mean_glucose`, `medications_per_day`, `num_lab_procedures_imputed`, and `time_in_hospital_clean`. It compressed relatively large values while accommodating zero-valued observations.

The cube-root transformation was selected for `prior_admission_count`, `days_since_last_discharge`, and `procedures_per_day`. This transformation reduced skewness while preserving zero values.

The `bmi` feature was not transformed because its original skewness of approximately 0.0887 indicated a nearly symmetric distribution.

The largest reduction in skewness occurred for `num_lab_procedures_imputed`, from 13.3796 to 1.1022. Although substantial skewness remained, the transformation reduced the influence of extreme values.

The transformed variables were retained in the Stage 3 dataset. Structural missingness was preserved, including missing values in `days_since_last_discharge`.

The original and transformed distributions were visualized and saved in the figures directory.

## 4. Task 3.3: Feature Scaling Comparison

Feature scaling was investigated to determine how different scaling methods affected numerical feature ranges and their contributions to Euclidean distances.

Eight numerical features were considered:

- `mean_glucose`
- `bmi`
- `prior_admission_count`
- `days_since_last_discharge`
- `medications_per_day`
- `procedures_per_day`
- `num_lab_procedures_imputed`
- `time_in_hospital_clean`

Three scaling techniques were evaluated: min-max scaling, z-score standardization, and robust scaling.

### 4.1 Scaling methods

**Min-max scaling** transforms values into a range determined by the minimum and maximum observed values, typically between 0 and 1.

**Z-score standardization** centers values around the mean and scales them using the standard deviation.

**Robust scaling** centers values around the median and scales them using the interquartile range, reducing dependence on extreme observations when determining the scale.

### 4.2 Distance-based comparison

A sample of 2,000 random pairs of admission records was used to compare the contribution of numerical features to squared Euclidean distances under the different scaling methods.

Temporary median imputation was applied to missing numerical values for this comparison. The original missing values in the master dataset were not replaced.

The most influential feature under each method was:

| Scaling method | Largest contributor | Contribution |
|---|---|---:|
| Unscaled | `bmi` | 89.33% |
| Min-max scaling | `prior_admission_count` | 28.99% |
| Z-score scaling | `num_lab_procedures_imputed` | 12.82% |
| Robust scaling | `days_since_last_discharge` | 31.38% |

### 4.3 Interpretation and decision

Without scaling, `bmi` dominated the distance calculation, contributing approximately 89.33% of the total squared distance. This demonstrated how differences in measurement scales can distort distance-based comparisons.

Min-max scaling reduced the dominance of features with large original numerical ranges but remained sensitive to extreme minimum and maximum values.

Robust scaling reduced dependence on extreme values when calculating scale parameters, although `days_since_last_discharge` still contributed substantially to the calculated distances.

Z-score standardization produced the most balanced distribution of feature contributions among the evaluated methods. Its largest individual contribution was approximately 12.82%.

Therefore, **z-score standardization was selected as the preferred scaling method for potential distance-based modeling**.

However, the scaled variables were not added to the final transformed dataset. All three methods were evaluated experimentally, and scaling can be applied later according to the requirements of the selected predictive model.

The scaling comparison was saved as `stage3_scaling_distance_contributions.png`.

## 5. Task 3.4: Categorical Encoding and Leakage Analysis

Categorical variables were reviewed according to their measurement characteristics and suitability for different encoding methods.

The dataset contained nominal categories, ordinal variables, numeric-coded categorical variables, identifiers, and high-cardinality categorical variables.

Examples included demographic categories, payer codes, medical specialties, diagnosis codes, age groups, and administrative identifiers.

Admission and patient identifiers were treated as identifiers rather than meaningful numerical predictors.

### 5.1 One-hot encoding

Manual one-hot encoding was evaluated using the payer-code variable.

Categories representing fewer than 1% of observations were grouped into an `Other_Rare` category. The `MC` category was selected as the reference category.

Ten one-hot indicator columns were constructed in the separate encoding experiment dataset.

This approach avoided assigning an artificial numerical order to nominal payer categories while reducing the influence of infrequent categories.

The experimental payer-code indicators were not incorporated into the final transformed dataset.

### 5.2 Frequency encoding

Frequency encoding was evaluated for the primary diagnosis variable, `diag_1_clean`, which contained 272 categories, including the missing-value category.

This method represented each diagnosis category using its observed frequency in the dataset.

The correlation between frequency encoding and the binary 30-day readmission target was approximately **0.005684**.

Frequency encoding therefore showed little linear association with the readmission target in this experiment.

### 5.3 Smoothed target-mean encoding

Smoothed target-mean encoding was also evaluated for primary diagnosis.

The binary target was defined as whether `readmitted_clean` indicated readmission within 30 days.

A smoothing parameter of 20 was used to reduce the influence of diagnosis categories with relatively few observations.

The observed readmission prevalence was **0.117527**, or approximately 11.75%.

When target-mean encoding was calculated using the entire dataset, its correlation with readmission was approximately **0.120752**.

However, this encoding used outcome information from the same observations being encoded, creating a risk of target leakage.

### 5.4 Leakage experiment

A supplementary experiment compared full-data target-mean encoding with leave-one-out target encoding.

Full-data encoding included each observation's target value when calculating the encoded diagnosis value.

Leave-one-out encoding excluded the observation's own target value from the diagnosis-category calculation.

The results were:

| Measure | Full-data encoding | Leave-one-out encoding |
|---|---:|---:|
| Observations | 20,140 | 20,140 |
| Diagnosis categories | 272 | 272 |
| Correlation with readmission | 0.120752 | 0.018535 |
| Missing encoded values | 0 | 0 |

The correlation decreased by **0.102217** when each observation's own outcome was excluded from its category-level encoding.

![Target encoding leakage experiment](../reports/figures/stage3_leakage_experiment.png)

*Figure 1: Comparison of full-data and leave-one-out target encoding for primary diagnosis. The decrease in correlation illustrates the influence of self-target leakage.*

This experiment demonstrated that including an observation's own target value in the encoding can artificially strengthen the apparent relationship between an encoded feature and the outcome.

However, leave-one-out encoding in this experiment still used the full-dataset target prevalence as its smoothing prior. Consequently, the experiment was not completely free from outcome information.

Furthermore, no held-out train/test split was performed. The experiment therefore demonstrates self-target leakage rather than measuring the effect of leakage on predictive performance for unseen patients.

**Decision:** Full-data target encoding was retained only as an experimental result and was not incorporated into the final transformed dataset.

## 6. Task 3.5: Medication, Allergy, and Discharge-Note Normalization

Task 3.5 involved normalizing medication names, grouping medications into therapeutic classes, transforming multi-valued allergy information, and auditing discharge notes for post-discharge information.

The medication JSON file contained **19,372 admission records and 239,426 prescription entries**.

### 6.1 Medication-name normalization

Medication names contained variations associated with brand names, generic names, strengths, formulations, and spelling inconsistencies.

The normalization procedure included:

1. Standardizing letter case and whitespace.
2. Removing medication strengths and formulation descriptions where appropriate.
3. Converting recognized brand names to generic names using a dictionary.
4. Applying fuzzy matching to identify likely spelling variations.
5. Retaining unresolved names separately rather than assigning uncertain generic names.

Initially, 3,285 distinct raw medication names were identified.

After cleaning strengths, formulations, and recognized brand names, 3,040 distinct cleaned names remained.

A curated reference set containing 30 generic medications was used for dictionary and fuzzy matching.

### 6.2 Medication normalization results

| Measure | Result |
|---|---:|
| Raw medication names | 3,285 |
| Cleaned medication names | 3,040 |
| Exact generic reference matches | 30 |
| Provisional fuzzy-matched names | 2,530 |
| Unresolved names | 480 |
| Unique names after provisional normalization | 510 |
| Prescription entries with unresolved names | 1,351 |

The unresolved prescription entries represented approximately 0.56% of all prescription entries.

The fuzzy-matched names were treated as provisional rather than independently verified medication identities.

### 6.3 Therapeutic-class mapping

The 30 recognized generic medications were assigned to 24 broad therapeutic classes.

Examples included beta blockers, anticoagulants, statins, sulfonylureas, ACE inhibitors, antibiotics, and proton pump inhibitors.

Two feature representations were initially constructed:

- **Count features:** Number of prescriptions associated with each therapeutic class.
- **Multi-hot features:** Binary indicators showing whether a therapeutic class was present.

Both representations were validated, with no inconsistencies between the counts and their corresponding binary indicators.

However, the final dataset retained only the **24 drug-class count features**.

This decision was made because count features preserve prescription-frequency information while still allowing binary indicators to be derived when needed.

For example, a beta-blocker count of three indicates three prescription entries, whereas a binary indicator would only show that the class was present.

The 24 multi-hot columns were removed to avoid retaining redundant representations.

Medication summary features were also retained, including total prescriptions, unique recognized generic medications, and unresolved prescription counts.

These counts describe recorded prescriptions and should not be interpreted directly as medication dosage, treatment intensity, or disease severity.

### 6.4 Allergy normalization

The allergy field contained lists, strings, multiple values separated by delimiters, missing entries, and the special value `NKDA`, representing no known drug allergies.

The normalization process standardized allergy names, separated multi-valued entries, removed duplicate labels, and distinguished NKDA from missing allergy information.

Seven named allergy categories were identified:

- Codeine
- Iodine contrast
- Latex
- NSAIDs
- Penicillin
- Shellfish
- Sulfa

The final allergy features included binary indicators for the seven categories, the number of recorded allergy categories, an NKDA indicator, and a missing-allergy indicator.

Validation confirmed that the allergy counts matched their corresponding category indicators and that no contradictory NKDA-plus-named-allergy records remained.

### 6.5 Integration with the master dataset

Before merging medication and allergy features, admission identifiers were compared across the source datasets.

The initial comparison found only 18,005 matching records because some medication admission IDs included an `ADM-` prefix.

After standardizing this optional prefix, all 19,372 medication and allergy records matched admissions in the master dataset.

The merge preserved all **20,140 master admissions**.

| Record availability | Admissions |
|---|---:|
| Medication and allergy records available | 19,372 |
| Medication and allergy records unavailable | 768 |
| Total | 20,140 |

The 768 admissions without medication and allergy source records were marked using availability indicators.

Their medication and allergy values remained missing rather than being replaced with zero, because an unavailable record does not establish that a patient had no prescriptions or allergies.

### 6.6 Discharge-note leakage audit

All 19,372 discharge notes were examined for statements referring to events after discharge.

The initial audit identified 97 distinct note statements.

The statements were reviewed to distinguish information available at discharge from events that occurred afterward.

Examples of information available at discharge included:

- Follow-up appointments advised for a future date.
- Education provided on diet and glucose monitoring.
- Social support information.
- Clinical observations during hospitalization.
- Discharge planning decisions.

These statements were not considered evidence of completed post-discharge events.

The audit identified **137 notes containing addenda describing subsequent emergency department returns**.

For example:

**Original note:**

> Education on diet and glucose monitoring provided. Addendum: re-presented to ED on day 10 post discharge.

**Cleaned note:**

> Education on diet and glucose monitoring provided.

The addendum revealed two kinds of post-discharge information:

1. The occurrence of a subsequent emergency department visit.
2. The number of days between discharge and that visit.

Both were considered potential leakage because they described events occurring after the intended prediction time.

Returning to the emergency department was not assumed to be equivalent to hospital readmission.

The identified addenda were removed using a text-matching procedure while preserving the original discharge-time statements.

### 6.7 Discharge-note audit results

| Audit measure | Result |
|---|---:|
| Total discharge notes | 19,372 |
| Original distinct note statements | 97 |
| Notes containing identified post-discharge addenda | 137 |
| Notes without identified addenda | 19,235 |
| Remaining matching addenda after cleaning | 0 |
| Distinct cleaned note statements | 8 |

The affected notes represented approximately 0.71% of all discharge notes.

The original discharge notes and the indicator identifying post-discharge addenda were excluded from the predictive features.

The cleaned notes and audit results were preserved separately in `stage3_discharge_notes_audit.csv`.

## 7. Final Dataset and Validation

After integrating medication and allergy features, the transformed dataset initially contained 121 columns.

The 24 drug-class multi-hot columns were subsequently removed because the corresponding count features preserved more information.

The final transformed dataset contained **20,140 admission records and 97 columns**.

### 7.1 Final dataset structure

| Component | Columns |
|---|---:|
| Existing Stage 3 variables, including 10 Task 3.1 features | 58 |
| Medication summary features | 3 |
| Drug-class count features | 24 |
| Allergy features | 10 |
| Source-record availability indicators | 2 |
| **Total** | **97** |

### 7.2 Validation results

The final validation confirmed:

| Validation check | Result |
|---|---|
| Unique admission identifiers | 20,140 |
| Prescription count mismatches | 0 |
| Drug-class count/indicator mismatches before removal | 0 |
| Allergy count mismatches | 0 |
| Missing medication records preserved | Yes |
| Missing allergy records preserved | Yes |
| Identified post-discharge addenda remaining after cleaning | 0 |

These results confirm that the feature integration preserved admission uniqueness and maintained internal consistency between the constructed medication and allergy features.

The final dataset was saved as `stage3_transformed.csv`.

## 8. Transformation Decisions and Methodological Limitations

The transformation process was guided by distributional characteristics, information preservation, interpretability, missing-data handling, and data-leakage considerations.

The main decisions were:

1. Apply logarithmic or cube-root transformations to positively skewed numerical variables.
2. Leave approximately symmetric BMI values unchanged.
3. Prefer z-score standardization for potential distance-based modeling, while keeping scaled representations separate from the final dataset.
4. Use rare-category grouping and one-hot encoding for the experimental payer-code representation.
5. Evaluate frequency and smoothed target encoding for high-cardinality diagnosis categories, without retaining full-data target encoding as a predictive feature.
6. Normalize medication names using dictionary matching and provisional fuzzy matching, preserving unresolved entries.
7. Retain drug-class prescription counts rather than redundant multi-hot features.
8. Normalize allergy categories while distinguishing NKDA, named allergies, and missing information.
9. Remove identified post-discharge emergency-visit addenda from discharge notes.
10. Standardize admission identifiers and preserve missing medication and allergy source records.

Several limitations should be considered.

**No train/test split was performed.** Consequently, the scaling parameters, frequency statistics, and target-encoding experiments were calculated using the available dataset rather than being fitted exclusively on training data. These results are exploratory and do not establish performance on unseen admissions.

**Medication-name normalization was partly provisional.** Fuzzy matching was used to resolve likely spelling variations, but the provisional matches were not independently verified against an authoritative medication terminology.

**Medication timing was not fully verified.** The medication features should not be assumed to be available at discharge without confirming when the prescriptions were recorded.

**The final CSV is a comprehensive transformed dataset rather than a fully model-ready predictor matrix.** It retains administrative, target, and potentially leakage-prone source variables for traceability. In particular, `readmitted_clean` is the outcome variable, while `days_to_next_encounter` describes future information and must not be used as a predictor. Identifiers and other variables unavailable at the intended prediction time must also be excluded before modeling.

The discharge-note audit addressed the post-discharge patterns identified in the available note templates. It does not establish that all possible forms of future information have been eliminated from every other source variable.

These limitations should be addressed when developing and evaluating predictive models.

## 9. Conclusion

Part 3 transformed the cleaned hospital readmission dataset through feature engineering, skewness reduction, scaling comparisons, categorical encoding experiments, and medication and allergy normalization.

Ten new features were constructed in Task 3.1. Numerical transformations reduced skewness across several variables, while scaling experiments demonstrated the importance of accounting for differences in feature magnitude.

The categorical encoding experiments illustrated the risk of self-target leakage when target-mean encoding is calculated using the same observations being encoded.

Medication normalization produced 24 therapeutic-class count features, while allergy normalization generated consistent indicators for recorded allergy categories. The discharge-note audit identified and removed post-discharge emergency-visit addenda from 137 records.

The resulting dataset contains **20,140 admissions and 97 columns**, with all original admission records preserved.

The transformation decisions were documented in `transformation_decisions.csv`, and the derived features were described in `feature_dictionary.csv`.

The final dataset provides a structured basis for subsequent analysis, subject to further feature selection, prediction-time availability checks, and leakage-controlled model evaluation.

## 10. Required Deliverables

| Deliverable | Description |
|---|---|
| `stage3_transformed.csv` | Final transformed dataset containing 20,140 admissions and 97 columns |
| `feature_dictionary.csv` | Definitions and metadata for 49 derived features |
| `transformation_decisions.csv` | Documentation of 18 transformation decisions |
| `stage3_leakage_experiment.png` | Comparison of full-data and leave-one-out target encoding correlations |
