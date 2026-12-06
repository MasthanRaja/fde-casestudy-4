import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import streamlit as st
from src.config import HealthThresholds
from src.log_processor import load_and_validate, filter_window
from src.metrics import calculate_metrics
from src.health_engine import add_health

st.set_page_config(page_title="API Integration Health", layout="wide")
st.title("API Integration Health")
st.caption("Morning operational view based on the most recent request-log window")
path = st.sidebar.text_input("CSV path", "data/request_logs.csv")
window = st.sidebar.number_input("Window (hours)", min_value=1, max_value=168, value=24)
try:
    logs = filter_window(load_and_validate(path), int(window))
    report = add_health(calculate_metrics(logs), HealthThresholds(default_window_hours=int(window)))
    counts = report["health"].value_counts()
    cols = st.columns(4)
    for col, state in zip(cols, ["HEALTHY", "DEGRADED", "UNHEALTHY", "INSUFFICIENT_DATA"]):
        col.metric(state.replace("_", " ").title(), int(counts.get(state, 0)))
    display = report.copy()
    for column in ["success_rate", "error_rate", "server_error_rate"]:
        display[column] = display[column].map(lambda x: f"{x:.1%}")
    display["avg_latency_ms"] = display["avg_latency_ms"].round(0)
    display["p95_latency_ms"] = display["p95_latency_ms"].round(0)
    st.dataframe(display, use_container_width=True, hide_index=True)
    st.subheader("Error rate by integration")
    st.bar_chart(report.set_index("integration")["error_rate"])
except Exception as exc:
    st.error(str(exc))
