from __future__ import annotations
import pandas as pd

def calculate_metrics(df: pd.DataFrame) -> pd.DataFrame:
    if df.empty:
        return pd.DataFrame(columns=["integration", "request_count", "success_rate", "error_rate", "server_error_rate", "avg_latency_ms", "p95_latency_ms", "last_seen"] )
    rows = []
    for name, group in df.groupby("integration", sort=True):
        count = len(group)
        rows.append({
            "integration": name,
            "request_count": count,
            "success_rate": float((~group["is_error"]).mean()),
            "error_rate": float(group["is_error"].mean()),
            "server_error_rate": float(group["is_server_error"].mean()),
            "avg_latency_ms": float(group["latency_ms"].mean()),
            "p95_latency_ms": float(group["latency_ms"].quantile(0.95)),
            "last_seen": group["timestamp"].max(),
        })
    return pd.DataFrame(rows)
