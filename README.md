
# Building Energy Performance Analysis

An end-to-end energy analytics and business intelligence project analysing building-level electricity consumption, energy efficiency, temporal consumption patterns and potential energy optimisation opportunities using Power BI and Python.

## Project Overview

This project transforms large-scale hourly electricity consumption data into actionable insights for energy management and operational decision-making.

The analysis focuses on identifying high-consumption buildings, benchmarking energy performance across building types, evaluating historical consumption patterns and prioritising potential energy efficiency improvements.

## Key Results

| Metric                            |             Result |
| --------------------------------- | -----------------: |
| Reporting Period                  |         2016–2017 |
| Buildings Analysed                |              1,576 |
| Building Categories               |                 17 |
| Valid Electricity Readings        |         26,372,337 |
| Total Electricity Consumption     |   3.65 billion kWh |
| Electricity EUI                   |     277.61 kWh/m² |
| Year-over-Year Consumption Growth |             -0.33% |
| Buildings Above Benchmark         |                512 |
| High Priority Buildings           |                379 |
| Potential Electricity Savings     | 992.58 million kWh |
| Potential Savings Percentage      |             27.17% |
| Independent KPI Validation        |       27/27 Passed |

## Business Objectives

- Monitor electricity consumption across buildings, sites and building categories.
- Identify buildings with unusually high electricity intensity.
- Compare building performance against building-type benchmarks.
- Analyse monthly, hourly and weekday consumption patterns.
- Evaluate year-over-year electricity consumption changes.
- Estimate benchmark-based electricity savings opportunities.
- Prioritise buildings for further energy efficiency investigation.
- Independently validate dashboard calculations using Python.

## Technology Stack

| Technology       | Application                                    |
| ---------------- | ---------------------------------------------- |
| Power BI Desktop | Interactive dashboards and reporting           |
| Power Query (M)  | Data cleaning and transformation               |
| DAX              | KPI calculations and time intelligence         |
| Python           | Independent data analysis and validation       |
| Pandas           | Data processing and aggregation                |
| NumPy            | Numerical analysis and precision investigation |
| Git and GitHub   | Version control and documentation              |
| VS Code          | Python development and project documentation   |

## Dataset

The project uses the Building Data Genome Project 2 (BDG2) dataset, containing hourly building energy meter readings and associated building metadata.

Dataset source: https://github.com/buds-lab/building-data-genome-project-2


### Dataset Attribution and Licence

**Original research:** Miller et al. (2020).
The Building Data Genome Project 2, energy meter
data from the ASHRAE Great Energy Predictor III
competition. Scientific Data, 7, 368.

- [Research publication](https://doi.org/10.1038/s41597-020-00712-x)
- [Original dataset repository](https://github.com/buds-lab/building-data-genome-project-2)
- [Creative Commons Attribution-ShareAlike 4.0 Licence](https://creativecommons.org/licenses/by-sa/4.0/)
- [Original licence notice](https://github.com/buds-lab/building-data-genome-project-2/blob/master/LICENSE)

The electricity and building metadata have been
transformed for analytical purposes, including data
cleaning, unpivoting, dimensional modelling and
KPI calculation.

The original data and adapted dataset embedded in
the Power BI report are distributed under CC BY-SA
4.0. Original attribution and applicable licence
notices are retained.

This independent portfolio project is not affiliated
with or endorsed by the original dataset creators.

### Dataset Characteristics

| Characteristic                            |      Value |
| ----------------------------------------- | ---------: |
| Metadata Records                          |      1,636 |
| Buildings with Electricity Meter Columns  |      1,578 |
| Buildings with Valid Electricity Readings |      1,576 |
| Hourly Timestamps                         |     17,544 |
| Total Potential Readings                  | 27,684,432 |
| Valid Readings                            | 26,372,337 |
| Missing Readings                          |  1,312,095 |
| Zero Readings                             |  1,159,758 |
| Negative Readings                         |          0 |
| Duplicate Timestamps                      |          0 |
| Unmatched Electricity Building IDs        |          0 |

The analysis focuses on electricity consumption. Weather data is not incorporated into the current analytical model.

## Data Preparation and Transformation

The following data preparation steps were implemented using Power Query:

- Validated building identifiers and referential integrity.
- Standardised building usage classifications.
- Replaced missing building classifications with Unknown.
- Validated building floor area values.
- Converted wide-format electricity data into a long-format fact table.
- Preserved numerical precision during electricity data transformation.
- Excluded missing electricity readings while retaining recorded zero values.
- Extracted date and hour attributes.
- Created a dedicated date dimension for time intelligence.

Detailed documentation:

[Data Quality Report](reports/data_quality_report.md)

## Data Model

The Power BI model follows a dimensional star schema.

```text
              Dim_Building
                    |
                    | 1:N
                    |
             Fact_Electricity
                    |
                    | N:1
                    |
                 Dim_Date
```

### Fact_Electricity

Stores hourly electricity consumption observations.

- Building_ID
- Timestamp
- Date
- Hour
- Electricity_kWh

### Dim_Building

Stores building-level descriptive attributes.

- Building_ID
- Building_Type
- Site_ID
- Floor_Area_m2
- Additional building metadata

### Dim_Date

Supports temporal analysis and time intelligence.

The dimensional model enables dynamic filtering across reporting periods, building categories and sites.

## Dashboard Overview

The Power BI report contains four analytical dashboard pages and one hidden KPI validation page.

### 1. Energy Overview

![Energy Overview](images/energy_overview.png)

Provides a portfolio-level overview of electricity consumption and building energy performance.

Key features:

- Total electricity consumption
- Total buildings
- Average electricity per building-hour
- Peak electricity consumption
- Electricity Energy Use Intensity (EUI)
- Year-over-year electricity growth
- Monthly consumption trends
- Electricity consumption by building type
- Electricity intensity by building type

### 2. Building Performance Analysis

![Building Performance Analysis](images/building_performance.png)

Evaluates individual building performance relative to comparable building categories.

Key features:

- Buildings above benchmark
- Percentage of buildings above benchmark
- Top 10 buildings by electricity intensity
- Building size versus electricity consumption
- Building-type benchmark comparison
- EUI deviation analysis
- Conditional performance classification

### 3. Temporal Consumption Analysis

![Temporal Consumption Analysis](images/temporal_consumption.png)

Identifies historical consumption patterns and evaluates changes over time.

Key features:

- Current and previous-year electricity consumption
- Year-over-year growth
- Average daily electricity consumption
- Monthly year-over-year comparison
- Average hourly portfolio consumption
- Weekday and weekend consumption patterns

### 4. Energy Optimisation and Recommendations

![Energy Optimisation](images/energy_optimisation.png)

Identifies and prioritises potential energy efficiency opportunities.

Key features:

- Buildings above benchmark
- Potential electricity savings
- Potential savings percentage
- High priority buildings
- Top 10 buildings by potential savings
- Potential savings by building type
- Building-level optimisation priority list

## KPI and Benchmarking Methodology

### Electricity Energy Use Intensity

Electricity EUI measures electricity consumption relative to building floor area.

```text
Electricity EUI = Total Electricity Consumption / Floor Area
```

At portfolio level, EUI is calculated using the combined floor area of buildings with electricity observations in the selected reporting period.

### Building-Type Benchmark

The benchmark is calculated as the arithmetic mean of individual building EUI values within the corresponding building category and applicable reporting context.

### EUI Deviation

```text
EUI Deviation = Actual EUI - Benchmark EUI
```

### EUI Deviation Percentage

```text
EUI Deviation % = (Actual EUI - Benchmark EUI) / Benchmark EUI
```

### High Priority Buildings

Buildings with an EUI deviation of at least 20% above their building-type benchmark are classified as high priority for further investigation.

### Potential Electricity Savings

```text
Potential Savings =
MAX(0, Actual EUI - Benchmark EUI) × Building Floor Area
```

Building-level savings estimates are aggregated to calculate portfolio-level potential savings.

These estimates represent theoretical benchmark-based opportunities rather than guaranteed or realised energy savings.

## DAX Measures

The Power BI model contains 20 DAX measures supporting:

- Electricity consumption KPIs
- Time intelligence
- Energy intensity calculations
- Building performance benchmarking
- Performance classification
- Potential electricity savings
- Dynamic reporting

Complete measure definitions:

[DAX Measures Documentation](dax/measures.md)

## Key Business Insights

### 1. Electricity Consumption

The analysed buildings consumed approximately 3.65 billion kWh of electricity during 2016–2017.

Education buildings represent the largest electricity-consuming category, followed by office buildings.

### 2. Year-over-Year Performance

| Year | Electricity Consumption |
| ---- | ----------------------: |
| 2016 |       1,829,821,722 kWh |
| 2017 |       1,823,849,274 kWh |

Electricity consumption decreased by approximately 0.33% in 2017 compared with 2016.

Changes in building coverage and operating conditions should be considered when interpreting this comparison.

### 3. Energy Intensity

Utility buildings exhibit the highest aggregate electricity intensity among the analysed building categories.

Electricity intensity provides an additional performance indicator beyond absolute electricity consumption.

### 4. Building Performance

Of the 1,576 analysed buildings:

- 512 buildings exceed their building-type benchmark.
- 32.49% of buildings are above benchmark.
- 379 buildings exceed the high-priority threshold.

These buildings represent candidates for targeted energy performance investigations.

### 5. Temporal Consumption Patterns

The temporal analysis indicates:

- Higher portfolio consumption during daytime hours.
- Lower average electricity consumption during weekends.
- Seasonal variation in monthly electricity consumption.

These patterns provide a starting point for investigating operating schedules and demand management opportunities.

### 6. Energy Optimisation Opportunities

The benchmark-based analysis identifies approximately 992.58 million kWh of theoretical electricity savings potential, equivalent to 27.17% of recorded portfolio consumption.

Education and office buildings represent the largest estimated savings opportunities.

## Business Recommendations

| Finding                                             | Recommended Action                                               |
| --------------------------------------------------- | ---------------------------------------------------------------- |
| High electricity consumption in education buildings | Prioritise energy audits and operational assessments             |
| Buildings significantly above benchmark             | Investigate equipment efficiency and operating conditions        |
| Higher daytime electricity consumption              | Review operating schedules and peak demand                       |
| Weekend electricity consumption                     | Assess unnecessary equipment operation during unoccupied periods |
| High electricity intensity                          | Investigate building-specific operational requirements           |
| Missing and zero electricity readings               | Review meter reliability and data completeness                   |
| Large benchmark-based savings estimates             | Conduct engineering and financial feasibility assessments        |

## Independent Python Validation

To ensure analytical reliability, Power BI calculations were independently reproduced using Python, Pandas and NumPy.

Validation covered nine KPIs across three reporting periods:

- 2016
- 2017
- Overall reporting period

### Validation Results

| Metric                  | Result |
| ----------------------- | -----: |
| Total Validation Checks |     27 |
| Passed                  |     27 |
| Failed                  |      0 |
| Pass Rate               |   100% |

### Overall KPI Reconciliation

| KPI                            |      Power BI |           Python | Status |
| ------------------------------ | ------------: | ---------------: | ------ |
| Total Electricity (kWh)        | 3,653,670,996 | 3,653,670,996.30 | PASS   |
| Total Buildings                |         1,576 |            1,576 | PASS   |
| Electricity EUI                |        277.61 |           277.61 | PASS   |
| Buildings with Valid Benchmark |         1,576 |            1,576 | PASS   |
| Buildings Above Benchmark      |           512 |              512 | PASS   |
| Buildings Above Benchmark (%)  |        32.49% |           32.49% | PASS   |
| High Priority Buildings        |           379 |              379 | PASS   |
| Potential Savings (kWh)        |   992,576,224 |   992,576,223.51 | PASS   |
| Potential Savings (%)          |        27.17% |           27.17% | PASS   |

Validation tolerances account for differences in displayed numerical precision.

### Precision Investigation

Independent validation identified an initial discrepancy between Power BI and Python electricity consumption totals.

The Power Query transformation applied inconsistent numerical data types to electricity columns before unpivoting.

The transformation was revised to preserve decimal precision by applying a consistent numerical data type after unpivoting.

| Metric                        |               Result |
| ----------------------------- | -------------------: |
| Original Power BI Total       |    3,653,684,229 kWh |
| Independent Python Total      | 3,653,670,996.30 kWh |
| Corrected Power BI Total      |    3,653,670,996 kWh |
| Original Absolute Difference  |        13,232.70 kWh |
| Corrected Absolute Difference |           0.2972 kWh |

The corrected result falls within the defined validation tolerance of 0.5 kWh.

### Validation Resources

- [Python KPI Validation Script](validation/validate_kpis.py)
- [Precision Investigation Script](validation/precision_investigation.py)
- [KPI Validation Results](validation/kpi_validation_results.csv)
- [Detailed KPI Validation Report](reports/kpi_validation_report.md)

## Repository Structure

```text
energy-performance-analytics/
│
├── dashboard/
│   └── Building_Energy_Performance_Analysis.pbix
│
├── data/
│   ├── raw/
│   └── processed/
│
├── dax/
│   └── measures.md
│
├── images/
│   ├── energy_overview.png
│   ├── building_performance.png
│   ├── temporal_consumption.png
│   └── energy_optimisation.png
│
├── reports/
│   ├── data_quality_report.md
│   └── kpi_validation_report.md
│
├── validation/
│   ├── validate_kpis.py
│   ├── precision_investigation.py
│   └── kpi_validation_results.csv
│
├── .gitignore
├── requirements.txt
└── README.md
```

## Reproducing the Analysis

### 1. Obtain the Dataset

Download the original dataset from the Building Data Genome Project 2 repository.

Place the required CSV files in:

```text
data/raw/
```

Required files for Python validation:

```text
electricity.csv
metadata.csv
```

### 2. Install Python Dependencies

Python 3.10 is recommended to reproduce the original validation environment.

```bash
python -m pip install -r requirements.txt
```

### 3. Run Independent KPI Validation

From the project root directory:

```bash
python validation/validate_kpis.py
```

The script generates:

```text
validation/kpi_validation_results.csv
```

### 4. Run the Historical Precision Investigation

```bash
python validation/precision_investigation.py
```

### 5. Open the Power BI Dashboard



### Configuring the Power BI Data Source

The Power BI report uses a central `DataFolderPath` parameter to manage its source file locations.

To refresh the report on another computer:

1. Download the original BDG2 electricity and metadata datasets.
2. Place `electricity.csv` and `metadata.csv` inside the `data/raw/` directory.
3. Open `dashboard/Building_Energy_Performance_Analysis.pbix` in Power BI Desktop.
4. Navigate to **Home → Transform data → Manage Parameters**.
5. Update `DataFolderPath` to the absolute path of your local `data/raw/` directory, including the trailing backslash.

   Example: `C:\Projects\energy-performance-analytics\data\raw\`
6. Select **Close & Apply**.
7. Refresh the report.

Both the electricity and building metadata queries use this shared parameter, eliminating the need to modify individual source paths.

The parameterised model was refreshed locally, and the displayed KPI results remained consistent with the previously validated results.

## Assumptions and Limitations

- The analysis covers electricity consumption rather than total building energy consumption.
- Electricity EUI represents consumption over the selected reporting period and is not annualised.
- Missing electricity observations are excluded rather than imputed.
- Recorded zero values are retained and may represent genuine zero consumption or metering issues.
- Building-type benchmarks are internal peer-group averages rather than external energy efficiency standards.
- Differences in climate, occupancy, operating hours and equipment are not explicitly normalised.
- Buildings may have different levels of meter data completeness.
- Benchmark and savings calculations are context-dependent and are not necessarily additive across reporting periods.
- Potential electricity savings represent theoretical opportunities, not verified or guaranteed reductions.
- The automated reconciliation compares Python calculations against recorded Power BI reference values and does not directly query the live Power BI model.

## Future Enhancements

- Weather-normalised electricity consumption analysis.
- Building-level data completeness indicators.
- Automated anomaly detection.
- Electricity demand forecasting.
- Energy cost and carbon emission estimation.
- Automated data refresh and validation workflows.
- More advanced benchmarking using comparable building characteristics.

## Skills Demonstrated

- End-to-end data analytics
- Business intelligence and dashboard development
- Dimensional data modelling
- Power Query and ETL
- DAX and time intelligence
- Energy performance benchmarking
- Exploratory data analysis
- Data quality and validation
- Python-based numerical reconciliation
- Business recommendations
- Technical documentation
- Version control

## Author

**Ambili Jacob**

Computer Science and Engineering Graduate | Data Analytics and Business Intelligence

LinkedIn: https://www.linkedin.com/in/ambilijacob2001/
