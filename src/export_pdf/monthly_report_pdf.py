"""
Generador de PDF para el cierre mensual de Nummos.

A diferencia de invoice_pdf.py (el de las facturas, pensado para el
cliente), este es deliberadamente sencillo: es un documento de uso
interno/contable, no algo que vaya a ver un tercero. Tablas simples,
sin logo, sin maquetación elaborada.

USO
---
    from src.export_pdf.monthly_report_pdf import build_monthly_report_pdf

    path = build_monthly_report_pdf(data, "cierre_2026_09.pdf")

`data` tiene esta forma:
    {
        "company_name": str,
        "period_label": str,          # ej. "Septiembre de 2026"
        "invoices": [
            {"number": str, "date": str, "client": str, "status": str, "total": float},
            ...
        ],
        "jobs_count": int,
        "jobs_done_count": int,
        "totals_by_status": {str: {"count": int, "total": float}},
        "grand_total": float,
    }
"""

from datetime import datetime
from reportlab.lib.pagesizes import A4
from reportlab.lib.units import cm
from reportlab.lib.colors import HexColor
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.enums import TA_LEFT, TA_RIGHT, TA_CENTER
from reportlab.platypus import (
    SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle
)

# Misma paleta que usa invoice_pdf.py, para que se note que son del mismo
# programa, pero usada aquí con mucha menos parafernalia.
_TEXT = HexColor("#2E3B45")
_ACCENT = HexColor("#4B6A88")
_MUTED = HexColor("#7F878D")
_HAIRLINE = HexColor("#D8DBDA")
_ROW_ALT = HexColor("#F5F6F5")


def _fmt_euro(amount: float) -> str:
    return f"{amount:,.2f} €".replace(",", ".")


def build_monthly_report_pdf(data: dict, output_path: str) -> str:
    doc = SimpleDocTemplate(
        output_path,
        pagesize=A4,
        leftMargin=2 * cm, rightMargin=2 * cm,
        topMargin=2 * cm, bottomMargin=2 * cm,
    )

    styles = getSampleStyleSheet()

    title_style = ParagraphStyle(
        "ReportTitle", parent=styles["Title"],
        textColor=_ACCENT, fontSize=18, alignment=TA_LEFT, spaceAfter=2,
    )
    subtitle_style = ParagraphStyle(
        "ReportSubtitle", parent=styles["Normal"],
        textColor=_MUTED, fontSize=10, alignment=TA_LEFT, spaceAfter=14,
    )
    section_style = ParagraphStyle(
        "SectionHeader", parent=styles["Heading2"],
        textColor=_ACCENT, fontSize=12, spaceBefore=12, spaceAfter=6,
    )
    normal_style = ParagraphStyle(
        "ReportNormal", parent=styles["Normal"],
        textColor=_TEXT, fontSize=9.5,
    )
    footer_style = ParagraphStyle(
        "ReportFooter", parent=styles["Normal"],
        textColor=_MUTED, fontSize=8, alignment=TA_CENTER, spaceBefore=20,
    )

    story = []

    # --- Cabecera ---------------------------------------------------- #
    story.append(Paragraph(f"Cierre mensual — {data.get('period_label', '')}", title_style))
    story.append(Paragraph(data.get("company_name", ""), subtitle_style))

    # --- Tabla de facturas / albaranes del mes ------------------------ #
    story.append(Paragraph("Facturas y albaranes del mes", section_style))

    invoices = data.get("invoices", [])

    if invoices:
        table_data = [["Nº", "Fecha", "Cliente", "Estado", "Total"]]

        for inv in invoices:
            table_data.append([
                inv.get("number", ""),
                inv.get("date", ""),
                inv.get("client", ""),
                inv.get("status", ""),
                _fmt_euro(inv.get("total", 0)),
            ])

        table = Table(table_data, colWidths=[2.6 * cm, 2.4 * cm, 6 * cm, 2.6 * cm, 2.6 * cm])
        table.setStyle(TableStyle([
            ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
            ("FONTSIZE", (0, 0), (-1, -1), 9),
            ("TEXTCOLOR", (0, 0), (-1, 0), _ACCENT),
            ("TEXTCOLOR", (0, 1), (-1, -1), _TEXT),
            ("LINEBELOW", (0, 0), (-1, 0), 0.7, _ACCENT),
            ("LINEBELOW", (0, -1), (-1, -1), 0.4, _HAIRLINE),
            ("ROWBACKGROUNDS", (0, 1), (-1, -1), [None, _ROW_ALT]),
            ("ALIGN", (4, 0), (4, -1), "RIGHT"),
            ("ALIGN", (1, 0), (1, -1), "CENTER"),
            ("TOPPADDING", (0, 0), (-1, -1), 4),
            ("BOTTOMPADDING", (0, 0), (-1, -1), 4),
        ]))
        story.append(table)

    else:
        story.append(Paragraph("No hay facturas ni albaranes registrados este mes.", normal_style))

    # --- Resumen por estado -------------------------------------------- #
    story.append(Paragraph("Resumen por estado", section_style))

    totals_by_status = data.get("totals_by_status", {})

    if totals_by_status:
        summary_data = [["Estado", "Cantidad", "Total"]]

        for status, info in totals_by_status.items():
            summary_data.append([
                status, str(info.get("count", 0)), _fmt_euro(info.get("total", 0))
            ])

        summary_table = Table(summary_data, colWidths=[6 * cm, 3 * cm, 4 * cm])
        summary_table.setStyle(TableStyle([
            ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
            ("FONTSIZE", (0, 0), (-1, -1), 9),
            ("TEXTCOLOR", (0, 0), (-1, 0), _ACCENT),
            ("TEXTCOLOR", (0, 1), (-1, -1), _TEXT),
            ("LINEBELOW", (0, 0), (-1, 0), 0.7, _ACCENT),
            ("ALIGN", (1, 0), (-1, -1), "RIGHT"),
            ("TOPPADDING", (0, 0), (-1, -1), 4),
            ("BOTTOMPADDING", (0, 0), (-1, -1), 4),
        ]))
        story.append(summary_table)

    story.append(Spacer(1, 10))
    story.append(Paragraph(
        f"<b>Total del mes: {_fmt_euro(data.get('grand_total', 0))}</b>", normal_style
    ))

    # --- Trabajos (una línea, sin tabla — no hace falta más detalle) --- #
    story.append(Paragraph("Trabajos", section_style))
    story.append(Paragraph(
        f"{data.get('jobs_count', 0)} trabajo(s) registrado(s) este mes, "
        f"{data.get('jobs_done_count', 0)} completado(s).",
        normal_style
    ))

    # --- Pie ------------------------------------------------------------ #
    story.append(Paragraph(
        f"Documento de uso interno, generado automáticamente por Nummos "
        f"el {datetime.now().strftime('%d/%m/%Y %H:%M')}.",
        footer_style
    ))

    doc.build(story)
    return output_path