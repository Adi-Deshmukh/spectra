"""
SPECTRA API Export Router & Report Generator
Generates ReportLab PDF reports and structured JSON exports.
"""

import io
from fastapi import APIRouter, HTTPException, Response
from reportlab.lib.pagesizes import letter
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib import colors
from typing import Dict, Any

router = APIRouter(prefix="/api/export", tags=["Export"])


def generate_pdf_report(report_data: Dict[str, Any]) -> bytes:
    buffer = io.BytesIO()
    doc = SimpleDocTemplate(buffer, pagesize=letter, rightMargin=36, leftMargin=36, topMargin=36, bottomMargin=36)
    styles = getSampleStyleSheet()

    title_style = ParagraphStyle(
        'DocTitle',
        parent=styles['Heading1'],
        fontSize=20,
        leading=24,
        textColor=colors.HexColor('#0F172A'),
        spaceAfter=12
    )

    h2_style = ParagraphStyle(
        'DocHeading2',
        parent=styles['Heading2'],
        fontSize=14,
        leading=18,
        textColor=colors.HexColor('#2563EB'),
        spaceBefore=14,
        spaceAfter=8
    )

    body_style = ParagraphStyle(
        'DocBody',
        parent=styles['Normal'],
        fontSize=10,
        leading=14,
        textColor=colors.HexColor('#334155')
    )

    story = []

    story.append(Paragraph("<b>SPECTRA — RF Signal Intelligence Report</b>", title_style))
    story.append(Paragraph("Automated Analysis of .IQ and .WAV Files | SIH 2026 (SIH26147)", body_style))
    story.append(Spacer(1, 12))

    story.append(Paragraph("1. Signal Overview & Metadata", h2_style))
    meta = report_data.get("metadata", {})
    overview_data = [
        ["Filename", meta.get("filename", "N/A"), "Format", meta.get("file_type", "N/A")],
        ["Sample Count", str(meta.get("sample_count", "N/A")), "Duration", f"{meta.get('duration_seconds', 0.0):.4f} s"],
        ["Sampling Rate", f"{meta.get('sample_rate', 0.0)/1e6:.3f} MS/s", "Channels", str(meta.get("channels", 1))],
    ]
    t1 = Table(overview_data, colWidths=[120, 150, 120, 150])
    t1.setStyle(TableStyle([
        ('BACKGROUND', (0,0), (-1,-1), colors.HexColor('#F8FAFC')),
        ('GRID', (0,0), (-1,-1), 0.5, colors.HexColor('#CBD5E1')),
        ('FONTNAME', (0,0), (-1,-1), 'Helvetica'),
        ('FONTSIZE', (0,0), (-1,-1), 9),
        ('PADDING', (0,0), (-1,-1), 6),
    ]))
    story.append(t1)
    story.append(Spacer(1, 14))

    story.append(Paragraph("2. Modulation & Signal Parameter Analysis", h2_style))
    story.append(Paragraph(f"<b>Top Modulation Hypothesis:</b> <font color='#2563EB'>{report_data.get('top_modulation', 'UNKNOWN')}</font> ({report_data.get('modulation_confidence', 0.0):.1f}% confidence)", body_style))
    story.append(Paragraph(f"<b>SNR Estimate:</b> {report_data.get('snr_db', 0.0):.2f} dB", body_style))
    story.append(Paragraph(f"<b>Occupied Bandwidth:</b> {report_data.get('occupied_bandwidth_hz', 0.0)/1e3:.1f} kHz", body_style))
    story.append(Spacer(1, 14))

    story.append(Paragraph("3. Analyst Explainability & Evidence Breakdown", h2_style))
    for ev in report_data.get("evidence_breakdown", []):
        story.append(Paragraph(f"• <b>{ev.get('source', '')}:</b> {ev.get('observation', '')} (Strength: {ev.get('strength', 0.0):.2f})", body_style))
        story.append(Spacer(1, 3))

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
