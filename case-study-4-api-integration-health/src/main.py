from __future__ import annotations
import argparse
from pathlib import Path
from .config import HealthThresholds
from .log_processor import load_and_validate, filter_window
from .metrics import calculate_metrics
from .health_engine import add_health

def run(input_path: str, output_path: str, window_hours: int = 24) -> None:
    thresholds = HealthThresholds(default_window_hours=window_hours)
    logs = filter_window(load_and_validate(input_path), window_hours)
    report = add_health(calculate_metrics(logs), thresholds)
    Path(output_path).parent.mkdir(parents=True, exist_ok=True)
    report.to_csv(output_path, index=False)
    print(report.to_string(index=False, formatters={"success_rate": "{:.1%}".format, "error_rate": "{:.1%}".format, "server_error_rate": "{:.1%}".format, "avg_latency_ms": "{:.0f}".format, "p95_latency_ms": "{:.0f}".format}))

def main():
    parser = argparse.ArgumentParser(description="Summarize API integration health from request logs")
    parser.add_argument("--input", default="data/request_logs.csv")
    parser.add_argument("--output", default="data/health_report.csv")
    parser.add_argument("--window-hours", type=int, default=24)
    args = parser.parse_args()
    run(args.input, args.output, args.window_hours)

if __name__ == "__main__":
    main()
