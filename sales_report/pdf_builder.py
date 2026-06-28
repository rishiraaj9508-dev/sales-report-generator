"""Builds the PDF sales report using ReportLab Platypus API."""

from datetime import datetime
from pathlib import Path

from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER, TA_LEFT, TA_RIGHT
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import cm, mm
from reportlab.platypus import (
    BaseDocTemplate,
    Frame,
    Image,
    NextPageTemplate,
    PageBreak,
    PageTemplate,
    Paragraph,
    Spacer,
    Table,
    TableStyle,
)
from reportlab.platypus.tableofcontents import TableOfContents

# ── Color theme ────────────────────────────────────────────────────────────────
C_DARK = colors.HexColor("#1a1a2e")
C_NAVY = colors.HexColor("#16213e")
C_BLUE = colors.HexColor("#0f3460")
C_ACCENT = colors.HexColor("#e94560")
C_WHITE = colors.white
C_LIGHT = colors.HexColor("#d0d8e8")
C_ROW_ALT = colors.HexColor("#1e2a45")

PAGE_W, PAGE_H = A4


# ── Custom DocTemplate with page numbers ──────────────────────────────────────
class SalesReportDoc(BaseDocTemplate):
    def __init__(self, filename: str, **kwargs):
        super().__init__(filename, **kwargs)
        self._toc = None  # will be set by build_pdf

    def afterFlowable(self, flowable):
        """Registers TOC entries when a Paragraph with a bookmark style is encountered."""
        if isinstance(flowable, Paragraph):
            style = flowable.style.name
            if style == "Heading1":
                level = 0
                text = flowable.getPlainText()
                key = f"h1_{text.replace(' ', '_').replace('&', 'and')}"
                self.canv.bookmarkPage(key)
                self.notify("TOCEntry", (level, text, self.page, key))
            elif style == "Heading2":
                level = 1
                text = flowable.getPlainText()
                key = f"h2_{text.replace(' ', '_').replace('&', 'and')}"
                self.canv.bookmarkPage(key)
                self.notify("TOCEntry", (level, text, self.page, key))


def _cover_bg(canvas, doc):
    """Draw dark background on cover page."""
    canvas.saveState()
    canvas.setFillColor(C_DARK)
    canvas.rect(0, 0, PAGE_W, PAGE_H, fill=1, stroke=0)
    # Accent strip on left
    canvas.setFillColor(C_ACCENT)
    canvas.rect(0, 0, 8 * mm, PAGE_H, fill=1, stroke=0)
    canvas.restoreState()


def _content_bg(canvas, doc):
    """Draw background + footer with page number on content pages."""
    canvas.saveState()
    canvas.setFillColor(C_DARK)
    canvas.rect(0, 0, PAGE_W, PAGE_H, fill=1, stroke=0)
    # Thin accent strip
    canvas.setFillColor(C_ACCENT)
    canvas.rect(0, 0, 4 * mm, PAGE_H, fill=1, stroke=0)

    # Footer
    canvas.setFillColor(C_NAVY)
    canvas.rect(0, 0, PAGE_W, 1.2 * cm, fill=1, stroke=0)
    canvas.setFillColor(C_LIGHT)
    canvas.setFont("Helvetica", 8)
    canvas.drawString(1.5 * cm, 4 * mm, "Annual Sales Report — Confidential")
    canvas.drawRightString(PAGE_W - 1.5 * cm, 4 * mm, f"Page {doc.page}")
    canvas.restoreState()


# ── Styles ─────────────────────────────────────────────────────────────────────
def _build_styles() -> dict:
    base = getSampleStyleSheet()
    styles = {}

    styles["cover_title"] = ParagraphStyle(
        "cover_title",
        parent=base["Title"],
        fontSize=36,
        textColor=C_WHITE,
        spaceAfter=8,
        alignment=TA_CENTER,
        fontName="Helvetica-Bold",
    )
    styles["cover_subtitle"] = ParagraphStyle(
        "cover_subtitle",
        fontSize=14,
        textColor=C_ACCENT,
        spaceAfter=6,
        alignment=TA_CENTER,
        fontName="Helvetica",
    )
    styles["cover_date"] = ParagraphStyle(
        "cover_date",
        fontSize=11,
        textColor=C_LIGHT,
        alignment=TA_CENTER,
        fontName="Helvetica",
    )
    styles["Heading1"] = ParagraphStyle(
        "Heading1",
        fontSize=18,
        textColor=C_ACCENT,
        spaceBefore=18,
        spaceAfter=8,
        fontName="Helvetica-Bold",
        borderPad=4,
    )
    styles["Heading2"] = ParagraphStyle(
        "Heading2",
        fontSize=13,
        textColor=C_LIGHT,
        spaceBefore=12,
        spaceAfter=6,
        fontName="Helvetica-Bold",
    )
    styles["body"] = ParagraphStyle(
        "body",
        fontSize=10,
        textColor=C_LIGHT,
        spaceAfter=6,
        leading=15,
        fontName="Helvetica",
    )
    styles["toc_h1"] = ParagraphStyle(
        "toc_h1",
        fontSize=12,
        textColor=C_WHITE,
        fontName="Helvetica-Bold",
        leading=18,
    )
    styles["toc_h2"] = ParagraphStyle(
        "toc_h2",
        fontSize=10,
        textColor=C_LIGHT,
        fontName="Helvetica",
        leftIndent=20,
        leading=16,
    )
    return styles


# ── KPI boxes (cover page) ─────────────────────────────────────────────────────
def _kpi_table(kpis: dict) -> Table:
    total_rev = f"${kpis['total_revenue']:,.0f}"
    total_units = f"{kpis['total_units']:,}"
    best = f"{kpis['best_month']} (${kpis['best_month_revenue']:,.0f})"

    kpi_data = [
        [
            Paragraph(f"<b>Total Revenue</b><br/>{total_rev}", _kpi_cell_style()),
            Paragraph(f"<b>Units Sold</b><br/>{total_units}", _kpi_cell_style()),
            Paragraph(f"<b>Best Month</b><br/>{best}", _kpi_cell_style()),
        ]
    ]
    col_w = (PAGE_W - 6 * cm) / 3
    t = Table(kpi_data, colWidths=[col_w, col_w, col_w], rowHeights=[2.2 * cm])
    t.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (0, 0), C_BLUE),
        ("BACKGROUND", (1, 0), (1, 0), C_NAVY),
        ("BACKGROUND", (2, 0), (2, 0), C_BLUE),
        ("TEXTCOLOR", (0, 0), (-1, -1), C_WHITE),
        ("ALIGN", (0, 0), (-1, -1), "CENTER"),
        ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
        ("ROUNDEDCORNERS", [6]),
        ("LINEABOVE", (0, 0), (0, 0), 2, C_ACCENT),
        ("LINEABOVE", (1, 0), (1, 0), 2, C_LIGHT),
        ("LINEABOVE", (2, 0), (2, 0), 2, C_ACCENT),
        ("LEFTPADDING", (0, 0), (-1, -1), 12),
        ("RIGHTPADDING", (0, 0), (-1, -1), 12),
        ("TOPPADDING", (0, 0), (-1, -1), 8),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 8),
        ("BOX", (0, 0), (0, 0), 0.5, C_ACCENT),
        ("BOX", (1, 0), (1, 0), 0.5, C_LIGHT),
        ("BOX", (2, 0), (2, 0), 0.5, C_ACCENT),
    ]))
    return t


def _kpi_cell_style() -> ParagraphStyle:
    return ParagraphStyle(
        "kpi_cell",
        fontSize=11,
        textColor=C_WHITE,
        alignment=TA_CENTER,
        fontName="Helvetica",
        leading=18,
    )


# ── Executive summary KPI table ────────────────────────────────────────────────
def _exec_kpi_table(kpis: dict, monthly: dict) -> Table:
    header = ["Metric", "Value"]
    rows = [
        ["Total Annual Revenue", f"${kpis['total_revenue']:,.0f}"],
        ["Total Units Sold", f"{kpis['total_units']:,}"],
        ["Best Performing Month", kpis["best_month"]],
        ["Best Month Revenue", f"${kpis['best_month_revenue']:,.0f}"],
        ["Average Monthly Revenue", f"${kpis['total_revenue'] / len(monthly):,.0f}"],
        ["Number of Months Tracked", str(len(monthly))],
    ]

    cell_style_normal = ParagraphStyle("cs", fontSize=10, textColor=C_LIGHT,
                                       fontName="Helvetica", leading=14)
    cell_style_bold = ParagraphStyle("csb", fontSize=10, textColor=C_WHITE,
                                     fontName="Helvetica-Bold", leading=14)
    hdr_style = ParagraphStyle("hdr", fontSize=10, textColor=C_WHITE,
                                fontName="Helvetica-Bold", alignment=TA_CENTER, leading=14)

    table_data = [[Paragraph(h, hdr_style) for h in header]]
    for i, row in enumerate(rows):
        s = cell_style_bold if i % 2 == 0 else cell_style_normal
        table_data.append([Paragraph(cell, s) for cell in row])

    col_w = PAGE_W - 5 * cm
    t = Table(table_data, colWidths=[col_w * 0.55, col_w * 0.45])
    style_cmds = [
        ("BACKGROUND", (0, 0), (-1, 0), C_BLUE),
        ("TEXTCOLOR", (0, 0), (-1, 0), C_WHITE),
        ("ALIGN", (0, 0), (-1, -1), "LEFT"),
        ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
        ("ROWBACKGROUNDS", (0, 1), (-1, -1), [C_NAVY, C_ROW_ALT]),
        ("GRID", (0, 0), (-1, -1), 0.3, colors.HexColor("#ffffff22")),
        ("LINEBELOW", (0, 0), (-1, 0), 1.5, C_ACCENT),
        ("LEFTPADDING", (0, 0), (-1, -1), 10),
        ("RIGHTPADDING", (0, 0), (-1, -1), 10),
        ("TOPPADDING", (0, 0), (-1, -1), 7),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 7),
        ("BOX", (0, 0), (-1, -1), 0.5, C_BLUE),
    ]
    t.setStyle(TableStyle(style_cmds))
    return t


# ── Detailed data table ────────────────────────────────────────────────────────
def _detail_table(records: list[dict]) -> Table:
    headers = ["Month", "Product", "Category", "Units Sold", "Revenue", "Region"]
    hdr_style = ParagraphStyle("dh", fontSize=8, textColor=C_WHITE,
                                fontName="Helvetica-Bold", alignment=TA_CENTER, leading=12)
    cell_style = ParagraphStyle("dc", fontSize=8, textColor=C_LIGHT,
                                fontName="Helvetica", leading=12)
    rev_style = ParagraphStyle("dr", fontSize=8, textColor=C_LIGHT,
                               fontName="Helvetica", alignment=TA_RIGHT, leading=12)

    table_data = [[Paragraph(h, hdr_style) for h in headers]]
    for i, rec in enumerate(records):
        row = [
            Paragraph(rec["month"], cell_style),
            Paragraph(rec["product"], cell_style),
            Paragraph(rec["category"], cell_style),
            Paragraph(f"{rec['units_sold']:,}", rev_style),
            Paragraph(f"${rec['revenue']:,.0f}", rev_style),
            Paragraph(rec["region"], cell_style),
        ]
        table_data.append(row)

    usable_w = PAGE_W - 5 * cm
    col_widths = [
        usable_w * 0.08,
        usable_w * 0.28,
        usable_w * 0.18,
        usable_w * 0.12,
        usable_w * 0.18,
        usable_w * 0.16,
    ]
    t = Table(table_data, colWidths=col_widths, repeatRows=1)
    style_cmds = [
        ("BACKGROUND", (0, 0), (-1, 0), C_BLUE),
        ("LINEBELOW", (0, 0), (-1, 0), 1.5, C_ACCENT),
        ("ROWBACKGROUNDS", (0, 1), (-1, -1), [C_NAVY, C_ROW_ALT]),
        ("GRID", (0, 0), (-1, -1), 0.3, colors.HexColor("#ffffff22")),
        ("ALIGN", (0, 0), (-1, -1), "LEFT"),
        ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
        ("LEFTPADDING", (0, 0), (-1, -1), 6),
        ("RIGHTPADDING", (0, 0), (-1, -1), 6),
        ("TOPPADDING", (0, 0), (-1, -1), 5),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 5),
        ("BOX", (0, 0), (-1, -1), 0.5, C_BLUE),
    ]
    t.setStyle(TableStyle(style_cmds))
    return t


# ── Main build function ────────────────────────────────────────────────────────
def build_pdf(data: dict, chart_paths: dict[str, str], output_path: str = "output/sales_report.pdf") -> str:
    out = Path(output_path)
    out.parent.mkdir(parents=True, exist_ok=True)

    styles = _build_styles()

    doc = SalesReportDoc(
        str(out),
        pagesize=A4,
        leftMargin=2.5 * cm,
        rightMargin=2.5 * cm,
        topMargin=2.5 * cm,
        bottomMargin=2 * cm,
        title="Annual Sales Report",
        author="Sales Analytics Team",
    )

    # ── Page templates ──────────────────────────────────────────────────────
    cover_frame = Frame(0, 0, PAGE_W, PAGE_H, id="cover_frame", leftPadding=3 * cm,
                        rightPadding=3 * cm, topPadding=3 * cm, bottomPadding=3 * cm)
    content_frame = Frame(
        2.5 * cm, 1.8 * cm,
        PAGE_W - 5 * cm, PAGE_H - 4.3 * cm,
        id="content_frame",
    )

    cover_tpl = PageTemplate(id="Cover", frames=[cover_frame], onPage=_cover_bg)
    content_tpl = PageTemplate(id="Content", frames=[content_frame], onPage=_content_bg)
    doc.addPageTemplates([cover_tpl, content_tpl])

    # ── TOC setup ───────────────────────────────────────────────────────────
    toc = TableOfContents()
    toc.levelStyles = [styles["toc_h1"], styles["toc_h2"]]
    toc.dotsMinLevel = 0
    doc._toc = toc

    # ── Story ───────────────────────────────────────────────────────────────
    story = []

    # ---- Cover page --------------------------------------------------------
    story.append(Spacer(1, 4 * cm))
    story.append(Paragraph("ANNUAL SALES REPORT", styles["cover_title"]))
    story.append(Spacer(1, 0.5 * cm))
    story.append(Paragraph("Performance Overview &amp; Analysis", styles["cover_subtitle"]))
    story.append(Spacer(1, 0.3 * cm))
    story.append(Paragraph(f"Generated: {datetime.now().strftime('%B %d, %Y')}", styles["cover_date"]))
    story.append(Spacer(1, 2.5 * cm))
    story.append(_kpi_table(data["kpis"]))
    story.append(Spacer(1, 1 * cm))
    story.append(Paragraph("Sales Analytics Team · Confidential", styles["cover_date"]))

    # Switch to content template
    story.append(NextPageTemplate("Content"))
    story.append(PageBreak())

    # ---- Table of Contents -------------------------------------------------
    story.append(Paragraph("Table of Contents", styles["Heading1"]))
    story.append(Spacer(1, 0.3 * cm))
    story.append(toc)
    story.append(PageBreak())

    # ---- Executive Summary -------------------------------------------------
    story.append(Paragraph("Executive Summary", styles["Heading1"]))
    story.append(Spacer(1, 0.2 * cm))
    story.append(Paragraph(
        "This report presents a comprehensive overview of sales performance across all product categories, "
        "regions, and months for the current fiscal year. Revenue has shown consistent month-over-month "
        "growth, with Electronics remaining the dominant category. The holiday quarter (Q4) produced the "
        "strongest results, driven by Laptop Pro X1 and Monitor 27inch.",
        styles["body"],
    ))
    story.append(Spacer(1, 0.5 * cm))
    story.append(Paragraph("Key Performance Indicators", styles["Heading2"]))
    story.append(Spacer(1, 0.2 * cm))
    story.append(_exec_kpi_table(data["kpis"], data["monthly"]))
    story.append(PageBreak())

    # ---- Charts section ----------------------------------------------------
    story.append(Paragraph("Charts &amp; Visualizations", styles["Heading1"]))

    chart_meta = [
        ("monthly_revenue", "Monthly Revenue", "Total revenue generated each month across all products and regions."),
        ("category_pie", "Revenue by Category", "Proportional breakdown of revenue contributed by each product category."),
        ("mom_trend", "Month-over-Month Trend", "Revenue trend line showing growth trajectory across the fiscal year."),
        ("top_products", "Top 5 Products by Revenue", "Highest-grossing products ranked by total annual revenue."),
    ]

    img_w = PAGE_W - 5.5 * cm
    img_h = img_w * 0.5

    for key, title, desc in chart_meta:
        story.append(Paragraph(title, styles["Heading2"]))
        story.append(Paragraph(desc, styles["body"]))
        story.append(Spacer(1, 0.2 * cm))
        img_path = chart_paths.get(key)
        if img_path and Path(img_path).exists():
            story.append(Image(img_path, width=img_w, height=img_h))
        story.append(Spacer(1, 0.6 * cm))

    story.append(PageBreak())

    # ---- Detailed Data Table -----------------------------------------------
    story.append(Paragraph("Detailed Sales Records", styles["Heading1"]))
    story.append(Paragraph(
        f"Complete transaction-level data for all {len(data['records'])} sales records.",
        styles["body"],
    ))
    story.append(Spacer(1, 0.3 * cm))
    story.append(_detail_table(data["records"]))

    # ── Build ───────────────────────────────────────────────────────────────
    doc.multiBuild(story)
    return str(out)
