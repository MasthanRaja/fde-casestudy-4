from __future__ import annotations
import pandas as pd
from .config import HealthThresholds

def classify(row, thresholds: HealthThresholds) -> tuple[str, str]:
    reasons = []
    if int(row["request_count"]) < thresholds.minimum_requests:
        return "INSUFFICIENT_DATA", f"Only {int(row['request_count'])} requests; need {thresholds.minimum_requests}"
    if row["error_rate"] >= thresholds.critical_error_rate:
        reasons.append(f"error rate {row['error_rate']:.1%} >= {thresholds.critical_error_rate:.1%}")
    if row["p95_latency_ms"] >= thresholds.critical_p95_latency_ms:
        reasons.append(f"p95 latency {row['p95_latency_ms']:.0f} ms >= {thresholds.critical_p95_latency_ms:.0f} ms")
    if reasons:
        return "UNHEALTHY", "; ".join(reasons)
    if row["error_rate"] >= thresholds.warning_error_rate:
        reasons.append(f"error rate {row['error_rate']:.1%} >= {thresholds.warning_error_rate:.1%}")
    if row["p95_latency_ms"] >= thresholds.warning_p95_latency_ms:
        reasons.append(f"p95 latency {row['p95_latency_ms']:.0f} ms >= {thresholds.warning_p95_latency_ms:.0f} ms")
    if reasons:
        return "DEGRADED", "; ".join(reasons)
    return "HEALTHY", "Error rate and p95 latency are within thresholds"

def add_health(metrics: pd.DataFrame, thresholds: HealthThresholds) -> pd.DataFrame:
    result = metrics.copy()
    if result.empty:
        result["health"] = pd.Series(dtype="object")
        result["reason"] = pd.Series(dtype="object")
        return result
    classifications = result.apply(lambda row: classify(row, thresholds), axis=1)
    result[["health", "reason"]] = pd.DataFrame(classifications.tolist(), index=result.index)
    order = {"UNHEALTHY": 0, "DEGRADED": 1, "INSUFFICIENT_DATA": 2, "HEALTHY": 3}
    result["_order"] = result["health"].map(order)
    return result.sort_values(["_order", "error_rate"], ascending=[True, False]).drop(columns="_order")
