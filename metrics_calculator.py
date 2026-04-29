"""
metrics_calculator.py
─────────────────────
Core computation engine for the Product Metrics Dashboard.
Calculates growth rates, churn, retention, ARPU, DAU/MAU,
and generates automatic insights & recommendations.
"""

import pandas as pd
import numpy as np


# ────────────────────────────────────────────────────────────
# Data Loading & Validation
# ────────────────────────────────────────────────────────────

REQUIRED_COLUMNS = [
    "month",
    "total_users",
    "new_users",
    "churned_users",
    "revenue",
    "daily_active_users",
]


def validate_csv(df: pd.DataFrame) -> tuple[bool, str]:
    """Return (is_valid, message) for an uploaded DataFrame."""
    if df.empty:
        return False, "The uploaded CSV is empty. Please upload a file with data."

    missing = [c for c in REQUIRED_COLUMNS if c not in df.columns]
    if missing:
        return (
            False,
            f"Missing columns: **{', '.join(missing)}**.\n\n"
            f"Expected columns: `{', '.join(REQUIRED_COLUMNS)}`",
        )

    return True, "CSV validated successfully ✅"


def prepare_dataframe(df: pd.DataFrame) -> pd.DataFrame:
    """
    Clean the raw CSV DataFrame and compute all derived metrics.
    Returns a new DataFrame with additional calculated columns.
    """
    df = df.copy()

    # Ensure numeric types
    for col in ["total_users", "new_users", "churned_users", "revenue", "daily_active_users"]:
        df[col] = pd.to_numeric(df[col], errors="coerce").fillna(0).astype(int)

    # Parse month → datetime for sorting/filtering
    df["date"] = pd.to_datetime(df["month"], format="%b-%Y", errors="coerce")
    # Fallback: try other common formats
    mask = df["date"].isna()
    if mask.any():
        df.loc[mask, "date"] = pd.to_datetime(df.loc[mask, "month"], errors="coerce")
    df.sort_values("date", inplace=True)
    df.reset_index(drop=True, inplace=True)

    # ── Derived metrics ──────────────────────────────────────
    # Growth rate (%)
    df["growth_rate"] = df["total_users"].pct_change() * 100

    # Retention & Churn rates
    df["churn_rate"] = (df["churned_users"] / df["total_users"]) * 100
    df["retention_rate"] = 100 - df["churn_rate"]

    # ARPU  (Average Revenue Per User)
    df["arpu"] = df["revenue"] / df["total_users"].replace(0, np.nan)

    # DAU / MAU ratio
    df["dau_mau"] = df["daily_active_users"] / df["total_users"].replace(0, np.nan)

    # Month-over-Month revenue change (%)
    df["mom_revenue_change"] = df["revenue"].pct_change() * 100

    # Cumulative revenue
    df["cumulative_revenue"] = df["revenue"].cumsum()

    # Fill NaN from first-row pct_change
    df.fillna(0, inplace=True)

    return df


# ────────────────────────────────────────────────────────────
# KPI Helpers
# ────────────────────────────────────────────────────────────

def get_kpi_values(df: pd.DataFrame) -> dict:
    """
    Extract the four headline KPIs from the most recent two months.
    Returns a dict with keys: total_users, revenue, growth_rate, churn_rate,
    plus their deltas.
    """
    if len(df) < 2:
        latest = df.iloc[-1]
        return {
            "total_users": int(latest["total_users"]),
            "total_users_delta": 0.0,
            "revenue": float(latest["revenue"]),
            "revenue_delta": 0.0,
            "growth_rate": 0.0,
            "churn_rate": float(latest["churn_rate"]),
        }

    latest = df.iloc[-1]
    prev = df.iloc[-2]

    users_delta = (
        ((latest["total_users"] - prev["total_users"]) / prev["total_users"]) * 100
        if prev["total_users"] != 0
        else 0
    )
    rev_delta = (
        ((latest["revenue"] - prev["revenue"]) / prev["revenue"]) * 100
        if prev["revenue"] != 0
        else 0
    )

    return {
        "total_users": int(latest["total_users"]),
        "total_users_delta": round(users_delta, 1),
        "revenue": float(latest["revenue"]),
        "revenue_delta": round(rev_delta, 1),
        "growth_rate": round(float(latest["growth_rate"]), 1),
        "churn_rate": round(float(latest["churn_rate"]), 2),
    }


# ────────────────────────────────────────────────────────────
# Auto-Generated Insights
# ────────────────────────────────────────────────────────────

def generate_insights(df: pd.DataFrame) -> list[dict]:
    """
    Return a list of insight dicts:
        { "title": str, "icon": str, "message": str, "severity": str }
    severity ∈ {"good", "warning", "danger"}
    """
    insights = []
    latest = df.iloc[-1]

    # 1. Growth Health
    gr = latest["growth_rate"]
    if gr > 20:
        insights.append({
            "title": "Growth Health",
            "icon": "🟢",
            "message": f"Excellent growth rate of {gr:.1f}%! Your product is scaling fast.",
            "severity": "good",
        })
    elif gr >= 10:
        insights.append({
            "title": "Growth Health",
            "icon": "🟡",
            "message": f"Moderate growth rate of {gr:.1f}%. Look for opportunities to accelerate.",
            "severity": "warning",
        })
    else:
        insights.append({
            "title": "Growth Health",
            "icon": "🔴",
            "message": f"Growth rate is {gr:.1f}% — needs attention. Consider revisiting acquisition channels.",
            "severity": "danger",
        })

    # 2. Churn Alert
    cr = latest["churn_rate"]
    if cr > 10:
        insights.append({
            "title": "Churn Alert",
            "icon": "🚨",
            "message": f"High churn detected ({cr:.1f}%)! Focus on retention campaigns and user feedback loops.",
            "severity": "danger",
        })
    elif cr >= 5:
        insights.append({
            "title": "Churn Alert",
            "icon": "🟡",
            "message": f"Churn rate at {cr:.1f}% — monitor closely and investigate drop-off points.",
            "severity": "warning",
        })
    else:
        insights.append({
            "title": "Churn Alert",
            "icon": "✅",
            "message": f"Churn is under control at {cr:.1f}%. Keep up the retention efforts!",
            "severity": "good",
        })

    # 3. Revenue Health (ARPU trend)
    if len(df) >= 3:
        arpu_recent = df["arpu"].iloc[-3:].tolist()
        if arpu_recent[-1] > arpu_recent[0]:
            insights.append({
                "title": "Revenue Health",
                "icon": "💹",
                "message": "ARPU is trending upward — monetization strategy is working well.",
                "severity": "good",
            })
        else:
            insights.append({
                "title": "Revenue Health",
                "icon": "⚠️",
                "message": "ARPU is dropping — review your pricing strategy and upsell funnels.",
                "severity": "warning",
            })
    else:
        insights.append({
            "title": "Revenue Health",
            "icon": "ℹ️",
            "message": "Not enough data to determine ARPU trend (need ≥ 3 months).",
            "severity": "warning",
        })

    # 4. Best Month
    best_idx = df["revenue"].idxmax()
    best = df.loc[best_idx]
    insights.append({
        "title": "Best Performing Month",
        "icon": "🏆",
        "message": (
            f"**{best['month']}** was the best month with "
            f"₹{best['revenue']:,.0f} revenue and {int(best['new_users']):,} new users."
        ),
        "severity": "good",
    })

    # 5. Worst Month
    worst_idx = df["revenue"].idxmin()
    worst = df.loc[worst_idx]
    insights.append({
        "title": "Worst Performing Month",
        "icon": "📉",
        "message": (
            f"**{worst['month']}** was the weakest month with "
            f"₹{worst['revenue']:,.0f} revenue and {int(worst['churned_users']):,} churned users."
        ),
        "severity": "danger",
    })

    return insights


# ────────────────────────────────────────────────────────────
# Recommendations Engine
# ────────────────────────────────────────────────────────────

def generate_recommendations(df: pd.DataFrame) -> list[dict]:
    """
    Return top-3 actionable PM recommendations based on data patterns.
    Each dict: { "title", "priority", "description", "impact" }
    """
    recs = []
    latest = df.iloc[-1]

    # Churn-based recommendation
    if latest["churn_rate"] > 5:
        recs.append({
            "title": "Launch a Retention Campaign",
            "priority": "High",
            "description": (
                "Churn is above 5%. Implement targeted re-engagement emails, "
                "in-app nudges, and an NPS survey to understand drop-off reasons."
            ),
            "impact": "Could reduce churn by 20-30% within 2 months.",
        })

    # Growth-based recommendation
    if latest["growth_rate"] < 15:
        recs.append({
            "title": "Diversify Acquisition Channels",
            "priority": "High",
            "description": (
                "Growth is slowing. Experiment with referral programs, "
                "content marketing, and partnership integrations to widen top-of-funnel."
            ),
            "impact": "Expected 15-25% uplift in new user signups.",
        })

    # DAU/MAU engagement
    if latest["dau_mau"] < 0.2:
        recs.append({
            "title": "Improve Daily Engagement",
            "priority": "Medium",
            "description": (
                "DAU/MAU ratio is below 0.20, indicating low daily stickiness. "
                "Add push notifications, daily streaks, or personalized content feeds."
            ),
            "impact": "Can increase DAU/MAU to 0.25+ within one quarter.",
        })

    # ARPU opportunity
    if len(df) >= 2 and df["arpu"].iloc[-1] < df["arpu"].iloc[-2]:
        recs.append({
            "title": "Review Monetization Strategy",
            "priority": "Medium",
            "description": (
                "ARPU has declined month-over-month. Consider introducing "
                "premium tiers, bundles, or value-add features."
            ),
            "impact": "Potential 10-15% ARPU recovery in next quarter.",
        })

    # Revenue growth
    if latest["mom_revenue_change"] < 10:
        recs.append({
            "title": "Accelerate Revenue Growth",
            "priority": "Medium",
            "description": (
                "Month-over-Month revenue growth is moderate. Explore upselling "
                "to power users and launching seasonal promotions."
            ),
            "impact": "Could boost MoM revenue growth by 5-10 percentage points.",
        })

    # Always ensure at least 3 recommendations
    if len(recs) < 3:
        recs.append({
            "title": "Invest in User Onboarding",
            "priority": "Low",
            "description": (
                "A world-class onboarding flow can improve activation by 30%. "
                "Add interactive walkthroughs, progress indicators, and quick-win moments."
            ),
            "impact": "Improved activation rate leading to higher LTV.",
        })

    return recs[:3]
