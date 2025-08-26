"""
Script to compute photovoltaic (PV) generation from measured solar irradiance
data and optionally simulate battery storage.

This example demonstrates how to read hourly global horizontal irradiance
(GHI) measurements, apply module and system efficiencies, multiply by a
specified array area to obtain PV generation, and optionally simulate
charge/discharge of a battery against a load profile. The script writes
the PV generation (power) series to a CSV file.

To use this script, adjust the `SOLAR_FILE`, `LOAD_FILE`, `AREA_M2` and
`BATTERY_CAPACITY_KWH` constants below to match your inputs. If you do not
need battery simulation, you can omit the load file and battery capacity.

Note: this script is provided as an illustrative example. You should
validate the efficiency assumptions and time alignment based on your
specific data sources.
"""

from __future__ import annotations

import pandas as pd
from pathlib import Path


# ----------------- CONFIGURATION -----------------
# Path to the solar irradiance CSV. Comment lines should start with '#'.
SOLAR_FILE = Path("solar irradiance.csv")
# Path to the load profile CSV (optional). Should contain a column
# named `total_power_w` with hourly power demand in watts.
LOAD_FILE = Path("total_load_8760h_scaled_30pct.csv")
# PV array area in square metres
AREA_M2 = 25.0
# Module conversion efficiency (fraction)
MODULE_EFFICIENCY = 0.20
# System efficiency (inverter, wiring losses) (fraction)
SYSTEM_EFFICIENCY = 0.95
# Battery capacity in kWh (optional). Set to 0 to disable simulation.
BATTERY_CAPACITY_KWH = 20.0
# Output file for PV generation only
PV_OUTPUT_FILE = Path("pv_generation_only.csv")
# Output file for full simulation results (PV, load, net, battery SOC)
SIM_OUTPUT_FILE = Path("pv_simulation_results.csv")


def compute_pv_generation(solar_path: Path, area_m2: float) -> pd.DataFrame:
    """Read solar data and compute PV generation per hour.

    Parameters
    ----------
    solar_path : Path
        Path to a CSV containing at least a `swgdn` column (global horizontal
        irradiance in W/m²) and `local_time` (timestamps). Lines starting
        with `#` are treated as comments.
    area_m2 : float
        Total PV module area in square metres.

    Returns
    -------
    pd.DataFrame
        A DataFrame with columns:
        `datetime` (parsed timestamps), `pv_generation_kWh` (energy per
        hour), and `pv_generation_W` (instantaneous power in W).
    """
    # Read irradiance data, skipping comment lines
    solar_df = pd.read_csv(solar_path, comment="#")
    # Convert local time column to datetime (adjust column name if needed)
    if "local_time" in solar_df.columns:
        solar_df["datetime"] = pd.to_datetime(solar_df["local_time"])
    else:
        solar_df["datetime"] = pd.to_datetime(solar_df.iloc[:, 1])
    # Compute PV energy per m² (kWh) for each hour
    solar_df["pv_energy_kWh_per_m2"] = (
        solar_df["swgdn"] * MODULE_EFFICIENCY * SYSTEM_EFFICIENCY / 1000.0
    )
    # PV energy and power for the entire array
    solar_df["pv_generation_kWh"] = solar_df["pv_energy_kWh_per_m2"] * area_m2
    solar_df["pv_generation_W"] = solar_df["pv_generation_kWh"] * 1000.0
    # Preserve only relevant columns
    return solar_df[["datetime", "pv_generation_kWh", "pv_generation_W"]]


def simulate_battery(
    pv_series_kWh: pd.Series,
    load_series_kWh: pd.Series,
    battery_capacity_kWh: float,
) -> pd.Series:
    """Simulate battery state of charge (SOC) for an off‑grid PV system.

    Parameters
    ----------
    pv_series_kWh : pd.Series
        Hourly PV generation in kWh.
    load_series_kWh : pd.Series
        Hourly load demand in kWh.
    battery_capacity_kWh : float
        Total battery storage capacity in kWh.

    Returns
    -------
    pd.Series
        The battery SOC at each hour (in kWh).
    """
    soc = battery_capacity_kWh
    soc_history = []
    for pv, load in zip(pv_series_kWh, load_series_kWh):
        net = pv - load
        if net >= 0:
            soc = min(battery_capacity_kWh, soc + net)
        else:
            # Discharge battery; if insufficient, battery drops to zero
            soc = max(0.0, soc + net)
        soc_history.append(soc)
    return pd.Series(soc_history)


def main() -> None:
    """Compute PV generation and optionally simulate battery."""
    # Compute PV generation from irradiance
    pv_df = compute_pv_generation(SOLAR_FILE, AREA_M2)
    # Write PV generation only (hour index + power)
    pv_df = pv_df.reset_index(drop=True)
    pv_df["hour"] = range(len(pv_df))
    pv_df[["hour", "pv_generation_W"]].to_csv(PV_OUTPUT_FILE, index=False)
    print(f"PV generation data saved to {PV_OUTPUT_FILE}")

    # If a load profile and battery capacity are provided, perform simulation
    if LOAD_FILE.exists() and BATTERY_CAPACITY_KWH > 0:
        load_df = pd.read_csv(LOAD_FILE)
        # Align lengths
        min_len = min(len(pv_df), len(load_df))
        pv_energy_kWh = pv_df.loc[: min_len - 1, "pv_generation_kWh"]
        load_energy_kWh = load_df.loc[: min_len - 1, "total_power_w"] / 1000.0
        soc_series = simulate_battery(pv_energy_kWh, load_energy_kWh, BATTERY_CAPACITY_KWH)
        # Build simulation result
        sim_df = pd.DataFrame({
            "datetime": pv_df.loc[: min_len - 1, "datetime"],
            "load_kW": load_energy_kWh * 1000.0,
            "pv_generation_W": pv_df.loc[: min_len - 1, "pv_generation_W"],
            "net_kWh": pv_energy_kWh - load_energy_kWh,
            "battery_SOC_kWh": soc_series,
        })
        sim_df.to_csv(SIM_OUTPUT_FILE, index=False)
        print(f"Simulation results saved to {SIM_OUTPUT_FILE}")


if __name__ == "__main__":
    main()
