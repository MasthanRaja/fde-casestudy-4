import pandas as pd
from src.config import HealthThresholds
from src.health_engine import classify

T = HealthThresholds()
def row(count=100, error=0.01, p95=500):
    return pd.Series({"request_count": count, "error_rate": error, "p95_latency_ms": p95})

def test_healthy(): assert classify(row(), T)[0] == "HEALTHY"
def test_degraded_by_error(): assert classify(row(error=0.03), T)[0] == "DEGRADED"
def test_unhealthy_by_latency(): assert classify(row(p95=2500), T)[0] == "UNHEALTHY"
def test_insufficient_data(): assert classify(row(count=5), T)[0] == "INSUFFICIENT_DATA"
