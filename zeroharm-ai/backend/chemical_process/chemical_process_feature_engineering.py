from __future__ import annotations

import pandas as pd

FEATURE_COLUMNS = [
    "reactor_temp_deviation",
    "reactor_pressure_deviation",
    "reactor_temp_roll_mean",
    "reactor_temp_roll_std",
    "reactor_pressure_roll_mean",
    "reactor_pressure_roll_std",
    "vibration_rms_roll_mean",
    "vibration_rms_roll_std",
    "motor_current_roll_mean",
    "power_consumption_kw_roll_mean",
    "efficiency_loss_pct",
    "feed_flow_rate",
    "coolant_flow_rate",
    "agitator_speed_rpm",
    "conversion_rate",
    "yield_pct",
]


def engineer_chemical_features(df: pd.DataFrame) -> pd.DataFrame:
    df = df.copy()
    df.columns = [str(c).strip().lower() for c in df.columns]
    if "timestamp" in df.columns:
        df["timestamp"] = pd.to_datetime(df["timestamp"], errors="coerce")
        df = df.sort_values(["reactor_id", "timestamp"] if "reactor_id" in df.columns else ["timestamp"])
    if "reactor_id" in df.columns:
        fill_columns = [col for col in df.columns if col != "reactor_id"]
        df[fill_columns] = df.groupby("reactor_id", group_keys=False)[fill_columns].ffill()
    df = df.ffill()
    for col in df.select_dtypes(include="number").columns:
        df[col] = df[col].fillna(df[col].median())
    df["reactor_temp_deviation"] = df.get("reactor_temp", 0) - df.get("temp_setpoint", 0)
    df["reactor_pressure_deviation"] = df.get("reactor_pressure", 0) - df.get("pressure_setpoint", 0)
    for col in ["reactor_temp", "reactor_pressure", "vibration_rms", "motor_current", "power_consumption_kw"]:
        if col in df.columns:
            roll = df.groupby("reactor_id")[col].rolling(5, min_periods=1) if "reactor_id" in df.columns else df[col].rolling(5, min_periods=1)
            df[f"{col}_roll_mean"] = roll.mean().reset_index(level=0, drop=True) if hasattr(roll, "mean") else df[col]
            df[f"{col}_roll_std"] = roll.std().reset_index(level=0, drop=True).fillna(0) if hasattr(roll, "std") else 0
    for col in FEATURE_COLUMNS:
        if col not in df.columns:
            df[col] = 0.0
        df[col] = pd.to_numeric(df[col], errors="coerce").fillna(0.0)
    return df
