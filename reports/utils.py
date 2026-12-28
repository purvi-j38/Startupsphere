import io
import math
import os
import re
from pathlib import Path
from typing import Dict, List, Optional, Tuple
from xml.sax.saxutils import escape as xml_escape

from django.utils import timezone
from reportlab.lib import colors
from reportlab.lib.pagesizes import letter
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.pdfgen import canvas
from reportlab.platypus import (
    Flowable,
    KeepTogether,
    PageBreak,
    Paragraph,
    SimpleDocTemplate,
    Spacer,
    Table,
    TableStyle,
)

from analysis.market_math import compute_tam_sam_som_bars, readability_band

# ==============================================================================
# StartupSphere AI — Midnight Cobalt Obsidian Theme (matches static/css/style.css)
# ==============================================================================
BG_CANVAS = colors.HexColor("#05070E")
BG_PANEL = colors.HexColor("#0A0F1C")
BG_SURFACE = colors.HexColor("#0D1322")
BG_SURFACE_2 = colors.HexColor("#121A2E")
BORDER_HAIR = colors.HexColor("#1F2E4F")
BORDER_STRONG = colors.HexColor("#35508A")
ORBIT_STROKE = colors.HexColor("#15213D")

TEXT_PRIMARY = colors.HexColor("#F4F7FF")
TEXT_SECONDARY = colors.HexColor("#A9B5CE")
TEXT_MUTED = colors.HexColor("#73809C")

ACCENT = colors.HexColor("#6894FF")
ACCENT_BRIGHT = colors.HexColor("#9BB8FF")
ACCENT_DEEP = colors.HexColor("#345FD9")
COBALT_BG = colors.HexColor("#0F1B38")
COBALT_BORDER = colors.HexColor("#2C4A91")

EMERALD = colors.HexColor("#34D399")
EMERALD_BG = colors.HexColor("#0B211C")
EMERALD_BORDER = colors.HexColor("#1D5B48")

AMBER = colors.HexColor("#FBBF24")
AMBER_BG = colors.HexColor("#221A0A")
AMBER_BORDER = colors.HexColor("#6B4F14")

ROSE = colors.HexColor("#FB7185")
ROSE_BG = colors.HexColor("#240F17")
ROSE_BORDER = colors.HexColor("#6F2538")

SLATE_BG = colors.HexColor("#101624")
SLATE_BORDER = colors.HexColor("#2B354C")

PAGE_W, PAGE_H = letter
MARGIN_X = 40
MARGIN_TOP = 50
MARGIN_BOTTOM = 44
CONTENT_W = PAGE_W - 2 * MARGIN_X  # 532 pt

# ==============================================================================
# Cross-Platform Unicode Font Registration (supports ₹, €, £, →, ↔, ×, ·)
# ==============================================================================
_FONT_CACHE: Optional[Dict[str, object]] = None


def _supports_inr(ttf_path: str) -> bool:
    try:
        font = TTFont("_probe_inr", ttf_path)
        return 0x20B9 in font.face.charToGlyph
    except Exception:
        return False


def _register_font_pair(name_base: str, regular: str, bold: str, italic: Optional[str] = None) -> bool:
    try:
        pdfmetrics.registerFont(TTFont(name_base, regular))
        pdfmetrics.registerFont(TTFont(f"{name_base}-Bold", bold))
        if italic and os.path.exists(italic):
            pdfmetrics.registerFont(TTFont(f"{name_base}-Italic", italic))
            it_name = f"{name_base}-Italic"
        else:
            it_name = name_base
        pdfmetrics.registerFontFamily(
            name_base,
            normal=name_base,
            bold=f"{name_base}-Bold",
            italic=it_name,
            boldItalic=f"{name_base}-Bold",
        )
        return True
    except Exception:
        return False


def _get_fonts() -> Dict[str, object]:
    global _FONT_CACHE
    if _FONT_CACHE is not None:
        return _FONT_CACHE

    local_fonts_dir = Path(__file__).resolve().parent / "fonts"
    sans_candidates = [
        # Optional bundled fonts
        (str(local_fonts_dir / "Inter-Regular.ttf"), str(local_fonts_dir / "Inter-Bold.ttf"), str(local_fonts_dir / "Inter-Italic.ttf")),
        (str(local_fonts_dir / "DejaVuSans.ttf"), str(local_fonts_dir / "DejaVuSans-Bold.ttf"), str(local_fonts_dir / "DejaVuSans-Oblique.ttf")),
        # Linux / Hugging Face Spaces (fonts-dejavu-core, fonts-noto-core, fonts-liberation2)
        ("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", "/usr/share/fonts/truetype/dejavu/DejaVuSans-Oblique.ttf"),
        ("/usr/share/fonts/truetype/noto/NotoSans-Regular.ttf", "/usr/share/fonts/truetype/noto/NotoSans-Bold.ttf", "/usr/share/fonts/truetype/noto/NotoSans-Italic.ttf"),
        ("/usr/share/fonts/truetype/liberation/LiberationSans-Regular.ttf", "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf", "/usr/share/fonts/truetype/liberation/LiberationSans-Italic.ttf"),
        # Windows
        ("C:\\Windows\\Fonts\\segoeui.ttf", "C:\\Windows\\Fonts\\segoeuib.ttf", "C:\\Windows\\Fonts\\segoeuii.ttf"),
        ("C:\\Windows\\Fonts\\arial.ttf", "C:\\Windows\\Fonts\\arialbd.ttf", "C:\\Windows\\Fonts\\ariali.ttf"),
        ("C:\\Windows\\Fonts\\calibri.ttf", "C:\\Windows\\Fonts\\calibrib.ttf", "C:\\Windows\\Fonts\\calibrii.ttf"),
    ]
    mono_candidates = [
        ("/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf", "/usr/share/fonts/truetype/dejavu/DejaVuSansMono-Bold.ttf"),
        ("/usr/share/fonts/truetype/liberation/LiberationMono-Regular.ttf", "/usr/share/fonts/truetype/liberation/LiberationMono-Bold.ttf"),
        ("C:\\Windows\\Fonts\\consola.ttf", "C:\\Windows\\Fonts\\consolab.ttf"),
    ]

    sans_name = "Helvetica"
    sans_bold = "Helvetica-Bold"
    sans_italic = "Helvetica-Oblique"
    has_unicode = False

    for reg, bld, ita in sans_candidates:
        if os.path.exists(reg) and os.path.exists(bld) and _supports_inr(reg):
            if _register_font_pair("SSSans", reg, bld, ita):
                sans_name = "SSSans"
                sans_bold = "SSSans-Bold"
                sans_italic = "SSSans-Italic" if (ita and os.path.exists(ita)) else "SSSans"
                has_unicode = True
                break

    mono_name = "Courier"
    mono_bold = "Courier-Bold"
    for reg, bld in mono_candidates:
        if os.path.exists(reg) and os.path.exists(bld):
            if _register_font_pair("SSMono", reg, bld):
                mono_name = "SSMono"
                mono_bold = "SSMono-Bold"
                break

    _FONT_CACHE = {
        "sans": sans_name,
        "sans_bold": sans_bold,
        "sans_italic": sans_italic,
        "mono": mono_name,
        "mono_bold": mono_bold,
        "unicode": has_unicode,
    }
    return _FONT_CACHE


def _pdf_safe(val) -> str:
    text = "" if val is None else str(val)
    if not _get_fonts()["unicode"]:
        replacements = (
            ("₹", "INR "),
            ("€", "EUR "),
            ("£", "GBP "),
            ("→", "->"),
            ("↔", "<->"),
            ("—", "-"),
            ("–", "-"),
            ("“", '"'),
            ("”", '"'),
            ("’", "'"),
            ("‘", "'"),
            ("…", "..."),
            ("·", "|"),
            ("×", "x"),
            ("•", "-"),
            ("✓", "[OK]"),
        )
        for src, dst in replacements:
            text = text.replace(src, dst)
    # Always tidy literal ASCII arrows into crisp Unicode arrow when font supports it
    if _get_fonts()["unicode"]:
        text = text.replace(" -> ", " → ").replace("->", "→")
    return text


def _esc(val) -> str:
    return xml_escape(_pdf_safe(val))


def _md_to_html(text) -> str:
    if not text:
        return ""
    safe = _esc(text).replace("\r\n", "\n").replace("\r", "\n")
    safe = re.sub(r"^\s*#{1,3}\s*(.*?)$", r"<br/><b><font color='#9BB8FF'>\1</font></b>", safe, flags=re.MULTILINE)
    safe = re.sub(r"\*\*(.*?)\*\*", r"<b>\1</b>", safe)
    safe = re.sub(r"^\s*[\*\-]\s+(.*?)$", r"&bull;&nbsp;\1", safe, flags=re.MULTILINE)
    safe = re.sub(r"(?<!\*)\*([^*\n]+?)\*(?!\*)", r"<i>\1</i>", safe)
    safe = re.sub(r"`([^`]+)`", r"<font color='#9BB8FF'>\1</font>", safe)
    safe = safe.replace("\n", "<br/>")
    safe = re.sub(r"^(?:<br/>)+", "", safe)
    safe = re.sub(r"(?:<br/>\s*){3,}", "<br/><br/>", safe)
    return safe


def _verdict_theme(verdict: str) -> Tuple[colors.Color, colors.Color, colors.Color, str]:
    """Returns (accent, bg, border, label) matching the app's semantic verdict badges."""
    v = (verdict or "").upper().strip()
    if v == "GO":
        return EMERALD, EMERALD_BG, EMERALD_BORDER, "GO"
    if v == "CONDITIONAL_GO":
        return AMBER, AMBER_BG, AMBER_BORDER, "CONDITIONAL GO"
    if v == "PIVOT":
        return AMBER, AMBER_BG, AMBER_BORDER, "PIVOT"
    if v == "NO_GO":
        return ROSE, ROSE_BG, ROSE_BORDER, "NO GO"
    return TEXT_SECONDARY, SLATE_BG, SLATE_BORDER, "NOT ASSESSED"


def _rubric_color(rating: str) -> Tuple[str, str]:
    """Returns (hex_fg, label_prefix) for investor rubric pills."""
    r = (rating or "").upper().strip()
    if r in ("LOW", "STRONG", "CLEAR", "FEASIBLE") and r != "LOW":
        return "#34D399", r
    if r == "LOW":
        return "#34D399", r  # LOW competition is good
    if r in ("MODERATE", "TIGHT"):
        return "#FBBF24", r
    return "#FB7185", r


def _severity_color(sev: str) -> colors.Color:
    s = (sev or "").upper().strip()
    if s == "HIGH":
        return ROSE
    if s == "MEDIUM":
        return AMBER
    return EMERALD


def _score_color(score: int) -> colors.Color:
    if score >= 80:
        return ACCENT
    if score >= 68:
        return AMBER
    return ROSE


def _pill_html(text: str, fg_hex: str = "#9BB8FF") -> str:
    return f"<font color='{fg_hex}' size='6.8'><b>{_esc(text)}</b></font>"


def _draw_four_point_star(c, cx, cy, outer_r, inner_r, fill_color):
    p = c.beginPath()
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
    c.setFillColor(fill_color)
    c.drawPath(p, stroke=0, fill=1)


# ==============================================================================
# Custom Dark Vector Flowables
# ==============================================================================
class CoverHeroCard(Flowable):
    """Dual hero card for Page 1: Strategic Verdict (left) + NLP Submission Score Ring (right)."""
    def __init__(self, verdict: str, headline: str, score: int, mode_note: str, width=CONTENT_W, height=132):
        super().__init__()
        self.verdict = verdict or ""
        self.headline = _pdf_safe(headline or "See Chapter 01 for full advisory breakdown and rubric ratings.")
        self.score = max(0, min(100, int(score or 0)))
        self.mode_note = _pdf_safe(mode_note)
        self.width = width
        self.height = height

    def draw(self):
        c = self.canv
        fonts = _get_fonts()
        v_fg, v_bg, v_bd, v_label = _verdict_theme(self.verdict)
        s_color = _score_color(self.score)

        c.saveState()
        # Outer obsidian card
        c.setFillColor(BG_SURFACE)
        c.setStrokeColor(BORDER_STRONG)
        c.setLineWidth(0.9)
        c.roundRect(0, 0, self.width, self.height, 12, stroke=1, fill=1)

        # Left accent bar colored by REAL verdict (never hardcoded!)
        c.setFillColor(v_fg)
        c.roundRect(0, 14, 4, self.height - 28, 2, stroke=0, fill=1)

        # Vertical divider separating verdict & NLP score ring
        div_x = self.width - 156
        c.setStrokeColor(BORDER_HAIR)
        c.setLineWidth(0.7)
        c.line(div_x, 16, div_x, self.height - 16)

        # Eyebrow
        c.setFillColor(ACCENT_BRIGHT)
        c.setFont(fonts["mono_bold"], 7)
        c.drawString(22, self.height - 26, "STRATEGIC INVESTOR VERDICT")

        # Verdict pill background
        pill_text = v_label
        c.setFont(fonts["sans_bold"], 11)
        pill_w = max(92, c.stringWidth(pill_text, fonts["sans_bold"], 11) + 26)
        c.setFillColor(v_bg)
        c.setStrokeColor(v_bd)
        c.setLineWidth(0.9)
        c.roundRect(22, self.height - 58, pill_w, 24, 6, stroke=1, fill=1)

        c.setFillColor(v_fg)
        c.drawCentredString(22 + pill_w / 2.0, self.height - 50, pill_text)

        # Wrapped blunt headline (max 2 lines)
        max_w = div_x - 36
        c.setFillColor(TEXT_PRIMARY)
        c.setFont(fonts["sans"], 9.2)
        words = self.headline.split()
        lines, cur = [], ""
        for w in words:
            cand = f"{cur} {w}".strip()
            if c.stringWidth(cand, fonts["sans"], 9.2) <= max_w:
                cur = cand
            else:
                lines.append(cur)
                cur = w
                if len(lines) == 2:
                    break
        if cur and len(lines) < 2:
            lines.append(cur)
        elif cur and len(lines) == 2:
            lines[1] = (lines[1][: max(0, len(lines[1]) - 3)] + "...") if len(lines[1]) > 6 else lines[1]

        y = self.height - 78
        for ln in lines:
            c.drawString(22, y, ln)
            y -= 13

        # Footnote
        c.setFillColor(TEXT_MUTED)
        c.setFont(fonts["mono"], 6.3)
        c.drawString(22, 16, self.mode_note[:72])

        # Right column: Vector NLP Submission Score Ring
        rcx = div_x + 78
        rcy = self.height / 2.0 + 4
        r = 35

        c.setStrokeColor(BG_SURFACE_2)
        c.setLineWidth(6.5)
        c.circle(rcx, rcy, r, stroke=1, fill=0)

        extent = -360.0 * (self.score / 100.0)
        c.setStrokeColor(s_color)
        c.setLineWidth(6.5)
        c.setLineCap(1)
        c.arc(rcx - r, rcy - r, rcx + r, rcy + r, startAng=90, extent=extent)

        c.setFillColor(TEXT_PRIMARY)
        c.setFont(fonts["sans_bold"], 19)
        c.drawCentredString(rcx, rcy - 5, f"{self.score}")
        c.setFillColor(TEXT_MUTED)
        c.setFont(fonts["mono"], 6.5)
        c.drawCentredString(rcx, rcy - 16, "/ 100")

        c.setFillColor(TEXT_SECONDARY)
        c.setFont(fonts["mono_bold"], 6.0)
        c.drawCentredString(rcx, 16, "INPUT CLARITY (NLP)")

        c.restoreState()


class DarkMetricBar(Flowable):
    """Sleek dark-theme horizontal progress bar with optional wrapped caption below (prevents label/value overlap)."""
    def __init__(self, label: str, value_text: str, ratio: float, bar_color=ACCENT, width=CONTENT_W, height=None, note: str = ""):
        super().__init__()
        self.label = _pdf_safe(label)
        self.value_text = _pdf_safe(value_text)
        self.note = _pdf_safe(note)
        self.ratio = max(0.0, min(1.0, float(ratio)))
        self.bar_color = bar_color
        self.width = width
        self.height = height if height is not None else (31 if self.note else 23)

    def draw(self):
        c = self.canv
        fonts = _get_fonts()
        c.saveState()

        bar_y = 11 if self.note else 2
        text_y = bar_y + 11

        c.setFont(fonts["mono"], 7.2)
        val_w = c.stringWidth(self.value_text, fonts["mono"], 7.2)

        # Truncate label cleanly only if it would ever collide with the right-aligned value
        max_lbl_w = max(40.0, self.width - val_w - 10.0)
        lbl = self.label
        c.setFont(fonts["sans_bold"], 7.6)
        if c.stringWidth(lbl, fonts["sans_bold"], 7.6) > max_lbl_w:
            while len(lbl) > 4 and c.stringWidth(lbl + "…", fonts["sans_bold"], 7.6) > max_lbl_w:
                lbl = lbl[:-1]
            lbl = lbl.rstrip() + "…"

        c.setFillColor(TEXT_PRIMARY)
        c.drawString(0, text_y, lbl)

        c.setFont(fonts["mono"], 7.2)
        c.setFillColor(TEXT_SECONDARY)
        c.drawRightString(self.width, text_y, self.value_text)

        # Dark track
        c.setFillColor(BG_SURFACE_2)
        c.roundRect(0, bar_y, self.width, 6.0, 3.0, stroke=0, fill=1)

        if self.ratio > 0:
            fill_w = max(6.0, self.width * self.ratio)
            c.setFillColor(self.bar_color)
            c.roundRect(0, bar_y, fill_w, 6.0, 3.0, stroke=0, fill=1)

        if self.note:
            note_txt = self.note
            c.setFont(fonts["sans"], 6.4)
            c.setFillColor(TEXT_MUTED)
            if c.stringWidth(note_txt, fonts["sans"], 6.4) > self.width:
                while len(note_txt) > 6 and c.stringWidth(note_txt + "…", fonts["sans"], 6.4) > self.width:
                    note_txt = note_txt[:-1]
                note_txt = note_txt.rstrip() + "…"
            c.drawString(0, 1.5, note_txt)

        c.restoreState()


class CoverOrbitalBg:
    """
    Page background painters executed by ReportLab BEFORE flowables
    (fixes the classic bug where drawing a solid rect in Canvas.save() hid Page 1!).
    """
    @staticmethod
    def draw_cover(c, doc):
        c.saveState()
        # Full-bleed Midnight Obsidian canvas
        c.setFillColor(BG_CANVAS)
        c.rect(0, 0, PAGE_W, PAGE_H, stroke=0, fill=1)

        # Architectural orbital rings top-right echoing landing hero
        c.setStrokeColor(ORBIT_STROKE)
        c.setLineWidth(1.0)
        for r in (230, 178, 128, 82):
            c.circle(PAGE_W - 65, PAGE_H - 95, r, stroke=1, fill=0)

        # Subtle bottom-left concentric arc accent
        c.setStrokeColor(colors.HexColor("#0F182E"))
        c.setLineWidth(0.8)
        for r in (150, 105):
            c.circle(40, 60, r, stroke=1, fill=0)

        # Top cobalt gradient strip
        c.setFillColor(ACCENT_DEEP)
        c.rect(0, PAGE_H - 4, PAGE_W * 0.48, 4, stroke=0, fill=1)
        c.setFillColor(ACCENT)
        c.rect(PAGE_W * 0.48, PAGE_H - 4, PAGE_W * 0.34, 4, stroke=0, fill=1)
        c.setFillColor(ACCENT_BRIGHT)
        c.rect(PAGE_W * 0.82, PAGE_H - 4, PAGE_W * 0.18, 4, stroke=0, fill=1)

        # Brand star monogram top-left (vertically centered with STARTUPSPHERE AI header text)
        _draw_four_point_star(c, MARGIN_X + 10, PAGE_H - 59, 10.5, 3.4, ACCENT)

        # Footer hairline
        c.setStrokeColor(BORDER_HAIR)
        c.setLineWidth(0.6)
        c.line(MARGIN_X, 44, PAGE_W - MARGIN_X, 44)
        c.restoreState()

    @staticmethod
    def draw_interior(c, doc):
        fonts = _get_fonts()
        c.saveState()
        # Full-bleed Midnight Obsidian canvas on EVERY interior page
        c.setFillColor(BG_CANVAS)
        c.rect(0, 0, PAGE_W, PAGE_H, stroke=0, fill=1)

        # Thin top cobalt edge bar
        c.setFillColor(ACCENT_DEEP)
        c.rect(0, PAGE_H - 2.5, PAGE_W * 0.65, 2.5, stroke=0, fill=1)
        c.setFillColor(ACCENT)
        c.rect(PAGE_W * 0.65, PAGE_H - 2.5, PAGE_W * 0.35, 2.5, stroke=0, fill=1)

        # Header lockup
        _draw_four_point_star(c, MARGIN_X + 4, PAGE_H - 24, 5.2, 1.8, ACCENT)
        c.setFont(fonts["mono_bold"], 6.8)
        c.setFillColor(ACCENT_BRIGHT)
        c.drawString(MARGIN_X + 15, PAGE_H - 26.5, "STARTUPSPHERE AI")

        c.setFont(fonts["mono"], 6.4)
        c.setFillColor(TEXT_MUTED)
        c.drawRightString(PAGE_W - MARGIN_X, PAGE_H - 26.5, "VENTURE INTELLIGENCE DOSSIER")

        c.setStrokeColor(BORDER_HAIR)
        c.setLineWidth(0.6)
        c.line(MARGIN_X, PAGE_H - 35, PAGE_W - MARGIN_X, PAGE_H - 35)

        # Footer rule
        c.line(MARGIN_X, 34, PAGE_W - MARGIN_X, 34)
        c.restoreState()


class BrandCanvas(canvas.Canvas):
    """Two-pass canvas ONLY for lightweight foreground footer labels ('PAGE X OF Y')."""
    def __init__(self, *args, workspace_label="PRIVATE WORKSPACE DOSSIER", **kwargs):
        super().__init__(*args, **kwargs)
        self._saved_page_states = []
        self._workspace_label = _pdf_safe(workspace_label)

    def showPage(self):
        self._saved_page_states.append(dict(self.__dict__))
        self._startPage()

    def save(self):
        num_pages = len(self._saved_page_states)
        fonts = _get_fonts()
        for state in self._saved_page_states:
            self.__dict__.update(state)
            self.saveState()
            if self._pageNumber == 1:
                self.setFont(fonts["mono_bold"], 6.5)
                self.setFillColor(TEXT_MUTED)
                self.drawString(MARGIN_X, 29, "STARTUPSPHERE AI  |  VENTURE INTELLIGENCE DOSSIER")
                self.drawRightString(PAGE_W - MARGIN_X, 29, f"{self._workspace_label}  |  {num_pages} PAGES")
            else:
                self.setFont(fonts["mono"], 6.3)
                self.setFillColor(TEXT_MUTED)
                self.drawString(MARGIN_X, 21, f"{self._workspace_label}  |  Generated by StartupSphere AI")
                self.setFont(fonts["mono_bold"], 6.5)
                self.setFillColor(ACCENT_BRIGHT)
                self.drawRightString(PAGE_W - MARGIN_X, 21, f"PAGE {self._pageNumber} OF {num_pages}")
            self.restoreState()
            super().showPage()
        super().save()


# ==============================================================================
# Layout Helpers (Reusable Dark Cards)
# ==============================================================================
def _card(content_rows, col_widths=None, bg=BG_PANEL, border=BORDER_HAIR, left_accent=None, pad_x=11, pad_y=9, space_after=6):
    t = Table(content_rows, colWidths=col_widths or [CONTENT_W])
    cmds = [
        ("BACKGROUND", (0, 0), (-1, -1), bg),
        ("BOX", (0, 0), (-1, -1), 0.65, border),
        ("TOPPADDING", (0, 0), (-1, -1), pad_y),
        ("BOTTOMPADDING", (0, 0), (-1, -1), pad_y),
        ("LEFTPADDING", (0, 0), (-1, -1), pad_x),
        ("RIGHTPADDING", (0, 0), (-1, -1), pad_x),
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
    ]
    if left_accent is not None:
        cmds.append(("LINEBEFORE", (0, 0), (0, -1), 3.0, left_accent))
    t.setStyle(TableStyle(cmds))
    t.spaceAfter = space_after
    return t


def _chapter_header(num: str, eyebrow: str, title: str, styles: dict, badge_text: str = "", badge_color: str = "#FBBF24"):
    right = _pill_html(badge_text, badge_color) if badge_text else ""
    left_p = Paragraph(
        f"<font color='#6894FF' size='6.8'><b>CHAPTER {num}  /  {_esc(eyebrow.upper())}</b></font><br/>"
        f"<font color='#F4F7FF' size='13.5'><b>{_esc(title)}</b></font>",
        styles["chapter"],
    )
    if right:
        tbl = Table([[left_p, Paragraph(right, styles["right_badge"])]], colWidths=[CONTENT_W - 120, 120])
        tbl.setStyle(TableStyle([
            ("VALIGN", (0, 0), (-1, -1), "BOTTOM"),
            ("LEFTPADDING", (0, 0), (-1, -1), 0),
            ("RIGHTPADDING", (0, 0), (-1, -1), 0),
            ("TOPPADDING", (0, 0), (-1, -1), 8),
            ("BOTTOMPADDING", (0, 0), (-1, -1), 5),
            ("LINEBELOW", (0, 0), (-1, -1), 0.7, BORDER_HAIR),
        ]))
        return tbl
    tbl = Table([[left_p]], colWidths=[CONTENT_W])
    tbl.setStyle(TableStyle([
        ("LEFTPADDING", (0, 0), (-1, -1), 0),
        ("RIGHTPADDING", (0, 0), (-1, -1), 0),
        ("TOPPADDING", (0, 0), (-1, -1), 8),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 5),
        ("LINEBELOW", (0, 0), (-1, -1), 0.7, BORDER_HAIR),
    ]))
    return tbl


def _bullet_html(items, color_hex: str = "#6894FF") -> str:
    if not items:
        return "<font color='#73809C'>None noted.</font>"
    return "<br/>".join(f"<font color='{color_hex}'>&bull;</font>&nbsp;&nbsp;{_esc(x)}" for x in items)


def _format_currency(idea, amount) -> str:
    fonts = _get_fonts()
    sym = getattr(idea, "currency_symbol", "$") if fonts["unicode"] else getattr(idea, "currency_pdf_prefix", "$")
    try:
        return f"{sym}{int(amount or 0):,}"
    except (TypeError, ValueError):
        return f"{sym}{amount}"


# ==============================================================================
# Main Report Builder
# ==============================================================================
class PDFReportGenerator:
    """
    Compiles StartupAnalysis records into full Midnight Cobalt Obsidian PDF dossiers
    matching StartupSphere AI's web theme, with Unicode font support (₹, €, £, →),
    proportional TAM/SAM/SOM bars, real verdict & rubric parity, and balanced pagination.
    """

    @staticmethod
    def _build_styles() -> dict:
        fonts = _get_fonts()
        sans = fonts["sans"]
        sans_b = fonts["sans_bold"]
        sans_i = fonts["sans_italic"]
        mono_b = fonts["mono_bold"]
        base = getSampleStyleSheet()["Normal"]

        return {
            "cover_brand": ParagraphStyle("CB", parent=base, fontName=mono_b, fontSize=8.5, leading=11, textColor=ACCENT_BRIGHT),
            "cover_eye": ParagraphStyle("CE", parent=base, fontName=mono_b, fontSize=7.2, leading=10, textColor=ACCENT, spaceAfter=8),
            "cover_title": ParagraphStyle("CT", parent=base, fontName=sans_b, fontSize=27, leading=32, textColor=TEXT_PRIMARY, spaceAfter=8),
            "cover_sub": ParagraphStyle("CS", parent=base, fontName=sans, fontSize=10, leading=15, textColor=TEXT_SECONDARY, spaceAfter=18),
            "cover_meta_k": ParagraphStyle("CMK", parent=base, fontName=mono_b, fontSize=6.2, leading=9, textColor=TEXT_MUTED),
            "cover_meta_v": ParagraphStyle("CMV", parent=base, fontName=sans_b, fontSize=8.8, leading=12.5, textColor=TEXT_PRIMARY),
            "cover_pitch": ParagraphStyle("CP", parent=base, fontName=sans_i, fontSize=9.6, leading=15, textColor=TEXT_PRIMARY),
            "chapter": ParagraphStyle("CH", parent=base, fontName=sans_b, fontSize=13, leading=17.5, textColor=TEXT_PRIMARY),
            "right_badge": ParagraphStyle("RB", parent=base, fontName=mono_b, fontSize=6.8, leading=9, alignment=2, textColor=AMBER),
            "label": ParagraphStyle("LB", parent=base, fontName=mono_b, fontSize=6.4, leading=9, textColor=ACCENT_BRIGHT, spaceAfter=2),
            "body": ParagraphStyle("BD", parent=base, fontName=sans, fontSize=7.9, leading=11.8, textColor=TEXT_SECONDARY),
            "body_bright": ParagraphStyle("BDB", parent=base, fontName=sans, fontSize=8.1, leading=12.2, textColor=TEXT_PRIMARY),
            "body_sm": ParagraphStyle("BDS", parent=base, fontName=sans, fontSize=7.3, leading=10.6, textColor=TEXT_SECONDARY),
            "h3": ParagraphStyle("H3", parent=base, fontName=sans_b, fontSize=8.8, leading=12, textColor=TEXT_PRIMARY, spaceAfter=3),
            "tbl_head": ParagraphStyle("TH", parent=base, fontName=mono_b, fontSize=6.4, leading=8.5, textColor=ACCENT_BRIGHT),
            "mono_sm": ParagraphStyle("MS", parent=base, fontName=mono_b, fontSize=6.8, leading=9.5, textColor=TEXT_MUTED),
        }

    @staticmethod
    def generate(analysis) -> bytes:
        buffer = io.BytesIO()
        doc = SimpleDocTemplate(
            buffer,
            pagesize=letter,
            leftMargin=MARGIN_X,
            rightMargin=MARGIN_X,
            topMargin=MARGIN_TOP,
            bottomMargin=MARGIN_BOTTOM,
        )

        st = PDFReportGenerator._build_styles()
        idea = analysis.startup_idea
        s = getattr(analysis, "structured_output", None) or {}
        nlp_ins = getattr(analysis, "nlp_insights", None) or {}
        verdict = (getattr(analysis, "verdict", "") or "").upper().strip()
        v_fg, v_bg, v_bd, v_label = _verdict_theme(verdict)
        exec_data = s.get("executive") or {}
        grounding = s.get("grounding") or {}
        verdict_rules = s.get("verdict_rules") or {}

        mode_raw = nlp_ins.get("execution_mode", "local_nlp_only")
        mode_map = {
            "hybrid_nlp_plus_gemini": "Hybrid NLP + Gemini",
            "hybrid_nlp_plus_gemini_cached": "Hybrid NLP + Gemini (Cached)",
            "local_nlp_only_fallback": "Local NLP Only (Gemini Unavailable)",
            "local_nlp_only_spam_skipped": "Local NLP Only (Low-Detail Skipped)",
            "local_nlp_only": "Local NLP Only",
        }
        mode_label = mode_map.get(mode_raw, mode_raw)

        g_status = grounding.get("status", "disabled" if not grounding else "")
        g_sources = grounding.get("sources") or []
        if g_status == "grounded" and g_sources:
            grounding_short = f"Search Grounded ({len(g_sources)} sources)"
        elif g_status == "failed":
            grounding_short = "Search Unavailable (Model Knowledge)"
        elif g_status == "cooldown":
            grounding_short = "Search Paused (Quota Cooldown)"
        else:
            grounding_short = "Model Knowledge + Local NLP"

        story = []

        # ======================================================================
        # PAGE 1: FULL-BLEED MIDNIGHT COBALT COVER DOSSIER
        # ======================================================================
        story.append(Table(
            [[Paragraph("&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;STARTUPSPHERE AI", st["cover_brand"])]],
            colWidths=[CONTENT_W],
            style=TableStyle([
                ("LEFTPADDING", (0, 0), (-1, -1), 0),
                ("TOPPADDING", (0, 0), (-1, -1), 0),
                ("BOTTOMPADDING", (0, 0), (-1, -1), 0),
            ]),
        ))
        story.append(Spacer(1, 56))
        story.append(Paragraph("EXECUTIVE VENTURE VALIDATION &amp; STRATEGIC BLUEPRINT", st["cover_eye"]))
        story.append(Paragraph(_esc(idea.name), st["cover_title"]))

        venture_disp = getattr(idea, "get_venture_type_display", lambda: "Software / Digital Product")()
        loc_area = (getattr(idea, "location_area", "") or "").strip()
        sub_parts = [f"<b><font color='#F4F7FF'>{_esc(idea.industry)}</font></b>", _esc(venture_disp)]
        if loc_area:
            sub_parts.append(_esc(loc_area))
        sub_parts.append(f"Market: <b><font color='#F4F7FF'>{_esc(idea.target_country)}</font></b>")
        story.append(Paragraph(" &nbsp;&middot;&nbsp; ".join(sub_parts), st["cover_sub"]))

        # Dual Executive Hero Card (Actual Verdict + NLP Submission Score Ring)
        headline = exec_data.get("headline") or (
            "Strategic enrichment unavailable — review local NLP diagnostics in Chapter 08."
            if not verdict
            else ""
        )
        mode_note = f"{mode_label}  |  {grounding_short}"
        story.append(CoverHeroCard(verdict, headline, analysis.score, mode_note, width=CONTENT_W, height=132))
        story.append(Spacer(1, 18))

        # Cover Metadata Grid
        meta_table = Table(
            [
                [
                    Paragraph("VENTURE TYPE", st["cover_meta_k"]),
                    Paragraph("TARGET MARKET", st["cover_meta_k"]),
                    Paragraph("EST. BUDGET", st["cover_meta_k"]),
                    Paragraph("FUNDING TARGET", st["cover_meta_k"]),
                ],
                [
                    Paragraph(_esc(venture_disp), st["cover_meta_v"]),
                    Paragraph(_esc(f"{idea.target_country}" + (f" · {loc_area}" if loc_area else "")), st["cover_meta_v"]),
                    Paragraph(_esc(_format_currency(idea, idea.estimated_budget)), st["cover_meta_v"]),
                    Paragraph(_esc(_format_currency(idea, idea.funding_requirement)), st["cover_meta_v"]),
                ],
            ],
            colWidths=[156, 152, 112, 112],
        )
        meta_table.setStyle(TableStyle([
            ("BACKGROUND", (0, 0), (-1, -1), BG_SURFACE),
            ("BOX", (0, 0), (-1, -1), 0.75, BORDER_HAIR),
            ("INNERGRID", (0, 0), (-1, -1), 0.5, BORDER_HAIR),
            ("TOPPADDING", (0, 0), (-1, 0), 10),
            ("BOTTOMPADDING", (0, 0), (-1, 0), 3),
            ("TOPPADDING", (0, 1), (-1, 1), 2),
            ("BOTTOMPADDING", (0, 1), (-1, 1), 11),
            ("LEFTPADDING", (0, 0), (-1, -1), 11),
            ("RIGHTPADDING", (0, 0), (-1, -1), 11),
            ("VALIGN", (0, 0), (-1, -1), "TOP"),
        ]))
        story.append(meta_table)
        story.append(Spacer(1, 18))

        # Elevator Pitch Callout (cobalt-matched, no off-palette purple!)
        if analysis.elevator_pitch:
            pitch_html = (
                f"<font color='#6894FF' size='6.8'><b>ELEVATOR PITCH MOAT</b></font><br/><br/>"
                f"“{_esc(analysis.elevator_pitch)}”"
            )
            story.append(_card([[Paragraph(pitch_html, st["cover_pitch"])]], bg=BG_SURFACE, border=BORDER_HAIR, left_accent=ACCENT, pad_x=16, pad_y=14, space_after=18))

        # Cover Dossier Snapshot Strip
        mp = analysis.market_potential or {}
        snap_tbl = Table(
            [
                [
                    Paragraph("TAM (UNVERIFIED AI EST.)", st["cover_meta_k"]),
                    Paragraph("GROWTH RATE", st["cover_meta_k"]),
                    Paragraph("GEMINI MODEL", st["cover_meta_k"]),
                    Paragraph("GENERATED", st["cover_meta_k"]),
                ],
                [
                    Paragraph(_esc(mp.get("tam") or "Not assessed"), st["cover_meta_v"]),
                    Paragraph(_esc(mp.get("growth_rate") or "Not assessed"), st["cover_meta_v"]),
                    Paragraph(_esc(nlp_ins.get("gemini_model") or "Local NLP"), st["cover_meta_v"]),
                    Paragraph(_esc(timezone.now().strftime("%b %d, %Y · %H:%M UTC")), st["cover_meta_v"]),
                ],
            ],
            colWidths=[142, 108, 134, 148],
        )
        snap_tbl.setStyle(TableStyle([
            ("BACKGROUND", (0, 0), (-1, -1), BG_PANEL),
            ("BOX", (0, 0), (-1, -1), 0.65, BORDER_HAIR),
            ("INNERGRID", (0, 0), (-1, -1), 0.4, BORDER_HAIR),
            ("TOPPADDING", (0, 0), (-1, 0), 9),
            ("BOTTOMPADDING", (0, 0), (-1, 0), 2),
            ("TOPPADDING", (0, 1), (-1, 1), 2),
            ("BOTTOMPADDING", (0, 1), (-1, 1), 9),
            ("LEFTPADDING", (0, 0), (-1, -1), 10),
            ("RIGHTPADDING", (0, 0), (-1, -1), 10),
            ("VALIGN", (0, 0), (-1, -1), "TOP"),
        ]))
        story.append(snap_tbl)
        story.append(Spacer(1, 20))

        # Table of Contents overview on Cover
        toc_rows = [
            [
                Paragraph("<font color='#6894FF'><b>01</b></font>&nbsp; Advisory Verdict &amp; Rubric", st["body_sm"]),
                Paragraph("<font color='#6894FF'><b>02</b></font>&nbsp; Problem &amp; Customer Fit", st["body_sm"]),
                Paragraph("<font color='#6894FF'><b>03</b></font>&nbsp; Market Sizing &amp; SWOT", st["body_sm"]),
                Paragraph("<font color='#6894FF'><b>04</b></font>&nbsp; Financials &amp; MVP", st["body_sm"]),
            ],
            [
                Paragraph("<font color='#6894FF'><b>05</b></font>&nbsp; 12-Month Roadmap &amp; GTM", st["body_sm"]),
                Paragraph("<font color='#6894FF'><b>06</b></font>&nbsp; Risks &amp; Tech Stack", st["body_sm"]),
                Paragraph("<font color='#6894FF'><b>07</b></font>&nbsp; Pitch, Brand &amp; Pivot", st["body_sm"]),
                Paragraph("<font color='#6894FF'><b>08</b></font>&nbsp; NLP Engine Diagnostics", st["body_sm"]),
            ],
        ]
        toc = Table(toc_rows, colWidths=[CONTENT_W / 4.0] * 4)
        toc.setStyle(TableStyle([
            ("BACKGROUND", (0, 0), (-1, -1), BG_PANEL),
            ("LINEABOVE", (0, 0), (-1, 0), 0.7, BORDER_HAIR),
            ("LINEBELOW", (0, -1), (-1, -1), 0.7, BORDER_HAIR),
            ("TOPPADDING", (0, 0), (-1, -1), 7),
            ("BOTTOMPADDING", (0, 0), (-1, -1), 7),
            ("LEFTPADDING", (0, 0), (-1, -1), 8),
            ("RIGHTPADDING", (0, 0), (-1, -1), 6),
        ]))
        story.append(toc)

        story.append(Spacer(1, 14))
        story.append(Paragraph(
            "Note: The <b>Input Clarity Score (NLP)</b> measures text clarity and structural fit across 6 local engines. "
            "It is separate from the <b>Strategic Verdict</b>, which evaluates market risk, differentiation, and capital feasibility.",
            ParagraphStyle("CovDisc", parent=st["body_sm"], textColor=TEXT_MUTED, fontSize=6.8, leading=10),
        ))

        story.append(PageBreak())

        # ======================================================================
        # CHAPTER 01: ADVISORY VERDICT & CRITICAL INVESTOR RUBRIC
        # ======================================================================
        ch1_items = [
            _chapter_header("01", "Advisory Verdict", "Executive Verdict & Critical Rubric", st, badge_text=v_label, badge_color=v_fg.hexval().replace("0x", "#")),
            Spacer(1, 7),
        ]

        if exec_data:
            verdict_card_html = (
                f"<font color='{v_fg.hexval().replace('0x', '#')}' size='7.2'><b>VERDICT: {_esc(v_label)}</b></font><br/>"
                f"<font color='#F4F7FF' size='9.5'><b>{_esc(exec_data.get('headline', ''))}</b></font><br/>"
                f"<font color='#A9B5CE' size='7.8'>{_esc(exec_data.get('summary', ''))}</font>"
            )
            ch1_items.append(_card([[Paragraph(verdict_card_html, st["body"])]], bg=v_bg, border=v_bd, left_accent=v_fg, pad_x=12, pad_y=10, space_after=6))

            if verdict_rules.get("triggered_rules"):
                ov_title = (
                    f"VERDICT RULE OVERRIDE ({verdict_rules.get('raw_model_verdict')} → {verdict_rules.get('final_verdict')})"
                    if verdict_rules.get("overridden")
                    else "DETERMINISTIC RULES CHECKED"
                )
                r_html = f"<font color='#FBBF24' size='6.6'><b>{_esc(ov_title)}</b></font><br/>{_bullet_html(verdict_rules['triggered_rules'], '#FBBF24')}"
                ch1_items.append(_card([[Paragraph(r_html, st["body_sm"])]], bg=AMBER_BG, border=AMBER_BORDER, left_accent=AMBER, pad_x=10, pad_y=7, space_after=6))

            if exec_data.get("failure_reasons"):
                fail_html = (
                    "<font color='#FB7185' size='6.8'><b>STRONGEST REASONS FOR FAILURE (LISTED FIRST)</b></font><br/>"
                    + _bullet_html(exec_data["failure_reasons"], "#FB7185")
                )
                ch1_items.append(_card([[Paragraph(fail_html, st["body_bright"])]], bg=ROSE_BG, border=ROSE_BORDER, left_accent=ROSE, pad_x=11, pad_y=8, space_after=6))

            col_w = (CONTENT_W - 8) / 2.0
            factors_html = "<font color='#6894FF' size='6.6'><b>KEY VERDICT FACTORS</b></font><br/>" + _bullet_html(exec_data.get("top_reasons", []), "#6894FF")
            actions_html = "<font color='#34D399' size='6.6'><b>IMMEDIATE DE-RISKING ACTIONS</b></font><br/>" + _bullet_html(exec_data.get("immediate_actions", []), "#34D399")
            pair_tbl = Table(
                [[
                    _card([[Paragraph(factors_html, st["body_sm"])]], col_widths=[col_w], bg=BG_PANEL, border=BORDER_HAIR, left_accent=ACCENT, pad_x=10, pad_y=8, space_after=0),
                    "",
                    _card([[Paragraph(actions_html, st["body_sm"])]], col_widths=[col_w], bg=BG_PANEL, border=BORDER_HAIR, left_accent=EMERALD, pad_x=10, pad_y=8, space_after=0),
                ]],
                colWidths=[col_w, 8, col_w],
            )
            pair_tbl.setStyle(TableStyle([
                ("VALIGN", (0, 0), (-1, -1), "TOP"),
                ("LEFTPADDING", (0, 0), (-1, -1), 0),
                ("RIGHTPADDING", (0, 0), (-1, -1), 0),
                ("TOPPADDING", (0, 0), (-1, -1), 0),
                ("BOTTOMPADDING", (0, 0), (-1, -1), 0),
            ]))
            ch1_items.append(pair_tbl)
            ch1_items.append(Spacer(1, 6))

            # 5-Dimension Critical Investor Rubric Grid
            rubric = s.get("rubric") or {}
            if rubric:
                r_rows = [[
                    Paragraph("RUBRIC DIMENSION", st["tbl_head"]),
                    Paragraph("RATING", st["tbl_head"]),
                    Paragraph("EVIDENCE-BASED RATIONALE", st["tbl_head"]),
                ]]
                for key, label in (
                    ("competition", "Competition"),
                    ("differentiation", "Differentiation"),
                    ("demand_evidence", "Demand Evidence"),
                    ("switching_reason", "Switching Reason"),
                    ("budget_feasibility", "Budget Feasibility"),
                ):
                    item = rubric.get(key) or {}
                    rating = item.get("rating", "N/A")
                    fg_hex, r_txt = _rubric_color(rating)
                    r_rows.append([
                        Paragraph(f"<b><font color='#F4F7FF'>{label}</font></b>", st["body_sm"]),
                        Paragraph(f"<font color='{fg_hex}' size='6.8'><b>{_esc(r_txt)}</b></font>", st["body_sm"]),
                        Paragraph(_esc(item.get("reason", "N/A")), st["body_sm"]),
                    ])
                r_tbl = Table(r_rows, colWidths=[106, 86, CONTENT_W - 192])
                r_tbl.setStyle(TableStyle([
                    ("BACKGROUND", (0, 0), (-1, 0), BG_SURFACE_2),
                    ("BACKGROUND", (0, 1), (-1, -1), BG_PANEL),
                    ("BOX", (0, 0), (-1, -1), 0.65, BORDER_HAIR),
                    ("LINEBELOW", (0, 0), (-1, -1), 0.45, BORDER_HAIR),
                    ("TOPPADDING", (0, 0), (-1, -1), 5.5),
                    ("BOTTOMPADDING", (0, 0), (-1, -1), 5.5),
                    ("LEFTPADDING", (0, 0), (-1, -1), 8),
                    ("RIGHTPADDING", (0, 0), (-1, -1), 8),
                    ("VALIGN", (0, 0), (-1, -1), "TOP"),
                ]))
                ch1_items.append(r_tbl)
                ch1_items.append(Spacer(1, 5))

            ev_note = exec_data.get("confidence_note", "")
            fp_note = "Applied to fit/team assessment" if nlp_ins.get("founder_profile_applied") else "Not provided in profile"
            meta_line = f"<b><font color='#F4F7FF'>Evidence Note:</font></b> {_esc(ev_note)}" if ev_note else ""
            meta_line += f"<br/><b><font color='#9BB8FF'>Founder Background:</font></b> {fp_note}"
            if g_status == "grounded" and g_sources:
                src_list = " · ".join(_esc(src.get("title", src.get("uri", "")))[:45] for src in g_sources[:4])
                meta_line += f"<br/><b><font color='#34D399'>Google Search Grounding:</font></b> Verified sources: {src_list}"
            elif g_status in ("failed", "cooldown"):
                meta_line += f"<br/><b><font color='#FBBF24'>Grounding Status:</font></b> {_esc(grounding_short)}"
            else:
                meta_line += "<br/><b><font color='#9BB8FF'>Grounding Status:</font></b> Model knowledge + local 6-engine NLP (Search disabled to conserve API quota)."
            ch1_items.append(_card([[Paragraph(meta_line, st["body_sm"])]], bg=BG_SURFACE, border=BORDER_HAIR, pad_x=10, pad_y=7, space_after=8))
        else:
            if nlp_ins.get("gemini_error"):
                ch1_items.append(_card(
                    [[Paragraph(f"<font color='#FBBF24' size='6.8'><b>GEMINI ENRICHMENT UNAVAILABLE</b></font><br/>{_esc(nlp_ins['gemini_error'])}", st["body_sm"])]],
                    bg=AMBER_BG, border=AMBER_BORDER, left_accent=AMBER, pad_x=10, pad_y=8, space_after=6,
                ))
            ch1_items.append(_card([[Paragraph(_md_to_html(analysis.validation_summary), st["body"])]], bg=BG_PANEL, border=BORDER_HAIR, left_accent=ACCENT, pad_x=11, pad_y=9, space_after=8))

        story.append(KeepTogether(ch1_items))

        # ======================================================================
        # CHAPTER 02: PROBLEM & CUSTOMER FIT
        # ======================================================================
        pf = s.get("problem_fit") or {}
        aud = s.get("audience") or {}
        half_w = (CONTENT_W - 8) / 2.0

        if pf:
            p_html = (
                "<font color='#6894FF' size='6.8'><b>PROBLEM-SOLUTION FIT</b></font><br/>"
                f"<font color='#A9B5CE'>{_esc(pf.get('summary', ''))}</font><br/><br/>"
                "<font color='#9BB8FF' size='6.4'><b>CORE VALUE PROPOSITION</b></font><br/>"
                f"<font color='#F4F7FF'>{_esc(pf.get('value_prop', ''))}</font><br/><br/>"
                "<font color='#6894FF' size='6.4'><b>KEY PAIN POINTS</b></font><br/>"
                + _bullet_html(pf.get("pain_points", []), "#6894FF")
            )
        else:
            p_html = "<font color='#6894FF' size='6.8'><b>PROBLEM SCOPE</b></font><br/>" + _md_to_html(analysis.problem_analysis)

        if aud:
            a_html = (
                "<font color='#6894FF' size='6.8'><b>TARGET CUSTOMER PERSONA</b></font><br/>"
                f"<font color='#F4F7FF'>{_esc(aud.get('primary_persona', ''))}</font><br/><br/>"
                "<font color='#9BB8FF' size='6.4'><b>BUYER SEGMENTS</b></font><br/>"
                + _bullet_html(aud.get("buyer_segments", []), "#9BB8FF")
                + "<br/><br/><font color='#34D399' size='6.4'><b>INITIAL ACQUISITION CHANNELS</b></font><br/>"
                + _bullet_html(aud.get("acquisition_channels", []), "#34D399")
                + f"<br/><br/><b><font color='#F4F7FF'>Willingness to Pay:</font></b> {_esc(aud.get('willingness_to_pay', 'N/A'))}"
            )
        else:
            a_html = "<font color='#6894FF' size='6.8'><b>AUDIENCE PROFILES</b></font><br/>" + _md_to_html(analysis.audience_analysis)

        ch2_tbl = Table(
            [[
                _card([[Paragraph(p_html, st["body_sm"])]], col_widths=[half_w], bg=BG_PANEL, border=BORDER_HAIR, left_accent=ACCENT, pad_x=10, pad_y=9, space_after=0),
                "",
                _card([[Paragraph(a_html, st["body_sm"])]], col_widths=[half_w], bg=BG_PANEL, border=BORDER_HAIR, left_accent=ACCENT_BRIGHT, pad_x=10, pad_y=9, space_after=0),
            ]],
            colWidths=[half_w, 8, half_w],
        )
        ch2_tbl.setStyle(TableStyle([
            ("VALIGN", (0, 0), (-1, -1), "TOP"),
            ("LEFTPADDING", (0, 0), (-1, -1), 0),
            ("RIGHTPADDING", (0, 0), (-1, -1), 0),
            ("TOPPADDING", (0, 0), (-1, -1), 0),
            ("BOTTOMPADDING", (0, 0), (-1, -1), 0),
        ]))
        story.append(KeepTogether([
            _chapter_header("02", "Problem & Buyers", "Core Problem & Customer Fit", st),
            Spacer(1, 7),
            ch2_tbl,
            Spacer(1, 8),
        ]))

        # ======================================================================
        # CHAPTER 03: MARKET SIZING, SWOT MATRIX & COMPETITION
        # ======================================================================
        bars = compute_tam_sam_som_bars(mp)
        tam_rows = []
        if bars["proportional"]:
            tam_rows = [
                [DarkMetricBar("TAM  ·  Total Addressable Market", f"{mp.get('tam', 'N/A')}  ({bars['tam_pct_label']})", bars["tam_ratio"], ACCENT, width=CONTENT_W - 22)],
                [DarkMetricBar("SAM  ·  Serviceable Addressable Market", f"{mp.get('sam', 'N/A')}  ({bars['sam_pct_label']})", bars["sam_ratio"], ACCENT_BRIGHT, width=CONTENT_W - 22)],
                [DarkMetricBar("SOM  ·  Serviceable Obtainable Market", f"{mp.get('som', 'N/A')}  ({bars['som_pct_label']})", bars["som_ratio"], EMERALD, width=CONTENT_W - 22)],
            ]
        else:
            tam_rows = [
                [Paragraph(
                    f"<b><font color='#F4F7FF'>TAM:</font></b> {_esc(mp.get('tam') or 'Not assessed')} &nbsp;|&nbsp; "
                    f"<b><font color='#F4F7FF'>SAM:</font></b> {_esc(mp.get('sam') or 'Not assessed')} &nbsp;|&nbsp; "
                    f"<b><font color='#F4F7FF'>SOM:</font></b> {_esc(mp.get('som') or 'Not assessed')} "
                    f"<font color='#73809C'>({_esc(bars['tam_pct_label'])})</font>",
                    st["body_sm"],
                )]
            ]
        tam_rows.append([Paragraph(
            f"<b><font color='#F4F7FF'>Growth Rate (CAGR):</font></b> <font color='#34D399'>{_esc(mp.get('growth_rate') or 'Not assessed')}</font>"
            + (f" &nbsp;|&nbsp; <b><font color='#F4F7FF'>Segments:</font></b> {_esc(', '.join(mp.get('segmentation', [])))}" if mp.get("segmentation") else "")
            + f"<br/><br/>{_md_to_html(mp.get('narrative', ''))}",
            st["body_sm"],
        )])
        tam_card = _card(tam_rows, bg=BG_PANEL, border=BORDER_HAIR, pad_x=11, pad_y=7, space_after=7)
        story.append(KeepTogether([
            _chapter_header("03", "Market & Strategy", "Market Sizing, SWOT & Competition", st, badge_text="UNVERIFIED AI EST.", badge_color="#FBBF24"),
            Spacer(1, 7),
            tam_card,
        ]))

        # Dark 2x2 SWOT Matrix (matches midnight obsidian theme!)
        swot = analysis.swot_analysis or {}
        swot_w = (CONTENT_W - 8) / 2.0
        s_box = _card([[Paragraph("<font color='#34D399' size='6.8'><b>STRENGTHS  ·  INTERNAL</b></font><br/>" + _bullet_html(swot.get("strengths", []), "#34D399"), st["body_sm"])]], col_widths=[swot_w], bg=EMERALD_BG, border=EMERALD_BORDER, left_accent=EMERALD, pad_x=10, pad_y=8, space_after=0)
        w_box = _card([[Paragraph("<font color='#FBBF24' size='6.8'><b>WEAKNESSES  ·  INTERNAL</b></font><br/>" + _bullet_html(swot.get("weaknesses", []), "#FBBF24"), st["body_sm"])]], col_widths=[swot_w], bg=AMBER_BG, border=AMBER_BORDER, left_accent=AMBER, pad_x=10, pad_y=8, space_after=0)
        o_box = _card([[Paragraph("<font color='#6894FF' size='6.8'><b>OPPORTUNITIES  ·  EXTERNAL</b></font><br/>" + _bullet_html(swot.get("opportunities", []), "#6894FF"), st["body_sm"])]], col_widths=[swot_w], bg=COBALT_BG, border=COBALT_BORDER, left_accent=ACCENT, pad_x=10, pad_y=8, space_after=0)
        t_box = _card([[Paragraph("<font color='#FB7185' size='6.8'><b>THREATS  ·  EXTERNAL</b></font><br/>" + _bullet_html(swot.get("threats", []), "#FB7185"), st["body_sm"])]], col_widths=[swot_w], bg=ROSE_BG, border=ROSE_BORDER, left_accent=ROSE, pad_x=10, pad_y=8, space_after=0)
        swot_grid = Table(
            [[s_box, "", w_box], ["", "", ""], [o_box, "", t_box]],
            colWidths=[swot_w, 8, swot_w],
            rowHeights=[None, 6, None],
        )
        swot_grid.setStyle(TableStyle([
            ("VALIGN", (0, 0), (-1, -1), "TOP"),
            ("LEFTPADDING", (0, 0), (-1, -1), 0),
            ("RIGHTPADDING", (0, 0), (-1, -1), 0),
            ("TOPPADDING", (0, 0), (-1, -1), 0),
            ("BOTTOMPADDING", (0, 0), (-1, -1), 0),
        ]))
        story.append(KeepTogether([
            Paragraph("STRATEGIC 2×2 SWOT MATRIX", st["label"]),
            Spacer(1, 2),
            swot_grid,
            Spacer(1, 8),
        ]))

        # 4-Column Competitor Differentiation Grid
        comp_rows = [[
            Paragraph("COMPETITOR", st["tbl_head"]),
            Paragraph("KEY STRENGTH", st["tbl_head"]),
            Paragraph("CORE WEAKNESS", st["tbl_head"]),
            Paragraph("OUR DIFFERENTIATION", st["tbl_head"]),
        ]]
        for c_item in (analysis.competitor_analysis or []):
            if not isinstance(c_item, dict):
                continue
            comp_rows.append([
                Paragraph(f"<b><font color='#F4F7FF'>{_esc(c_item.get('name', 'N/A'))}</font></b>", st["body_sm"]),
                Paragraph(_esc(c_item.get("strength", "N/A")), st["body_sm"]),
                Paragraph(_esc(c_item.get("weakness", "N/A")), st["body_sm"]),
                Paragraph(_esc(c_item.get("differentiation", "N/A")), st["body_sm"]),
            ])
        if len(comp_rows) > 1:
            comp_tbl = Table(comp_rows, colWidths=[104, 120, 146, CONTENT_W - 370])
            comp_tbl.setStyle(TableStyle([
                ("BACKGROUND", (0, 0), (-1, 0), BG_SURFACE_2),
                ("BACKGROUND", (0, 1), (-1, -1), BG_PANEL),
                ("BOX", (0, 0), (-1, -1), 0.65, BORDER_HAIR),
                ("LINEBELOW", (0, 0), (-1, -1), 0.45, BORDER_HAIR),
                ("TOPPADDING", (0, 0), (-1, -1), 6),
                ("BOTTOMPADDING", (0, 0), (-1, -1), 6),
                ("LEFTPADDING", (0, 0), (-1, -1), 7),
                ("RIGHTPADDING", (0, 0), (-1, -1), 7),
                ("VALIGN", (0, 0), (-1, -1), "TOP"),
            ]))
            story.append(KeepTogether([
                Paragraph("COMPETITOR DIFFERENTIATION GRID", st["label"]),
                Spacer(1, 2),
                comp_tbl,
                Spacer(1, 8),
            ]))

        # ======================================================================
        # CHAPTER 04: FINANCIALS, UNIT ECONOMICS & MVP BLUEPRINT
        # ======================================================================
        rev = s.get("revenue") or {}
        inv = s.get("investment") or {}
        if rev:
            tiers_html = _bullet_html(rev.get("pricing_tiers", []), "#6894FF")
            rev_html = (
                f"<font color='#6894FF' size='6.8'><b>REVENUE MODEL</b></font><br/>"
                f"<font color='#F4F7FF' size='8.4'><b>{_esc(rev.get('model_type', ''))}</b></font><br/><br/>"
                f"<font color='#9BB8FF' size='6.4'><b>PRICING TIERS</b></font><br/>{tiers_html}<br/><br/>"
                f"<b><font color='#F4F7FF'>Unit Economics:</font></b> {_esc(rev.get('unit_economics', ''))}<br/>"
                f"<b><font color='#F4F7FF'>Margins:</font></b> {_esc(rev.get('margin_note', ''))}"
            )
        else:
            rev_html = "<font color='#6894FF' size='6.8'><b>REVENUE MODEL</b></font><br/>" + _md_to_html(analysis.revenue_model)

        if inv:
            inv_content = [
                [Paragraph(
                    f"<font color='#6894FF' size='6.8'><b>CAPITAL PLAN &amp; ALLOCATION</b></font><br/>"
                    f"<b><font color='#F4F7FF'>Year 1 Target:</font></b> {_esc(inv.get('year1_target', 'N/A'))}<br/>"
                    f"<b><font color='#34D399'>Year 3 Target:</font></b> {_esc(inv.get('year3_target', 'N/A'))}<br/>"
                    f"<b><font color='#F4F7FF'>Runway:</font></b> {_esc(inv.get('runway_note', 'N/A'))}",
                    st["body_sm"],
                )]
            ]
            for alloc in inv.get("allocations", []):
                pct = max(1, min(100, int(alloc.get("percent") or 0)))
                inv_content.append([
                    DarkMetricBar(
                        str(alloc.get("category", "Other")),
                        f"{pct}%",
                        pct / 100.0,
                        ACCENT,
                        width=half_w - 22,
                        note=str(alloc.get("amount_note", "")),
                    )
                ])
            inv_card = _card(inv_content, col_widths=[half_w], bg=BG_PANEL, border=BORDER_HAIR, left_accent=EMERALD, pad_x=10, pad_y=6, space_after=0)
        else:
            inv_card = _card([[Paragraph("<font color='#6894FF' size='6.8'><b>CAPITAL ALLOCATION</b></font><br/>" + _md_to_html(analysis.investment_requirement), st["body_sm"])]], col_widths=[half_w], bg=BG_PANEL, border=BORDER_HAIR, left_accent=EMERALD, pad_x=10, pad_y=8, space_after=0)

        ch4_pair = Table(
            [[
                _card([[Paragraph(rev_html, st["body_sm"])]], col_widths=[half_w], bg=BG_PANEL, border=BORDER_HAIR, left_accent=ACCENT, pad_x=10, pad_y=8, space_after=0),
                "",
                inv_card,
            ]],
            colWidths=[half_w, 8, half_w],
        )
        ch4_pair.setStyle(TableStyle([
            ("VALIGN", (0, 0), (-1, -1), "TOP"),
            ("LEFTPADDING", (0, 0), (-1, -1), 0),
            ("RIGHTPADDING", (0, 0), (-1, -1), 0),
            ("TOPPADDING", (0, 0), (-1, -1), 0),
            ("BOTTOMPADDING", (0, 0), (-1, -1), 0),
        ]))
        story.append(KeepTogether([
            _chapter_header("04", "Operations & Financials", "Revenue Model, Capital & MVP Blueprint", st),
            Spacer(1, 7),
            ch4_pair,
            Spacer(1, 6),
        ]))

        mvp_steps = s.get("mvp_steps") or []
        if mvp_steps:
            step_rows = []
            for stp in mvp_steps:
                step_rows.append([
                    Paragraph(f"<font color='#6894FF'><b>STEP 0{_esc(stp.get('step', ''))}</b></font>", st["tbl_head"]),
                    Paragraph(f"<b><font color='#F4F7FF'>{_esc(stp.get('title', ''))}</font></b><br/>{_esc(stp.get('detail', ''))}", st["body_sm"]),
                    Paragraph(f"<font color='#9BB8FF'><b>~{_esc(stp.get('est_weeks', '?'))}w</b></font>", ParagraphStyle("MW", parent=st["body_sm"], alignment=2)),
                ])
            mvp_tbl = Table(step_rows, colWidths=[56, CONTENT_W - 102, 46])
            mvp_tbl.setStyle(TableStyle([
                ("BACKGROUND", (0, 0), (-1, -1), BG_PANEL),
                ("BOX", (0, 0), (-1, -1), 0.65, BORDER_HAIR),
                ("LINEBELOW", (0, 0), (-1, -1), 0.45, BORDER_HAIR),
                ("TOPPADDING", (0, 0), (-1, -1), 6),
                ("BOTTOMPADDING", (0, 0), (-1, -1), 6),
                ("LEFTPADDING", (0, 0), (-1, -1), 8),
                ("RIGHTPADDING", (0, 0), (-1, -1), 8),
                ("VALIGN", (0, 0), (-1, -1), "TOP"),
            ]))
            story.append(KeepTogether([
                Paragraph("MVP EXECUTION BLUEPRINT", st["label"]),
                Spacer(1, 2),
                mvp_tbl,
                Spacer(1, 8),
            ]))
        elif analysis.mvp_suggestions:
            story.append(_card([[Paragraph("<font color='#6894FF' size='6.8'><b>MVP EXECUTION BLUEPRINT</b></font><br/>" + _md_to_html(analysis.mvp_suggestions), st["body_sm"])]], bg=BG_PANEL, border=BORDER_HAIR, pad_x=10, pad_y=8, space_after=8))

        # ======================================================================
        # CHAPTER 05: 12-MONTH ROADMAP (2×2 GRID — NO ORPHAN PHASE 4!) & GTM
        # ======================================================================
        phases = [p for p in (analysis.growth_roadmap or []) if isinstance(p, dict)]
        phase_cards = []
        for idx, ph in enumerate(phases, start=1):
            p_html = (
                f"<font color='#6894FF' size='6.5'><b>PHASE 0{idx}</b></font><br/>"
                f"<font color='#F4F7FF' size='8.4'><b>{_esc(ph.get('phase', 'Milestone'))}</b></font><br/>"
                + _bullet_html(ph.get("milestones", []), "#9BB8FF")
            )
            phase_cards.append(_card([[Paragraph(p_html, st["body_sm"])]], col_widths=[half_w], bg=BG_PANEL, border=BORDER_HAIR, left_accent=ACCENT if idx % 2 else ACCENT_BRIGHT, pad_x=10, pad_y=8, space_after=0))

        roadmap_rows = []
        for i in range(0, len(phase_cards), 2):
            left_c = phase_cards[i]
            right_c = phase_cards[i + 1] if (i + 1) < len(phase_cards) else ""
            roadmap_rows.append([left_c, "", right_c])
            if i + 2 < len(phase_cards):
                roadmap_rows.append(["", "", ""])

        rm_elems = [_chapter_header("05", "Execution Timeline", "12-Month Roadmap & Go-To-Market", st), Spacer(1, 7)]
        if roadmap_rows:
            row_heights = [None if r % 2 == 0 else 6 for r in range(len(roadmap_rows))]
            rm_tbl = Table(roadmap_rows, colWidths=[half_w, 8, half_w], rowHeights=row_heights)
            rm_tbl.setStyle(TableStyle([
                ("VALIGN", (0, 0), (-1, -1), "TOP"),
                ("LEFTPADDING", (0, 0), (-1, -1), 0),
                ("RIGHTPADDING", (0, 0), (-1, -1), 0),
                ("TOPPADDING", (0, 0), (-1, -1), 0),
                ("BOTTOMPADDING", (0, 0), (-1, -1), 0),
            ]))
            rm_elems.append(rm_tbl)
            rm_elems.append(Spacer(1, 6))

        mkt = s.get("marketing") or {}
        if mkt:
            gtm_html = (
                "<font color='#6894FF' size='6.8'><b>GO-TO-MARKET STRATEGY &amp; KPIs</b></font><br/>"
                f"<font color='#F4F7FF'><b>Launch Hook:</b> {_esc(mkt.get('launch_hook', ''))}</font><br/>"
                f"<b><font color='#9BB8FF'>Channels:</font></b> {_esc(', '.join(mkt.get('channels', [])))}<br/>"
                f"<b><font color='#9BB8FF'>SEO Keywords:</font></b> {_esc(', '.join(mkt.get('seo_keywords', [])))}<br/>"
                f"<b><font color='#34D399'>KPIs:</font></b> {_esc('  ·  '.join(mkt.get('kpis', [])))}"
            )
        else:
            gtm_html = "<font color='#6894FF' size='6.8'><b>GO-TO-MARKET STRATEGY</b></font><br/>" + _md_to_html(analysis.marketing_strategies)
        rm_elems.append(_card([[Paragraph(gtm_html, st["body_sm"])]], bg=BG_SURFACE, border=BORDER_HAIR, left_accent=ACCENT, pad_x=10, pad_y=8, space_after=8))
        story.append(KeepTogether(rm_elems))

        # ======================================================================
        # CHAPTER 06: RISKS, COMPLIANCE & TECH ARCHITECTURE
        # ======================================================================
        rk = s.get("risks") or {}
        ch6_items = [
            _chapter_header("06", "Compliance & Stack", "Risk Assessment & Technology Architecture", st, badge_text="REGULATIONS: AI EST.", badge_color="#FBBF24"),
            Spacer(1, 7),
        ]
        if rk:
            r_score = int(rk.get("risk_score_out_of_10") or 0)
            rs_col = ROSE if r_score >= 7 else (AMBER if r_score >= 5 else EMERALD)
            r_head_html = (
                f"<font color='{rs_col.hexval().replace('0x', '#')}' size='9'><b>RISK SCORE: {r_score} / 10</b></font>"
                f" &nbsp;&nbsp;|&nbsp;&nbsp; <b><font color='#F4F7FF'>Regulations to Verify:</font></b> "
                f"{_esc(', '.join(rk.get('regulations', [])))}"
            )
            ch6_items.append(_card([[Paragraph(r_head_html, st["body_sm"])]], bg=BG_SURFACE, border=BORDER_HAIR, left_accent=rs_col, pad_x=10, pad_y=7, space_after=5))

            r_rows = []
            for item in rk.get("items", []):
                sev = str(item.get("severity", "MEDIUM")).upper()
                sev_col = _severity_color(sev)
                r_rows.append([
                    Paragraph(f"<font color='{sev_col.hexval().replace('0x', '#')}'><b>{_esc(sev)}</b></font>", st["tbl_head"]),
                    Paragraph(
                        f"<b><font color='#F4F7FF'>{_esc(item.get('risk', ''))}</font></b><br/>"
                        f"<font color='#A9B5CE'>→ {_esc(item.get('mitigation', ''))}</font>",
                        st["body_sm"],
                    ),
                ])
            if r_rows:
                rt = Table(r_rows, colWidths=[56, CONTENT_W - 56])
                rt.setStyle(TableStyle([
                    ("BACKGROUND", (0, 0), (-1, -1), BG_PANEL),
                    ("BOX", (0, 0), (-1, -1), 0.65, BORDER_HAIR),
                    ("LINEBELOW", (0, 0), (-1, -1), 0.45, BORDER_HAIR),
                    ("TOPPADDING", (0, 0), (-1, -1), 6),
                    ("BOTTOMPADDING", (0, 0), (-1, -1), 6),
                    ("LEFTPADDING", (0, 0), (-1, -1), 8),
                    ("RIGHTPADDING", (0, 0), (-1, -1), 8),
                    ("VALIGN", (0, 0), (-1, -1), "TOP"),
                ]))
                ch6_items.append(rt)
                ch6_items.append(Spacer(1, 6))
        else:
            ch6_items.append(_card([[Paragraph(_md_to_html(analysis.risks_challenges), st["body_sm"])]], bg=BG_PANEL, border=BORDER_HAIR, left_accent=AMBER, pad_x=10, pad_y=8, space_after=6))

        tech_rows = []
        for cat, items in (analysis.tech_stack or {}).items():
            if not items:
                continue
            joined = ", ".join(str(i) for i in items) if isinstance(items, (list, tuple)) else str(items)
            if not joined.strip():
                continue
            tech_rows.append([
                Paragraph(f"<font color='#6894FF'><b>{_esc(cat.upper())}</b></font>", st["tbl_head"]),
                Paragraph(_esc(joined), st["body_sm"]),
            ])
        if tech_rows:
            tt = Table(tech_rows, colWidths=[106, CONTENT_W - 106])
            tt.setStyle(TableStyle([
                ("BACKGROUND", (0, 0), (-1, -1), BG_PANEL),
                ("BOX", (0, 0), (-1, -1), 0.65, BORDER_HAIR),
                ("LINEBELOW", (0, 0), (-1, -1), 0.45, BORDER_HAIR),
                ("TOPPADDING", (0, 0), (-1, -1), 5.5),
                ("BOTTOMPADDING", (0, 0), (-1, -1), 5.5),
                ("LEFTPADDING", (0, 0), (-1, -1), 8),
                ("RIGHTPADDING", (0, 0), (-1, -1), 8),
                ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
            ]))
            ch6_items.append(Paragraph("RECOMMENDED TECHNOLOGY ARCHITECTURE", st["label"]))
            ch6_items.append(Spacer(1, 2))
            ch6_items.append(tt)
            ch6_items.append(Spacer(1, 8))
        story.append(KeepTogether(ch6_items))

        # ======================================================================
        # CHAPTER 07: INVESTOR ALIGNMENT, BRAND CONCEPT LAB & PIVOT GUIDE
        # ======================================================================
        pg = s.get("pitching") or {}
        ch7_items = [
            _chapter_header("07", "Fundraising & Brand", "Investor Alignment, Brand Lab & Pivot Guide", st, badge_text="INVESTORS: AI EST.", badge_color="#FBBF24"),
            Spacer(1, 4),
            _card([[Paragraph("<font color='#6894FF' size='6.6'><b>VC INVESTOR PITCH CASE</b></font><br/>" + _md_to_html(analysis.investor_pitch), st["body_sm"])]], bg=BG_PANEL, border=BORDER_HAIR, left_accent=ACCENT, pad_x=10, pad_y=5, space_after=4),
        ]

        if pg:
            inv_lines = [
                f"<b><font color='#F4F7FF'>{_esc(i.get('name', ''))}</font></b> "
                f"<font color='#9BB8FF'>({_esc(i.get('stage', ''))})</font> — {_esc(i.get('focus', ''))}"
                for i in pg.get("target_investors", [])
            ]
            deck_lines = [f"<font color='#6894FF'><b>{idx}.</b></font> {_esc(sl)}" for idx, sl in enumerate(pg.get("deck_outline", []), 1)]
            left_pg = (
                "<font color='#6894FF' size='6.5'><b>PITCHING GUIDE &amp; TARGET INVESTORS</b></font><br/>"
                f"<b><font color='#F4F7FF'>Ask:</font></b> {_esc(pg.get('ask_summary', ''))}<br/><br/>"
                + "<br/>".join(inv_lines)
            )
            right_pg = "<font color='#9BB8FF' size='6.5'><b>SUGGESTED DECK OUTLINE</b></font><br/>" + "<br/>".join(deck_lines)
            pg_pair = Table(
                [[
                    _card([[Paragraph(left_pg, st["body_sm"])]], col_widths=[half_w], bg=BG_PANEL, border=BORDER_HAIR, pad_x=9, pad_y=5, space_after=0),
                    "",
                    _card([[Paragraph(right_pg, st["body_sm"])]], col_widths=[half_w], bg=BG_PANEL, border=BORDER_HAIR, pad_x=9, pad_y=5, space_after=0),
                ]],
                colWidths=[half_w, 8, half_w],
            )
            pg_pair.setStyle(TableStyle([
                ("VALIGN", (0, 0), (-1, -1), "TOP"),
                ("LEFTPADDING", (0, 0), (-1, -1), 0),
                ("RIGHTPADDING", (0, 0), (-1, -1), 0),
                ("TOPPADDING", (0, 0), (-1, -1), 0),
                ("BOTTOMPADDING", (0, 0), (-1, -1), 0),
            ]))
            ch7_items.append(pg_pair)
            ch7_items.append(Spacer(1, 4))
        elif analysis.pitching_guide:
            ch7_items.append(_card([[Paragraph(_md_to_html(analysis.pitching_guide), st["body_sm"])]], bg=BG_PANEL, border=BORDER_HAIR, pad_x=9, pad_y=5, space_after=4))

        mods = s.get("modification_suggestions") or []
        fscope = s.get("future_scope") or []
        piv_html = (
            "<font color='#FBBF24' size='6.5'><b>PIVOT &amp; DIFFERENTIATION GUIDE</b></font><br/>"
            + (_bullet_html(mods, "#FBBF24") if mods else _md_to_html(analysis.modification_suggestions))
        )
        hor_html = (
            "<font color='#34D399' size='6.5'><b>LONG-TERM SCALING VISION</b></font><br/>"
            + (_bullet_html(fscope, "#34D399") if fscope else _md_to_html(analysis.future_scope))
        )
        ph_pair = Table(
            [[
                _card([[Paragraph(piv_html, st["body_sm"])]], col_widths=[half_w], bg=BG_PANEL, border=BORDER_HAIR, left_accent=AMBER, pad_x=9, pad_y=5, space_after=0),
                "",
                _card([[Paragraph(hor_html, st["body_sm"])]], col_widths=[half_w], bg=BG_PANEL, border=BORDER_HAIR, left_accent=EMERALD, pad_x=9, pad_y=5, space_after=0),
            ]],
            colWidths=[half_w, 8, half_w],
        )
        ph_pair.setStyle(TableStyle([
            ("VALIGN", (0, 0), (-1, -1), "TOP"),
            ("LEFTPADDING", (0, 0), (-1, -1), 0),
            ("RIGHTPADDING", (0, 0), (-1, -1), 0),
            ("TOPPADDING", (0, 0), (-1, -1), 0),
            ("BOTTOMPADDING", (0, 0), (-1, -1), 0),
        ]))
        ch7_items.append(ph_pair)

        b_names = [str(n) for n in (analysis.business_names or []) if n]
        b_tags = [str(t) for t in (analysis.taglines or []) if t]
        if b_names or b_tags:
            ch7_items.append(Spacer(1, 4))
            brand_html = "<font color='#6894FF' size='6.5'><b>BRAND CONCEPT LAB  (NAMES &amp; TAGLINES)</b></font><br/>"
            if b_names:
                brand_html += f"<b><font color='#F4F7FF'>Names:</font></b> {_esc('  ·  '.join(b_names))}<br/>"
            if b_tags:
                brand_html += "<b><font color='#F4F7FF'>Taglines:</font></b> " + _esc("  |  ".join(f'"{t}"' for t in b_tags))
            ch7_items.append(_card([[Paragraph(brand_html, st["body_sm"])]], bg=BG_SURFACE, border=BORDER_HAIR, pad_x=9, pad_y=5, space_after=2))
        else:
            ch7_items.append(Spacer(1, 3))

        story.append(KeepTogether(ch7_items))

        # ======================================================================
        # CHAPTER 08: LOCAL NLP ENGINE DIAGNOSTICS (COMPACT, NEVER SPLITS!)
        # ======================================================================
        if nlp_ins:
            sb = nlp_ins.get("score_breakdown") or {}
            sk = nlp_ins.get("sklearn") or {}
            st_m = nlp_ins.get("sentence_transformers") or {}
            nk = nlp_ins.get("nltk") or {}
            sp = nlp_ins.get("spacy") or {}
            libs = nlp_ins.get("libraries_active") or {}
            raw_yk = [k.get("keyword", "") for k in (nlp_ins.get("yake") or {}).get("keywords", [])[:10] if isinstance(k, dict) and k.get("keyword")]
            # Deduplicate single-word echoes in legacy saved reports too
            yk = []
            seen_toks = []
            for kw in raw_yk:
                toks = set(re.findall(r"[a-z0-9]+", kw.lower()))
                if toks and any(toks.issubset(p) for p in seen_toks):
                    continue
                yk.append(kw)
                if toks:
                    seen_toks.append(toks)
                if len(yk) >= 6:
                    break
            ge = [t.get("label", "") for t in (nlp_ins.get("gensim") or {}).get("topics", [])[:3] if isinstance(t, dict) and t.get("label")]
            ents = [f"{e.get('text')} ({e.get('label')})" for e in (sp.get("entities") or [])[:5] if isinstance(e, dict)]

            ps_val = float(sb.get("problem_solution_fit") or 0)
            aa_val = float(sb.get("audience_alignment") or 0)
            cq_val = float(sb.get("clarity_quality") or 0)
            df_val = float(sb.get("domain_fit") or 0)
            ff_val = float(sb.get("financial_feasibility") or 0)
            flesch = nk.get("flesch_reading_ease", 0)
            r_band = readability_band(flesch)

            lib_chips = "  ·  ".join(
                f"<font color='{'#34D399' if active else '#73809C'}'><b>{_esc(lib.upper())}</b></font>"
                for lib, active in libs.items()
            )
            call_meta = nlp_ins.get("gemini_call_meta") or {}
            perf_line = ""
            if call_meta.get("latency_ms"):
                perf_line = (
                    f" &nbsp;|&nbsp; <b><font color='#F4F7FF'>Gemini Latency:</font></b> {round(call_meta['latency_ms'] / 1000, 1)}s"
                    + (f" ({call_meta.get('total_tokens')} tokens)" if call_meta.get("total_tokens") else "")
                )

            bar_w = CONTENT_W - 22
            ch8_card = _card(
                [
                    [Paragraph(f"<font color='#6894FF' size='6.4'><b>ACTIVE ENGINES:</b></font>  {lib_chips}", st["body_sm"])],
                    [DarkMetricBar("Problem-Solution Fit", f"{sb.get('problem_solution_fit', 0)} / 25", ps_val / 25.0, ACCENT, width=bar_w, height=19)],
                    [DarkMetricBar("Audience Alignment", f"{sb.get('audience_alignment', 0)} / 20", aa_val / 20.0, ACCENT_BRIGHT, width=bar_w, height=19)],
                    [DarkMetricBar("Clarity & Quality", f"{sb.get('clarity_quality', 0)} / 20", cq_val / 20.0, EMERALD, width=bar_w, height=19)],
                    [DarkMetricBar("Domain Fit", f"{sb.get('domain_fit', 0)} / 20", df_val / 20.0, ACCENT, width=bar_w, height=19)],
                    [DarkMetricBar("Financial Feasibility", f"{sb.get('financial_feasibility', 0)} / 15", ff_val / 15.0, AMBER, width=bar_w, height=19)],
                    [Paragraph(
                        f"<b><font color='#F4F7FF'>Matched Archetype:</font></b> {_esc((nlp_ins.get('matched_archetype') or {}).get('label', 'N/A'))} &nbsp;|&nbsp; "
                        f"<b><font color='#F4F7FF'>Intent:</font></b> {_esc(sk.get('predicted_intent', 'N/A'))} &nbsp;|&nbsp; "
                        f"<b><font color='#F4F7FF'>Quality:</font></b> {_esc(sk.get('quality_label', 'N/A'))}<br/>"
                        f"<b><font color='#F4F7FF'>Semantic Fit (MiniLM):</font></b> Problem ↔ Solution {round((st_m.get('problem_solution_sim') or 0) * 100)}%, "
                        f"Audience ↔ Solution {round((st_m.get('audience_solution_sim') or 0) * 100)}%<br/>"
                        f"<b><font color='#F4F7FF'>NLTK Telemetry:</font></b> {nk.get('word_count', 0)} words, "
                        f"Readability {flesch} ({_esc(r_band)}), Urgency: {_esc(nk.get('problem_urgency_label', 'N/A'))}<br/>"
                        f"<b><font color='#F4F7FF'>YAKE Keywords:</font></b> {_esc(', '.join(yk) or 'N/A')}<br/>"
                        + (f"<b><font color='#F4F7FF'>spaCy Entities:</font></b> {_esc(', '.join(ents))}<br/>" if ents else "")
                        + (f"<b><font color='#F4F7FF'>Themes (Submission):</font></b> {_esc(' | '.join(ge))}<br/>" if ge else "")
                        + f"<b><font color='#F4F7FF'>Mode:</font></b> {_esc(mode_label)}{perf_line}",
                        st["body_sm"],
                    )],
                ],
                bg=BG_PANEL, border=BORDER_HAIR, left_accent=ACCENT, pad_x=10, pad_y=3.2, space_after=3,
            )

            story.append(KeepTogether([
                _chapter_header("08", "Local NLP Telemetry", "NLP Engine Diagnostics Summary", st, badge_text=f"{analysis.score} / 100 NLP", badge_color="#6894FF"),
                Spacer(1, 3),
                ch8_card,
                Paragraph(
                    "Disclaimer: AI-generated market sizing, regulatory references, competitor assessments, and investor lists are unverified estimates "
                    "and should be validated with primary market research and qualified legal/financial advisors.",
                    ParagraphStyle("Disc", parent=st["body_sm"], fontSize=6.1, leading=8.4, textColor=TEXT_MUTED),
                ),
            ]))

        owner_name = (getattr(getattr(idea, "user", None), "username", "") or "USER").upper()
        workspace_label = f"PRIVATE WORKSPACE · {owner_name}"

        def _canvas_factory(*args, **kwargs):
            return BrandCanvas(*args, workspace_label=workspace_label, **kwargs)

        doc.build(
            story,
            onFirstPage=CoverOrbitalBg.draw_cover,
            onLaterPages=CoverOrbitalBg.draw_interior,
            canvasmaker=_canvas_factory,
        )
        pdf_data = buffer.getvalue()
        buffer.close()
        return pdf_data
