import io
import math
import re
from xml.sax.saxutils import escape as xml_escape
from django.utils import timezone
from reportlab.lib.pagesizes import letter
from reportlab.platypus import (
    SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle,
    PageBreak, KeepTogether, Flowable
)
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib import colors
from reportlab.pdfgen import canvas


# StartupSphere AI — Reference Midnight Obsidian & Electric Cobalt Palette
OBSIDIAN = colors.HexColor("#06080F")
OBSIDIAN_PANEL = colors.HexColor("#0C1222")
OBSIDIAN_BORDER = colors.HexColor("#223257")
INDIGO = colors.HexColor("#345FD9")
INDIGO_SOFT = colors.HexColor("#6894FF")
CYAN = colors.HexColor("#9BB8FF")
EMERALD = colors.HexColor("#10B981")
AMBER = colors.HexColor("#F59E0B")
ROSE = colors.HexColor("#EF4444")
SLATE_900 = colors.HexColor("#0F172A")
SLATE_600 = colors.HexColor("#475569")
SLATE_400 = colors.HexColor("#94A3B8")
SLATE_200 = colors.HexColor("#E2E8F0")
SLATE_100 = colors.HexColor("#F1F5F9")
SLATE_50 = colors.HexColor("#F8FAFC")


def _esc(val):
    return xml_escape("" if val is None else str(val))


def _md_to_html(text):
    if not text:
        return ""
    text = _esc(text)
    text = re.sub(r'###\s*(.*?)(?:\n|$)', r'<br/><b>\1</b><br/>', text)
    text = re.sub(r'##\s*(.*?)(?:\n|$)', r'<br/><b>\1</b><br/>', text)
    text = re.sub(r'\*\*(.*?)\*\*', r'<b>\1</b>', text)
    text = re.sub(r'^\s*[\*\-]\s*(.*?)(?:\n|$)', r'&bull;&nbsp;\1<br/>', text, flags=re.MULTILINE)
    text = text.replace('\n', '<br/>')
    text = re.sub(r'(?:<br/>\s*){2,}', '<br/><br/>', text)
    return text


def _score_palette(score):
    if score >= 80:
        return colors.HexColor("#6894FF"), "VIABLE / HIGH POTENTIAL"
    if score >= 70:
        return colors.HexColor("#FBBF24"), "MODERATE VIABILITY"
    return ROSE, "HIGH RISK / PIVOT ADVISED"


class VectorScoreRing(Flowable):
    """Bespoke dark-surface viability score card with crisp vector progress arc."""
    def __init__(self, score, width=504, height=118):
        super().__init__()
        self.score = max(0, min(100, int(score or 0)))
        self.width = width
        self.height = height

    def draw(self):
        c = self.canv
        accent, label = _score_palette(self.score)

        # Panel background
        c.saveState()
        c.setFillColor(OBSIDIAN_PANEL)
        c.setStrokeColor(OBSIDIAN_BORDER)
        c.setLineWidth(1)
        c.roundRect(0, 0, self.width, self.height, 14, stroke=1, fill=1)

        # Left accent bar
        c.setFillColor(accent)
        c.roundRect(0, 14, 4, self.height - 28, 2, stroke=0, fill=1)

        # Text column
        c.setFillColor(INDIGO_SOFT)
        c.setFont("Helvetica-Bold", 8)
        c.drawString(26, self.height - 32, "COMPOSITE VIABILITY INDEX")

        c.setFillColor(colors.white)
        c.setFont("Helvetica-Bold", 19)
        c.drawString(26, self.height - 58, label)

        c.setFillColor(SLATE_400)
        c.setFont("Helvetica", 9.5)
        c.drawString(26, 28, "Weighted across Problem Fit, Audience, Clarity, Domain & Financials.")

        # Vector circular ring on right
        cx = self.width - 72
        cy = self.height / 2
        r = 38

        c.setStrokeColor(OBSIDIAN_BORDER)
        c.setLineWidth(7)
        c.circle(cx, cy, r, stroke=1, fill=0)

        extent = -360.0 * (self.score / 100.0)
        c.setStrokeColor(accent)
        c.setLineWidth(7)
        c.setLineCap(1)
        c.arc(cx - r, cy - r, cx + r, cy + r, startAng=90, extent=extent)

        c.setFillColor(colors.white)
        c.setFont("Helvetica-Bold", 22)
        c.drawCentredString(cx, cy - 5, f"{self.score}")
        c.setFillColor(SLATE_400)
        c.setFont("Helvetica", 7.5)
        c.drawCentredString(cx, cy - 18, "/ 100")

        c.restoreState()


class HorizontalMetricBar(Flowable):
    """Compact vector progress bar for NLP breakdowns and TAM/SAM/SOM sizing."""
    def __init__(self, label, value_text, ratio, bar_color=INDIGO, width=504, height=26):
        super().__init__()
        self.label = label
        self.value_text = value_text
        self.ratio = max(0.03, min(1.0, float(ratio)))
        self.bar_color = bar_color
        self.width = width
        self.height = height

    def draw(self):
        c = self.canv
        c.saveState()
        c.setFont("Helvetica-Bold", 8.5)
        c.setFillColor(SLATE_900)
        c.drawString(0, 15, self.label)

        c.setFont("Helvetica", 8.5)
        c.setFillColor(SLATE_600)
        c.drawRightString(self.width, 15, self.value_text)

        c.setFillColor(SLATE_100)
        c.roundRect(0, 3, self.width, 7, 3.5, stroke=0, fill=1)

        c.setFillColor(self.bar_color)
        c.roundRect(0, 3, self.width * self.ratio, 7, 3.5, stroke=0, fill=1)
        c.restoreState()


class BrandCanvas(canvas.Canvas):
    """
    Two-pass canvas:
    - Page 1: Full-bleed obsidian architectural cover with 4-point star motif & orbital rings.
    - Page 2+: Clean editorial white/slate interior with indigo hairline header & 'Page X of Y' footer.
    """
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self._saved_page_states = []

    def showPage(self):
        self._saved_page_states.append(dict(self.__dict__))
        self._startPage()

    def save(self):
        num_pages = len(self._saved_page_states)
        for state in self._saved_page_states:
            self.__dict__.update(state)
            self._draw_chrome(num_pages)
            super().showPage()
        super().save()

    def _draw_star(self, cx, cy, outer_r, inner_r, fill_color, stroke_color=None):
        p = self.beginPath()
        for i in range(8):
            angle = (i * math.pi / 4.0) - math.pi / 2.0
            r = outer_r if i % 2 == 0 else inner_r
            x = cx + math.cos(angle) * r
            y = cy + math.sin(angle) * r
            if i == 0:
                p.moveTo(x, y)
            else:
                p.lineTo(x, y)
        p.close()
        self.setFillColor(fill_color)
        if stroke_color:
            self.setStrokeColor(stroke_color)
            self.setLineWidth(1)
            self.drawPath(p, stroke=1, fill=1)
        else:
            self.drawPath(p, stroke=0, fill=1)

    def _draw_chrome(self, page_count):
        self.saveState()
        w, h = letter

        if self._pageNumber == 1:
            # Full-bleed obsidian background
            self.setFillColor(OBSIDIAN)
            self.rect(0, 0, w, h, stroke=0, fill=1)

            # Subtle geometric orbital rings top-right (echoing 3D hero)
            self.setStrokeColor(colors.HexColor("#1E213A"))
            self.setLineWidth(1)
            self.circle(w - 90, h - 120, 170, stroke=1, fill=0)
            self.circle(w - 90, h - 120, 125, stroke=1, fill=0)
            self.circle(w - 90, h - 120, 82, stroke=1, fill=0)

            # Top accent gradient line
            self.setFillColor(INDIGO)
            self.rect(0, h - 5, w * 0.65, 5, stroke=0, fill=1)
            self.setFillColor(CYAN)
            self.rect(w * 0.65, h - 5, w * 0.35, 5, stroke=0, fill=1)

            # Sculptural 4-point brand star monogram top-left
            self._draw_star(68, h - 68, 14, 4.5, INDIGO_SOFT)

            # Bottom cover metadata hairline
            self.setStrokeColor(OBSIDIAN_BORDER)
            self.setLineWidth(0.7)
            self.line(54, 58, w - 54, 58)
            self.setFont("Helvetica-Bold", 7.5)
            self.setFillColor(SLATE_400)
            self.drawString(54, 42, "STARTUPSPHERE AI  ·  VENTURE INTELLIGENCE DOSSIER")
            self.drawRightString(w - 54, 42, f"CONFIDENTIAL  ·  {page_count} PAGES")
        else:
            # Interior header rule
            self.setFillColor(INDIGO)
            self.rect(0, h - 3, w, 3, stroke=0, fill=1)

            self.setFont("Helvetica-Bold", 7.5)
            self.setFillColor(INDIGO)
            self.drawString(54, h - 38, "STARTUPSPHERE AI")

            self.setFont("Helvetica", 7.5)
            self.setFillColor(SLATE_400)
            self.drawRightString(w - 54, h - 38, "EXECUTIVE VENTURE VALIDATION DOSSIER")

            self.setStrokeColor(SLATE_200)
            self.setLineWidth(0.6)
            self.line(54, h - 46, w - 54, h - 46)

            # Footer rule
            self.line(54, 50, w - 54, 50)
            self.setFont("Helvetica", 7.5)
            self.setFillColor(SLATE_400)
            self.drawString(54, 36, "CONFIDENTIAL  ·  Generated by StartupSphere AI")
            self.setFont("Helvetica-Bold", 7.5)
            self.setFillColor(SLATE_600)
            self.drawRightString(w - 54, 36, f"PAGE {self._pageNumber} OF {page_count}")

        self.restoreState()


class PDFReportGenerator:
    """
    Compiles StartupAnalysis records into executive, obsidian-covered PDF dossiers.
    """

    @staticmethod
    def generate(analysis):
        buffer = io.BytesIO()

        doc = SimpleDocTemplate(
            buffer,
            pagesize=letter,
            rightMargin=54,
            leftMargin=54,
            topMargin=60,
            bottomMargin=62
        )

        styles = getSampleStyleSheet()

        cover_brand = ParagraphStyle(
            'SS_CoverBrand', parent=styles['Normal'],
            fontName='Helvetica-Bold', fontSize=10, leading=14,
            textColor=INDIGO_SOFT, spaceAfter=48
        )
        cover_eyebrow = ParagraphStyle(
            'SS_CoverEye', parent=styles['Normal'],
            fontName='Helvetica-Bold', fontSize=8.5, leading=12,
            textColor=CYAN, spaceAfter=12
        )
        cover_title = ParagraphStyle(
            'SS_CoverTitle', parent=styles['Normal'],
            fontName='Helvetica-Bold', fontSize=32, leading=36,
            textColor=colors.white, spaceAfter=14
        )
        cover_sub = ParagraphStyle(
            'SS_CoverSub', parent=styles['Normal'],
            fontName='Helvetica', fontSize=11.5, leading=17,
            textColor=SLATE_400, spaceAfter=28
        )
        cover_meta_k = ParagraphStyle(
            'SS_MetaK', parent=styles['Normal'],
            fontName='Helvetica-Bold', fontSize=7.5, leading=11,
            textColor=SLATE_400
        )
        cover_meta_v = ParagraphStyle(
            'SS_MetaV', parent=styles['Normal'],
            fontName='Helvetica', fontSize=9.5, leading=13,
            textColor=colors.white
        )
        cover_pitch = ParagraphStyle(
            'SS_CoverPitch', parent=styles['Normal'],
            fontName='Helvetica-Oblique', fontSize=10.5, leading=16,
            textColor=colors.HexColor("#E2E8F0")
        )

        ch_index_style = ParagraphStyle(
            'SS_ChIdx', parent=styles['Normal'],
            fontName='Helvetica-Bold', fontSize=7.5, leading=10,
            textColor=INDIGO, spaceBefore=14, spaceAfter=2, keepWithNext=True
        )
        h1_style = ParagraphStyle(
            'SS_H1', parent=styles['Normal'],
            fontName='Helvetica-Bold', fontSize=17, leading=21,
            textColor=SLATE_900, spaceBefore=0, spaceAfter=10, keepWithNext=True
        )
        h2_style = ParagraphStyle(
            'SS_H2', parent=styles['Normal'],
            fontName='Helvetica-Bold', fontSize=11, leading=15,
            textColor=INDIGO, spaceBefore=12, spaceAfter=5, keepWithNext=True
        )
        body_style = ParagraphStyle(
            'SS_Body', parent=styles['Normal'],
            fontName='Helvetica', fontSize=9.5, leading=14.5,
            textColor=SLATE_900, spaceAfter=8
        )
        bullet_style = ParagraphStyle(
            'SS_Bullet', parent=body_style,
            leftIndent=14, firstLineIndent=-9, spaceAfter=4
        )

        story = []
        idea = analysis.startup_idea

        # ====================================================
        # PAGE 1: OBSIDIAN LUXURY COVER DOSSIER
        # ====================================================
        story.append(Spacer(1, 2))
        story.append(Paragraph("&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;STARTUPSPHERE AI", cover_brand))
        story.append(Spacer(1, 26))
        story.append(Paragraph("EXECUTIVE VENTURE VALIDATION &amp; STRATEGIC BLUEPRINT", cover_eyebrow))
        story.append(Paragraph(f"{_esc(idea.name)}", cover_title))
        story.append(Paragraph(
            f"Prepared for <b>{_esc(idea.industry)}</b> &nbsp;·&nbsp; Target Market: <b>{_esc(idea.target_country)}</b>",
            cover_sub
        ))

        # Vector Score Ring Panel
        story.append(VectorScoreRing(analysis.score, width=504, height=118))
        story.append(Spacer(1, 28))

        # Dark Metadata Dossier Grid
        meta_rows = [
            [
                Paragraph("INDUSTRY VERTICAL", cover_meta_k),
                Paragraph("TARGET COUNTRY", cover_meta_k),
                Paragraph("EST. BUDGET", cover_meta_k),
                Paragraph("FUNDING TARGET", cover_meta_k),
            ],
            [
                Paragraph(_esc(idea.industry), cover_meta_v),
                Paragraph(_esc(idea.target_country), cover_meta_v),
                Paragraph(f"${idea.estimated_budget:,}", cover_meta_v),
                Paragraph(f"${idea.funding_requirement:,}", cover_meta_v),
            ]
        ]
        meta_table = Table(meta_rows, colWidths=[148, 124, 116, 116])
        meta_table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, -1), OBSIDIAN_PANEL),
            ('BOX', (0, 0), (-1, -1), 0.8, OBSIDIAN_BORDER),
            ('INNERGRID', (0, 0), (-1, -1), 0.4, OBSIDIAN_BORDER),
            ('TOPPADDING', (0, 0), (-1, 0), 11),
            ('BOTTOMPADDING', (0, 0), (-1, 0), 4),
            ('TOPPADDING', (0, 1), (-1, 1), 4),
            ('BOTTOMPADDING', (0, 1), (-1, 1), 12),
            ('LEFTPADDING', (0, 0), (-1, -1), 12),
            ('RIGHTPADDING', (0, 0), (-1, -1), 12),
            ('VALIGN', (0, 0), (-1, -1), 'TOP'),
        ]))
        story.append(meta_table)
        story.append(Spacer(1, 26))

        # Elevator Pitch Block
        pitch_table = Table(
            [[Paragraph(f"<font color='#A78BFA' size='7.5'><b>ELEVATOR PITCH MOAT</b></font><br/><br/>"
                        f"“{_esc(analysis.elevator_pitch)}”", cover_pitch)]],
            colWidths=[504]
        )
        pitch_table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, -1), OBSIDIAN_PANEL),
            ('LINEBEFORE', (0, 0), (0, -1), 3.5, INDIGO_SOFT),
            ('BOX', (0, 0), (-1, -1), 0.7, OBSIDIAN_BORDER),
            ('TOPPADDING', (0, 0), (-1, -1), 16),
            ('BOTTOMPADDING', (0, 0), (-1, -1), 16),
            ('LEFTPADDING', (0, 0), (-1, -1), 18),
            ('RIGHTPADDING', (0, 0), (-1, -1), 18),
        ]))
        story.append(pitch_table)
        story.append(Spacer(1, 18))

        story.append(Paragraph(
            f"<font color='#64748B' size='8'>Generated {timezone.now().strftime('%B %d, %Y  ·  %H:%M UTC')}</font>",
            styles['Normal']
        ))

        story.append(PageBreak())

        # ====================================================
        # PAGE 2: PROBLEM VALIDATION & SWOT MATRIX
        # ====================================================
        story.append(Paragraph("CHAPTER 01  /  PROBLEM &amp; CUSTOMER FIT", ch_index_style))
        story.append(Paragraph("Core Problem &amp; Market Validation", h1_style))
        story.append(Paragraph("Problem Scope Analysis", h2_style))
        story.append(Paragraph(_md_to_html(analysis.problem_analysis), body_style))

        story.append(Paragraph("Target Audience Demographic Profiles", h2_style))
        story.append(Paragraph(_md_to_html(analysis.audience_analysis), body_style))
        story.append(Spacer(1, 14))

        story.append(Paragraph("CHAPTER 02  /  STRATEGIC MATRIX", ch_index_style))
        story.append(Paragraph("2×2 SWOT Analysis Structure", h1_style))

        swot = analysis.swot_analysis or {}
        str_text = "<br/>".join([f"&bull; {_esc(x)}" for x in swot.get('strengths', [])])
        wek_text = "<br/>".join([f"&bull; {_esc(x)}" for x in swot.get('weaknesses', [])])
        opp_text = "<br/>".join([f"&bull; {_esc(x)}" for x in swot.get('opportunities', [])])
        thr_text = "<br/>".join([f"&bull; {_esc(x)}" for x in swot.get('threats', [])])

        swot_table = Table([
            [
                Paragraph(f"<font color='#059669' size='8'><b>STRENGTHS · INTERNAL</b></font><br/><br/><font size='8.5'>{str_text}</font>", body_style),
                Paragraph(f"<font color='#DC2626' size='8'><b>WEAKNESSES · INTERNAL</b></font><br/><br/><font size='8.5'>{wek_text}</font>", body_style),
            ],
            [
                Paragraph(f"<font color='#0284C7' size='8'><b>OPPORTUNITIES · EXTERNAL</b></font><br/><br/><font size='8.5'>{opp_text}</font>", body_style),
                Paragraph(f"<font color='#D97706' size='8'><b>THREATS · EXTERNAL</b></font><br/><br/><font size='8.5'>{thr_text}</font>", body_style),
            ]
        ], colWidths=[248, 248], spaceBefore=6)
        swot_table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (0, 0), colors.HexColor("#ECFDF5")),
            ('BACKGROUND', (1, 0), (1, 0), colors.HexColor("#FEF2F2")),
            ('BACKGROUND', (0, 1), (0, 1), colors.HexColor("#F0F9FF")),
            ('BACKGROUND', (1, 1), (1, 1), colors.HexColor("#FFFBEB")),
            ('BOX', (0, 0), (-1, -1), 0.75, SLATE_200),
            ('LINEAFTER', (0, 0), (0, 1), 0.75, SLATE_200),
            ('LINEBELOW', (0, 0), (1, 0), 0.75, SLATE_200),
            ('TOPPADDING', (0, 0), (-1, -1), 13),
            ('BOTTOMPADDING', (0, 0), (-1, -1), 13),
            ('LEFTPADDING', (0, 0), (-1, -1), 14),
            ('RIGHTPADDING', (0, 0), (-1, -1), 14),
            ('VALIGN', (0, 0), (-1, -1), 'TOP'),
        ]))
        story.append(swot_table)

        story.append(PageBreak())

        # ====================================================
        # PAGE 3: MARKET SIZING, COMPETITORS & ROADMAP
        # ====================================================
        story.append(Paragraph("CHAPTER 03  /  MARKET SIZING &amp; COMPETITION", ch_index_style))
        story.append(Paragraph("TAM / SAM / SOM &amp; Landscape", h1_style))

        mp = analysis.market_potential or {}
        story.append(HorizontalMetricBar("TAM  ·  Total Addressable Market", str(mp.get('tam', 'N/A')), 1.0, INDIGO))
        story.append(Spacer(1, 6))
        story.append(HorizontalMetricBar("SAM  ·  Serviceable Addressable Market", str(mp.get('sam', 'N/A')), 0.58, CYAN))
        story.append(Spacer(1, 6))
        story.append(HorizontalMetricBar("SOM  ·  Serviceable Obtainable Market", str(mp.get('som', 'N/A')), 0.24, EMERALD))
        story.append(Spacer(1, 10))

        story.append(Paragraph(f"<b>Compound Annual Growth Rate:</b> &nbsp;{_esc(mp.get('growth_rate', 'Not Set'))}", body_style))
        story.append(Paragraph("Market Opportunity &amp; Momentum", h2_style))
        story.append(Paragraph(_md_to_html(mp.get('narrative', '')), body_style))

        story.append(Paragraph("Competitor Differentiation Grid", h2_style))
        comp_rows = [[
            Paragraph("<b>COMPETITOR</b>", ParagraphStyle('SS_CH', parent=body_style, fontSize=7.5, textColor=SLATE_600)),
            Paragraph("<b>CORE WEAKNESS</b>", ParagraphStyle('SS_CH', parent=body_style, fontSize=7.5, textColor=SLATE_600)),
            Paragraph("<b>OUR DIFFERENTIATION</b>", ParagraphStyle('SS_CH', parent=body_style, fontSize=7.5, textColor=SLATE_600)),
        ]]
        for c_item in (analysis.competitor_analysis or []):
            comp_rows.append([
                Paragraph(f"<b>{_esc(c_item.get('name', 'N/A'))}</b>", body_style),
                Paragraph(_esc(c_item.get('weakness', 'N/A')), body_style),
                Paragraph(_esc(c_item.get('differentiation', 'N/A')), body_style),
            ])
        comp_table = Table(comp_rows, colWidths=[118, 182, 204])
        comp_table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), SLATE_50),
            ('LINEBELOW', (0, 0), (-1, -1), 0.5, SLATE_200),
            ('TOPPADDING', (0, 0), (-1, -1), 8),
            ('BOTTOMPADDING', (0, 0), (-1, -1), 8),
            ('LEFTPADDING', (0, 0), (-1, -1), 8),
            ('RIGHTPADDING', (0, 0), (-1, -1), 8),
            ('VALIGN', (0, 0), (-1, -1), 'TOP'),
        ]))
        story.append(comp_table)
        story.append(Spacer(1, 16))

        story.append(Paragraph("CHAPTER 04  /  EXECUTION TIMELINE", ch_index_style))
        story.append(Paragraph("12-Month Execution Roadmap", h1_style))
        for idx, phase in enumerate(analysis.growth_roadmap or [], start=1):
            story.append(Paragraph(f"PHASE 0{idx}  ·  {_esc(phase.get('phase', 'Milestone'))}", h2_style))
            for mil in phase.get('milestones', []):
                story.append(Paragraph(f"&bull;&nbsp;&nbsp;{_esc(mil)}", bullet_style))

        story.append(PageBreak())

        # ====================================================
        # PAGE 4: COMMERCIALS & TECH
        # ====================================================
        story.append(Paragraph("CHAPTER 05  /  OPERATIONS &amp; COMMERCIALS", ch_index_style))
        story.append(Paragraph("Revenue, MVP &amp; Architecture", h1_style))

        story.append(Paragraph("Revenue Model &amp; Monetization Channels", h2_style))
        story.append(Paragraph(_md_to_html(analysis.revenue_model), body_style))

        story.append(Paragraph("MVP Execution Recommendation", h2_style))
        story.append(Paragraph(_md_to_html(analysis.mvp_suggestions), body_style))

        story.append(Paragraph("Departmental Funding Allocation", h2_style))
        story.append(Paragraph(_md_to_html(analysis.investment_requirement), body_style))

        story.append(Paragraph("Recommended Technology Architecture", h2_style))
        tech_rows = []
        for cat, items in (analysis.tech_stack or {}).items():
            tech_rows.append([
                Paragraph(f"<b>{_esc(cat.upper())}</b>", ParagraphStyle('SS_TC', parent=body_style, fontSize=8, textColor=INDIGO)),
                Paragraph(_esc(", ".join(str(i) for i in items)), body_style),
            ])
        if tech_rows:
            tech_table = Table(tech_rows, colWidths=[120, 384])
            tech_table.setStyle(TableStyle([
                ('BACKGROUND', (0, 0), (-1, -1), SLATE_50),
                ('LINEBELOW', (0, 0), (-1, -1), 0.5, SLATE_200),
                ('TOPPADDING', (0, 0), (-1, -1), 7),
                ('BOTTOMPADDING', (0, 0), (-1, -1), 7),
                ('LEFTPADDING', (0, 0), (-1, -1), 10),
                ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
            ]))
            story.append(tech_table)

        story.append(PageBreak())

        # ====================================================
        # PAGE 5: GTM, RISKS & SCALING
        # ====================================================
        story.append(Paragraph("CHAPTER 06  /  GO-TO-MARKET &amp; RISK", ch_index_style))
        story.append(Paragraph("GTM, Compliance &amp; Scaling Strategy", h1_style))

        story.append(Paragraph("Go-To-Market (GTM) Strategy &amp; KPIs", h2_style))
        story.append(Paragraph(_md_to_html(analysis.marketing_strategies), body_style))

        story.append(Paragraph("Risk Assessment &amp; Regulatory Compliance", h2_style))
        story.append(Paragraph(_md_to_html(analysis.risks_challenges), body_style))

        story.append(Paragraph("Long-Term Growth &amp; Scaling Vision", h2_style))
        story.append(Paragraph(_md_to_html(analysis.future_scope), body_style))

        story.append(PageBreak())

        # ====================================================
        # PAGE 6: PITCH, PIVOT, NLP TELEMETRY & VERDICT
        # ====================================================
        pitch_section = [
            Paragraph("CHAPTER 07  /  INVESTOR ALIGNMENT", ch_index_style),
            Paragraph("Investor Pitch Case", h1_style),
            Paragraph(_md_to_html(analysis.investor_pitch), body_style),
        ]

        if hasattr(analysis, 'modification_suggestions') and analysis.modification_suggestions:
            pitch_section.append(Paragraph("Pivot &amp; Differentiation Guide", h2_style))
            pitch_section.append(Paragraph(_md_to_html(analysis.modification_suggestions), body_style))

        if hasattr(analysis, 'pitching_guide') and analysis.pitching_guide:
            pitch_section.append(Paragraph("Investor Directory &amp; Pitching Guide", h2_style))
            pitch_section.append(Paragraph(_md_to_html(analysis.pitching_guide), body_style))

        nlp_ins = getattr(analysis, 'nlp_insights', None) or {}
        if nlp_ins:
            pitch_section.append(Spacer(1, 10))
            pitch_section.append(Paragraph("CHAPTER 08  /  LOCAL NLP TELEMETRY", ch_index_style))
            pitch_section.append(Paragraph("NLP Diagnostics Summary", h1_style))
            sb = nlp_ins.get('score_breakdown', {})
            sk = nlp_ins.get('sklearn', {})
            st = nlp_ins.get('sentence_transformers', {})
            nk = nlp_ins.get('nltk', {})
            yk = [k.get('keyword', '') for k in nlp_ins.get('yake', {}).get('keywords', [])[:6]]

            pitch_section.append(HorizontalMetricBar("Problem-Solution Fit", f"{sb.get('problem_solution_fit', 0)} / 25", sb.get('problem_solution_fit', 0) / 25.0, INDIGO))
            pitch_section.append(Spacer(1, 4))
            pitch_section.append(HorizontalMetricBar("Audience Alignment", f"{sb.get('audience_alignment', 0)} / 20", sb.get('audience_alignment', 0) / 20.0, CYAN))
            pitch_section.append(Spacer(1, 4))
            pitch_section.append(HorizontalMetricBar("Clarity & Quality", f"{sb.get('clarity_quality', 0)} / 20", sb.get('clarity_quality', 0) / 20.0, EMERALD))
            pitch_section.append(Spacer(1, 4))
            pitch_section.append(HorizontalMetricBar("Domain Fit", f"{sb.get('domain_fit', 0)} / 20", sb.get('domain_fit', 0) / 20.0, INDIGO_SOFT))
            pitch_section.append(Spacer(1, 4))
            pitch_section.append(HorizontalMetricBar("Financial Feasibility", f"{sb.get('financial_feasibility', 0)} / 15", sb.get('financial_feasibility', 0) / 15.0, AMBER))
            pitch_section.append(Spacer(1, 10))

            diag_text = (
                f"<b>Matched Archetype:</b> {_esc(nlp_ins.get('matched_archetype', {}).get('label', 'N/A'))} &nbsp;|&nbsp; "
                f"<b>Predicted Intent:</b> {_esc(sk.get('predicted_intent', 'N/A'))} &nbsp;|&nbsp; "
                f"<b>Quality Check:</b> {_esc(sk.get('quality_label', 'N/A'))}<br/>"
                f"<b>Semantic Fit (MiniLM):</b> Problem-Solution {round(st.get('problem_solution_sim', 0) * 100)}%, "
                f"Audience-Solution {round(st.get('audience_solution_sim', 0) * 100)}%<br/>"
                f"<b>NLTK Metrics:</b> {nk.get('word_count', 0)} words, Readability {nk.get('flesch_reading_ease', 0)}, "
                f"Urgency: {_esc(nk.get('problem_urgency_label', 'N/A'))}<br/>"
                f"<b>Top YAKE Keywords:</b> {_esc(', '.join(yk) or 'N/A')}"
            )
            pitch_section.append(Paragraph(diag_text, body_style))

        pitch_section.append(Spacer(1, 12))
        pitch_section.append(Paragraph("FINAL VERDICT  /  STRATEGIC ADVISORY", ch_index_style))
        summary_table = Table(
            [[Paragraph(f"<b>AI Consultant Advisory:</b><br/><br/>" + _md_to_html(analysis.validation_summary), body_style)]],
            colWidths=[504]
        )
        summary_table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, -1), colors.HexColor("#F0FDF4")),
            ('LINEBEFORE', (0, 0), (0, -1), 4, EMERALD),
            ('BOX', (0, 0), (-1, -1), 0.7, colors.HexColor("#BBF7D0")),
            ('TOPPADDING', (0, 0), (-1, -1), 12),
            ('BOTTOMPADDING', (0, 0), (-1, -1), 12),
            ('LEFTPADDING', (0, 0), (-1, -1), 14),
            ('RIGHTPADDING', (0, 0), (-1, -1), 14),
        ]))
        pitch_section.append(summary_table)

        story.append(KeepTogether(pitch_section))

        doc.build(story, canvasmaker=BrandCanvas)
        pdf_data = buffer.getvalue()
        buffer.close()
        return pdf_data
