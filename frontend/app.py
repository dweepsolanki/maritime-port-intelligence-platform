"""
YellowSense Maritime Intelligence Dashboard
---------------------------------------------
Streamlit frontend for the AI-Powered Maritime Cargo Forecasting
& Trade Intelligence Platform.

Sections:
  A. Executive Header        — platform branding + live status
  B. KPI Cards               — key operational metrics
  C. Cargo Forecasting       — line chart with forecast trend
  D. Vessel Congestion       — port traffic bar/area charts
  E. Trade Analytics         — import/export distribution
  F. Maritime Alerts Panel   — operational risk alerts
  G. Dataset Upload Summary  — uploaded CSV tracker

Future backend integration:
  Replace mock data functions (prefixed with _mock_) with
  requests.get("http://127.0.0.1:8000/<endpoint>").json()
  No structural changes needed — just swap the data source.
"""

import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from datetime import datetime, timedelta
from pathlib import Path
from typing import Optional
import random

# ─────────────────────────────────────────────
# PAGE CONFIG — must be first Streamlit call
# ─────────────────────────────────────────────
st.set_page_config(
    page_title="YellowSense Maritime Intelligence",
    page_icon="🚢",
    layout="wide",
    initial_sidebar_state="collapsed"
)

# ─────────────────────────────────────────────
# CUSTOM CSS — enterprise-grade styling
# ─────────────────────────────────────────────
st.markdown("""
<style>
    /* ── Global ── */
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700&display=swap');

    html, body, [class*="css"] {
        font-family: 'Inter', sans-serif;
    }

    /* ── Warm premium background — entire app canvas ── */
    .stApp {
        background: linear-gradient(160deg, #fffdf0 0%, #fef9e0 50%, #fdf5d0 100%);
        min-height: 100vh;
    }

    /* Streamlit's inner block container — keep consistent warm tint */
    .block-container {
        background: transparent;
        padding-top: 2rem;
        padding-bottom: 3rem;
    }

    /* hide default streamlit chrome */
    #MainMenu, footer, header { visibility: hidden; }

    /* ── Executive Header ── */
    .exec-header {
        background: linear-gradient(135deg, #1a1f36 0%, #2d3561 100%);
        border-radius: 16px;
        padding: 36px 40px;
        margin-bottom: 28px;
        display: flex;
        justify-content: space-between;
        align-items: center;
    }
    .exec-title {
        color: #FFD95A;
        font-size: 28px;
        font-weight: 700;
        letter-spacing: -0.5px;
        margin: 0;
    }
    .exec-subtitle {
        color: #cbd5e0;
        font-size: 14px;
        margin-top: 6px;
        font-weight: 400;
    }
    .status-badge {
        background: rgba(72, 199, 142, 0.15);
        border: 1px solid #48c78e;
        color: #48c78e;
        padding: 8px 18px;
        border-radius: 50px;
        font-size: 13px;
        font-weight: 600;
        letter-spacing: 0.3px;
    }
    .status-dot {
        display: inline-block;
        width: 8px;
        height: 8px;
        background: #48c78e;
        border-radius: 50%;
        margin-right: 7px;
        animation: pulse 2s infinite;
    }
    @keyframes pulse {
        0%   { opacity: 1; }
        50%  { opacity: 0.4; }
        100% { opacity: 1; }
    }

    /* ── KPI Cards — warm cream with yellow accent ── */
    .kpi-card {
        background: linear-gradient(145deg, #ffffff 0%, #fffef5 100%);
        border-radius: 16px;
        padding: 24px 22px;
        box-shadow: 0 4px 18px rgba(180, 150, 0, 0.10), 0 1px 4px rgba(0,0,0,0.04);
        border-left: 4px solid #FFD700;
        border-top: 1px solid rgba(255, 220, 0, 0.25);
        height: 100%;
        transition: transform 0.2s, box-shadow 0.2s;
    }
    .kpi-card:hover {
        transform: translateY(-3px);
        box-shadow: 0 8px 28px rgba(180, 150, 0, 0.16), 0 2px 6px rgba(0,0,0,0.06);
    }
    .kpi-label {
        color: #374151;
        font-size: 11.5px;
        font-weight: 700;
        text-transform: uppercase;
        letter-spacing: 0.9px;
        margin-bottom: 10px;
    }
    .kpi-value {
        color: #111827;
        font-size: 32px;
        font-weight: 700;
        line-height: 1;
        margin-bottom: 8px;
    }
    .kpi-delta-pos {
        color: #2f855a;
        font-size: 13px;
        font-weight: 600;
    }
    .kpi-delta-neg {
        color: #c53030;
        font-size: 13px;
        font-weight: 600;
    }
    .kpi-icon {
        font-size: 22px;
        margin-bottom: 12px;
    }

    /* ── Section Headers ── */
    .section-header {
        color: #111827;
        font-size: 18px;
        font-weight: 700;
        margin-bottom: 4px;
        padding-bottom: 0;
        letter-spacing: -0.2px;
    }
    .section-sub {
        color: #374151;
        font-size: 13px;
        margin-bottom: 18px;
        font-weight: 400;
    }

    /* ── Chart Cards — warm white containers ── */
    .chart-card {
        background: linear-gradient(145deg, #ffffff 0%, #fffef7 100%);
        border-radius: 16px;
        padding: 24px;
        box-shadow: 0 4px 18px rgba(180, 150, 0, 0.08), 0 1px 4px rgba(0,0,0,0.04);
        border: 1px solid rgba(255, 220, 0, 0.18);
        margin-bottom: 24px;
    }

    /* Plotly chart wrappers inherit warm card feel */
    [data-testid="stPlotlyChart"] {
        background: linear-gradient(145deg, #ffffff 0%, #fffef7 100%);
        border-radius: 16px;
        padding: 16px 8px;
        box-shadow: 0 4px 18px rgba(180, 150, 0, 0.08), 0 1px 4px rgba(0,0,0,0.04);
        border: 1px solid rgba(255, 220, 0, 0.15);
    }

    /* ── Alert Cards — warm-tinted backgrounds ── */
    .alert-critical {
        background: linear-gradient(135deg, #fff8f8 0%, #fff0f0 100%);
        border-left: 4px solid #e53e3e;
        border-radius: 12px;
        padding: 14px 18px;
        margin-bottom: 10px;
        box-shadow: 0 2px 8px rgba(229, 62, 62, 0.08);
    }
    .alert-warning {
        background: linear-gradient(135deg, #fffef0 0%, #fffbe0 100%);
        border-left: 4px solid #D4A017;
        border-radius: 12px;
        padding: 14px 18px;
        margin-bottom: 10px;
        box-shadow: 0 2px 8px rgba(212, 160, 23, 0.10);
    }
    .alert-info {
        background: linear-gradient(135deg, #f0f8ff 0%, #e8f4fd 100%);
        border-left: 4px solid #2b6cb0;
        border-radius: 12px;
        padding: 14px 18px;
        margin-bottom: 10px;
        box-shadow: 0 2px 8px rgba(43, 108, 176, 0.08);
    }
    .alert-title {
        font-weight: 700;
        font-size: 14px;
        color: #111827;
    }
    .alert-body {
        font-size: 13px;
        color: #1f2937;
        margin-top: 3px;
        line-height: 1.5;
    }
    .alert-time {
        font-size: 11px;
        color: #4b5563;
        margin-top: 4px;
    }

    /* ── Dataset Table ── */
    .dataset-card {
        background: linear-gradient(145deg, #ffffff 0%, #fffef7 100%);
        border-radius: 16px;
        padding: 24px;
        box-shadow: 0 4px 18px rgba(180, 150, 0, 0.08);
        border: 1px solid rgba(255, 220, 0, 0.18);
    }

    /* Streamlit dataframe table — warm tint */
    [data-testid="stDataFrame"] {
        border-radius: 12px;
        overflow: hidden;
        border: 1px solid rgba(255, 215, 0, 0.2);
    }

    /* File uploader — warm border */
    [data-testid="stFileUploader"] {
        background: rgba(255, 253, 240, 0.8);
        border-radius: 12px;
        border: 1.5px dashed rgba(212, 160, 23, 0.5);
        padding: 4px;
    }

    /* ── Divider — warm amber tint ── */
    .section-divider {
        border: none;
        border-top: 1px solid rgba(212, 160, 23, 0.25);
        margin: 32px 0;
    }

    /* ── Plotly chart background override ── */
    .js-plotly-plot .plotly .bg { fill: transparent !important; }

    /* ── Streamlit success / warning / error toasts — warm style ── */
    [data-testid="stAlert"] {
        border-radius: 12px;
    }

    /* ══════════════════════════════════════════
       SECURITY OPERATIONS CENTER — CSS
    ══════════════════════════════════════════ */

    /* SOC dark header banner */
    .soc-header {
        background: linear-gradient(135deg, #0f172a 0%, #1e293b 60%, #1a2744 100%);
        border-radius: 16px;
        padding: 28px 36px;
        margin-bottom: 24px;
        display: flex;
        justify-content: space-between;
        align-items: center;
        border: 1px solid rgba(99, 179, 237, 0.15);
    }
    .soc-title {
        color: #63b3ed;
        font-size: 20px;
        font-weight: 700;
        letter-spacing: -0.3px;
    }
    .soc-subtitle {
        color: #94a3b8;
        font-size: 13px;
        margin-top: 4px;
    }
    .soc-posture-badge {
        background: rgba(72, 199, 142, 0.12);
        border: 1.5px solid #48c78e;
        color: #48c78e;
        padding: 8px 20px;
        border-radius: 50px;
        font-size: 13px;
        font-weight: 700;
        letter-spacing: 0.5px;
    }

    /* Security indicator badge pill */
    .sec-indicator {
        background: linear-gradient(145deg, #ffffff, #f8faff);
        border-radius: 12px;
        padding: 16px 18px;
        box-shadow: 0 2px 10px rgba(43, 108, 176, 0.08);
        border-left: 4px solid #2b6cb0;
        margin-bottom: 10px;
        display: flex;
        align-items: center;
        gap: 12px;
    }
    .sec-indicator.active  { border-left-color: #2f855a; }
    .sec-indicator.standby { border-left-color: #D4A017; }
    .sec-indicator-icon  { font-size: 20px; min-width: 24px; }
    .sec-indicator-label { font-size: 13px; font-weight: 600; color: #111827; }
    .sec-indicator-detail{ font-size: 11.5px; color: #4b5563; margin-top: 2px; }
    .sec-status-pill {
        margin-left: auto;
        font-size: 10px;
        font-weight: 700;
        text-transform: uppercase;
        letter-spacing: 0.6px;
        padding: 3px 10px;
        border-radius: 20px;
    }
    .pill-active  { background: rgba(47,133,90,0.12);  color: #2f855a; }
    .pill-standby { background: rgba(212,160,23,0.12); color: #D4A017; }

    /* Threat alert cards */
    .threat-critical {
        background: linear-gradient(135deg, #fff5f5, #fff0f0);
        border-left: 4px solid #e53e3e;
        border-radius: 12px;
        padding: 14px 18px;
        margin-bottom: 10px;
        box-shadow: 0 2px 8px rgba(229,62,62,0.10);
    }
    .threat-high {
        background: linear-gradient(135deg, #fffef0, #fffbe0);
        border-left: 4px solid #D4A017;
        border-radius: 12px;
        padding: 14px 18px;
        margin-bottom: 10px;
        box-shadow: 0 2px 8px rgba(212,160,23,0.10);
    }
    .threat-medium {
        background: linear-gradient(135deg, #f0f8ff, #e8f4fd);
        border-left: 4px solid #2b6cb0;
        border-radius: 12px;
        padding: 14px 18px;
        margin-bottom: 10px;
        box-shadow: 0 2px 8px rgba(43,108,176,0.08);
    }
    .threat-low {
        background: linear-gradient(135deg, #f0fff4, #e6ffed);
        border-left: 4px solid #2f855a;
        border-radius: 12px;
        padding: 14px 18px;
        margin-bottom: 10px;
        box-shadow: 0 2px 8px rgba(47,133,90,0.08);
    }
    .threat-title  { font-weight: 700; font-size: 13.5px; color: #111827; }
    .threat-detail { font-size: 12.5px; color: #1f2937; margin-top: 3px; line-height: 1.5; }
    .threat-meta   { font-size: 11px; color: #4b5563; margin-top: 5px; }
    .mitre-tag {
        display: inline-block;
        background: rgba(43,108,176,0.10);
        color: #2b6cb0;
        font-size: 10px;
        font-weight: 700;
        padding: 2px 8px;
        border-radius: 4px;
        margin-right: 6px;
        letter-spacing: 0.3px;
    }

    /* Agency collaboration cards */
    .agency-card {
        background: linear-gradient(145deg, #ffffff, #f8faff);
        border-radius: 14px;
        padding: 18px 20px;
        box-shadow: 0 3px 12px rgba(43,108,176,0.08);
        border-top: 3px solid #2b6cb0;
        height: 100%;
        transition: transform 0.2s;
    }
    .agency-card:hover { transform: translateY(-2px); }
    .agency-card.connected { border-top-color: #2f855a; }
    .agency-card.pending   { border-top-color: #D4A017; }
    .agency-card.offline   { border-top-color: #e53e3e; }
    .agency-icon   { font-size: 26px; margin-bottom: 8px; }
    .agency-name   { font-size: 13px; font-weight: 700; color: #111827; }
    .agency-short  { font-size: 11px; color: #4b5563; margin-bottom: 6px; }
    .agency-role   { font-size: 11.5px; color: #374151; line-height: 1.4; margin-bottom: 8px; }
    .agency-status-pill {
        display: inline-block;
        font-size: 10px;
        font-weight: 700;
        text-transform: uppercase;
        letter-spacing: 0.5px;
        padding: 3px 10px;
        border-radius: 20px;
        margin-bottom: 6px;
    }
    .pill-connected { background: rgba(47,133,90,0.12);  color: #2f855a; }
    .pill-pending   { background: rgba(212,160,23,0.12); color: #D4A017; }
    .pill-offline   { background: rgba(229,62,62,0.12);  color: #e53e3e; }
    .agency-clearance {
        font-size: 10.5px;
        font-weight: 600;
        color: #6b7280;
        text-transform: uppercase;
        letter-spacing: 0.4px;
    }
</style>
""", unsafe_allow_html=True)


# ─────────────────────────────────────────────
# MOCK DATA GENERATORS
# Replace these with requests.get(BACKEND_URL) calls later
# ─────────────────────────────────────────────

BACKEND_URL = "http://127.0.0.1:8000"  # swap in when connecting FastAPI


# ─────────────────────────────────────────────
# BACKEND API HELPERS
# Fetch live data from FastAPI; fall back to mock on connection error
# ─────────────────────────────────────────────
import requests as _requests

@st.cache_data(ttl=60)  # cache each API response for 60 seconds
def _fetch(endpoint: str) -> Optional[dict]:
    """GET BACKEND_URL/endpoint — returns parsed JSON or None on failure."""
    try:
        r = _requests.get(f"{BACKEND_URL}{endpoint}", timeout=4)
        r.raise_for_status()
        return r.json()
    except Exception:
        return None

def _mock_cargo_forecast() -> pd.DataFrame:
    """Weekly cargo volume + 4-week forecast trend (mock fallback)."""
    base = datetime(2024, 1, 1)
    dates = [base + timedelta(weeks=i) for i in range(28)]
    random.seed(42)
    actual = [320 + i * 4 + random.randint(-20, 20) for i in range(24)]
    forecast = [None] * 24 + [actual[-1] + i * 5 + random.randint(-10, 10) for i in range(1, 5)]
    actual_full = actual + [None] * 4
    return pd.DataFrame({"date": dates, "actual": actual_full, "forecast": forecast})


def get_cargo_forecast() -> pd.DataFrame:
    """
    Try live backend first; fall back to mock.
    Returns a DataFrame with columns: date, actual, forecast
    where 'actual' covers history and 'forecast' covers future dates.
    """
    data = _fetch("/forecast/cargo")
    if data:
        chart = data["chart"]
        # History rows
        hist_df = pd.DataFrame({
            "date":     pd.to_datetime(chart["history_dates"]),
            "actual":   chart["history_values"],
            "forecast": [None] * len(chart["history_dates"]),
        })
        # Forecast rows
        fore_df = pd.DataFrame({
            "date":     pd.to_datetime(chart["forecast_dates"]),
            "actual":   [None] * len(chart["forecast_dates"]),
            "forecast": chart["forecast_values"],
        })
        return pd.concat([hist_df, fore_df], ignore_index=True)
    return _mock_cargo_forecast()


def _mock_vessel_traffic() -> pd.DataFrame:
    """Daily vessel arrivals per major port."""
    ports = ["Mumbai", "Chennai", "Kandla", "JNPT", "Vizag", "Kochi"]
    random.seed(7)
    return pd.DataFrame({
        "port": ports,
        "arrivals": [random.randint(18, 65) for _ in ports],
        "departures": [random.randint(15, 60) for _ in ports],
        "at_anchor": [random.randint(3, 14) for _ in ports],
    })


def _mock_congestion_trend() -> pd.DataFrame:
    """Hourly congestion score over last 7 days (mock fallback)."""
    base = datetime.now() - timedelta(days=7)
    hours = [base + timedelta(hours=i) for i in range(168)]
    random.seed(99)
    scores = [round(0.45 + 0.3 * abs(((i % 24) - 12) / 12) + random.uniform(-0.1, 0.1), 2)
              for i in range(168)]
    return pd.DataFrame({"datetime": hours, "congestion_score": scores})


def get_congestion_trend() -> pd.DataFrame:
    """Try live backend; fall back to mock."""
    data = _fetch("/forecast/congestion")
    if data:
        chart = data["chart"]
        hist_df = pd.DataFrame({
            "datetime":        pd.to_datetime(chart["history_hours"]),
            "congestion_score": chart["history_scores"],
        })
        fore_df = pd.DataFrame({
            "datetime":        pd.to_datetime(chart["forecast_hours"]),
            "congestion_score": chart["forecast_scores"],
        })
        return pd.concat([hist_df, fore_df], ignore_index=True)
    return _mock_congestion_trend()


def _mock_trade_data() -> pd.DataFrame:
    """Monthly import/export volumes (mock fallback)."""
    months = pd.date_range("2024-01-01", periods=12, freq="MS")
    random.seed(21)
    return pd.DataFrame({
        "month":   months,
        "imports": [420 + random.randint(-30, 50) + i * 8 for i in range(12)],
        "exports": [380 + random.randint(-25, 45) + i * 6 for i in range(12)],
    })


def get_trade_data() -> pd.DataFrame:
    """Try live backend; fall back to mock."""
    data = _fetch("/forecast/trade")
    if data:
        chart = data["chart"]
        return pd.DataFrame({
            "month":   pd.to_datetime([m + "-01" for m in chart["history_months"]]),
            "imports": chart["imports_actual"],
            "exports": chart["exports_actual"],
        })
    return _mock_trade_data()


def _mock_commodity_split() -> pd.DataFrame:
    return pd.DataFrame({
        "commodity": ["Crude Oil", "Containers", "Coal", "LNG", "Fertilizers", "Steel"],
        "volume_mt": [340, 280, 195, 160, 95, 75],
    })


def _mock_alerts() -> list[dict]:
    """Static alert list (mock fallback)."""
    now = datetime.now()
    return [
        {"level": "critical", "title": "⚠ High Congestion — JNPT",
         "body": "Vessel queue exceeds 38 ships. ETA delays of 18–24 hrs expected.",
         "time": (now - timedelta(minutes=12)).strftime("%H:%M")},
        {"level": "warning", "title": "📦 Cargo Spike Predicted — Mumbai",
         "body": "Forecast model detects +34% volume surge in next 72 hours.",
         "time": (now - timedelta(minutes=45)).strftime("%H:%M")},
        {"level": "warning", "title": "🌊 Weather Disruption Risk — West Coast",
         "body": "Cyclonic activity detected. 3 vessels rerouted. Monitor Bay of Bengal.",
         "time": (now - timedelta(hours=1, minutes=10)).strftime("%H:%M")},
        {"level": "info", "title": "📈 Trade Growth Signal — Chennai",
         "body": "Export volumes up 12% WoW. Container throughput at seasonal high.",
         "time": (now - timedelta(hours=2)).strftime("%H:%M")},
        {"level": "info", "title": "🛳 New Vessel Class Detected — Kandla",
         "body": "VLCC class vessel registered. Berth allocation advisory issued.",
         "time": (now - timedelta(hours=3, minutes=30)).strftime("%H:%M")},
    ]


def get_alerts() -> list[dict]:
    """
    Convert live recommendation engine output into alert-card format.
    Falls back to static mock if backend is offline.
    """
    data = _fetch("/forecast/recommendations")
    if data:
        level_map = {"CRITICAL": "critical", "HIGH": "warning",
                     "MEDIUM": "warning",    "LOW": "info"}
        icon_map  = {"Congestion": "⚠", "Cargo": "📦",
                     "Trade": "📈",      "Operations": "🛳"}
        now = datetime.now()
        alerts = []
        for i, rec in enumerate(data["recommendations"]):
            icon  = icon_map.get(rec["category"], "ℹ")
            level = level_map.get(rec["priority"], "info")
            alerts.append({
                "level": level,
                "title": f"{icon} {rec['recommendation']}",
                "body":  f"{rec['detail']} — {rec['action']}",
                "time":  (now - timedelta(minutes=i * 18)).strftime("%H:%M"),
            })
        return alerts
    return _mock_alerts()


def _mock_kpis() -> dict:
    return {
        "cargo_volume":      {"value": "2.84M MT",  "delta": "+8.3%",  "positive": True,  "icon": "📦"},
        "vessel_arrivals":   {"value": "247",        "delta": "+12",    "positive": True,  "icon": "🚢"},
        "congestion_score":  {"value": "6.4 / 10",  "delta": "+1.2",   "positive": False, "icon": "🔴"},
        "trade_growth":      {"value": "11.7%",      "delta": "+2.1pp", "positive": True,  "icon": "📈"},
        "forecast_accuracy": {"value": "91.3%",      "delta": "+0.8%",  "positive": True,  "icon": "🎯"},
    }


def get_kpis() -> dict:
    """
    Enrich KPI cards with live backend data where available.
    Cargo volume, congestion score, and forecast accuracy come from
    the forecasting engines; vessel arrivals and trade growth stay mock.
    """
    base = _mock_kpis()
    cargo = _fetch("/forecast/cargo")
    cong  = _fetch("/forecast/congestion")
    trade = _fetch("/forecast/trade")

    if cargo:
        vol   = cargo["current_volume_mt000"]
        delta = f"{cargo['trend_change_pct']:+.1f}%"
        base["cargo_volume"] = {
            "value": f"{vol:.0f}K MT", "delta": delta,
            "positive": cargo["trend_change_pct"] >= 0, "icon": "📦"
        }
        base["forecast_accuracy"] = {
            "value": f"{cargo['confidence_pct']}%", "delta": "+0.8%",
            "positive": True, "icon": "🎯"
        }
    if cong:
        score = cong["current_risk_score"]
        base["congestion_score"] = {
            "value": f"{score} / 10", "delta": f"{score - 5.0:+.1f}",
            "positive": score < 5.0, "icon": "🔴"
        }
    if trade:
        growth = trade["export_mom_growth_pct"]
        base["trade_growth"] = {
            "value": f"{growth:+.1f}%", "delta": f"{growth - 9.6:+.1f}pp",
            "positive": growth >= 0, "icon": "📈"
        }
    return base


def _get_uploaded_datasets() -> list[dict]:
    """Scan uploads/ folder and return metadata for each CSV."""
    uploads_dir = Path(__file__).resolve().parents[1] / "uploads"
    files = []
    if uploads_dir.exists():
        for f in sorted(uploads_dir.glob("*.csv"), key=lambda x: x.stat().st_mtime, reverse=True):
            stat = f.stat()
            try:
                df = pd.read_csv(f, nrows=5)
                rows = len(pd.read_csv(f))
                cols = len(df.columns)
            except Exception:
                rows, cols = "—", "—"
            files.append({
                "filename": f.name,
                "size_kb": round(stat.st_size / 1024, 1),
                "uploaded": datetime.fromtimestamp(stat.st_mtime).strftime("%Y-%m-%d %H:%M"),
                "rows": rows,
                "columns": cols,
            })
    return files


# ─────────────────────────────────────────────
# SECURITY DATA HELPERS
# Each function tries the live API first; returns safe mock on failure
# ─────────────────────────────────────────────

@st.cache_data(ttl=60)  # refresh security data every 60 seconds
def get_system_status() -> dict:
    data = _fetch("/security/system-status")
    if data:
        return data
    # Minimal mock so the panel never crashes when backend is offline
    return {
        "overall_posture": "SECURE",
        "assessed_at": datetime.now().isoformat(),
        "indicators": [
            {"label": "AES-256 Data Protection",   "status": "active",  "icon": "🔒", "color": "#2f855a", "detail": "Datasets encrypted at rest."},
            {"label": "Secure Processing Active",   "status": "active",  "icon": "🛡", "color": "#2f855a", "detail": "Isolated compute context."},
            {"label": "DPDP-Compliant Processing",  "status": "active",  "icon": "✅",    "color": "#2b6cb0", "detail": "DPDP Act 2023 aligned."},
            {"label": "Confidential Compute Ready", "status": "standby", "icon": "⚙️",   "color": "#D4A017", "detail": "TEE available on demand."},
            {"label": "Audit Trail Enabled",        "status": "active",  "icon": "📋", "color": "#2f855a", "detail": "All actions logged."},
            {"label": "TLS 1.3 In Transit",         "status": "active",  "icon": "🔐", "color": "#2f855a", "detail": "Encrypted inter-service comms."},
        ],
    }


@st.cache_data(ttl=60)
def get_threat_alerts() -> dict:
    data = _fetch("/security/threat-alerts?count=5")
    if data:
        return data
    now = datetime.now()
    return {
        "total_alerts": 3,
        "summary": {"critical": 0, "high": 1, "medium": 1, "low": 1},
        "alerts": [
            {"severity": "high",   "icon": "🟠", "alert_id": "THR-2024",
             "category": "API Anomaly",    "title": "Anomalous API request frequency",
             "detail": "Forecast endpoint received 47 requests in 60 seconds.",
             "source": "API Gateway",      "mitre": "T1499",
             "timestamp": (now - timedelta(minutes=14)).strftime("%H:%M")},
            {"severity": "medium", "icon": "🔵", "alert_id": "THR-2025",
             "category": "Data Integrity", "title": "Dataset schema mismatch on ingestion",
             "detail": "Uploaded CSV contains 3 unregistered columns.",
             "source": "Upload Pipeline",  "mitre": "T1565.001",
             "timestamp": (now - timedelta(minutes=31)).strftime("%H:%M")},
            {"severity": "low",    "icon": "🟢", "alert_id": "THR-2026",
             "category": "Compliance",     "title": "DPDP retention window approaching",
             "detail": "3 datasets uploaded >90 days ago. Review retention policy.",
             "source": "Compliance Monitor", "mitre": "DPDP Act 2023",
             "timestamp": (now - timedelta(hours=1)).strftime("%H:%M")},
        ],
    }


@st.cache_data(ttl=60)
def get_audit_log_data(limit: int = 20) -> list[dict]:
    data = _fetch(f"/security/audit-logs?limit={limit}")
    if data:
        return data.get("logs", [])
    # Static mock rows so the table always renders
    now = datetime.now()
    return [
        {"timestamp": (now - timedelta(minutes=i * 8)).strftime("%Y-%m-%d %H:%M:%S"),
         "action": a, "module": m, "status": "success", "detail": d}
        for i, (a, m, d) in enumerate([
            ("forecast_request",   "forecasting", "cargo endpoint called"),
            ("csv_upload",         "upload",       "cargo_data_jun2024.csv"),
            ("audit_log_read",     "security",     "limit=20"),
            ("system_status_read", "security",     ""),
            ("forecast_request",   "forecasting",  "congestion endpoint called"),
        ])
    ]


@st.cache_data(ttl=60)
def get_collaboration_data() -> dict:
    data = _fetch("/security/collaboration-status")
    if data:
        return data
    return {
        "fabric": "Maritime Secure Data Exchange (MSDE)",
        "agencies": [
            {"icon": "⚓", "short_name": "PAI",          "name": "Port Authority of India",
             "role": "Vessel movements, berth allocation",
             "status": "connected", "clearance": "Internal",
             "data_shared": ["Vessel AIS", "Berth Logs"], "color": "#2f855a"},
            {"icon": "🏗", "short_name": "CBIC/Customs", "name": "Central Board of Indirect Taxes & Customs",
             "role": "Import/export declarations",
             "status": "connected", "clearance": "Restricted",
             "data_shared": ["Bill of Lading", "HS Codes"], "color": "#2f855a"},
            {"icon": "📊", "short_name": "DGFT",         "name": "Directorate General of Foreign Trade",
             "role": "Export licensing, trade policy",
             "status": "pending",   "clearance": "Restricted",
             "data_shared": ["Export Licences"], "color": "#D4A017"},
            {"icon": "🛡", "short_name": "MIU",          "name": "Maritime Intelligence Unit",
             "role": "Threat feeds, vessel risk scores",
             "status": "connected", "clearance": "Confidential",
             "data_shared": ["Threat Feeds", "Sanctions Lists"], "color": "#2b6cb0"},
        ],
    }


# ─────────────────────────────────────────────
# SECURITY RENDER HELPERS
# ─────────────────────────────────────────────

def render_sec_indicator(ind: dict):
    """Render one security status badge row."""
    pill_class = "pill-active" if ind["status"] == "active" else "pill-standby"
    card_class = ind["status"]  # maps to .sec-indicator.active / .standby
    st.markdown(f"""
    <div class="sec-indicator {card_class}">
        <div class="sec-indicator-icon">{ind['icon']}</div>
        <div>
            <div class="sec-indicator-label">{ind['label']}</div>
            <div class="sec-indicator-detail">{ind['detail']}</div>
        </div>
        <span class="sec-status-pill {pill_class}">{ind['status']}</span>
    </div>
    """, unsafe_allow_html=True)


def render_threat_card(alert: dict):
    """Render one threat intelligence alert card."""
    sev   = alert.get("severity", "low")
    icon  = alert.get("icon", "⚪")
    st.markdown(f"""
    <div class="threat-{sev}">
        <div class="threat-title">{icon} [{alert['alert_id']}] {alert['title']}</div>
        <div class="threat-detail">{alert['detail']}</div>
        <div class="threat-meta">
            <span class="mitre-tag">{alert.get('mitre','')}</span>
            Source: {alert.get('source','')} &nbsp;·&nbsp; 🕐 {alert.get('timestamp','')}
        </div>
    </div>
    """, unsafe_allow_html=True)


def render_agency_card(agency: dict):
    """Render one inter-agency collaboration card."""
    status      = agency["status"]
    pill_class  = f"pill-{status}"
    card_class  = status
    shared_tags = " ".join(
        f'<span style="background:rgba(43,108,176,0.08);color:#2b6cb0;'
        f'font-size:10px;padding:2px 7px;border-radius:4px;margin-right:4px;'
        f'font-weight:600;">{t}</span>'
        for t in agency.get("data_shared", [])
    )
    st.markdown(f"""
    <div class="agency-card {card_class}">
        <div class="agency-icon">{agency['icon']}</div>
        <div class="agency-name">{agency['name']}</div>
        <div class="agency-short">{agency['short_name']}</div>
        <div class="agency-role">{agency['role']}</div>
        <span class="agency-status-pill {pill_class}">{status}</span>
        <div style="margin-top:8px;">{shared_tags}</div>
        <div class="agency-clearance" style="margin-top:8px;">
            🔒 Clearance: {agency['clearance']}
        </div>
    </div>
    """, unsafe_allow_html=True)


# ─────────────────────────────────────────────
# CHART HELPERS
# ─────────────────────────────────────────────

CHART_LAYOUT = dict(
    paper_bgcolor="rgba(0,0,0,0)",
    plot_bgcolor="rgba(255,253,240,0.0)",          # transparent — card bg shows through
    font=dict(family="Inter", color="#1f2937", size=12),
    margin=dict(l=10, r=10, t=36, b=10),
    legend=dict(
        orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1,
        bgcolor="rgba(255,253,240,0.85)",
        bordercolor="rgba(212,160,23,0.25)",
        borderwidth=1,
        font=dict(color="#111827", size=12),
    ),
    xaxis=dict(showgrid=False, zeroline=False, color="#1f2937"),
    yaxis=dict(showgrid=True, gridcolor="rgba(212,160,23,0.15)", zeroline=False, color="#1f2937"),
    title_font=dict(family="Inter", size=14, color="#111827"),
)

YELLOW = "#FFE066"
NAVY   = "#2d3561"
GREEN  = "#48c78e"
RED    = "#f14668"
BLUE   = "#3182ce"


def chart_cargo_forecast(df: pd.DataFrame) -> go.Figure:
    fig = go.Figure()
    fig.add_trace(go.Scatter(
        x=df["date"], y=df["actual"],
        name="Actual Volume", mode="lines+markers",
        line=dict(color=NAVY, width=2.5),
        marker=dict(size=5),
    ))
    fig.add_trace(go.Scatter(
        x=df["date"], y=df["forecast"],
        name="Forecast", mode="lines+markers",
        line=dict(color=YELLOW, width=2.5, dash="dot"),
        marker=dict(size=6, symbol="diamond"),
    ))
    fig.update_layout(**CHART_LAYOUT, title="Weekly Cargo Volume & 4-Week Forecast (MT '000)")
    return fig


def chart_vessel_traffic(df: pd.DataFrame) -> go.Figure:
    fig = go.Figure()
    fig.add_trace(go.Bar(name="Arrivals",   x=df["port"], y=df["arrivals"],   marker_color=NAVY))
    fig.add_trace(go.Bar(name="Departures", x=df["port"], y=df["departures"], marker_color=YELLOW))
    fig.add_trace(go.Bar(name="At Anchor",  x=df["port"], y=df["at_anchor"],  marker_color=GREEN))
    fig.update_layout(**CHART_LAYOUT, barmode="group", title="Vessel Traffic by Port (Today)")
    return fig


def chart_congestion_trend(df: pd.DataFrame) -> go.Figure:
    fig = go.Figure()
    fig.add_trace(go.Scatter(
        x=df["datetime"], y=df["congestion_score"],
        fill="tozeroy", mode="lines",
        line=dict(color=RED, width=1.8),
        fillcolor="rgba(241,70,104,0.12)",
        name="Congestion Score",
    ))
    fig.add_hline(y=0.7, line_dash="dot", line_color=RED,
                  annotation_text="Critical Threshold", annotation_position="top right")
    fig.update_layout(**CHART_LAYOUT, title="Port Congestion Score — Last 7 Days")
    fig.update_yaxes(range=[0, 1.1])
    return fig


def chart_trade_trend(df: pd.DataFrame) -> go.Figure:
    fig = go.Figure()
    fig.add_trace(go.Scatter(
        x=df["month"], y=df["imports"],
        name="Imports", mode="lines+markers",
        line=dict(color=BLUE, width=2.5), marker=dict(size=6),
    ))
    fig.add_trace(go.Scatter(
        x=df["month"], y=df["exports"],
        name="Exports", mode="lines+markers",
        line=dict(color=GREEN, width=2.5), marker=dict(size=6),
    ))
    fig.update_layout(**CHART_LAYOUT, title="Monthly Import / Export Volume (MT '000)")
    return fig


def chart_commodity_split(df: pd.DataFrame) -> go.Figure:
    fig = px.pie(
        df, names="commodity", values="volume_mt",
        color_discrete_sequence=[NAVY, YELLOW, GREEN, BLUE, RED, "#9f7aea"],
        hole=0.52,
    )
    fig.update_traces(textposition="outside", textinfo="percent+label")
    fig.update_layout(
        paper_bgcolor="rgba(0,0,0,0)",
        font=dict(family="Inter", color="#111827", size=12),
        margin=dict(l=10, r=10, t=36, b=10),
        showlegend=False,
        title="Commodity Mix — Current Month",
        title_font=dict(family="Inter", size=14, color="#111827"),
    )
    return fig


# ─────────────────────────────────────────────
# RENDER HELPERS
# ─────────────────────────────────────────────

def render_kpi_card(label: str, value: str, delta: str, positive: bool, icon: str):
    delta_class = "kpi-delta-pos" if positive else "kpi-delta-neg"
    arrow = "▲" if positive else "▼"
    st.markdown(f"""
    <div class="kpi-card">
        <div class="kpi-icon">{icon}</div>
        <div class="kpi-label">{label}</div>
        <div class="kpi-value">{value}</div>
        <div class="{delta_class}">{arrow} {delta} vs last week</div>
    </div>
    """, unsafe_allow_html=True)


def render_alert(alert: dict):
    css_class = f"alert-{alert['level']}"
    st.markdown(f"""
    <div class="{css_class}">
        <div class="alert-title">{alert['title']}</div>
        <div class="alert-body">{alert['body']}</div>
        <div class="alert-time">🕐 {alert['time']} today</div>
    </div>
    """, unsafe_allow_html=True)


# ─────────────────────────────────────────────
# MAIN DASHBOARD
# ─────────────────────────────────────────────

def main():
    # ── A. EXECUTIVE HEADER ──────────────────
    st.markdown("""
    <div class="exec-header">
        <div>
            <div class="exec-title">🚢 YellowSense Maritime Intelligence Platform</div>
            <div class="exec-subtitle">
                AI-Powered Cargo Forecasting &amp; Trade Intelligence &nbsp;|&nbsp;
                Indian Ocean Region &nbsp;|&nbsp; Live Operational View
            </div>
        </div>
        <div class="status-badge">
            <span class="status-dot"></span>All Systems Operational
        </div>
    </div>
    """, unsafe_allow_html=True)

    # ── B. KPI CARDS ─────────────────────────
    kpis = get_kpis()
    kpi_keys   = list(kpis.keys())
    kpi_labels = ["Cargo Volume", "Vessel Arrivals", "Congestion Score", "Trade Growth", "Forecast Accuracy"]

    cols = st.columns(5, gap="medium")
    for col, key, label in zip(cols, kpi_keys, kpi_labels):
        with col:
            k = kpis[key]
            render_kpi_card(label, k["value"], k["delta"], k["positive"], k["icon"])

    st.markdown("<hr class='section-divider'>", unsafe_allow_html=True)

    # ── C. CARGO FORECASTING ─────────────────
    st.markdown("<div class='section-header'>📦 Cargo Forecasting</div>", unsafe_allow_html=True)
    st.markdown("<div class='section-sub'>Historical cargo movement with AI-generated 4-week forward forecast</div>",
                unsafe_allow_html=True)

    cargo_df = get_cargo_forecast()
    st.plotly_chart(chart_cargo_forecast(cargo_df), use_container_width=True)

    st.markdown("<hr class='section-divider'>", unsafe_allow_html=True)

    # ── D. VESSEL CONGESTION INTELLIGENCE ────
    st.markdown("<div class='section-header'>🔴 Vessel Congestion Intelligence</div>", unsafe_allow_html=True)
    st.markdown("<div class='section-sub'>Real-time port traffic and congestion scoring across major Indian ports</div>",
                unsafe_allow_html=True)

    col_left, col_right = st.columns([3, 2], gap="large")
    with col_left:
        vessel_df = _mock_vessel_traffic()
        st.plotly_chart(chart_vessel_traffic(vessel_df), use_container_width=True)
    with col_right:
        cong_df = get_congestion_trend()
        st.plotly_chart(chart_congestion_trend(cong_df), use_container_width=True)

    st.markdown("<hr class='section-divider'>", unsafe_allow_html=True)

    # ── E. TRADE ANALYTICS ───────────────────
    st.markdown("<div class='section-header'>📈 Trade Analytics</div>", unsafe_allow_html=True)
    st.markdown("<div class='section-sub'>Import/export trends and commodity distribution across major trade corridors</div>",
                unsafe_allow_html=True)

    col_trade, col_pie = st.columns([3, 2], gap="large")
    with col_trade:
        trade_df = get_trade_data()
        st.plotly_chart(chart_trade_trend(trade_df), use_container_width=True)
    with col_pie:
        comm_df = _mock_commodity_split()
        st.plotly_chart(chart_commodity_split(comm_df), use_container_width=True)

    # Summary stat row under trade charts
    trade_latest = get_trade_data().iloc[-1]
    s1, s2, s3, s4 = st.columns(4, gap="medium")
    for col, label, val, delta, pos in [
        (s1, "Total Trade Volume",  "1.24M MT",  "+9.4%",  True),
        (s2, "Trade Balance",       "+44K MT",   "+3.1%",  True),
        (s3, "Active Trade Routes", "38",        "+2",     True),
        (s4, "Avg Port Dwell Time", "2.4 days",  "-0.3d",  True),
    ]:
        with col:
            render_kpi_card(label, val, delta, pos, "")

    st.markdown("<hr class='section-divider'>", unsafe_allow_html=True)

    # ── F. MARITIME ALERTS + G. DATASET SUMMARY ──
    col_alerts, col_datasets = st.columns([2, 3], gap="large")

    with col_alerts:
        st.markdown("<div class='section-header'>🚨 Maritime Alerts</div>", unsafe_allow_html=True)
        st.markdown("<div class='section-sub'>Live operational risk signals</div>", unsafe_allow_html=True)
        for alert in get_alerts():
            render_alert(alert)

    with col_datasets:
        st.markdown("<div class='section-header'>🗂 Uploaded Datasets</div>", unsafe_allow_html=True)
        st.markdown("<div class='section-sub'>CSV files ingested into the platform</div>", unsafe_allow_html=True)

        datasets = _get_uploaded_datasets()

        # Inline CSV uploader — calls FastAPI backend
        uploaded = st.file_uploader("Upload a new CSV dataset", type=["csv"], label_visibility="collapsed")
        if uploaded:
            import requests, io
            try:
                resp = requests.post(
                    f"{BACKEND_URL}/upload/",
                    files={"file": (uploaded.name, uploaded.getvalue(), "text/csv")},
                    timeout=10,
                )
                if resp.status_code == 200:
                    st.success(f"✅ {uploaded.name} uploaded successfully ({resp.json().get('size_bytes', 0):,} bytes)")
                    st.rerun()
                else:
                    st.error(f"Upload failed: {resp.json().get('detail', 'Unknown error')}")
            except requests.exceptions.ConnectionError:
                st.warning("⚠ Backend offline — file saved locally for demo purposes.")
                save_path = Path(__file__).resolve().parents[1] / "uploads" / uploaded.name
                save_path.write_bytes(uploaded.getvalue())
                st.rerun()

        if datasets:
            df_display = pd.DataFrame(datasets)
            df_display.columns = ["Filename", "Size (KB)", "Uploaded At", "Rows", "Columns"]
            st.dataframe(df_display, use_container_width=True, hide_index=True)
        else:
            st.markdown("""
            <div style="background:linear-gradient(145deg,#fffef5,#fffbe8); border-radius:12px; padding:32px;
                        text-align:center; color:#374151; border: 1.5px dashed rgba(212,160,23,0.4);">
                <div style="font-size:32px; margin-bottom:8px;">📂</div>
                <div style="font-weight:700; color:#111827;">No datasets uploaded yet</div>
                <div style="font-size:13px; margin-top:4px; color:#374151;">Upload a CSV above to get started</div>
            </div>
            """, unsafe_allow_html=True)

    st.markdown("<div style='padding-bottom:32px;'></div>", unsafe_allow_html=True)

    # ════════════════════════════════════════════════════════════════════════════════
    # H. SECURITY OPERATIONS CENTER
    # ════════════════════════════════════════════════════════════════════════════════
    st.markdown("<hr class='section-divider'>", unsafe_allow_html=True)

    # ── SOC Header banner ────────────────────────────────────────────────────────────────────────────────
    sys_status = get_system_status()
    posture    = sys_status.get("overall_posture", "SECURE")
    assessed   = sys_status.get("assessed_at", "")[:19].replace("T", " ")

    st.markdown(f"""
    <div class="soc-header">
        <div>
            <div class="soc-title">🛡️ Security Operations Center</div>
            <div class="soc-subtitle">
                Maritime Cyber Intelligence &amp; Secure Collaboration Layer
                &nbsp;·&nbsp; Last assessed: {assessed} UTC
            </div>
        </div>
        <div class="soc-posture-badge">✔ Platform Posture: {posture}</div>
    </div>
    """, unsafe_allow_html=True)

    # ── Row 1: Security indicators + Threat alerts ────────────────────────────────────────────────────────────────────────────────
    col_sec, col_threats = st.columns([1, 1], gap="large")

    with col_sec:
        st.markdown("<div class='section-header'>🔒 Secure Processing Status</div>",
                    unsafe_allow_html=True)
        st.markdown("<div class='section-sub'>Active encryption, compliance, and compute indicators</div>",
                    unsafe_allow_html=True)
        for ind in sys_status.get("indicators", []):
            render_sec_indicator(ind)

    with col_threats:
        threat_data = get_threat_alerts()
        summary     = threat_data.get("summary", {})

        st.markdown("<div class='section-header'>🚨 Threat Intelligence</div>",
                    unsafe_allow_html=True)

        # Compact severity summary row
        sev_cols = st.columns(4, gap="small")
        for scol, (sev, color, label) in zip(sev_cols, [
            ("critical", "#e53e3e", "Critical"),
            ("high",     "#D4A017", "High"),
            ("medium",   "#2b6cb0", "Medium"),
            ("low",      "#2f855a", "Low"),
        ]):
            cnt = summary.get(sev, 0)
            with scol:
                st.markdown(
                    f'<div style="background:rgba(0,0,0,0.03);border-radius:10px;'
                    f'padding:10px 14px;border-left:3px solid {color};margin-bottom:12px;">'
                    f'<div style="font-size:22px;font-weight:700;color:{color};">{cnt}</div>'
                    f'<div style="font-size:11px;color:#4b5563;font-weight:600;'
                    f'text-transform:uppercase;letter-spacing:0.5px;">{label}</div></div>',
                    unsafe_allow_html=True
                )

        for alert in threat_data.get("alerts", []):
            render_threat_card(alert)

    # ── Row 2: Audit trail + Collaboration ────────────────────────────────────────────────────────────────────────────────
    st.markdown("<hr class='section-divider'>", unsafe_allow_html=True)
    col_audit, col_collab = st.columns([3, 2], gap="large")

    with col_audit:
        st.markdown("<div class='section-header'>📋 Audit Trail</div>", unsafe_allow_html=True)
        st.markdown("<div class='section-sub'>Tamper-evident log of all platform actions</div>",
                    unsafe_allow_html=True)

        logs = get_audit_log_data(limit=20)
        if logs:
            df_logs = pd.DataFrame(logs)[["timestamp", "action", "module", "status", "detail"]]
            df_logs.columns = ["Timestamp", "Action", "Module", "Status", "Detail"]
            st.dataframe(df_logs, use_container_width=True, hide_index=True, height=320)
        else:
            st.info("No audit events recorded yet. Interact with the platform to generate logs.")

    with col_collab:
        collab_data = get_collaboration_data()
        st.markdown("<div class='section-header'>🤝 Secure Collaboration</div>",
                    unsafe_allow_html=True)
        st.markdown(
            f"<div class='section-sub'>{collab_data.get('fabric', 'MSDE')} — "
            f"Inter-agency data-sharing status</div>",
            unsafe_allow_html=True
        )
        # 2×2 grid of agency cards
        agencies = collab_data.get("agencies", [])
        r1c1, r1c2 = st.columns(2, gap="medium")
        r2c1, r2c2 = st.columns(2, gap="medium")
        for col, agency in zip([r1c1, r1c2, r2c1, r2c2], agencies[:4]):
            with col:
                render_agency_card(agency)

    st.markdown("<div style='padding-bottom:40px;'></div>", unsafe_allow_html=True)


if __name__ == "__main__":
    main()
