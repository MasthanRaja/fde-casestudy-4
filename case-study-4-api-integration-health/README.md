# API Integration Health

A transparent, operations-focused v1 for BRIGHTLINE HR. It converts request logs into a morning health report across payroll, e-signature, ATS, directory-sync and notifications.

## Expected CSV schema

`timestamp,integration,status_code,latency_ms`

Timestamps must be parseable and status codes must be 100–599. HTTP 4xx and 5xx are counted as errors.

## Run

```bash
python -m venv .venv
# Windows: .venv\Scripts\activate
# Linux/macOS: source .venv/bin/activate
pip install -r requirements.txt
python -m src.main --input data/request_logs.csv --window-hours 24
```

The report is written to `data/health_report.csv`.

## Dashboard

```bash
streamlit run dashboard/app.py
```

## Tests

```bash
pytest -q
```

## Default decision rules

| State | Rule |
|---|---|
| HEALTHY | Error rate <2% and p95 latency <1000 ms |
| DEGRADED | Error rate >=2% or p95 latency >=1000 ms |
| UNHEALTHY | Error rate >=5% or p95 latency >=2000 ms |
| INSUFFICIENT_DATA | Fewer than 20 requests in the window |

A critical condition takes precedence. Thresholds are centralized in `src/config.py`.

## Known limitations

- Batch CSV input, not streaming.
- Global rather than per-integration thresholds.
- No alert delivery, persistence, authentication or SLO burn-rate logic.
- Client errors count as failures; production use should separate platform faults from customer-caused 4xx errors.
- The latest timestamp in the data anchors the analysis window, making seed data reproducible.
