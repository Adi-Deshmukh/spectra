"""
SPECTRA API Export Router & Report Generator
Generates ReportLab PDF reports with embedded signal visualization graphics and parameter tables.
"""

try:
    from io import BytesIO
except (ImportError, AttributeError):
    from _io import BytesIO  # type: ignore

from typing import Dict, Any
import numpy as np

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

from fastapi import APIRouter, HTTPException, Response
from reportlab.lib.pagesizes import letter
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, Image
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib import colors

router = APIRouter(prefix="/api/export", tags=["Export"])


def _generate_signal_thumbnail(report_data: Dict[str, Any]) -> BytesIO:
    """Generate in-memory dual-panel plot with PSD spectrum and Constellation diagram."""
    fig, (ax_psd, ax_const) = plt.subplots(1, 2, figsize=(7.2, 2.7), dpi=140)
    fig.patch.set_facecolor("#0F172A")

    # 1. Welch PSD Plot
    freq_data = report_data.get("freq_domain", {})
    chart_data = freq_data.get("chart_data", freq_data)
    psd_f = np.array(chart_data.get("psd_freqs", []))
    psd_v = np.array(chart_data.get("psd_db", []))

    ax_psd.set_facecolor("#090D16")
    if len(psd_f) > 0 and len(psd_v) > 0:
        ax_psd.plot(psd_f / 1e3, psd_v, color="#38BDF8", linewidth=1.2, label="Welch PSD")
        ax_psd.grid(True, linestyle="--", alpha=0.3, color="#475569")
        ax_psd.set_title("Power Spectral Density", color="#F8FAFC", fontsize=9, fontweight="bold", pad=6)
        ax_psd.set_xlabel("Frequency (kHz)", color="#94A3B8", fontsize=7.5)
        ax_psd.set_ylabel("Power (dB)", color="#94A3B8", fontsize=7.5)
        ax_psd.tick_params(colors="#94A3B8", labelsize=7)
    else:
        ax_psd.text(0.5, 0.5, "Spectral Data Unavailable", color="#94A3B8", ha="center", va="center", fontsize=8)

    # 2. Constellation Diagram
    const_data = report_data.get("constellation", {})
    pts = const_data.get("symbol_sampled", {})
    if not pts.get("i") or len(pts.get("i", [])) == 0:
        pts = const_data.get("normalized", const_data.get("raw", {}))

    i_vals = np.array(pts.get("i", []))
    q_vals = np.array(pts.get("q", []))

    ax_const.set_facecolor("#090D16")
    if len(i_vals) > 0 and len(q_vals) > 0:
        ax_const.scatter(i_vals[:1000], q_vals[:1000], color="#34D399", s=4, alpha=0.65, edgecolors="none")
        ax_const.axhline(0, color="#475569", linestyle="--", linewidth=0.6, alpha=0.6)
        ax_const.axvline(0, color="#475569", linestyle="--", linewidth=0.6, alpha=0.6)
        ax_const.grid(True, linestyle="--", alpha=0.3, color="#475569")
        ax_const.set_title("Constellation Scatter (I / Q)", color="#F8FAFC", fontsize=9, fontweight="bold", pad=6)
        ax_const.set_xlabel("In-phase (I)", color="#94A3B8", fontsize=7.5)
        ax_const.set_ylabel("Quadrature (Q)", color="#94A3B8", fontsize=7.5)
        ax_const.tick_params(colors="#94A3B8", labelsize=7)
        ax_const.set_aspect("equal", adjustable="datalim")
    else:
        ax_const.text(0.5, 0.5, "Constellation Unavailable", color="#94A3B8", ha="center", va="center", fontsize=8)

    plt.tight_layout()
    img_buf = BytesIO()
    fig.savefig(img_buf, format="png", bbox_inches="tight", facecolor=fig.get_facecolor(), edgecolor="none")
    plt.close(fig)
    img_buf.seek(0)
    return img_buf


def generate_pdf_report(report_data: Dict[str, Any]) -> bytes:
    buffer = BytesIO()
    doc = SimpleDocTemplate(
        buffer,
        pagesize=letter,
        rightMargin=32,
        leftMargin=32,
        topMargin=28,
        bottomMargin=28
    )
    styles = getSampleStyleSheet()

    title_style = ParagraphStyle(
        'DocTitle',
        parent=styles['Heading1'],
        fontSize=18,
        leading=22,
        textColor=colors.HexColor('#0F172A'),
        spaceAfter=3
    )

    sub_style = ParagraphStyle(
        'DocSubtitle',
        parent=styles['Normal'],
        fontSize=8.5,
        leading=11,
        textColor=colors.HexColor('#64748B'),
        spaceAfter=10
    )

    h2_style = ParagraphStyle(
        'DocHeading2',
        parent=styles['Heading2'],
        fontSize=11.5,
        leading=15,
        textColor=colors.HexColor('#1E40AF'),
        spaceBefore=10,
        spaceAfter=5
    )

    body_style = ParagraphStyle(
        'DocBody',
        parent=styles['Normal'],
        fontSize=8.5,
        leading=12,
        textColor=colors.HexColor('#334155')
    )

    table_header_style = ParagraphStyle(
        'TableHeader',
        parent=styles['Normal'],
        fontSize=8,
        leading=10,
        fontName='Helvetica-Bold',
        textColor=colors.HexColor('#0F172A')
    )

    table_cell_style = ParagraphStyle(
        'TableCell',
        parent=styles['Normal'],
        fontSize=8,
        leading=10,
        fontName='Helvetica',
        textColor=colors.HexColor('#1E293B')
    )

    story = []

    # Title & SIH Header
    story.append(Paragraph("<b>SPECTRA — Automated Signal Intelligence Report</b>", title_style))
    story.append(Paragraph("AI-Assisted Demodulation, Channel Characterization & Explainability | SIH 2026", sub_style))

    # 1. Metadata Overview Table
    story.append(Paragraph("1. Signal Acquisition & File Overview", h2_style))
    meta = report_data.get("metadata", {})
    filename = str(meta.get("filename", report_data.get("filename", "N/A")))
    fmt = str(meta.get("format", meta.get("file_type", "IQ")))
    samples = int(meta.get("sample_count", report_data.get("time_domain", {}).get("sample_count", 0)))
    duration = float(meta.get("duration_seconds", 0.0))
    sr = float(meta.get("sample_rate", 1e6))
    cf = meta.get("center_frequency")
    cf_str = f"{cf/1e6:.3f} MHz" if cf is not None else "0.0 MHz (Baseband)"

    overview_data = [
        [Paragraph("<b>Filename:</b>", table_header_style), Paragraph(filename, table_cell_style),
         Paragraph("<b>Format / Type:</b>", table_header_style), Paragraph(fmt, table_cell_style)],
        [Paragraph("<b>Sample Count:</b>", table_header_style), Paragraph(f"{samples:,}", table_cell_style),
         Paragraph("<b>Duration:</b>", table_header_style), Paragraph(f"{duration:.4f} s", table_cell_style)],
        [Paragraph("<b>Sample Rate:</b>", table_header_style), Paragraph(f"{sr/1e6:.3f} MS/s", table_cell_style),
         Paragraph("<b>Center Frequency:</b>", table_header_style), Paragraph(cf_str, table_cell_style)],
    ]
    t_meta = Table(overview_data, colWidths=[95, 175, 105, 170])
    t_meta.setStyle(TableStyle([
        ('BACKGROUND', (0,0), (-1,-1), colors.HexColor('#F8FAFC')),
        ('GRID', (0,0), (-1,-1), 0.5, colors.HexColor('#CBD5E1')),
        ('TOPPADDING', (0,0), (-1,-1), 4),
        ('BOTTOMPADDING', (0,0), (-1,-1), 4),
    ]))
    story.append(t_meta)
    story.append(Spacer(1, 6))

    # 2. Embedded Visualization Graphics
    story.append(Paragraph("2. Spectral & Constellation Signatures", h2_style))
    try:
        img_buf = _generate_signal_thumbnail(report_data)
        img_flowable = Image(img_buf, width=545, height=205)
        story.append(img_flowable)
    except Exception as e:
        story.append(Paragraph(f"<i>Visualization generation failed: {str(e)}</i>", body_style))

    story.append(Spacer(1, 6))

    # 3. Parameter Profile Table
    story.append(Paragraph("3. Extracted Parameter Profile & Origin", h2_style))
    param_table_rows = report_data.get("parameter_table", [])
    if param_table_rows:
        t_param_data = [[
            Paragraph("<b>Parameter</b>", table_header_style),
            Paragraph("<b>Measured Result</b>", table_header_style),
            Paragraph("<b>Analysis Source</b>", table_header_style),
            Paragraph("<b>Confidence</b>", table_header_style),
            Paragraph("<b>Ground Truth</b>", table_header_style)
        ]]
        for row in param_table_rows:
            t_param_data.append([
                Paragraph(str(row.get("parameter", "")), table_cell_style),
                Paragraph(f"<b>{row.get('result', '')}</b>", table_cell_style),
                Paragraph(str(row.get("source", "")), table_cell_style),
                Paragraph(str(row.get("confidence", "")), table_cell_style),
                Paragraph(str(row.get("ground_truth", "N/A")), table_cell_style)
            ])
        t_params = Table(t_param_data, colWidths=[110, 110, 150, 85, 90])
        t_params.setStyle(TableStyle([
            ('BACKGROUND', (0,0), (-1,0), colors.HexColor('#EEF2F6')),
            ('GRID', (0,0), (-1,-1), 0.5, colors.HexColor('#CBD5E1')),
            ('TOPPADDING', (0,0), (-1,-1), 3.5),
            ('BOTTOMPADDING', (0,0), (-1,-1), 3.5),
        ]))
        story.append(t_params)
    else:
        top_mod = report_data.get("top_modulation", "UNKNOWN")
        mod_conf = report_data.get("modulation_confidence", 0.0)
        snr = report_data.get("snr_db", 0.0)
        bw = report_data.get("occupied_bandwidth_hz", 0.0)
        story.append(Paragraph(f"<b>Modulation:</b> {top_mod} ({mod_conf:.1f}% confidence) | <b>SNR:</b> {snr:.2f} dB | <b>Occupied BW:</b> {bw/1e3:.1f} kHz", body_style))

    story.append(Spacer(1, 6))

    # 4. Analyst Explainability & Evidence Breakdown
    story.append(Paragraph("4. Multi-Modal Evidence & Explainability Engine ('Why?')", h2_style))
    evidence_list = report_data.get("evidence_breakdown", [])
    if report_data.get("conflicting_evidence"):
        story.append(Paragraph("<font color='#DC2626'><b>[ALERT] Conflicting Evidence Detected:</b> Review candidate hypotheses below.</font>", body_style))
        story.append(Spacer(1, 3))

    for ev in evidence_list:
        src = ev.get("source", "")
        obs = ev.get("observation", "")
        str_val = ev.get("strength", 0.0)
        color_hex = "#DC2626" if src == "conflict_detector" else "#1E40AF"
        story.append(Paragraph(f"• <b><font color='{color_hex}'>{src}:</font></b> {obs} <font color='#64748B'>(Strength: {str_val:.2f})</font>", body_style))
        story.append(Spacer(1, 2))

    doc.build(story)
    buffer.seek(0)
    return buffer.getvalue()


@router.post("/pdf")
async def export_pdf_report(report_data: dict):
    try:
        pdf_bytes = generate_pdf_report(report_data)
        return Response(
            content=pdf_bytes,
            media_type="application/pdf",
            headers={"Content-Disposition": f"attachment; filename=SPECTRA_Report_{report_data.get('filename', 'signal')}.pdf"}
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"PDF export failed: {str(e)}")

