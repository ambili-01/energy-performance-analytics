# DAX Measures — Building Energy Performance Analysis

## Overview

The Power BI model contains 20 measures across `Dim_Building` (9) and `Fact_Electricity` (11). The following definitions reproduce the extracted model expressions, with whitespace normalised. Measures respond to the applicable report filter context.

## 1. Electricity consumption and building coverage

### Total Electricity (kWh)
**Home table:** Fact_Electricity

```dax
Total Electricity (kWh) =
SUM(Fact_Electricity[Electricity_kWh])
```
Aggregates electricity readings in the selected period, building and site context.

### Total Buildings
**Home table:** Fact_Electricity

```dax
Total Buildings =
DISTINCTCOUNT(Fact_Electricity[Building_ID])
```
Counts distinct buildings with fact records in the current context, rather than all metadata buildings.

### Avg. kWh per Building-Hour
**Home table:** Fact_Electricity

```dax
Avg. kWh per Building-Hour =
AVERAGE(Fact_Electricity[Electricity_kWh])
```
Calculates the mean of individual recorded building-hour readings. Zero readings are included; blanks are excluded.

### Peak Electricity (kWh)
**Home table:** Fact_Electricity

```dax
Peak Electricity (kWh) =
MAX(Fact_Electricity[Electricity_kWh])
```
Identifies the largest individual building-hour reading, not the simultaneous portfolio peak.

## 2. Temporal consumption and time intelligence

### Average Daily Electricity (kWh)
**Home table:** Fact_Electricity

```dax
Average Daily Electricity (kWh) =
AVERAGEX(
    VALUES(Dim_Date[Date]),
    [Total Electricity (kWh)]
)
```
Averages daily portfolio totals across dates in the current context. Blank daily totals are excluded by the iterator.

### Average Portfolio Hourly Electricity (kWh)
**Home table:** Fact_Electricity

```dax
Average Portfolio Hourly Electricity (kWh) =
AVERAGEX(
    VALUES(Fact_Electricity[Timestamp]),
    CALCULATE([Total Electricity (kWh)])
)
```
Aggregates consumption across buildings for each recorded timestamp and averages those totals. When grouped by hour of day, it describes the typical hourly portfolio consumption profile. This is different from the mean individual building-hour reading.

### Previous Year Electricity (kWh)
**Home table:** Dim_Building

```dax
Previous Year Electricity (kWh) =
IF(
    HASONEVALUE(Dim_Date[Year]),
    CALCULATE(
        [Total Electricity (kWh)],
        SAMEPERIODLASTYEAR(Dim_Date[Date])
    ),
    BLANK()
)
```
Returns electricity consumption for the corresponding prior-year period when exactly one year is in context. Requires an appropriate date table and date context.

### YoY Electricity Growth (%)
**Home table:** Fact_Electricity

```dax
YoY Electricity Growth (%) =
VAR PriorYearConsumption =
    CALCULATE(
        [Total Electricity (kWh)],
        SAMEPERIODLASTYEAR(Dim_Date[Date])
    )
RETURN
    IF(
        HASONEVALUE(Dim_Date[Year]),
        DIVIDE(
            [Total Electricity (kWh)] - PriorYearConsumption,
            PriorYearConsumption
        ),
        BLANK()
    )
```
Calculates relative year-over-year growth for a single year in context. Returns blank for multiple years or an unavailable or zero prior-year denominator.

### YoY Electricity Change %
**Home table:** Dim_Building

```dax
YoY Electricity Change % =
VAR CurrentConsumption =
    [Total Electricity (kWh)]
VAR PriorConsumption =
    CALCULATE(
        [Total Electricity (kWh)],
        SAMEPERIODLASTYEAR(Dim_Date[Date])
    )
RETURN
    DIVIDE(
        CurrentConsumption - PriorConsumption,
        PriorConsumption
    )
```
Calculates relative change against the corresponding prior-year period without an explicit single-year guard. Its behaviour may differ from the guarded growth measure in multi-year contexts.

## 3. Energy intensity and benchmarking

### Electricity EUI (kWh/m²)
**Home table:** Fact_Electricity

```dax
Electricity EUI (kWh/m²) =
DIVIDE(
    [Total Electricity (kWh)],
    CALCULATE(
        SUM(Dim_Building[Floor_Area_m2]),
        TREATAS(
            VALUES(Fact_Electricity[Building_ID]),
            Dim_Building[Building_ID]
        )
    )
)
```
Divides consumption by the floor area of buildings represented in the current electricity fact context. `TREATAS` transfers the fact building IDs to the building dimension. Portfolio EUI is a ratio of totals, not a simple average of building EUIs. EUI is cumulative for the selected period, not annualised; it measures electricity only.

### Building Type Benchmark EUI
**Home table:** Dim_Building

```dax
Building Type Benchmark EUI =
VAR CurrentType =
    SELECTEDVALUE(Dim_Building[Building_Type])
RETURN
    CALCULATE(
        AVERAGEX(
            VALUES(Dim_Building[Building_ID]),
            [Electricity EUI (kWh/m²)]
        ),
        REMOVEFILTERS(Dim_Building[Building_ID]),
        KEEPFILTERS(
            Dim_Building[Building_Type] = CurrentType
        )
    )
```
Computes the arithmetic mean of individual building EUIs for the current building type, removing the building ID filter while retaining other applicable filters, such as site and period. Blank EUIs are excluded. Intended for contexts where one building type can be determined. This is an internal peer benchmark, not an external efficiency standard.

### EUI Deviation
**Home table:** Dim_Building

```dax
EUI Deviation =
VAR Actual = [Electricity EUI (kWh/m²)]
VAR Benchmark = [Building Type Benchmark EUI]
RETURN
    IF(
        NOT ISBLANK(Actual) &&
        NOT ISBLANK(Benchmark),
        Actual - Benchmark
    )
```
Calculates the absolute difference from the peer benchmark in kWh/m² when both values are available.

### EUI Deviation %
**Home table:** Dim_Building

```dax
EUI Deviation % =
DIVIDE(
    [EUI Deviation],
    [Building Type Benchmark EUI]
)
```
Expresses deviation relative to the benchmark. Positive values indicate above-benchmark intensity. Returns blank for an invalid denominator.

### Energy Performance Status
**Home table:** Dim_Building

```dax
Energy Performance Status =
VAR Deviation = [EUI Deviation %]
RETURN
    SWITCH(
        TRUE(),
        ISBLANK(Deviation), "No Data",
        Deviation > 0.20, "High Intensity",
        Deviation > 0, "Above Benchmark",
        Deviation >= -0.20, "Within Benchmark",
        "Low Intensity"
    )
```
Classifies buildings by relative deviation:

| Deviation | Status |
|---|---|
| Blank | No Data |
| Greater than 20% | High Intensity |
| Greater than 0% through 20% | Above Benchmark |
| -20% through 0% | Within Benchmark |
| Below -20% | Low Intensity |

## 4. Benchmark coverage and priority

### Buildings with Valid Benchmark
**Home table:** Dim_Building

```dax
Buildings with Valid Benchmark =
COUNTROWS(
    FILTER(
        VALUES(Dim_Building[Building_ID]),
        NOT ISBLANK([EUI Deviation %])
    )
) + 0
```
Counts buildings with a calculable relative deviation. Adding zero ensures an empty count is displayed as zero.

### Buildings Above Benchmark
**Home table:** Dim_Building

```dax
Buildings Above Benchmark =
COUNTROWS(
    FILTER(
        VALUES(Dim_Building[Building_ID]),
        [EUI Deviation %] > 0
    )
) + 0
```
Counts buildings whose EUI exceeds their applicable peer benchmark.

### % Buildings Above Benchmark
**Home table:** Dim_Building

```dax
% Buildings Above Benchmark =
DIVIDE(
    [Buildings Above Benchmark],
    [Buildings with Valid Benchmark]
)
```
Measures the proportion of benchmark-eligible buildings above their benchmark. The denominator excludes buildings without a valid relative deviation.

### High Priority Buildings
**Home table:** Fact_Electricity

```dax
High Priority Buildings =
COUNTROWS(
    FILTER(
        VALUES(Dim_Building[Building_ID]),
        [EUI Deviation %] >= 0.20
    )
)
```
Counts buildings at least 20% above benchmark. An empty result may return blank. The inclusive threshold differs from the strict greater-than threshold used for High Intensity in Energy Performance Status.

## 5. Energy optimisation

### Potential Electricity Savings (kWh)
**Home table:** Fact_Electricity

```dax
Potential Electricity Savings (kWh) =
SUMX(
    VALUES(Dim_Building[Building_ID]),
    VAR ActualEUI =
        [Electricity EUI (kWh/m²)]
    VAR BenchmarkEUI =
        [Building Type Benchmark EUI]
    VAR FloorArea =
        CALCULATE(MAX(Dim_Building[Floor_Area_m2]))
    RETURN
        IF(
            NOT ISBLANK(ActualEUI) &&
            NOT ISBLANK(BenchmarkEUI) &&
            FloorArea > 0,
            ROUND(
                MAX(0, ActualEUI - BenchmarkEUI) * FloorArea,
                2
            )
        )
)
```
Estimates the electricity reduction if above-benchmark buildings reached their peer benchmark. Negative deviations contribute zero, invalid inputs return blank, and each eligible building's estimate is rounded to two decimal places before aggregation. This is a theoretical benchmarking opportunity, not a guaranteed achievable saving.

### Potential Savings %
**Home table:** Fact_Electricity

```dax
Potential Savings % =
DIVIDE(
    [Potential Electricity Savings (kWh)],
    [Total Electricity (kWh)]
)
```
Expresses theoretical savings as a proportion of electricity consumption in the same filter context. A filtered priority table and an unfiltered portfolio card can therefore show different percentages.

## 6. Independent validation

The Python validation script independently reconciles nine KPIs across 2016, 2017 and the combined period. All 27 automated comparisons passed within the configured display-precision tolerances.

| KPI | 2016 | 2017 | Overall |
|---|---:|---:|---:|
| Total Electricity (kWh) | 1,829,821,722 | 1,823,849,274 | 3,653,670,996 |
| Total Buildings | 1,543 | 1,552 | 1,576 |
| Electricity EUI (kWh/m²) | 142.41 | 140.40 | 277.61 |
| Buildings with Valid Benchmark | 1,543 | 1,552 | 1,576 |
| Buildings Above Benchmark | 496 | 511 | 512 |
| % Buildings Above Benchmark | 32.15% | 32.93% | 32.49% |
| High Priority Buildings | 373 | 387 | 379 |
| Potential Electricity Savings (kWh) | 497,011,837 | 506,143,936 | 992,576,224 |
| Potential Savings % | 27.16% | 27.75% | 27.17% |

Values are displayed at the precision used for the Power BI reconciliation. The automated checks do not constitute exhaustive validation of all 20 measures or every slicer combination.

- [Validation script](../validation/validate_kpis.py)
- [Validation results](../validation/kpi_validation_results.csv)
- [KPI validation report](../reports/kpi_validation_report.md)

## 7. Interpretation and implementation limitations

- EUI is period-specific and electricity-only. Unequal measurement coverage can affect comparisons.
- Peer benchmarks are dynamic, unweighted means of individual building EUIs; they are sensitive to outliers and peer-group composition.
- Zero readings are retained and may represent genuine zero consumption or metering issues.
- Savings, benchmark counts and EUI are non-additive across periods because the relevant populations and benchmarks are recalculated.
- Weather, occupancy, operating schedules and engineering feasibility are not explicitly adjusted for in these measures.
- The high-priority threshold and performance-status threshold differ at exactly 20%; both original definitions are retained.
- Both YoY measures are retained; their single-year handling differs.
- Percentage expressions return ratios; percentage display formatting converts them to percentages.
