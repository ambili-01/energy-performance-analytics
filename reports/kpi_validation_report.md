
# KPI Validation Report

## 1. Objective

The objective of this validation was to independently verify the accuracy and consistency of the Power BI energy performance dashboard using Python, Pandas and NumPy.

The validation covers electricity consumption, building coverage, Energy Use Intensity (EUI), building-type benchmarking and potential electricity savings across 2016, 2017 and the combined reporting period.

## 2. Dataset Overview

| Metric                                    |                         Value |
| ----------------------------------------- | ----------------------------: |
| Reporting period                          | January 2016 – December 2017 |
| Building metadata records                 |                         1,636 |
| Buildings with electricity columns        |                         1,578 |
| Buildings with valid electricity readings |                         1,576 |
| Hourly timestamps                         |                        17,544 |
| Total raw electricity readings            |                    27,684,432 |
| Valid electricity readings                |                    26,372,337 |
| Missing electricity readings              |                     1,312,095 |
| Zero electricity readings                 |                     1,159,758 |
| Negative electricity readings             |                             0 |
| Building categories after cleaning        |                            17 |

## 3. Data Quality and Referential Integrity

The following data quality checks were performed:

- Duplicate building identifiers
- Missing building identifiers
- Duplicate electricity timestamps
- Missing, zero and negative electricity readings
- Referential integrity between electricity records and building metadata
- Building-level electricity data coverage
- Missing building classifications
- Floor area validity

### Key Findings

- No duplicate or missing building identifiers were identified.
- No duplicate electricity timestamps were identified.
- All 1,578 electricity building identifiers matched the building metadata.
- Two buildings contained entirely missing electricity readings.
- Four buildings contained only zero-valued valid electricity readings.
- Fifty-eight metadata buildings had no corresponding electricity column.
- Twenty-one missing primary building classifications were assigned to the Unknown category.
- All building floor areas were positive and non-missing.

Missing electricity readings were excluded from consumption calculations, while valid zero readings were retained.

## 4. Independent Validation Methodology

The original electricity and building metadata CSV files were processed independently using Python.

The validation workflow included:

1. Loading the original datasets.
2. Inspecting data quality and referential integrity.
3. Reproducing relevant Power Query metadata transformations.
4. Aggregating electricity consumption by building and reporting period.
5. Independently calculating energy performance indicators.
6. Comparing Python results against Power BI reference values.
7. Applying numerical validation tolerances.
8. Exporting structured validation results to CSV.

## 5. KPI Calculation Methodology

### Total Electricity Consumption

Calculated as the sum of all valid electricity readings within the selected reporting period.

### Total Buildings

Calculated as the number of unique buildings with at least one valid electricity reading within the reporting period.

### Electricity Energy Use Intensity

Electricity EUI = Total electricity consumption / Total applicable building floor area

Portfolio-level EUI uses the combined floor area of buildings with valid electricity readings rather than a simple average of individual building EUIs.

### Building Type Benchmark

The benchmark is calculated as the arithmetic mean of individual building EUIs within the same building type and reporting period.

### EUI Deviation

EUI Deviation = Actual Building EUI − Building Type Benchmark EUI

### Percentage EUI Deviation

EUI Deviation (%) = (EUI Deviation / Building Type Benchmark EUI) × 100

### Buildings Above Benchmark

Buildings with a positive percentage EUI deviation.

### High Priority Buildings

Buildings with an EUI deviation of at least 20% above their building-type benchmark.

### Potential Electricity Savings

Potential Savings (kWh) = MAX(0, Actual EUI − Benchmark EUI) × Building Floor Area

Building-level potential savings are rounded to two decimal places before aggregation.

### Potential Savings Percentage

Potential Savings (%) = (Total Potential Electricity Savings / Total Electricity Consumption) × 100

## 6. Validated KPI Results

| KPI                                 |             2016 |             2017 |          Overall |
| ----------------------------------- | ---------------: | ---------------: | ---------------: |
| Total Electricity (kWh)             | 1,829,821,722.38 | 1,823,849,273.92 | 3,653,670,996.30 |
| Total Buildings                     |            1,543 |            1,552 |            1,576 |
| Electricity EUI (kWh/m²)           |           142.41 |           140.40 |           277.61 |
| Buildings with Valid Benchmark      |            1,543 |            1,552 |            1,576 |
| Buildings Above Benchmark           |              496 |              511 |              512 |
| Buildings Above Benchmark (%)       |           32.15% |           32.93% |           32.49% |
| High Priority Buildings             |              373 |              387 |              379 |
| Potential Electricity Savings (kWh) |   497,011,837.07 |   506,143,935.86 |   992,576,223.51 |
| Potential Savings (%)               |           27.16% |           27.75% |           27.17% |

## 7. Numerical Precision Investigation

During the initial validation, a discrepancy was identified between the electricity consumption totals calculated in Power BI and Python.

| Metric                              |            Value |
| ----------------------------------- | ---------------: |
| Original Power BI total (kWh)       | 3,653,684,229.00 |
| Independent Python total (kWh)      | 3,653,670,996.30 |
| Original absolute discrepancy (kWh) |        13,232.70 |
| Corrected Power BI total (kWh)      | 3,653,670,996.00 |
| Final absolute discrepancy (kWh)    |           0.2972 |
| Discrepancy reduction               |         99.9978% |

### Root Cause

The original Power Query transformation applied inconsistent numeric data types to individual electricity columns before unpivoting the dataset.

Premature integer conversion introduced numerical precision differences in the aggregated electricity consumption.

### Corrective Action

The Power Query transformation was revised to:

- Preserve electricity readings before unpivoting.
- Unpivot building electricity columns into a standard fact-table structure.
- Apply a consistent decimal numeric data type to the electricity consumption column after unpivoting.
- Exclude null electricity readings while retaining valid zero readings.

Following the correction, the remaining discrepancy was within the rounding tolerance of the displayed Power BI reference value.

The historical investigation is retained separately in `validation/precision_investigation.py`.

## 8. Validation Tolerances

| Metric Type                   |      Absolute Tolerance |
| ----------------------------- | ----------------------: |
| Electricity consumption       |                 0.5 kWh |
| Potential electricity savings |                 0.5 kWh |
| Electricity EUI               |           0.005 kWh/m² |
| Percentage-based KPIs         | 0.005 percentage points |
| Building counts               |                       0 |

The tolerances reflect the displayed precision of the Power BI reference values.

## 9. Automated Validation Results

| Validation Metric        | Result |
| ------------------------ | -----: |
| KPIs tested              |      9 |
| Reporting periods tested |      3 |
| Total validation checks  |     27 |
| Passed                   |     27 |
| Failed                   |      0 |
| Pass rate                |   100% |

All automated KPI comparisons passed within their defined numerical tolerances.

The validation script exports the results to `validation/kpi_validation_results.csv` and raises an assertion error if any KPI comparison fails.

## 10. Key Business Findings

- Approximately 3.65 billion kWh of electricity consumption was recorded across 1,576 buildings.
- Electricity consumption decreased by approximately 0.33% from 2016 to 2017.
- 512 buildings exceeded their respective building-type benchmarks across the combined reporting period.
- 379 buildings were classified as high priority based on the 20% EUI deviation threshold.
- Approximately 992.58 million kWh of theoretical electricity savings were identified through building-type benchmarking.
- The estimated savings represent 27.17% of recorded electricity consumption.

## 11. Analytical Limitations

- Potential electricity savings are theoretical benchmark-based estimates rather than guaranteed achievable savings.
- Building-type benchmarks are internal portfolio averages, not external industry standards.
- The 20% high-priority threshold is an analytical prioritisation rule.
- Building operating hours, occupancy, equipment characteristics and weather conditions are not explicitly normalised in the benchmark calculation.
- Missing electricity readings and differences in building-level data coverage may affect comparisons.
- Buildings with only zero readings are retained because zero is treated as a valid recorded value, although these buildings may require further investigation.
- Buildings with unknown usage classifications are grouped together, potentially reducing benchmark comparability.
- Extreme electricity readings may influence arithmetic mean benchmarks.
- Overall EUI represents cumulative electricity consumption across the two-year reporting period rather than annualised EUI.
- Benchmark-based metrics and building counts are non-additive across reporting periods.
- Automated validation covers nine KPIs across three reporting periods and does not exhaustively test every dashboard measure or slicer combination.
- Agreement between Python and Power BI confirms computational consistency but does not independently establish the accuracy of the original meter readings.

## 12. Reproducibility

Run the main validation script from the project root:

```bash
python validation/validate_kpis.py
```

To reproduce the historical numerical precision investigation:

```bash
python validation/precision_investigation.py
```

Validation files:

- `validation/validate_kpis.py` — Independent KPI calculations and automated comparisons.
- `validation/precision_investigation.py` — Historical numerical precision investigation.
- `validation/kpi_validation_results.csv` — Structured KPI validation results.

## 13. Conclusion

The independent validation confirmed that the selected Power BI dashboard KPIs are consistent with calculations performed directly on the original datasets using Python.

All 27 automated KPI comparisons passed within the defined numerical tolerances. The numerical precision investigation also identified and resolved a discrepancy in the original Power Query transformation.

The validation establishes computational consistency, reproducibility and transparency for the core energy performance indicators used in the dashboard.# KPI Validation Report



## 1. Objective



The objective of this validation was to independently verify the accuracy and consistency of the Power BI energy performance dashboard using Python, Pandas and NumPy.



The validation covers electricity consumption, building coverage, Energy Use Intensity (EUI), building-type benchmarking and potential electricity savings across 2016, 2017 and the combined reporting period.



## 2. Dataset Overview



| Metric | Value |

|---|---:|

| Reporting period | January 2016 – December 2017 |

| Building metadata records | 1,636 |

| Buildings with electricity columns | 1,578 |

| Buildings with valid electricity readings | 1,576 |

| Hourly timestamps | 17,544 |

| Total raw electricity readings | 27,684,432 |

| Valid electricity readings | 26,372,337 |

| Missing electricity readings | 1,312,095 |

| Zero electricity readings | 1,159,758 |

| Negative electricity readings | 0 |

| Building categories after cleaning | 17 |



## 3. Data Quality and Referential Integrity



The following data quality checks were performed:



- Duplicate building identifiers

- Missing building identifiers

- Duplicate electricity timestamps

- Missing, zero and negative electricity readings

- Referential integrity between electricity records and building metadata

- Building-level electricity data coverage

- Missing building classifications

- Floor area validity



### Key Findings



- No duplicate or missing building identifiers were identified.

- No duplicate electricity timestamps were identified.

- All 1,578 electricity building identifiers matched the building metadata.

- Two buildings contained entirely missing electricity readings.

- Four buildings contained only zero-valued valid electricity readings.

- Fifty-eight metadata buildings had no corresponding electricity column.

- Twenty-one missing primary building classifications were assigned to the Unknown category.

- All building floor areas were positive and non-missing.



Missing electricity readings were excluded from consumption calculations, while valid zero readings were retained.



## 4. Independent Validation Methodology



The original electricity and building metadata CSV files were processed independently using Python.



The validation workflow included:



1. Loading the original datasets.

2. Inspecting data quality and referential integrity.

3. Reproducing relevant Power Query metadata transformations.

4. Aggregating electricity consumption by building and reporting period.

5. Independently calculating energy performance indicators.

6. Comparing Python results against Power BI reference values.

7. Applying numerical validation tolerances.

8. Exporting structured validation results to CSV.



## 5. KPI Calculation Methodology



### Total Electricity Consumption



Calculated as the sum of all valid electricity readings within the selected reporting period.



### Total Buildings



Calculated as the number of unique buildings with at least one valid electricity reading within the reporting period.



### Electricity Energy Use Intensity



Electricity EUI = Total electricity consumption / Total applicable building floor area



Portfolio-level EUI uses the combined floor area of buildings with valid electricity readings rather than a simple average of individual building EUIs.



### Building Type Benchmark



The benchmark is calculated as the arithmetic mean of individual building EUIs within the same building type and reporting period.



### EUI Deviation



EUI Deviation = Actual Building EUI − Building Type Benchmark EUI



### Percentage EUI Deviation



EUI Deviation (%) = (EUI Deviation / Building Type Benchmark EUI) × 100



### Buildings Above Benchmark



Buildings with a positive percentage EUI deviation.



### High Priority Buildings



Buildings with an EUI deviation of at least 20% above their building-type benchmark.



### Potential Electricity Savings



Potential Savings (kWh) = MAX(0, Actual EUI − Benchmark EUI) × Building Floor Area



Building-level potential savings are rounded to two decimal places before aggregation.



### Potential Savings Percentage



Potential Savings (%) = (Total Potential Electricity Savings / Total Electricity Consumption) × 100



## 6. Validated KPI Results



| KPI | 2016 | 2017 | Overall |

|---|---:|---:|---:|

| Total Electricity (kWh) | 1,829,821,722.38 | 1,823,849,273.92 | 3,653,670,996.30 |

| Total Buildings | 1,543 | 1,552 | 1,576 |

| Electricity EUI (kWh/m²) | 142.41 | 140.40 | 277.61 |

| Buildings with Valid Benchmark | 1,543 | 1,552 | 1,576 |

| Buildings Above Benchmark | 496 | 511 | 512 |

| Buildings Above Benchmark (%) | 32.15% | 32.93% | 32.49% |

| High Priority Buildings | 373 | 387 | 379 |

| Potential Electricity Savings (kWh) | 497,011,837.07 | 506,143,935.86 | 992,576,223.51 |

| Potential Savings (%) | 27.16% | 27.75% | 27.17% |



## 7. Numerical Precision Investigation



During the initial validation, a discrepancy was identified between the electricity consumption totals calculated in Power BI and Python.



| Metric | Value |

|---|---:|

| Original Power BI total (kWh) | 3,653,684,229.00 |

| Independent Python total (kWh) | 3,653,670,996.30 |

| Original absolute discrepancy (kWh) | 13,232.70 |

| Corrected Power BI total (kWh) | 3,653,670,996.00 |

| Final absolute discrepancy (kWh) | 0.2972 |

| Discrepancy reduction | 99.9978% |



### Root Cause



The original Power Query transformation applied inconsistent numeric data types to individual electricity columns before unpivoting the dataset.



Premature integer conversion introduced numerical precision differences in the aggregated electricity consumption.



### Corrective Action



The Power Query transformation was revised to:



- Preserve electricity readings before unpivoting.

- Unpivot building electricity columns into a standard fact-table structure.

- Apply a consistent decimal numeric data type to the electricity consumption column after unpivoting.

- Exclude null electricity readings while retaining valid zero readings.



Following the correction, the remaining discrepancy was within the rounding tolerance of the displayed Power BI reference value.



The historical investigation is retained separately in `validation/precision_investigation.py`.



## 8. Validation Tolerances



| Metric Type | Absolute Tolerance |

|---|---:|

| Electricity consumption | 0.5 kWh |

| Potential electricity savings | 0.5 kWh |

| Electricity EUI | 0.005 kWh/m² |

| Percentage-based KPIs | 0.005 percentage points |

| Building counts | 0 |



The tolerances reflect the displayed precision of the Power BI reference values.



## 9. Automated Validation Results



| Validation Metric | Result |

|---|---:|

| KPIs tested | 9 |

| Reporting periods tested | 3 |

| Total validation checks | 27 |

| Passed | 27 |

| Failed | 0 |

| Pass rate | 100% |



All automated KPI comparisons passed within their defined numerical tolerances.



The validation script exports the results to `validation/kpi_validation_results.csv` and raises an assertion error if any KPI comparison fails.



## 10. Key Business Findings



- Approximately 3.65 billion kWh of electricity consumption was recorded across 1,576 buildings.

- Electricity consumption decreased by approximately 0.33% from 2016 to 2017.

- 512 buildings exceeded their respective building-type benchmarks across the combined reporting period.

- 379 buildings were classified as high priority based on the 20% EUI deviation threshold.

- Approximately 992.58 million kWh of theoretical electricity savings were identified through building-type benchmarking.

- The estimated savings represent 27.17% of recorded electricity consumption.



## 11. Analytical Limitations



- Potential electricity savings are theoretical benchmark-based estimates rather than guaranteed achievable savings.

- Building-type benchmarks are internal portfolio averages, not external industry standards.

- The 20% high-priority threshold is an analytical prioritisation rule.

- Building operating hours, occupancy, equipment characteristics and weather conditions are not explicitly normalised in the benchmark calculation.

- Missing electricity readings and differences in building-level data coverage may affect comparisons.

- Buildings with only zero readings are retained because zero is treated as a valid recorded value, although these buildings may require further investigation.

- Buildings with unknown usage classifications are grouped together, potentially reducing benchmark comparability.

- Extreme electricity readings may influence arithmetic mean benchmarks.

- Overall EUI represents cumulative electricity consumption across the two-year reporting period rather than annualised EUI.

- Benchmark-based metrics and building counts are non-additive across reporting periods.

- Automated validation covers nine KPIs across three reporting periods and does not exhaustively test every dashboard measure or slicer combination.

- Agreement between Python and Power BI confirms computational consistency but does not independently establish the accuracy of the original meter readings.



## 12. Reproducibility



Run the main validation script from the project root:



```bash

python validation/validate_kpis.py

```



To reproduce the historical numerical precision investigation:



```bash

python validation/precision_investigation.py

```



Validation files:



- `validation/validate_kpis.py` — Independent KPI calculations and automated comparisons.

- `validation/precision_investigation.py` — Historical numerical precision investigation.

- `validation/kpi_validation_results.csv` — Structured KPI validation results.



## 13. Conclusion



The independent validation confirmed that the selected Power BI dashboard KPIs are consistent with calculations performed directly on the original datasets using Python.



All 27 automated KPI comparisons passed within the defined numerical tolerances. The numerical precision investigation also identified and resolved a discrepancy in the original Power Query transformation.



The validation establishes computational consistency, reproducibility and transparency for the core energy performance indicators used in the dashboard.
