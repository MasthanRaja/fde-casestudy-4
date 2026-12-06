import pandas as pd
from src.metrics import calculate_metrics

def test_metrics():
    df = pd.DataFrame({
        "timestamp": pd.to_datetime(["2026-01-01T00:00:00Z", "2026-01-01T00:01:00Z"]),
        "integration": ["payroll", "payroll"],
        "status_code": [200, 500],
        "latency_ms": [100, 300],
        "is_error": [False, True],
        "is_server_error": [False, True],
    })
    result = calculate_metrics(df).iloc[0]
    assert result["request_count"] == 2
    assert result["error_rate"] == 0.5
    assert result["avg_latency_ms"] == 200
