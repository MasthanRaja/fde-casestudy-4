# Solution Design: API Integration Health

## Problem and desired outcome

BRIGHTLINE HR currently discovers integration failures through customer support tickets. Operations needs a morning view that identifies which integrations are healthy, explains why attention is required, and avoids manual log inspection. The v1 processes request logs for five integrations and produces an integration-level health report.

## Assumptions and decisions

The seed data contains a timestamp, integration name, HTTP status code and latency in milliseconds. The default analysis window is the latest 24 hours represented in the data. HTTP 4xx and 5xx responses count toward the error rate, while a separate 5xx metric is retained for diagnosis. Tail latency uses p95 rather than an average because averages hide slow customer experiences. At least 20 requests are required before assigning health; lower volume is labelled `INSUFFICIENT_DATA` rather than healthy.

Initial thresholds are explicit hypotheses: degraded at 2% errors or 1000 ms p95; unhealthy at 5% errors or 2000 ms p95. A critical breach wins over a warning. These values should be calibrated against historical baselines, customer SLAs and each provider's behavior. The report refreshes daily for the requested morning workflow, although the same logic can run every 5–15 minutes later.

## Architecture

1. **Ingest and validate:** Read CSV logs, enforce required columns, parse timestamps/numeric fields and reject invalid rows.
2. **Window and aggregate:** Select the most recent 24-hour window and calculate volume, success/error/5xx rates, mean latency, p95 latency and last-seen time per integration.
3. **Classify:** Apply centralized thresholds and produce `HEALTHY`, `DEGRADED`, `UNHEALTHY` or `INSUFFICIENT_DATA`, with a human-readable reason.
4. **Present:** Write a CSV for downstream use and provide a Streamlit dashboard for the operations morning check.

The design separates ingestion, metric calculation and classification so each concern is testable and thresholds can change without rewriting aggregation logic.

## Trade-offs and failure modes

A rule-based model is explainable and fast to deliver, but static global thresholds may misclassify naturally slow or low-volume integrations. Counting all 4xx responses may attribute customer configuration errors to platform health. A 24-hour window is stable for a morning report but can delay detection and mask short incidents. Missing logs are especially dangerous: a completely silent integration may not appear, so production monitoring must compare against an inventory of expected integrations and expected traffic.

## Production evolution on Google Cloud

For production, route logs through Cloud Logging or Pub/Sub, validate and enrich them with Dataflow or Cloud Run, store raw and aggregated data in BigQuery, and expose metrics through Cloud Monitoring dashboards and alerting policies. Use Secret Manager for credentials, service accounts with least privilege, structured logs, dead-letter handling and idempotent processing. Add per-integration SLOs, rolling windows, baseline/anomaly comparisons, alert deduplication and owner/runbook links.

## With more time

Calibrate thresholds using 30–90 days of history; distinguish retryable 5xx/429 responses from customer-caused 4xx; detect missing traffic; add trend comparison with the prior period; support configurable per-integration SLAs; add contract and end-to-end tests; containerize the app; and send deduplicated alerts to Teams, email or PagerDuty. An optional LLM could summarize already-computed evidence, but it should never determine health or invent root cause.
