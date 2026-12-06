from dataclasses import dataclass

@dataclass(frozen=True)
class HealthThresholds:
    warning_error_rate: float = 0.02
    critical_error_rate: float = 0.05
    warning_p95_latency_ms: float = 1000.0
    critical_p95_latency_ms: float = 2000.0
    minimum_requests: int = 20
    default_window_hours: int = 24
