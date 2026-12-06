from __future__ import annotations
import pandas as pd

REQUIRED_COLUMNS = {"timestamp", "integration", "status_code", "latency_ms"}

def load_and_validate(path: str) -> pd.DataFrame:
    df = pd.read_csv(path)
    missing = REQUIRED_COLUMNS - set(df.columns)
    if missing:
        raise ValueError(f"Missing required columns: {sorted(missing)}")
    if df.empty:
        raise ValueError("Input log file is empty")

    df = df.copy()
    df["timestamp"] = pd.to_datetime(df["timestamp"], utc=True, errors="coerce")
    df["status_code"] = pd.to_numeric(df["status_code"], errors="coerce")
    df["latency_ms"] = pd.to_numeric(df["latency_ms"], errors="coerce")
    invalid = df[["timestamp", "integration", "status_code", "latency_ms"]].isna().any(axis=1)
    if invalid.any():
        raise ValueError(f"Found {int(invalid.sum())} rows with invalid required values")
    if (df["latency_ms"] < 0).any():
        raise ValueError("latency_ms cannot be negative")
    if (~df["status_code"].between(100, 599)).any():
        raise ValueError("status_code must be between 100 and 599")
    df["integration"] = df["integration"].astype(str).str.strip()
    df["is_error"] = df["status_code"] >= 400
    df["is_server_error"] = df["status_code"] >= 500
    return df.sort_values("timestamp")

def filter_window(df: pd.DataFrame, hours: int, now=None) -> pd.DataFrame:
    if hours <= 0:
        raise ValueError("hours must be positive")
    end = pd.Timestamp(now) if now is not None else df["timestamp"].max()
    if end.tzinfo is None:
        end = end.tz_localize("UTC")
    return df[df["timestamp"] >= end - pd.Timedelta(hours=hours)].copy()
