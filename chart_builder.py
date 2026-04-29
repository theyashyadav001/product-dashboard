"""
chart_builder.py
────────────────
Plotly chart factory for the Product Metrics Dashboard.
Each function returns a plotly.graph_objects.Figure.
"""

import plotly.express as px
import plotly.graph_objects as go
import pandas as pd

# ── Premium colour palette ─────────────────────────────────
BLUE = "#3b82f6"
GREEN = "#10b981"
ORANGE = "#f59e0b"
RED = "#ef4444"
PURPLE = "#8b5cf6"
TEAL = "#06b6d4"
PINK = "#ec4899"

DARK_BG = "rgba(0,0,0,0)"   # transparent — blends with page bg
CARD_BG = "#111827"
GRID = "rgba(255,255,255,0.04)"
TXT = "#e2e8f0"
TXT_DIM = "#64748b"


def _style(fig, title):
    """Apply premium dark-theme layout."""
    fig.update_layout(
        title=dict(
            text=title,
            font=dict(size=16, color=TXT, family="Inter, sans-serif"),
            x=0.02, y=0.96,
        ),
        paper_bgcolor=DARK_BG,
        plot_bgcolor=CARD_BG,
        font=dict(color=TXT_DIM, family="Inter, sans-serif", size=12),
        margin=dict(l=48, r=24, t=56, b=48),
        legend=dict(
            bgcolor="rgba(0,0,0,0)",
            font=dict(color=TXT_DIM, size=11),
            orientation="h",
            yanchor="bottom", y=1.02,
            xanchor="right", x=1,
        ),
        hoverlabel=dict(
            bgcolor="#1e293b",
            font_size=13,
            font_color=TXT,
            bordercolor="rgba(56,189,248,0.3)",
        ),
        xaxis=dict(
            gridcolor=GRID,
            showgrid=False,
            tickfont=dict(color=TXT_DIM, size=10),
            linecolor="rgba(255,255,255,0.06)",
        ),
        yaxis=dict(
            gridcolor=GRID,
            showgrid=True,
            tickfont=dict(color=TXT_DIM, size=10),
            linecolor="rgba(255,255,255,0.06)",
        ),
        height=380,
    )
    return fig


# ── TAB 1 charts ──────────────────────────────────────────

def user_growth_line(df):
    fig = px.line(df, x="month", y="total_users", markers=True,
                  labels={"month": "Month", "total_users": "Total Users"})
    fig.update_traces(
        line=dict(color=BLUE, width=3, shape="spline"),
        marker=dict(size=7, color=BLUE, line=dict(width=2, color="#1e293b")),
        fill="tozeroy",
        fillcolor="rgba(59,130,246,0.08)",
        hovertemplate="<b>%{x}</b><br>Users: %{y:,.0f}<extra></extra>",
    )
    return _style(fig, "📈 User Growth Over Time")


def revenue_bar(df):
    fig = px.bar(df, x="month", y="revenue",
                 labels={"month": "Month", "revenue": "Revenue (₹)"})
    fig.update_traces(
        marker=dict(
            color=df["revenue"],
            colorscale=[[0, "#064e3b"], [1, "#10b981"]],
            cornerradius=4,
        ),
        hovertemplate="<b>%{x}</b><br>Revenue: ₹%{y:,.0f}<extra></extra>",
    )
    return _style(fig, "💰 Monthly Revenue")


def retention_churn_pie(df):
    latest = df.iloc[-1]
    retained = int(latest["total_users"] - latest["churned_users"])
    churned = int(latest["churned_users"])
    fig = go.Figure(data=[go.Pie(
        labels=["Retained Users", "Churned Users"],
        values=[retained, churned],
        marker=dict(colors=[GREEN, RED],
                     line=dict(color="#111827", width=3)),
        hole=0.55,
        textinfo="label+percent",
        textfont=dict(size=12, color=TXT),
        hovertemplate="%{label}: %{value:,.0f} (%{percent})<extra></extra>",
    )])
    return _style(fig, "🔄 Retention vs Churn (Latest Month)")


def acquisition_vs_churn_bar(df):
    fig = go.Figure()
    fig.add_trace(go.Bar(
        x=df["month"], y=df["new_users"], name="New Users",
        marker=dict(color=BLUE, cornerradius=3),
        hovertemplate="<b>%{x}</b><br>New: %{y:,.0f}<extra></extra>",
    ))
    fig.add_trace(go.Bar(
        x=df["month"], y=df["churned_users"], name="Churned",
        marker=dict(color=RED, cornerradius=3),
        hovertemplate="<b>%{x}</b><br>Churned: %{y:,.0f}<extra></extra>",
    ))
    fig.update_layout(barmode="group", bargap=0.25)
    return _style(fig, "👥 Acquisition vs Churn")


# ── TAB 2 charts ──────────────────────────────────────────

def dau_mau_line(df):
    fig = px.line(df, x="month", y="dau_mau", markers=True,
                  labels={"month": "Month", "dau_mau": "DAU/MAU Ratio"})
    fig.update_traces(
        line=dict(color=TEAL, width=3, shape="spline"),
        marker=dict(size=7, color=TEAL),
        hovertemplate="<b>%{x}</b><br>DAU/MAU: %{y:.3f}<extra></extra>",
    )
    fig.add_hline(y=0.2, line_dash="dot", line_color=ORANGE, line_width=1.5,
                  annotation_text="Good (0.20)", annotation_position="top left",
                  annotation_font=dict(color=ORANGE, size=10))
    fig.add_hline(y=0.5, line_dash="dot", line_color=GREEN, line_width=1.5,
                  annotation_text="Excellent (0.50)", annotation_position="top left",
                  annotation_font=dict(color=GREEN, size=10))
    return _style(fig, "📱 DAU/MAU Ratio")


def arpu_line(df):
    fig = px.line(df, x="month", y="arpu", markers=True,
                  labels={"month": "Month", "arpu": "ARPU (₹)"})
    fig.update_traces(
        line=dict(color=PURPLE, width=3, shape="spline"),
        marker=dict(size=7, color=PURPLE),
        fill="tozeroy",
        fillcolor="rgba(139,92,246,0.06)",
        hovertemplate="<b>%{x}</b><br>ARPU: ₹%{y:,.2f}<extra></extra>",
    )
    return _style(fig, "💵 Average Revenue Per User")


def cumulative_revenue_area(df):
    fig = px.area(df, x="month", y="cumulative_revenue",
                  labels={"month": "Month", "cumulative_revenue": "Cumulative Revenue (₹)"})
    fig.update_traces(
        line=dict(color=GREEN, width=2.5),
        fillcolor="rgba(16,185,129,0.12)",
        hovertemplate="<b>%{x}</b><br>Cumulative: ₹%{y:,.0f}<extra></extra>",
    )
    return _style(fig, "📊 Cumulative Revenue Growth")
