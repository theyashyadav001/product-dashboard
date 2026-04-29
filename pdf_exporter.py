"""
pdf_exporter.py
───────────────
Generates a professional PDF report from dashboard data
using ReportLab.
"""

import io
from datetime import datetime
from reportlab.lib.pagesizes import A4
from reportlab.lib.units import mm
from reportlab.lib.colors import HexColor
from reportlab.platypus import (
    SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle,
)
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.enums import TA_LEFT, TA_CENTER


# Colours
BLUE = HexColor("#1f77b4")
GREEN = HexColor("#2ca02c")
DARK = HexColor("#1a1c23")
WHITE = HexColor("#ffffff")
LIGHT_GRAY = HexColor("#e0e0e0")


def build_pdf(kpis: dict, insights: list, recommendations: list) -> bytes:
    """
    Generate a PDF report and return the raw bytes.
    Parameters
    ----------
    kpis : dict  – output of metrics_calculator.get_kpi_values()
    insights : list[dict] – output of generate_insights()
    recommendations : list[dict] – output of generate_recommendations()
    """
    buf = io.BytesIO()
    doc = SimpleDocTemplate(buf, pagesize=A4,
                            topMargin=20*mm, bottomMargin=20*mm,
                            leftMargin=18*mm, rightMargin=18*mm)
    styles = getSampleStyleSheet()

    # Custom styles
    title_style = ParagraphStyle("PDFTitle", parent=styles["Title"],
                                  fontSize=22, textColor=BLUE,
                                  spaceAfter=6*mm, alignment=TA_CENTER)
    heading_style = ParagraphStyle("PDFHeading", parent=styles["Heading2"],
                                    fontSize=14, textColor=BLUE,
                                    spaceBefore=6*mm, spaceAfter=3*mm)
    body_style = ParagraphStyle("PDFBody", parent=styles["BodyText"],
                                 fontSize=11, leading=15, spaceAfter=2*mm)
    small_style = ParagraphStyle("PDFSmall", parent=styles["BodyText"],
                                  fontSize=9, textColor=HexColor("#888888"),
                                  alignment=TA_CENTER)

    elements = []

    # ── Title ─────────────────────────────────────────────
    elements.append(Paragraph("📊 Product Metrics Dashboard — Report", title_style))
    elements.append(Paragraph(
        f"Generated on {datetime.now().strftime('%d %B %Y, %I:%M %p')}", small_style))
    elements.append(Spacer(1, 8*mm))

    # ── KPI Table ─────────────────────────────────────────
    elements.append(Paragraph("Key Performance Indicators", heading_style))
    kpi_data = [
        ["Metric", "Value", "Change"],
        ["Total Users", f"{kpis['total_users']:,}", f"{kpis['total_users_delta']:+.1f}%"],
        ["Monthly Revenue", f"₹{kpis['revenue']:,.0f}", f"{kpis['revenue_delta']:+.1f}%"],
        ["Growth Rate", f"{kpis['growth_rate']:.1f}%", "—"],
        ["Churn Rate", f"{kpis['churn_rate']:.2f}%", "—"],
    ]
    t = Table(kpi_data, colWidths=[60*mm, 50*mm, 40*mm])
    t.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), BLUE),
        ("TEXTCOLOR", (0, 0), (-1, 0), WHITE),
        ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
        ("FONTSIZE", (0, 0), (-1, -1), 11),
        ("ALIGN", (1, 0), (-1, -1), "CENTER"),
        ("GRID", (0, 0), (-1, -1), 0.5, LIGHT_GRAY),
        ("ROWBACKGROUNDS", (0, 1), (-1, -1), [WHITE, HexColor("#f5f5f5")]),
        ("TOPPADDING", (0, 0), (-1, -1), 4),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 4),
    ]))
    elements.append(t)
    elements.append(Spacer(1, 6*mm))

    # ── Insights ──────────────────────────────────────────
    elements.append(Paragraph("Top Insights", heading_style))
    for ins in insights[:3]:
        elements.append(Paragraph(
            f"{ins['icon']}  <b>{ins['title']}</b>: {ins['message']}", body_style))
    elements.append(Spacer(1, 4*mm))

    # ── Recommendations ───────────────────────────────────
    elements.append(Paragraph("Recommendations", heading_style))
    for rec in recommendations[:3]:
        elements.append(Paragraph(
            f"<b>[{rec['priority']}]</b> {rec['title']}", body_style))
        elements.append(Paragraph(
            f"  {rec['description']}", body_style))
        elements.append(Paragraph(
            f"  <i>Expected Impact:</i> {rec['impact']}", body_style))
        elements.append(Spacer(1, 2*mm))

    # ── Build ─────────────────────────────────────────────
    doc.build(elements)
    return buf.getvalue()
