# Part 4: Data Discretization

## 4.1 Unsupervised Binning

### Methodology

Three unsupervised binning methods were applied to four numerical variables from the Stage 3 transformed hospital readmission dataset: `age_clean`, `num_procedures_clean`, `abnormal_lab_fraction`, and `bmi`. These variables represent patient age, healthcare utilization, laboratory abnormalities, and body mass index, respectively.

The methods were evaluated using requested bin counts of \(k=3,5,8\):

- **Equal-width binning:** Divided each variable's numerical range into intervals of equal width.
- **Equal-frequency binning:** Selected boundaries based on cumulative frequencies to obtain approximately equal numbers of observations per bin. Identical values were kept together.
- **One-dimensional k-means binning:** Used k-means clustering to group similar numerical values, with boundaries calculated from the midpoints between adjacent cluster centroids.

Equal-width and equal-frequency binning were implemented manually, while scikit-learn was used for k-means.

For each method, bin boundaries, bin sizes, empty bins, and tiny bins were recorded. A tiny bin was defined as a nonempty bin containing fewer than 30 observations. Missing values were excluded from bin calculations.

### Results

A total of 36 binning experiments were conducted across the four variables, three methods, and three requested bin counts.

| Method | Empty bins | Tiny bins | Main observation |
|---|---:|---:|---|
| Equal-width | 1 | 1 | Produced unequal bin sizes and an empty interval for procedure counts |
| Equal-frequency | 0 | 0 | Produced relatively balanced bins but sometimes fewer bins than requested |
| K-means | 0 | 0 | Grouped similar values, with bin sizes determined by the data distribution |

**Equal-width binning:** The method produced uneven bin sizes, particularly for variables with concentrated observations. For example, at \(k=3\), the age bin sizes were 2,346, 11,438, and 6,356. At \(k=8\), the procedure-count variable produced one empty bin because no integer observations fell within the interval.

**Equal-frequency binning:** This method generally produced more balanced bins. For BMI at \(k=8\), bin sizes ranged from 1,942 to 1,944. However, repeated values affected the procedure-count variable, producing only four bins when five were requested and five bins when eight were requested.

**K-means binning:** Cluster boundaries followed the concentration of observations. For age at \(k=3\), the bin sizes were 4,578, 8,752, and 6,810. For procedure counts at \(k=8\), only seven clusters were possible because the variable contained seven distinct values.

### Effects of Outliers and Ties

Equal-width binning is sensitive to extreme values because the minimum and maximum determine the interval width. Extreme observations can stretch the numerical range and leave relatively few records in some intervals.

Equal-frequency binning is less sensitive to extreme values when determining boundaries, but repeated values can prevent the creation of the requested number of bins without splitting identical observations.

K-means is sensitive to extreme observations because it minimizes within-cluster squared distances. Extreme values can influence cluster centroids and consequently affect the resulting boundaries.

The procedure-count variable demonstrated the strongest effect of ties. Its seven distinct integer values limited the number of meaningful bins, while equal-width binning produced an empty interval at \(k=8\).

Overall, the three methods demonstrated different trade-offs between interval width, observation balance, and numerical similarity. The complete results, including bin boundaries and bin sizes, were saved in `stage4_binning_comparison.csv`.

## 4.2 Entropy-Based Discretization

### Methodology

Entropy-based discretization was applied to the same four numerical variables using 30-day hospital readmission as the target.

The target was represented as a binary variable, with readmission within 30 days (`<30`) assigned to the positive class and other readmission outcomes assigned to the negative class.

A decision-tree classifier with an entropy splitting criterion was used to identify informative thresholds. The model was configured with a maximum of five leaf nodes and a minimum of 30 observations per leaf.

Unlike unsupervised methods, entropy-based discretization considers the target distribution when selecting boundaries. It aims to identify splits that reduce uncertainty about the target.

### Results

| Variable | Number of bins | Selected internal boundaries | Smallest bin |
|---|---:|---|---:|
| Age | 5 | 53.5, 67.5, 72.5, 87.5 | 806 |
| Number of procedures | 5 | 0.5, 1.5, 3.5, 5.5 | 49 |
| Abnormal laboratory fraction | 5 | 0.0742, 0.2183, 0.4495, 0.5420 | 1,422 |
| BMI | 5 | 25.8660, 33.9650, 36.7619, 45.2765 | 62 |

All four variables produced five nonempty bins, with no bin containing fewer than 30 observations.

The boundaries differed from those produced by unsupervised binning because they were selected according to the readmission target rather than solely the distribution of the numerical variables.

For example, age was divided at 53.5, 67.5, 72.5, and 87.5 years. These thresholds represent data-driven distinctions in the observed readmission distribution rather than predefined clinical age categories.

The procedure-count variable produced a relatively small final bin containing 49 observations, while BMI produced a final bin containing 62 observations.

These results demonstrate that entropy-based discretization can identify target-related distinctions while enforcing a minimum bin size.

## 4.3 Concept Hierarchies

### Diagnosis Concept Hierarchy

A diagnosis concept hierarchy was constructed using the primary diagnosis variable, `diag_1_clean`, which contained 20,137 non-missing records and 271 distinct diagnosis codes.

The hierarchy consisted of three levels:

**Full diagnosis code → Three-digit ICD-9-CM category → ICD-9-CM chapter**

For example, the full diagnosis code `250.53` was generalized to category `250`, which belongs to the endocrine, nutritional and metabolic diseases chapter.

Supplementary V codes and external-cause E codes were handled separately. All non-missing primary diagnosis codes were successfully mapped, with no unrecognized or unmapped records.

### Diagnosis Hierarchy Results

| Hierarchy level | Distinct values | Values with fewer than 30 records | Share of records in low-support values | Information gain (bits) |
|---|---:|---:|---:|---:|
| Full diagnosis code | 271 | 93 | 8.472% | 0.011737 |
| Three-digit category | 244 | 93 | 8.472% | 0.010291 |
| ICD-9-CM chapter | 14 | 0 | 0% | 0.000853 |
| Adaptive diagnosis hierarchy | 191 | 0 | 0% | 0.008593 |

The number of distinct values decreased as diagnosis codes were generalized. The full-code level retained the highest information gain but contained 93 low-support categories, representing 8.472% of the evaluated admissions.

At the chapter level, all categories contained at least 30 observations, but information gain decreased substantially to 0.000853 bits.

This illustrates the trade-off between retaining detailed diagnostic information and reducing category sparsity.

### Adaptive Diagnosis Roll-Up

An adaptive roll-up strategy was implemented using a minimum support threshold of 30 records.

The strategy retained the full diagnosis code when its frequency was at least 30. Otherwise, the code was replaced by its three-digit category if that category had sufficient support. If neither level met the threshold, the code was generalized to its ICD-9-CM chapter.

The threshold of 30 was selected because the assignment explicitly identifies categories with fewer than 30 records as low-support values. It also provides a practical basis for reducing sparsity while retaining detailed categories where possible. The threshold is not a guarantee of statistical reliability.

The adaptive hierarchy reduced the number of distinct diagnosis groups from 271 to 191 and eliminated all categories with fewer than 30 observations.

Of the 20,137 admissions with valid primary diagnoses, 18,431 retained their full diagnosis codes, while 1,706 were generalized to ICD chapters. No records were assigned to the intermediate category level.

The adaptive hierarchy achieved an information gain of 0.008593 bits, retaining approximately 73.2% of the full-code information gain while eliminating low-support groups.

These results support the selected threshold as a practical compromise between diagnostic detail and category support.

### Age Concept Hierarchy

A separate age hierarchy was constructed using clinically interpretable age ranges:

**Exact age → Detailed age group → Broad age group**

The detailed age groups were 0–17, 18–34, 35–49, 50–64, 65–74, 75–84, and 85+ years.

The broad age groups were 0–17, 18–64, and 65+ years.

These ranges were predefined for interpretability rather than selected through target-based optimization.

### Age Hierarchy Results

| Hierarchy level | Distinct values | Values with fewer than 30 records | Share of records in low-support values | Information gain (bits) |
|---|---:|---:|---:|---:|
| Exact age | 83 | 7 | 0.6703% | 0.027709 |
| Detailed age group | 7 | 0 | 0% | 0.023068 |
| Broad age group | 3 | 0 | 0% | 0.015974 |

The exact-age level contained 83 distinct ages, of which seven had fewer than 30 observations. These accounted for 0.6703% of admissions.

Both grouped levels eliminated low-support categories.

The detailed age grouping retained approximately 83.3% of the exact-age information gain while reducing the number of distinct values from 83 to seven.

Therefore, the detailed age hierarchy was selected as a suitable representation that balances interpretability, category support, and information preservation.

## 4.4 Final Dataset and Deliverables

The Stage 4 dataset was created by preserving the Stage 3 variables and adding four entropy-based discretized variables and five concept hierarchy variables.

| Measure | Result |
|---|---:|
| Stage 3 dataset | 20,140 rows × 97 columns |
| Stage 4 dataset | 20,140 rows × 106 columns |
| New entropy-based variables | 4 |
| New hierarchy variables | 5 |

All original records were preserved. Missing values in the numerical variables remained missing after discretization.

The following output files were generated:

- `stage4_discretized.csv` — Final dataset containing discretized variables and concept hierarchies.
- `stage4_binning_comparison.csv` — Comparison of the 36 unsupervised binning experiments.
- `stage4_diagnosis_hierarchy.csv` — Diagnosis hierarchy statistics and adaptive roll-up results.
- `stage4_age_hierarchy.csv` — Age hierarchy statistics.

## 4.5 Limitations

All 20,140 admissions were used without a train/test split. Consequently, the information-gain values reported for the diagnosis and age hierarchies were calculated on the complete dataset.

Although Task 4.3 requested information gain for training and test data, this analysis reports full-dataset information gain only. The results therefore describe associations within the observed data and should not be interpreted as evidence of generalization to unseen records.

Similarly, the entropy-based discretization thresholds were learned using the same dataset. These boundaries may reflect dataset-specific patterns, and their predictive usefulness would require independent validation.

## 4.6 Conclusion

Part 4 successfully implemented three unsupervised binning methods and entropy-based discretization for four numerical variables. The results demonstrated how data distribution, repeated values, and extreme observations influence bin boundaries and sizes.

Diagnosis and age concept hierarchies were also constructed and evaluated using category support and information gain. The adaptive diagnosis hierarchy eliminated low-support categories while retaining approximately 73.2% of the full-code information gain. Detailed age grouping retained approximately 83.3% of the information gain associated with exact age.

The final Stage 4 dataset contains 20,140 admissions and 106 variables, preserving the original data while adding discretized features and interpretable concept hierarchies for subsequent analysis.