
"""
Historical investigation of the electricity consumption
precision discrepancy between Python and Power BI.

The discrepancy was resolved by applying decimal data
types after unpivoting electricity readings in Power Query.
"""

from pathlib import Path
import pandas as pd
import numpy as np

ROOT = Path(__file__).resolve().parents[1]

electricity = pd.read_csv(
    ROOT / "data" / "raw" / "electricity.csv",
    parse_dates=["timestamp"]
)

readings = electricity.drop(columns=["timestamp"])

original_power_bi_total = 3653684229

corrected_power_bi_total = 3653670996

python_total = readings.sum().sum()

print("\n--- HISTORICAL PRECISION INVESTIGATION ---")

rounding_results = {
    "Original readings": python_total,
    "Rounded to 3 decimals": readings.round(3).sum().sum(),
    "Rounded to 2 decimals": readings.round(2).sum().sum(),
    "Rounded to 1 decimal": readings.round(1).sum().sum(),
    "Rounded to whole numbers": readings.round(0).sum().sum(),
    "Truncated readings": np.floor(readings).sum().sum(),
    "Rounded up readings": np.ceil(readings).sum().sum()
}

for method, value in rounding_results.items():

    print(f"\n{method}")
    print(f"Total: {value:,.2f}")

    print(
        f"Difference from original Power BI: "
        f"{value - original_power_bi_total:,.2f}"
    )

print("\n--- FINAL RECONCILIATION ---")

print(f"Python total: {python_total:,.2f}")

print(
    f"Original Power BI total: "
    f"{original_power_bi_total:,.2f}"
)

print(
    f"Corrected Power BI total: "
    f"{corrected_power_bi_total:,.2f}"
)

print(
    f"Original absolute difference: "
    f"{abs(python_total - original_power_bi_total):,.2f}"
)

print(
    f"Corrected absolute difference: "
    f"{abs(python_total - corrected_power_bi_total):,.4f}"
)

assert abs(python_total - corrected_power_bi_total) <= 0.5

print("\nPrecision reconciliation: PASS")
