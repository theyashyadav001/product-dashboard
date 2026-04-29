"""
app.py – Product Metrics Dashboard
───────────────────────────────────
A Streamlit application for Product Managers to visualize
and analyze product health metrics from a simple CSV upload.

Run:  streamlit run app.py
"""

import streamlit as st
import pandas as pd
import os

from metrics_calculator import (
    validate_csv, prepare_dataframe, get_kpi_values,
    generate_insights, generate_recommendations, REQUIRED_COLUMNS,
)
import chart_builder as cb
from pdf_exporter import build_pdf

# ──────────────────────────────────────────────────────────
# Page Configuration
# ──────────────────────────────────────────────────────────
st.set_page_config(
    page_title="Product Metrics Dashboard",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ── Force dark theme + premium CSS ───────────────────────
st.markdown("""
<style>
/* ─── Google Font ─── */
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700;800&display=swap');

/* ─── Force dark theme everywhere ─── */
:root {
    color-scheme: dark;
}
html, body, [class*="st-"],
.stApp, .main, .block-container,
[data-testid="stAppViewContainer"],
[data-testid="stMain"] {
    font-family: 'Inter', -apple-system, sans-serif !important;
    background-color: #0a0e17 !important;
    color: #e2e8f0 !important;
}
[data-testid="stAppViewContainer"] {
    background: linear-gradient(135deg, #0a0e17 0%, #0f1520 50%, #0a0e17 100%) !important;
}
header[data-testid="stHeader"] {
    background: rgba(10,14,23,0.9) !important;
    backdrop-filter: blur(12px);
}

/* ─── Sidebar ─── */
section[data-testid="stSidebar"] {
    background: linear-gradient(180deg, #0d1117 0%, #131a24 100%) !important;
    border-right: 1px solid rgba(56,189,248,0.08);
}
section[data-testid="stSidebar"] > div {
    padding-top: 1rem;
}

/* ─── Success / info banners ─── */
div[data-testid="stAlert"] {
    background: rgba(16,185,129,0.08) !important;
    border: 1px solid rgba(16,185,129,0.2) !important;
    border-radius: 10px;
}

/* ─── Tabs ─── */
div[data-testid="stTabs"] button[role="tab"] {
    font-weight: 600;
    font-size: 0.9rem;
    padding: 12px 28px;
    color: #94a3b8 !important;
    border-bottom: 2px solid transparent;
    transition: all 0.3s ease;
}
div[data-testid="stTabs"] button[role="tab"][aria-selected="true"] {
    color: #38bdf8 !important;
    border-bottom-color: #38bdf8 !important;
}
div[data-testid="stTabs"] button[role="tab"]:hover {
    color: #e2e8f0 !important;
}

/* ─── KPI Metric Cards ─── */
div[data-testid="stMetric"] {
    border-radius: 16px;
    padding: 22px 24px;
    box-shadow: 0 8px 32px rgba(0,0,0,0.3);
    transition: transform 0.25s ease, box-shadow 0.25s ease;
    border: 1px solid rgba(255,255,255,0.04);
}
div[data-testid="stMetric"]:hover {
    transform: translateY(-4px);
    box-shadow: 0 12px 40px rgba(0,0,0,0.5);
}
div[data-testid="stMetric"] label {
    font-weight: 700 !important;
    font-size: 0.72rem !important;
    letter-spacing: 1.2px;
    text-transform: uppercase;
    color: rgba(255,255,255,0.55) !important;
}
div[data-testid="stMetric"] [data-testid="stMetricValue"] {
    font-size: 1.6rem !important;
    font-weight: 800 !important;
    color: #ffffff !important;
}
div[data-testid="stMetric"] [data-testid="stMetricDelta"] {
    font-size: 0.8rem !important;
    font-weight: 600 !important;
}

/* Color each KPI card differently */
div[data-testid="stHorizontalBlock"] > div:nth-child(1) div[data-testid="stMetric"] {
    background: linear-gradient(135deg, #1e3a5f 0%, #0f2744 100%);
    border-left: 3px solid #3b82f6;
}
div[data-testid="stHorizontalBlock"] > div:nth-child(2) div[data-testid="stMetric"] {
    background: linear-gradient(135deg, #1a3d2e 0%, #0f2a1e 100%);
    border-left: 3px solid #10b981;
}
div[data-testid="stHorizontalBlock"] > div:nth-child(3) div[data-testid="stMetric"] {
    background: linear-gradient(135deg, #2d1f5e 0%, #1a1240 100%);
    border-left: 3px solid #8b5cf6;
}
div[data-testid="stHorizontalBlock"] > div:nth-child(4) div[data-testid="stMetric"] {
    background: linear-gradient(135deg, #3d1f1f 0%, #2a1212 100%);
    border-left: 3px solid #ef4444;
}

/* ─── Buttons ─── */
div.stButton > button {
    background: linear-gradient(135deg, #1e293b 0%, #0f172a 100%) !important;
    color: #e2e8f0 !important;
    border: 1px solid rgba(56,189,248,0.15) !important;
    border-radius: 10px !important;
    font-weight: 600 !important;
    padding: 0.5rem 1rem !important;
    transition: all 0.3s ease !important;
}
div.stButton > button:hover {
    border-color: rgba(56,189,248,0.4) !important;
    box-shadow: 0 4px 20px rgba(56,189,248,0.15) !important;
    transform: translateY(-1px);
}

/* ─── Download buttons ─── */
div.stDownloadButton > button {
    background: linear-gradient(135deg, #1e293b 0%, #0f172a 100%) !important;
    color: #e2e8f0 !important;
    border: 1px solid rgba(56,189,248,0.15) !important;
    border-radius: 10px !important;
    font-weight: 600 !important;
    transition: all 0.3s ease !important;
}

/* ─── Dataframe ─── */
div[data-testid="stDataFrame"] {
    border-radius: 12px;
    overflow: hidden;
    border: 1px solid rgba(255,255,255,0.06);
}

/* ─── File uploader ─── */
div[data-testid="stFileUploader"] {
    background: rgba(255,255,255,0.02);
    border-radius: 12px;
    padding: 8px;
}
div[data-testid="stFileUploader"] section {
    border: 2px dashed rgba(56,189,248,0.2) !important;
    border-radius: 10px !important;
    background: rgba(15,23,42,0.6) !important;
}

/* ─── Expander ─── */
details[data-testid="stExpander"] {
    background: rgba(255,255,255,0.02) !important;
    border: 1px solid rgba(255,255,255,0.05) !important;
    border-radius: 10px !important;
}

/* ─── Insight cards ─── */
.insight-card {
    background: linear-gradient(135deg, #111827 0%, #0f172a 100%);
    border-left: 4px solid #3b82f6;
    border-radius: 12px;
    padding: 20px 24px;
    margin-bottom: 14px;
    box-shadow: 0 4px 16px rgba(0,0,0,0.2);
    transition: transform 0.2s ease;
}
.insight-card:hover { transform: translateX(4px); }
.insight-card.good   { border-left-color: #10b981; }
.insight-card.warning { border-left-color: #f59e0b; }
.insight-card.danger  { border-left-color: #ef4444; }
.insight-card strong { color: #f1f5f9; font-size: 1.05rem; }
.insight-card br + * { color: #94a3b8; line-height: 1.6; }

/* ─── Recommendation cards ─── */
.rec-card {
    background: linear-gradient(135deg, #111827 0%, #0f172a 100%);
    border: 1px solid rgba(255,255,255,0.06);
    border-radius: 14px;
    padding: 22px 26px;
    margin-bottom: 16px;
    box-shadow: 0 4px 20px rgba(0,0,0,0.25);
    transition: transform 0.2s ease, box-shadow 0.2s ease;
}
.rec-card:hover {
    transform: translateY(-2px);
    box-shadow: 0 8px 30px rgba(0,0,0,0.35);
}
.priority-high   { color: #ef4444; font-weight: 700; font-size: 0.8rem;
                    background: rgba(239,68,68,0.1); padding: 3px 10px;
                    border-radius: 6px; }
.priority-medium { color: #f59e0b; font-weight: 700; font-size: 0.8rem;
                    background: rgba(245,158,11,0.1); padding: 3px 10px;
                    border-radius: 6px; }
.priority-low    { color: #10b981; font-weight: 700; font-size: 0.8rem;
                    background: rgba(16,185,129,0.1); padding: 3px 10px;
                    border-radius: 6px; }

/* ─── Welcome hero ─── */
.welcome-hero {
    text-align: center;
    padding: 80px 20px 60px;
    max-width: 640px;
    margin: 0 auto;
}
.welcome-icon {
    font-size: 4.5rem;
    margin-bottom: 8px;
    display: block;
    animation: float 3s ease-in-out infinite;
}
@keyframes float {
    0%, 100% { transform: translateY(0); }
    50% { transform: translateY(-10px); }
}
.welcome-hero h2 {
    color: #f1f5f9;
    font-weight: 700;
    font-size: 1.8rem;
    margin-bottom: 12px;
}
.welcome-hero p {
    color: #64748b;
    font-size: 1.05rem;
    line-height: 1.7;
}
.welcome-hero .hint {
    display: inline-block;
    margin-top: 24px;
    padding: 10px 24px;
    background: rgba(56,189,248,0.08);
    border: 1px solid rgba(56,189,248,0.15);
    border-radius: 10px;
    color: #38bdf8;
    font-size: 0.9rem;
    font-weight: 500;
}

/* ─── Section headers ─── */
.section-header {
    color: #f1f5f9;
    font-weight: 700;
    font-size: 1.2rem;
    margin-bottom: 4px;
}
.section-sub {
    color: #475569;
    font-size: 0.85rem;
    margin-bottom: 20px;
}

/* ─── Dividers ─── */
hr {
    border-color: rgba(255,255,255,0.05) !important;
    margin: 1.5rem 0 !important;
}
</style>
""", unsafe_allow_html=True)

# ──────────────────────────────────────────────────────────
# Sidebar
# ──────────────────────────────────────────────────────────
sample_path = os.path.join(os.path.dirname(__file__), "sample_data.csv")

with st.sidebar:
    st.markdown("## 📊 Product Metrics Dashboard")
    st.caption("Instant product health analytics for PMs")
    st.markdown("---")

    # Determine if data is currently loaded
    has_data = st.session_state.get("use_sample", False)

    # ── Data Source section ────────────────────────────────
    st.markdown("**📂 Data Source**")

    # CSV uploader — always visible
    uploaded = st.file_uploader(
        "Upload your CSV file",
        type=["csv"],
        help="CSV must include: month, total_users, new_users, churned_users, revenue, daily_active_users",
    )

    # Show current data status
    if uploaded is not None:
        st.markdown(
            '<div style="background:rgba(16,185,129,0.1); border:1px solid rgba(16,185,129,0.25); '
            'border-radius:8px; padding:8px 12px; margin:6px 0; font-size:0.85rem;">'
            '✅ <strong>Using uploaded file:</strong> ' + uploaded.name + '</div>',
            unsafe_allow_html=True,
        )
    elif has_data:
        st.markdown(
            '<div style="background:rgba(56,189,248,0.1); border:1px solid rgba(56,189,248,0.2); '
            'border-radius:8px; padding:8px 12px; margin:6px 0; font-size:0.85rem;">'
            '📊 <strong>Using sample data</strong></div>',
            unsafe_allow_html=True,
        )

    # Action buttons row
    col_load, col_reset = st.columns(2)
    with col_load:
        if st.button("🧪 Sample Data", use_container_width=True,
                     help="Load built-in demo data"):
            st.session_state["use_sample"] = True
            st.rerun()
    with col_reset:
        if st.button("🔄 Reset", use_container_width=True,
                     help="Clear data & upload a new file"):
            st.session_state["use_sample"] = False
            st.rerun()

    # Download sample CSV
    if os.path.exists(sample_path):
        with open(sample_path, "rb") as f:
            st.download_button(
                "📥 Download Sample CSV",
                data=f.read(),
                file_name="sample_data.csv",
                mime="text/csv",
                use_container_width=True,
            )

    st.markdown("---")

    # Date range filter
    st.markdown("**📅 Date Range**")
    date_start = st.date_input("Start Date", value=None, key="d_start")
    date_end = st.date_input("End Date", value=None, key="d_end")

    st.markdown("---")

    # Metric toggles
    st.markdown("**📋 Metrics to Display**")
    show_users = st.checkbox("User Metrics", value=True)
    show_revenue = st.checkbox("Revenue Metrics", value=True)
    show_retention = st.checkbox("Retention Metrics", value=True)

    st.markdown("---")

    # Download PDF button
    download_pdf = st.button("📄 Download Report (PDF)", use_container_width=True)

    # Expected CSV format reference
    with st.expander("ℹ️ Expected CSV Format"):
        st.code(
            "month,total_users,new_users,churned_users,revenue,daily_active_users\n"
            "Jan-2024,10000,2000,500,500000,2000\n"
            "Feb-2024,11500,2500,400,580000,2300",
            language="csv",
        )


# ──────────────────────────────────────────────────────────
# Data Loading
# ──────────────────────────────────────────────────────────
df_raw = None

if uploaded is not None:
    # Uploaded file always takes priority
    df_raw = pd.read_csv(uploaded)
elif st.session_state.get("use_sample"):
    if os.path.exists(sample_path):
        df_raw = pd.read_csv(sample_path)
    else:
        st.error("sample_data.csv not found alongside app.py.")

# ── Empty state ──────────────────────────────────────────
if df_raw is None:
    st.markdown("""
    <div class="welcome-hero">
        <span class="welcome-icon">📊</span>
        <h2>Product Metrics Dashboard</h2>
        <p>
            Upload a CSV file using the sidebar or click
            <strong>Load Sample Data</strong> to instantly visualize
            your product's growth, revenue, retention, and engagement.
        </p>
        <span class="hint">👈 Use the sidebar to get started</span>
    </div>
    """, unsafe_allow_html=True)
    st.stop()

# ── Validate ─────────────────────────────────────────────
with st.spinner("Validating data…"):
    ok, msg = validate_csv(df_raw)
if not ok:
    st.error(msg)
    st.stop()

# ── Prepare ──────────────────────────────────────────────
with st.spinner("Crunching numbers…"):
    df = prepare_dataframe(df_raw)

# Date range filter
if date_start:
    df = df[df["date"] >= pd.Timestamp(date_start)]
if date_end:
    df = df[df["date"] <= pd.Timestamp(date_end)]

if df.empty:
    st.warning("No data in the selected date range.")
    st.stop()

st.success(f"Loaded **{len(df)} months** of data successfully!")

# ── Compute shared objects ────────────────────────────────
kpis = get_kpi_values(df)
insights = generate_insights(df)
recommendations = generate_recommendations(df)

# ── PDF download handling ────────────────────────────────
if download_pdf:
    pdf_bytes = build_pdf(kpis, insights, recommendations)
    st.sidebar.download_button(
        label="⬇️ Save PDF Now",
        data=pdf_bytes,
        file_name="product_metrics_report.pdf",
        mime="application/pdf",
    )


# ══════════════════════════════════════════════════════════
# TABS
# ══════════════════════════════════════════════════════════
tab1, tab2, tab3 = st.tabs([
    "📋  Overview",
    "🔍  Detailed Analysis",
    "💡  Insights & Recommendations",
])

# ──────────────────────────────────────────────────────────
# TAB 1 – Overview
# ──────────────────────────────────────────────────────────
with tab1:
    st.markdown('<div class="section-header">Key Performance Indicators</div>', unsafe_allow_html=True)
    st.markdown('<div class="section-sub">Latest month snapshot with month-over-month deltas</div>', unsafe_allow_html=True)

    # KPI cards — 4 columns
    c1, c2, c3, c4 = st.columns(4, gap="medium")
    with c1:
        st.metric("Total Users", f"{kpis['total_users']:,}",
                   delta=f"{kpis['total_users_delta']:+.1f}%")
    with c2:
        # Format revenue shorter to avoid truncation
        rev = kpis['revenue']
        if rev >= 1_000_000:
            rev_str = f"₹{rev/1_000_000:.2f}M"
        elif rev >= 1_000:
            rev_str = f"₹{rev/1_000:.0f}K"
        else:
            rev_str = f"₹{rev:,.0f}"
        st.metric("Revenue", rev_str,
                   delta=f"{kpis['revenue_delta']:+.1f}%")
    with c3:
        st.metric("Growth Rate", f"{kpis['growth_rate']:.1f}%")
    with c4:
        churn_color = "inverse" if kpis["churn_rate"] > 10 else "normal"
        st.metric("Churn Rate", f"{kpis['churn_rate']:.2f}%",
                   delta=f"{kpis['churn_rate']:.2f}%",
                   delta_color=churn_color)

    st.markdown("---")

    # Row 1 charts
    if show_users:
        r1c1, r1c2 = st.columns(2, gap="medium")
        with r1c1:
            st.plotly_chart(cb.user_growth_line(df), use_container_width=True, key="ug")
        with r1c2:
            st.plotly_chart(cb.acquisition_vs_churn_bar(df), use_container_width=True, key="ac")

    # Row 2 charts
    if show_revenue or show_retention:
        r2c1, r2c2 = st.columns(2, gap="medium")
        if show_revenue:
            with r2c1:
                st.plotly_chart(cb.revenue_bar(df), use_container_width=True, key="rb")
        if show_retention:
            with r2c2:
                st.plotly_chart(cb.retention_churn_pie(df), use_container_width=True, key="rc")

# ──────────────────────────────────────────────────────────
# TAB 2 – Detailed Analysis
# ──────────────────────────────────────────────────────────
with tab2:
    st.markdown('<div class="section-header">📊 Full Metrics Table</div>', unsafe_allow_html=True)
    st.markdown('<div class="section-sub">All calculated metrics across every month in your dataset</div>', unsafe_allow_html=True)

    display_cols = {
        "month": "Month",
        "total_users": "Total Users",
        "new_users": "New Users",
        "churned_users": "Churned",
        "revenue": "Revenue (₹)",
        "growth_rate": "Growth %",
        "retention_rate": "Retention %",
        "churn_rate": "Churn %",
        "arpu": "ARPU (₹)",
        "mom_revenue_change": "MoM %",
    }
    table_df = df[list(display_cols.keys())].rename(columns=display_cols)

    fmt = {
        "Total Users": "{:,.0f}",
        "New Users": "{:,.0f}",
        "Churned": "{:,.0f}",
        "Revenue (₹)": "₹{:,.0f}",
        "Growth %": "{:.1f}%",
        "Retention %": "{:.1f}%",
        "Churn %": "{:.2f}%",
        "ARPU (₹)": "₹{:,.2f}",
        "MoM %": "{:.1f}%",
    }
    styled = table_df.style.format(fmt)
    st.dataframe(styled, use_container_width=True, height=460)

    csv_bytes = table_df.to_csv(index=False).encode()
    st.download_button("📥 Download Table as CSV", csv_bytes,
                       "product_metrics_table.csv", "text/csv")

    st.markdown("---")
    st.markdown('<div class="section-header">📈 Deep-Dive Charts</div>', unsafe_allow_html=True)
    st.markdown('<div class="section-sub">Engagement, monetization, and cumulative growth trends</div>', unsafe_allow_html=True)

    d1, d2 = st.columns(2, gap="medium")
    with d1:
        st.plotly_chart(cb.dau_mau_line(df), use_container_width=True, key="dm")
    with d2:
        st.plotly_chart(cb.arpu_line(df), use_container_width=True, key="ar")

    st.plotly_chart(cb.cumulative_revenue_area(df), use_container_width=True, key="cr")

# ──────────────────────────────────────────────────────────
# TAB 3 – Insights & Recommendations
# ──────────────────────────────────────────────────────────
with tab3:
    st.markdown('<div class="section-header">🔎 Auto-Generated Insights</div>', unsafe_allow_html=True)
    st.markdown('<div class="section-sub">AI-analyzed patterns from your product data</div>', unsafe_allow_html=True)

    for ins in insights:
        sev = ins["severity"]
        st.markdown(f"""
        <div class="insight-card {sev}">
            <strong>{ins['icon']} {ins['title']}</strong><br/>
            <span style="color:#94a3b8">{ins['message']}</span>
        </div>
        """, unsafe_allow_html=True)

    st.markdown("---")
    st.markdown('<div class="section-header">🎯 PM Recommendations</div>', unsafe_allow_html=True)
    st.markdown('<div class="section-sub">Actionable next steps based on your metrics</div>', unsafe_allow_html=True)

    for rec in recommendations:
        p = rec["priority"].lower()
        st.markdown(f"""
        <div class="rec-card">
            <span class="priority-{p}">{rec['priority'].upper()}</span>
            &nbsp;&nbsp;<strong style="color:#f1f5f9; font-size:1.05rem;">{rec['title']}</strong>
            <p style="margin:10px 0 6px; color:#94a3b8; line-height:1.6;">{rec['description']}</p>
            <p style="margin:0; color:#64748b; font-size:0.9rem;">
                ⚡ <em>Expected Impact:</em> {rec['impact']}</p>
        </div>
        """, unsafe_allow_html=True)
