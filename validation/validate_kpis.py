
from pathlib import Path
import pandas as pd
import numpy as np

ROOT = Path(__file__).resolve().parents[1]
RAW_DATA = ROOT / "data" / "raw"

# Load raw datasets
metadata = pd.read_csv(RAW_DATA / "metadata.csv")
electricity = pd.read_csv(
    RAW_DATA / "electricity.csv",
    parse_dates=["timestamp"]
)

# Metadata validation
print("\n--- BUILDING METADATA ---")
print("Shape:", metadata.shape)
print("Unique building IDs:", metadata["building_id"].nunique())
print("Duplicate building IDs:", metadata["building_id"].duplicated().sum())
print("Missing building IDs:", metadata["building_id"].isna().sum())

# Electricity validation
print("\n--- ELECTRICITY DATA ---")
print("Shape:", electricity.shape)
print("Building columns:", electricity.shape[1] - 1)
print("Start date:", electricity["timestamp"].min())
print("End date:", electricity["timestamp"].max())
print("Duplicate timestamps:", electricity["timestamp"].duplicated().sum())

# Electricity readings
readings = electricity.drop(columns=["timestamp"])

print("\n--- DATA QUALITY ---")
print("Total readings:", readings.size)
print("Missing readings:", readings.isna().sum().sum())
print("Zero readings:", readings.eq(0).sum().sum())
print("Negative readings:", readings.lt(0).sum().sum())

# Referential integrity
meter_buildings = set(readings.columns)
metadata_buildings = set(metadata["building_id"])

print("\n--- REFERENTIAL INTEGRITY ---")
print("Electricity buildings:", len(meter_buildings))
print("Metadata buildings:", len(metadata_buildings))
print("Matched buildings:", len(meter_buildings & metadata_buildings))
print("Unmatched electricity buildings:", len(meter_buildings - metadata_buildings))

print("\nInitial validation completed.")

# --------------------------------------------------
# PHASE 2: Independent Electricity KPI Validation
# --------------------------------------------------

print("\n--- BUILDING COVERAGE ---")

all_missing_buildings = readings.columns[
    readings.isna().all()
].tolist()

all_zero_buildings = readings.columns[
    readings.notna().any()
    & readings.fillna(0).eq(0).all()
].tolist()

print("Buildings with entirely missing readings:",
      len(all_missing_buildings))
print("Building IDs:", all_missing_buildings)

print("Buildings with only zero readings:",
      len(all_zero_buildings))
print("Building IDs:", all_zero_buildings)

# Overall electricity KPIs
print("\n--- OVERALL ELECTRICITY KPIs ---")

total_electricity = readings.sum().sum()
valid_readings = readings.count().sum()
total_buildings = readings.notna().any().sum()
average_electricity = total_electricity / valid_readings
peak_electricity = readings.max().max()

print(f"Total Electricity (kWh): {total_electricity:,.2f}")
print(f"Valid Electricity Readings: {valid_readings:,}")
print(f"Total Buildings: {total_buildings:,}")
print(f"Average kWh per Building-Hour: {average_electricity:,.2f}")
print(f"Peak Electricity (kWh): {peak_electricity:,.2f}")

# Annual electricity KPIs
print("\n--- ANNUAL ELECTRICITY KPIs ---")

annual_results = []

for year in sorted(electricity["timestamp"].dt.year.unique()):

    yearly_readings = readings.loc[
        electricity["timestamp"].dt.year == year
    ]

    annual_total = yearly_readings.sum().sum()
    annual_count = yearly_readings.count().sum()

    annual_results.append({
        "Year": year,
        "Total Electricity (kWh)": annual_total,
        "Total Buildings": yearly_readings.notna().any().sum(),
        "Valid Readings": annual_count,
        "Average kWh per Building-Hour": (
            annual_total / annual_count
        ),
        "Peak Electricity (kWh)": yearly_readings.max().max()
    })

annual_kpis = pd.DataFrame(annual_results)

annual_kpis["YoY Growth (%)"] = (
    annual_kpis["Total Electricity (kWh)"]
    .pct_change() * 100
)

print(annual_kpis.round(2).to_string(index=False))

print("\nPhase 2 validation completed.")




# --------------------------------------------------
# PHASE 4: Independent Electricity EUI Validation
# --------------------------------------------------


print("\n--- METADATA CLEANING ---")

building_metadata = metadata[
    [
        "building_id",
        "site_id",
        "primaryspaceusage",
        "sub_primaryspaceusage",
        "sqm"
    ]
].copy()

# Clean building classifications
for column in [
    "primaryspaceusage",
    "sub_primaryspaceusage"
]:
    building_metadata[column] = (
        building_metadata[column]
        .fillna("")
        .str.strip()
        .str.replace(
            r"[\x00-\x1f\x7f-\x9f]",
            "",
            regex=True
        )
        .replace({
            "Leave completely empty": "Unknown",
            "": "Unknown"
        })
    )

# Correct subtype capitalisation
building_metadata["sub_primaryspaceusage"] = (
    building_metadata["sub_primaryspaceusage"]
    .str.replace("office", "Office", regex=False)
)

# Rename columns AFTER cleaning
building_metadata = building_metadata.rename(
    columns={
        "building_id": "Building_ID",
        "site_id": "Site_ID",
        "primaryspaceusage": "Building_Type",
        "sub_primaryspaceusage": "Building_Subtype",
        "sqm": "Floor_Area_m2"
    }
)

building_metadata["Floor_Area_m2"] = pd.to_numeric(
    building_metadata["Floor_Area_m2"],
    errors="raise"
)

print("Metadata records:", len(building_metadata))

print("Building types:",
      building_metadata["Building_Type"].nunique())

print("Missing building types:",
      building_metadata["Building_Type"].isna().sum())

print("\nBuilding type distribution:")
print(building_metadata["Building_Type"].value_counts())


# Floor area quality
print("\n--- FLOOR AREA QUALITY ---")

print("Missing floor areas:",
      building_metadata["Floor_Area_m2"].isna().sum())

print("Zero floor areas:",
      building_metadata["Floor_Area_m2"].eq(0).sum())

print("Negative floor areas:",
      building_metadata["Floor_Area_m2"].lt(0).sum())

print("Minimum floor area:",
      building_metadata["Floor_Area_m2"].min())

print("Maximum floor area:",
      building_metadata["Floor_Area_m2"].max())

print("Total metadata floor area:",
      f"{building_metadata['Floor_Area_m2'].sum():,.2f}")

# Calculate EUI for each reporting period
print("\n--- INDEPENDENT EUI VALIDATION ---")

def calculate_portfolio_eui(period_readings):

    active_buildings = period_readings.columns[
        period_readings.notna().any()
    ]

    active_metadata = building_metadata[
        building_metadata["Building_ID"].isin(
            active_buildings
        )
    ]

    total_consumption = period_readings.sum().sum()

    total_floor_area = (
        active_metadata["Floor_Area_m2"].sum()
    )

    eui = (
        total_consumption / total_floor_area
        if total_floor_area != 0
        else np.nan
    )

    return {
        "Buildings": len(active_buildings),
        "Total Electricity (kWh)": total_consumption,
        "Total Floor Area (m2)": total_floor_area,
        "Electricity EUI": eui
    }


eui_results = []

for year in [2016, 2017]:

    yearly_readings = readings.loc[
        electricity["timestamp"].dt.year == year
    ]

    result = calculate_portfolio_eui(yearly_readings)

    result["Period"] = str(year)

    eui_results.append(result)

overall_result = calculate_portfolio_eui(readings)

overall_result["Period"] = "Overall"

eui_results.append(overall_result)

# Corrected Power BI reference values
power_bi_eui = {
    "2016": 142.41,
    "2017": 140.40,
    "Overall": 277.61
}

for result in eui_results:

    period = result["Period"]
    python_eui = result["Electricity EUI"]
    expected_eui = power_bi_eui[period]

    passed = round(python_eui, 2) == expected_eui

    print(f"\nPeriod: {period}")
    print(f"Buildings: {result['Buildings']:,}")

    print(
        f"Electricity: "
        f"{result['Total Electricity (kWh)']:,.2f}"
    )

    print(
        f"Floor area: "
        f"{result['Total Floor Area (m2)']:,.2f}"
    )

    print(f"Python EUI: {python_eui:,.2f}")
    print(f"Power BI EUI: {expected_eui:,.2f}")

    print("Status:", "PASS" if passed else "FAIL")

print("\nPhase 4 validation completed.")

# --------------------------------------------------
# PHASE 5: Benchmark and Energy Savings Validation
# --------------------------------------------------

print("\n--- BENCHMARK AND SAVINGS VALIDATION ---")


def calculate_benchmark_kpis(period_readings):

    # Aggregate electricity consumption by building
    consumption = period_readings.sum(
        axis=0,
        min_count=1
    )

    building_consumption = (
        consumption.dropna()
        .rename("Total_Electricity_kWh")
        .rename_axis("Building_ID")
        .reset_index()
    )

    # Join electricity consumption with metadata
    building_performance = building_consumption.merge(
        building_metadata,
        on="Building_ID",
        how="left",
        validate="one_to_one"
    )

    # Building-level EUI
    building_performance["Electricity_EUI"] = (
        building_performance["Total_Electricity_kWh"]
        / building_performance["Floor_Area_m2"]
    )

    # Average EUI within each building type
    building_performance["Benchmark_EUI"] = (
        building_performance
        .groupby("Building_Type")["Electricity_EUI"]
        .transform("mean")
    )

    # EUI deviation
    building_performance["EUI_Deviation"] = (
        building_performance["Electricity_EUI"]
        - building_performance["Benchmark_EUI"]
    )

    # Percentage deviation
    building_performance["EUI_Deviation_Pct"] = (
        building_performance["EUI_Deviation"]
        / building_performance["Benchmark_EUI"]
        .replace(0, np.nan)
    )

    # Potential electricity savings
    building_performance["Potential_Savings_kWh"] = (
        building_performance["EUI_Deviation"]
        .clip(lower=0)
        * building_performance["Floor_Area_m2"]
    ).round(2)

    # Portfolio-level KPIs
    valid_benchmark = (
        building_performance["EUI_Deviation_Pct"]
        .notna()
        .sum()
    )

    above_benchmark = (
        building_performance["EUI_Deviation_Pct"]
        .gt(0)
        .sum()
    )

    high_priority = (
        building_performance["EUI_Deviation_Pct"]
        .ge(0.20)
        .sum()
    )

    potential_savings = (
        building_performance["Potential_Savings_kWh"]
        .sum()
    )

    total_electricity = (
        building_performance["Total_Electricity_kWh"]
        .sum()
    )

    return {
        "Buildings with Valid Benchmark": valid_benchmark,

        "Buildings Above Benchmark": above_benchmark,

        "% Buildings Above Benchmark": (
            above_benchmark / valid_benchmark * 100
            if valid_benchmark else np.nan
        ),

        "High Priority Buildings": high_priority,

        "Potential Electricity Savings (kWh)": (
            potential_savings
        ),

        "Potential Savings %": (
            potential_savings / total_electricity * 100
            if total_electricity else np.nan
        )
    }


benchmark_results = []

for year in [2016, 2017]:

    yearly_readings = readings.loc[
        electricity["timestamp"].dt.year == year
    ]

    result = calculate_benchmark_kpis(yearly_readings)

    result["Period"] = str(year)

    benchmark_results.append(result)


overall_benchmark = calculate_benchmark_kpis(readings)

overall_benchmark["Period"] = "Overall"

benchmark_results.append(overall_benchmark)


for result in benchmark_results:

    print(f"\nPeriod: {result['Period']}")

    for metric, value in result.items():

        if metric != "Period":
            print(f"{metric}: {value:,.2f}")


print("\nPhase 5 validation completed.")

# --------------------------------------------------
# PHASE 6: Automated KPI Validation Report
# --------------------------------------------------

print("\n--- AUTOMATED KPI VALIDATION REPORT ---")

reference_values = {
    "2016": {
        "Total Electricity (kWh)": 1829821722,
        "Total Buildings": 1543,
        "Electricity EUI": 142.41,
        "Buildings with Valid Benchmark": 1543,
        "Buildings Above Benchmark": 496,
        "% Buildings Above Benchmark": 32.15,
        "High Priority Buildings": 373,
        "Potential Electricity Savings (kWh)": 497011837,
        "Potential Savings %": 27.16
    },
    "2017": {
        "Total Electricity (kWh)": 1823849274,
        "Total Buildings": 1552,
        "Electricity EUI": 140.40,
        "Buildings with Valid Benchmark": 1552,
        "Buildings Above Benchmark": 511,
        "% Buildings Above Benchmark": 32.93,
        "High Priority Buildings": 387,
        "Potential Electricity Savings (kWh)": 506143936,
        "Potential Savings %": 27.75
    },
    "Overall": {
        "Total Electricity (kWh)": 3653670996,
        "Total Buildings": 1576,
        "Electricity EUI": 277.61,
        "Buildings with Valid Benchmark": 1576,
        "Buildings Above Benchmark": 512,
        "% Buildings Above Benchmark": 32.49,
        "High Priority Buildings": 379,
        "Potential Electricity Savings (kWh)": 992576224,
        "Potential Savings %": 27.17
    }
}

validation_rows = []

for eui_result, benchmark_result in zip(
    eui_results,
    benchmark_results
):

    period = eui_result["Period"]

    python_values = {
        "Total Electricity (kWh)":
            eui_result["Total Electricity (kWh)"],

        "Total Buildings":
            eui_result["Buildings"],

        "Electricity EUI":
            eui_result["Electricity EUI"]
    }

    python_values.update({
        key: value
        for key, value in benchmark_result.items()
        if key != "Period"
    })

    for metric, expected in reference_values[period].items():

        actual = python_values[metric]

        if metric in [
            "Total Electricity (kWh)",
            "Potential Electricity Savings (kWh)"
        ]:
            tolerance = 0.5

        elif metric in [
            "Electricity EUI",
            "% Buildings Above Benchmark",
            "Potential Savings %"
        ]:
            tolerance = 0.005

        else:
            tolerance = 0

        difference = abs(actual - expected)

        status = (
            "PASS"
            if difference <= tolerance + 1e-8
            else "FAIL"
        )

        validation_rows.append({
            "Period": period,
            "KPI": metric,
            "Power_BI_Value": expected,
            "Python_Value": actual,
            "Absolute_Difference": difference,
            "Tolerance": tolerance,
            "Status": status
        })

validation_df = pd.DataFrame(validation_rows)

output_path = (
    ROOT / "validation" / "kpi_validation_results.csv"
)

validation_df.to_csv(
    output_path,
    index=False,
    float_format="%.8f"
)

passed = validation_df["Status"].eq("PASS").sum()
failed = validation_df["Status"].eq("FAIL").sum()

print(
    validation_df.to_string(
        index=False,
        float_format=lambda x: f"{x:,.6f}"
    )
)
print("\n--- VALIDATION SUMMARY ---")
print("Total checks:", len(validation_df))
print("Passed:", passed)
print("Failed:", failed)

print(
    f"Pass rate: "
    f"{passed / len(validation_df) * 100:.2f}%"
)

print("\nResults saved to:", output_path)

assert failed == 0, "One or more KPI validations failed."

print("\nPhase 6 validation completed.")
