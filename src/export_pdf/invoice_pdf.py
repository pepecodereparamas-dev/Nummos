"""
Generador de PDF para facturas / albaranes de Nummos.

Diseño: sobrio, serio, con jerarquía tipográfica como protagonista y acentos
de color mínimos tomados de la propia paleta de la app (theme ROLES). Sin
bloques de color agresivos ni "plantilla de marketing" — el objetivo es que
transmita seriedad y confianza, como cualquier documento fiscal debe hacerlo.

USO BÁSICO
----------
    from invoice_pdf import build_invoice_pdf

    path = build_invoice_pdf(data, "F260918007.pdf")

`data` es un dict con esta forma exacta (todas las claves son opcionales
salvo que se indique lo contrario; None se trata como "sin dato"):

    {
        "company": {                       # datos de MyCompany (el usuario)
            "name": str,                   # obligatorio
            "street": str,
            "number": str,
            "floor": str | None,
            "door": str | None,
            "city": str,
            "postal_code": str,
            "community": str,
            "phone_number": str,
            "email": str,
            "nif": str,
            "iban": str | None,
            "logo_dir": str | None,        # ruta absoluta a un PNG/JPG
        },
        "client": {                        # tal cual llega en item_data["client"]
            "name": str,
            "street": str,
            "number": str,
            "floor": str | None,
            "door": str | None,
            "city": str,
            "postal_code": str,
            "community": str,
            "nif": str,
            "email": str,
            "phone_number": str,
        },
        "invoice_number": str | None,       # None -> se muestra "Provisional"
        "date": str | date,                 # fecha de emisión (ISO o date)
        "due_date": str | date | None,      # None -> "Sin vencimiento"
        "payment_method": str,              # ej. "Tarjeta", "Bizum"...
        "status": str,                      # "Albarán" | "Pendiente" | "Pagada" | "Impagada"
        "subtotal": float,
        "discount": float,                  # MONTO ya calculado, no %
        "iva": float,                       # MONTO ya calculado, no %
        "iva_percent": int,                 # opcional, solo para el rótulo "I.V.A (21%)"
        "total": float,
        "items": [
            {
                "product_name": str,
                "quantity": int,
                "unit_price": float,
                "total": float,
            },
            ...
        ],
    }

`build_invoice_pdf` devuelve la ruta final del PDF generado.
"""

from __future__ import annotations

import os
from datetime import date, datetime
from typing import Any

from reportlab.lib.pagesizes import A4
from reportlab.lib.units import mm
from reportlab.lib import colors
from reportlab.lib.colors import HexColor
from reportlab.lib.enums import TA_LEFT, TA_RIGHT, TA_CENTER
from reportlab.lib.styles import ParagraphStyle
from reportlab.platypus import (
    BaseDocTemplate, PageTemplate, Frame, NextPageTemplate,
    Paragraph, Spacer, Table, TableStyle, KeepTogether,
)
from reportlab.pdfgen.canvas import Canvas
from reportlab.pdfbase.pdfmetrics import stringWidth


# --------------------------------------------------------------------------- #
# Paleta — por defecto usa los mismos tonos que ROLES/COLORS de la app.
# Se puede sobreescribir pasando `theme=` a build_invoice_pdf con cualquier
# dict que tenga estas mismas claves.
# --------------------------------------------------------------------------- #

DEFAULT_THEME = {
    "ink": "#2E3B45",          # texto principal (más oscuro que blue_text para imprenta)
    "text": "#4B6A88",         # blue_text de la app — encabezados, acentos
    "text_muted": "#7F878D",   # grey de la app — texto secundario
    "accent": "#5A7890",       # dark_blue de la app — líneas, totales
    "accent_soft": "#8FA7BB",  # soft_blue — detalles suaves
    "hairline": "#D8DBDA",     # soft_gray — líneas divisorias
    "row_alt": "#F5F6F5",      # fondo de fila alterna, muy sutil
    "warning": "#B15B4F",      # soft_red — para "Impagada"
    "ok": "#6E8F6B",           # verde discreto — para "Pagada" (no está en tu paleta, es nuevo)
}

PAGE_SIZE = A4
PAGE_W, PAGE_H = PAGE_SIZE

MARGIN_LEFT = 42
MARGIN_RIGHT = 42
MARGIN_BOTTOM = 54

TOP_MARGIN_FIRST = 250
TOP_MARGIN_LATER = 96

FONT_REGULAR = "Helvetica"
FONT_BOLD = "Helvetica-Bold"
FONT_OBLIQUE = "Helvetica-Oblique"


# --------------------------------------------------------------------------- #
# Helpers de formato
# --------------------------------------------------------------------------- #

def fmt_euro(amount: float | None) -> str:
    """Formato de moneda español correcto: 1.234,56 € (miles con punto,
    decimales con coma) — a diferencia de un f-string ingenuo, esto no
    rompe con importes de 4+ cifras."""
    amount = amount or 0.0
    s = f"{amount:,.2f}"
    integer_part, decimal_part = s.split(".")
    integer_part = integer_part.replace(",", ".")
    return f"{integer_part},{decimal_part} €"


def fmt_date(value: Any) -> str:
    if not value:
        return ""
    if isinstance(value, (date, datetime)):
        return value.strftime("%d/%m/%Y")
    text = str(value)
    day = text.split("T")[0]
    try:
        y, m, d = day.split("-")
        return f"{d}/{m}/{y}"
    except ValueError:
        return text


def build_address_lines(entity: dict) -> list[str]:
    """A partir de un dict tipo Client/MyCompany, arma las líneas de
    dirección ya formateadas, listas para imprimir una debajo de otra."""
    if not entity:
        return []

    street = entity.get("street", "")
    number = entity.get("number", "")
    floor = entity.get("floor")
    door = entity.get("door")

    line1_parts = [p for p in (street, number) if p]
    line1 = ", ".join(line1_parts) if len(line1_parts) > 1 else "".join(line1_parts)

    floor_door = " ".join(p for p in (floor, door) if p)
    if floor_door:
        line1 = f"{line1}, {floor_door}" if line1 else floor_door

    postal_code = entity.get("postal_code", "")
    city = entity.get("city", "")
    line2 = " ".join(p for p in (postal_code, city) if p)

    lines = [line for line in (line1, line2) if line]
    return lines


def status_color(status: str, theme: dict) -> str:
    mapping = {
        "Albarán": theme["text_muted"],
        "Pendiente": theme["accent_soft"],
        "Pagada": theme["ok"],
        "Impagada": theme["warning"],
    }
    return mapping.get(status, theme["text_muted"])


def document_title(status: str) -> str:
    """El propio título del documento cambia según el estado —
    un Albarán no debería salir de la impresora diciendo 'FACTURA'."""
    return "ALBARÁN" if status == "Albarán" else "FACTURA"


# --------------------------------------------------------------------------- #
# Estilos de párrafo (se generan en función del theme, por si se personaliza)
# --------------------------------------------------------------------------- #

def _build_styles(theme: dict) -> dict[str, ParagraphStyle]:
    return {
        "company_name": ParagraphStyle(
            "company_name", fontName=FONT_BOLD, fontSize=15,
            textColor=HexColor(theme["ink"]), leading=18,
        ),
        "small": ParagraphStyle(
            "small", fontName=FONT_REGULAR, fontSize=8.3,
            textColor=HexColor(theme["text_muted"]), leading=12,
        ),
        "small_right": ParagraphStyle(
            "small_right", fontName=FONT_REGULAR, fontSize=8.3,
            textColor=HexColor(theme["text_muted"]), leading=12, alignment=TA_RIGHT,
        ),
        "doc_title": ParagraphStyle(
            "doc_title", fontName=FONT_BOLD, fontSize=24,
            textColor=HexColor(theme["accent"]), leading=26, alignment=TA_RIGHT,
        ),
        "meta_label": ParagraphStyle(
            "meta_label", fontName=FONT_REGULAR, fontSize=8.3,
            textColor=HexColor(theme["text_muted"]), alignment=TA_RIGHT, leading=12,
        ),
        "meta_value": ParagraphStyle(
            "meta_value", fontName=FONT_BOLD, fontSize=10,
            textColor=HexColor(theme["ink"]), alignment=TA_RIGHT, leading=13,
        ),
        "section_label": ParagraphStyle(
            "section_label", fontName=FONT_BOLD, fontSize=8,
            textColor=HexColor(theme["accent"]), leading=11,
            spaceAfter=3,
        ),
        "client_name": ParagraphStyle(
            "client_name", fontName=FONT_BOLD, fontSize=11.5,
            textColor=HexColor(theme["ink"]), leading=14,
        ),
        "client_line": ParagraphStyle(
            "client_line", fontName=FONT_REGULAR, fontSize=9,
            textColor=HexColor(theme["text_muted"]), leading=12.5,
        ),
        "footer": ParagraphStyle(
            "footer", fontName=FONT_REGULAR, fontSize=7.6,
            textColor=HexColor(theme["text_muted"]), leading=10,
        ),
        "footer_right": ParagraphStyle(
            "footer_right", fontName=FONT_REGULAR, fontSize=7.6,
            textColor=HexColor(theme["text_muted"]), leading=10, alignment=TA_RIGHT,
        ),
        "notes": ParagraphStyle(
            "notes", fontName=FONT_OBLIQUE, fontSize=8.3,
            textColor=HexColor(theme["text_muted"]), leading=12,
        ),
    }


# --------------------------------------------------------------------------- #
# Cabecera / pie — dibujados directamente en el canvas para tener control
# absoluto de la posición (más preciso que confiar en flujo de Platypus).
# --------------------------------------------------------------------------- #

class _HeaderFooterMixin:
    """Mixin con las rutinas de dibujo compartidas por las page templates."""

    def _accent_bar(self, canvas: Canvas):
        canvas.saveState()
        canvas.setFillColor(HexColor(self.theme["accent"]))
        canvas.rect(0, PAGE_H - 5, PAGE_W, 5, fill=1, stroke=0)
        canvas.restoreState()

    def _footer(self, canvas: Canvas, doc, page_label: str):
        canvas.saveState()

        y_line = MARGIN_BOTTOM + 22
        canvas.setStrokeColor(HexColor(self.theme["hairline"]))
        canvas.setLineWidth(0.6)
        canvas.line(MARGIN_LEFT, y_line, PAGE_W - MARGIN_RIGHT, y_line)

        company = self.data.get("company") or {}
        left_bits = []
        if company.get("iban"):
            left_bits.append(f"IBAN: {company['iban']}")
        if company.get("email"):
            left_bits.append(company["email"])
        left_text = "   ·   ".join(left_bits)

        canvas.setFont(FONT_REGULAR, 7.6)
        canvas.setFillColor(HexColor(self.theme["text_muted"]))
        canvas.drawString(MARGIN_LEFT, MARGIN_BOTTOM + 8, left_text)

        canvas.drawRightString(
            PAGE_W - MARGIN_RIGHT, MARGIN_BOTTOM + 8, page_label
        )

        canvas.setFont(FONT_OBLIQUE, 7.2)
        canvas.drawCentredString(
            PAGE_W / 2, MARGIN_BOTTOM - 6,
            "Documento generado electrónicamente por Nummos.",
        )

        canvas.restoreState()

    def _wrapped_paragraph_height(self, text: str, style: ParagraphStyle, width: float) -> float:
        p = Paragraph(text, style)
        _, h = p.wrap(width, 1000)
        return h


class _FirstPageDecorator(_HeaderFooterMixin):
    """Dibuja el encabezado completo (empresa + documento + cliente) de la
    primera página. Es deliberadamente el bloque más denso de información:
    todo lo que hace falta para identificar el documento sin mirar más."""

    def __init__(self, data: dict, theme: dict, styles: dict):
        self.data = data
        self.theme = theme
        self.styles = styles

    def __call__(self, canvas: Canvas, doc):
        self._accent_bar(canvas)
        self._draw_company_and_meta(canvas)
        self._draw_client_block(canvas)
        self._footer(canvas, doc, f"Página {doc.page}")

    def _draw_company_and_meta(self, canvas: Canvas):
        theme, styles = self.theme, self.styles
        company = self.data.get("company") or {}
        top_y = PAGE_H - 40

        # ---- columna izquierda: identidad de la empresa ----
        logo_path = company.get("logo_dir")
        text_x = MARGIN_LEFT
        available_w = 300

        if logo_path and os.path.isfile(logo_path):
            try:
                logo_h = 46
                canvas.drawImage(
                    logo_path, MARGIN_LEFT, top_y - logo_h,
                    height=logo_h, width=logo_h * 2.2,
                    preserveAspectRatio=True, anchor="sw", mask="auto",
                )
                text_x = MARGIN_LEFT + logo_h * 2.2 + 14
                available_w = 300 - (logo_h * 2.2 + 14)
            except Exception:
                pass  # si el logo no se puede leer, seguimos sin él

        name_p = Paragraph(company.get("name", "Mi Empresa"), styles["company_name"])
        name_w, name_h = name_p.wrap(available_w, 40)
        name_p.drawOn(canvas, text_x, top_y - name_h + 4)

        address_lines = build_address_lines(company)
        extra_bits = []
        if company.get("nif"):
            extra_bits.append(f"NIF: {company['nif']}")
        if company.get("phone_number"):
            extra_bits.append(company["phone_number"])
        if extra_bits:
            address_lines.append("  ·  ".join(extra_bits))

        info_text = "<br/>".join(address_lines)
        info_p = Paragraph(info_text, styles["small"])
        info_w, info_h = info_p.wrap(available_w, 60)
        info_p.drawOn(canvas, text_x, top_y - name_h - info_h - 2)

        left_bottom_y = top_y - name_h - info_h - 2

        # ---- columna derecha: título del documento + metadatos ----
        status = self.data.get("status", "")
        title_text = document_title(status)
        title_p = Paragraph(title_text, styles["doc_title"])
        title_w, title_h = title_p.wrap(260, 40)
        title_p.drawOn(canvas, PAGE_W - MARGIN_RIGHT - 260, top_y - title_h + 6)

        # etiqueta de estado, como una pequeña "píldora" bajo el título
        badge_y = top_y - title_h - 6
        color = status_color(status, theme)
        badge_text = status.upper()
        canvas.setFont(FONT_BOLD, 7.5)
        badge_text_w = stringWidth(badge_text, FONT_BOLD, 7.5)
        badge_pad_x = 8
        badge_w = badge_text_w + badge_pad_x * 2
        badge_h = 15
        badge_x = PAGE_W - MARGIN_RIGHT - badge_w

        canvas.saveState()
        canvas.setFillColor(HexColor(color))
        canvas.roundRect(badge_x, badge_y - badge_h, badge_w, badge_h, 3, fill=1, stroke=0)
        canvas.setFillColor(colors.white)
        canvas.drawCentredString(badge_x + badge_w / 2, badge_y - badge_h + 4.3, badge_text)
        canvas.restoreState()

        invoice_number = self.data.get("invoice_number") or "Provisional"
        meta_rows = [
            ("Nº documento", invoice_number),
            ("Fecha emisión", fmt_date(self.data.get("date"))),
            ("Vencimiento", fmt_date(self.data.get("due_date")) or "Sin vencimiento"),
        ]

        meta_y = badge_y - badge_h - 12
        for label, value in meta_rows:
            label_p = Paragraph(label, styles["meta_label"])
            value_p = Paragraph(value, styles["meta_value"])

            label_w, label_h = label_p.wrap(260, 20)
            value_w, value_h = value_p.wrap(260, 20)

            label_p.drawOn(canvas, PAGE_W - MARGIN_RIGHT - 260, meta_y - label_h)
            meta_y -= label_h + 1
            value_p.drawOn(canvas, PAGE_W - MARGIN_RIGHT - 260, meta_y - value_h)
            meta_y -= value_h + 7

        self.header_bottom_y = min(left_bottom_y, meta_y)

    def _draw_client_block(self, canvas: Canvas):
        theme, styles = self.theme, self.styles
        client = self.data.get("client") or {}
        payment_method = self.data.get("payment_method", "")

        block_top = PAGE_H - 160
        canvas.saveState()
        canvas.setStrokeColor(HexColor(theme["hairline"]))
        canvas.setLineWidth(0.6)
        canvas.line(MARGIN_LEFT, block_top, PAGE_W - MARGIN_RIGHT, block_top)
        canvas.restoreState()

        col_w = (PAGE_W - MARGIN_LEFT - MARGIN_RIGHT) / 2 - 10

        # -- columna izquierda: Facturar a --
        label_p = Paragraph("FACTURAR A", styles["section_label"])
        _, label_h = label_p.wrap(col_w, 20)
        label_p.drawOn(canvas, MARGIN_LEFT, block_top - 18)

        name_p = Paragraph(client.get("name", ""), styles["client_name"])
        _, name_h = name_p.wrap(col_w, 30)
        name_p.drawOn(canvas, MARGIN_LEFT, block_top - 18 - label_h - name_h + 4)

        lines = build_address_lines(client)
        extra = []
        if client.get("nif"):
            extra.append(f"NIF: {client['nif']}")
        if client.get("email"):
            extra.append(client["email"])
        if extra:
            lines.append("  ·  ".join(extra))

        detail_p = Paragraph("<br/>".join(lines), styles["client_line"])
        _, detail_h = detail_p.wrap(col_w, 60)
        detail_p.drawOn(
            canvas, MARGIN_LEFT, block_top - 18 - label_h - name_h - detail_h
        )

        # -- columna derecha: forma de pago --
        right_x = MARGIN_LEFT + col_w + 20
        label2_p = Paragraph("FORMA DE PAGO", styles["section_label"])
        _, label2_h = label2_p.wrap(col_w, 20)
        label2_p.drawOn(canvas, right_x, block_top - 18)

        value2_p = Paragraph(payment_method or "—", styles["client_name"])
        _, value2_h = value2_p.wrap(col_w, 30)
        value2_p.drawOn(canvas, right_x, block_top - 18 - label2_h - value2_h + 4)


class _LaterPageDecorator(_HeaderFooterMixin):
    """Encabezado reducido para páginas 2+ — cuando una factura tiene muchas
    líneas y no cabe en una sola hoja, no hace falta repetir toda la
    identidad de la empresa, solo lo mínimo para no perder contexto."""

    def __init__(self, data: dict, theme: dict, styles: dict):
        self.data = data
        self.theme = theme
        self.styles = styles

    def __call__(self, canvas: Canvas, doc):
        self._accent_bar(canvas)

        theme, styles = self.theme, self.styles
        company_name = (self.data.get("company") or {}).get("name", "")
        invoice_number = self.data.get("invoice_number") or "Provisional"
        title_text = document_title(self.data.get("status", ""))

        canvas.saveState()
        canvas.setFont(FONT_BOLD, 11)
        canvas.setFillColor(HexColor(theme["ink"]))
        canvas.drawString(MARGIN_LEFT, PAGE_H - 46, company_name)

        canvas.setFont(FONT_REGULAR, 9)
        canvas.setFillColor(HexColor(theme["text_muted"]))
        canvas.drawRightString(
            PAGE_W - MARGIN_RIGHT, PAGE_H - 46,
            f"{title_text} {invoice_number} (continuación)",
        )

        canvas.setStrokeColor(HexColor(theme["hairline"]))
        canvas.setLineWidth(0.6)
        canvas.line(MARGIN_LEFT, PAGE_H - 58, PAGE_W - MARGIN_RIGHT, PAGE_H - 58)
        canvas.restoreState()

        self._footer(canvas, doc, f"Página {doc.page}")


# --------------------------------------------------------------------------- #
# Tabla de items
# --------------------------------------------------------------------------- #

def _build_items_table(items: list[dict], theme: dict, available_w: float) -> Table:
    col_desc = available_w * 0.48
    col_qty = available_w * 0.13
    col_price = available_w * 0.19
    col_total = available_w - col_desc - col_qty - col_price

    header = ["DESCRIPCIÓN", "CANTIDAD", "PRECIO UNIT.", "IMPORTE"]

    body_style = ParagraphStyle(
        "item_desc", fontName=FONT_REGULAR, fontSize=9.3,
        textColor=HexColor(theme["ink"]), leading=12.5,
    )
    num_style = ParagraphStyle(
        "item_num", fontName=FONT_REGULAR, fontSize=9.3,
        textColor=HexColor(theme["ink"]), leading=12.5, alignment=TA_RIGHT,
    )
    center_style = ParagraphStyle(
        "item_center", parent=num_style, alignment=TA_CENTER,
    )

    rows = [header]
    for item in items:
        rows.append([
            Paragraph(str(item.get("product_name", "")), body_style),
            Paragraph(str(item.get("quantity", "")), center_style),
            Paragraph(fmt_euro(item.get("unit_price")), num_style),
            Paragraph(fmt_euro(item.get("total")), num_style),
        ])

    table = Table(
        rows,
        colWidths=[col_desc, col_qty, col_price, col_total],
        repeatRows=1,
    )

    style_cmds = [
        ("FONTNAME", (0, 0), (-1, 0), FONT_BOLD),
        ("FONTSIZE", (0, 0), (-1, 0), 8.2),
        ("TEXTCOLOR", (0, 0), (-1, 0), HexColor(theme["text_muted"])),
        ("BOTTOMPADDING", (0, 0), (-1, 0), 8),
        ("TOPPADDING", (0, 0), (-1, 0), 4),
        ("LINEBELOW", (0, 0), (-1, 0), 1, HexColor(theme["accent"])),
        ("ALIGN", (1, 0), (1, 0), "CENTER"),
        ("ALIGN", (2, 0), (3, 0), "RIGHT"),

        ("TOPPADDING", (0, 1), (-1, -1), 6),
        ("BOTTOMPADDING", (0, 1), (-1, -1), 6),
        ("LINEBELOW", (0, 1), (-1, -2), 0.4, HexColor(theme["hairline"])),
        ("LINEBELOW", (0, -1), (-1, -1), 0.6, HexColor(theme["accent"])),
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
    ]

    for i in range(1, len(rows)):
        if i % 2 == 0:
            style_cmds.append(("BACKGROUND", (0, i), (-1, i), HexColor(theme["row_alt"])))

    table.setStyle(TableStyle(style_cmds))
    return table


def _build_totals_table(data: dict, theme: dict, available_w: float) -> Table:
    subtotal = data.get("subtotal", 0) or 0
    discount = data.get("discount", 0) or 0
    iva = data.get("iva", 0) or 0
    total = data.get("total", 0) or 0
    iva_percent = data.get("iva_percent")

    iva_label = f"I.V.A ({iva_percent}%)" if iva_percent is not None else "I.V.A"

    label_style = ParagraphStyle(
        "totals_label", fontName=FONT_REGULAR, fontSize=9.3,
        textColor=HexColor(theme["text_muted"]), alignment=TA_RIGHT,
    )
    value_style = ParagraphStyle(
        "totals_value", fontName=FONT_REGULAR, fontSize=9.3,
        textColor=HexColor(theme["ink"]), alignment=TA_RIGHT,
    )
    total_label_style = ParagraphStyle(
        "total_label", fontName=FONT_BOLD, fontSize=11.5,
        textColor=colors.white, alignment=TA_RIGHT,
    )
    total_value_style = ParagraphStyle(
        "total_value", fontName=FONT_BOLD, fontSize=11.5,
        textColor=colors.white, alignment=TA_RIGHT,
    )

    rows = [
        [Paragraph("Subtotal", label_style), Paragraph(fmt_euro(subtotal), value_style)],
    ]

    if discount:
        rows.append([
            Paragraph("Descuento", label_style),
            Paragraph(f"− {fmt_euro(discount)}", value_style),
        ])

    rows.append([Paragraph(iva_label, label_style), Paragraph(fmt_euro(iva), value_style)])
    rows.append([Paragraph("TOTAL", total_label_style), Paragraph(fmt_euro(total), total_value_style)])

    col_label = available_w * 0.55
    col_value = available_w - col_label

    table = Table(rows, colWidths=[col_label, col_value])

    last = len(rows) - 1
    style_cmds = [
        ("TOPPADDING", (0, 0), (-1, last - 1), 4),
        ("BOTTOMPADDING", (0, 0), (-1, last - 1), 4),
        ("LINEABOVE", (0, last), (-1, last), 0.6, HexColor(theme["accent"])),
        ("BACKGROUND", (0, last), (-1, last), HexColor(theme["accent"])),
        ("TOPPADDING", (0, last), (-1, last), 8),
        ("BOTTOMPADDING", (0, last), (-1, last), 8),
        ("RIGHTPADDING", (0, last), (-1, last), 10),
        ("LEFTPADDING", (0, last), (-1, last), 10),
    ]
    table.setStyle(TableStyle(style_cmds))
    return table


# --------------------------------------------------------------------------- #
# Función principal
# --------------------------------------------------------------------------- #

def build_invoice_pdf(
    data: dict,
    output_path: str,
    theme: dict | None = None,
) -> str:
    """Genera el PDF de la factura/albarán descrito por `data` (ver el
    docstring del módulo para la forma exacta) y lo guarda en `output_path`.
    Devuelve la ruta final."""

    theme = {**DEFAULT_THEME, **(theme or {})}
    styles = _build_styles(theme)

    available_w = PAGE_W - MARGIN_LEFT - MARGIN_RIGHT

    doc = BaseDocTemplate(
        output_path,
        pagesize=PAGE_SIZE,
        leftMargin=MARGIN_LEFT,
        rightMargin=MARGIN_RIGHT,
        topMargin=TOP_MARGIN_FIRST,
        bottomMargin=MARGIN_BOTTOM,
        title=f"{document_title(data.get('status', ''))} {data.get('invoice_number') or ''}".strip(),
        author=(data.get("company") or {}).get("name", ""),
    )

    frame_first = Frame(
        MARGIN_LEFT, MARGIN_BOTTOM,
        available_w, PAGE_H - TOP_MARGIN_FIRST - MARGIN_BOTTOM,
        id="first",
        leftPadding=0, rightPadding=0, topPadding=0, bottomPadding=0,
    )
    frame_later = Frame(
        MARGIN_LEFT, MARGIN_BOTTOM,
        available_w, PAGE_H - TOP_MARGIN_LATER - MARGIN_BOTTOM,
        id="later",
        leftPadding=0, rightPadding=0, topPadding=0, bottomPadding=0,
    )

    first_decorator = _FirstPageDecorator(data, theme, styles)
    later_decorator = _LaterPageDecorator(data, theme, styles)

    doc.addPageTemplates([
        PageTemplate(id="First", frames=[frame_first], onPage=first_decorator),
        PageTemplate(id="Later", frames=[frame_later], onPage=later_decorator),
    ])

    story = [NextPageTemplate("Later")]

    items = data.get("items") or []
    story.append(_build_items_table(items, theme, available_w))
    story.append(Spacer(1, 14))

    totals_w = available_w * 0.42
    totals_table = _build_totals_table(data, theme, totals_w)

    # Empuja la tabla de totales a la derecha con una tabla contenedora
    # de una sola fila (truco estándar en reportlab para alinear a la derecha).
    right_align_wrapper = Table(
        [[totals_table]],
        colWidths=[available_w],
    )
    right_align_wrapper.setStyle(TableStyle([
        ("ALIGN", (0, 0), (0, 0), "RIGHT"),
        ("LEFTPADDING", (0, 0), (0, 0), 0),
        ("RIGHTPADDING", (0, 0), (0, 0), 0),
        ("TOPPADDING", (0, 0), (0, 0), 0),
        ("BOTTOMPADDING", (0, 0), (0, 0), 0),
    ]))
    story.append(KeepTogether(right_align_wrapper))

    notes = data.get("notes")
    if notes:
        story.append(Spacer(1, 16))
        story.append(Paragraph(notes, styles["notes"]))

    doc.build(story)
    return output_path


# --------------------------------------------------------------------------- #
# Demo / auto-test con datos de ejemplo
# --------------------------------------------------------------------------- #

if __name__ == "__main__":
    sample_data = {
        "company": {
            "name": "Excavaciones y Reformas Ordás S.L.",
            "street": "Calle Espronceda",
            "number": "20",
            "floor": "1º",
            "door": "C",
            "city": "Gijón",
            "postal_code": "33208",
            "community": "Asturias",
            "phone_number": "985 12 34 56",
            "email": "administracion@ordasreformas.es",
            "nif": "B33112233",
            "iban": "ES12 3456 7890 1234 5678 9012",
            "logo_dir": None,
        },
        "client": {
            "name": "Informática Villaviciosa S.L.",
            "street": "Avenida de la Constitución",
            "number": "45",
            "floor": None,
            "door": None,
            "city": "Villaviciosa",
            "postal_code": "33300",
            "community": "Asturias",
            "nif": "B33998877",
            "email": "compras@informaticavillaviciosa.es",
            "phone_number": "985 98 76 54",
        },
        "invoice_number": "F260918007",
        "date": "2026-09-18",
        "due_date": "2026-10-18",
        "payment_method": "Transferencia bancaria",
        "status": "Pendiente",
        "subtotal": 1270.00,
        "discount": 63.50,
        "iva": 253.30,
        "iva_percent": 21,
        "total": 1459.80,
        "items": [
            {"product_name": "Excavación profunda de zanja", "quantity": 1, "unit_price": 890.00, "total": 890.00},
            {"product_name": "Retirada y transporte de escombros", "quantity": 2, "unit_price": 120.00, "total": 240.00},
            {"product_name": "Suministro de zahorra compactada", "quantity": 4, "unit_price": 35.00, "total": 140.00},
        ],
        "notes": "Gracias por confiar en nosotros. Cualquier duda sobre esta factura, no dude en contactarnos.",
    }

    out = build_invoice_pdf(sample_data, "sample_invoice.pdf")
    print(f"PDF generado en: {out}")