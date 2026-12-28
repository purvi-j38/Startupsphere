import re
from django import template
from django.utils.html import escape
from django.utils.safestring import mark_safe

register = template.Library()

_HEADING_RE = re.compile(r"^\s{0,3}(#{1,6})\s+(.*?)\s*#*\s*$")
_UL_RE = re.compile(r"^\s*(?:[-*+•])\s+(.*)$")
_OL_RE = re.compile(r"^\s*\d+[.)]\s+(.*)$")
_HR_RE = re.compile(r"^\s*(?:[-*_]\s*){3,}$")
_BQ_RE = re.compile(r"^\s*&gt;\s?(.*)$")

_CODE_RE = re.compile(r"`([^`]+)`")
_LINK_RE = re.compile(r"\[([^\]]+)\]\((https?://[^\s)]+)\)")
_BOLD_RE = re.compile(r"\*\*(.+?)\*\*|__(.+?)__")
_ITALIC_RE = re.compile(r"(?<!\*)\*([^*\n]+?)\*(?!\*)|(?<!\w)_([^_\n]+?)_(?!\w)")


def _format_inline(escaped_text: str) -> str:
    """Formats inline markdown on already HTML-escaped text."""
    # Strip stray leading heading hashes if they sneak into inline strings
    text = re.sub(r"^\s*#{1,6}\s+", "", escaped_text)

    # Inline code first (protect its contents from bold/italic regexes)
    code_tokens = []

    def _save_code(match):
        code_tokens.append(f"<code>{match.group(1)}</code>")
        return f"\x00CODE{len(code_tokens) - 1}\x00"

    text = _CODE_RE.sub(_save_code, text)

    # Safe http/https links
    text = _LINK_RE.sub(
        r'<a href="\2" target="_blank" rel="noopener noreferrer" class="text-accent">\1</a>',
        text,
    )

    # Bold then italic
    text = _BOLD_RE.sub(lambda m: f"<strong>{m.group(1) or m.group(2)}</strong>", text)
    text = _ITALIC_RE.sub(lambda m: f"<em>{m.group(1) or m.group(2)}</em>", text)

    # Clean up any leftover orphan '**' or heading markers like ' ### '
    text = re.sub(r"\*{2,}", "", text)
    text = re.sub(r"(?:^|\s)#{2,6}\s+", " ", text).strip()

    # Restore inline code
    for idx, html in enumerate(code_tokens):
        text = text.replace(f"\x00CODE{idx}\x00", html)

    return text


@register.filter(name="render_md")
def render_md(value):
    """
    Safely renders markdown prose into clean semantic HTML.
    Escapes raw HTML first to prevent XSS.
    """
    if value is None:
        return ""
    raw = str(value).replace("\x00", "").replace("\r\n", "\n").replace("\r", "\n").strip()
    if not raw:
        return ""

    escaped_lines = escape(raw).split("\n")
    out = []
    para_buf = []
    list_type = None  # "ul" or "ol"
    list_items = []
    bq_items = []

    def flush_para():
        nonlocal para_buf
        if para_buf:
            joined = "<br>".join(_format_inline(ln) for ln in para_buf)
            out.append(f"<p>{joined}</p>")
            para_buf = []

    def flush_list():
        nonlocal list_type, list_items
        if list_type and list_items:
            inner = "".join(f"<li>{_format_inline(item)}</li>" for item in list_items)
            out.append(f"<{list_type}>{inner}</{list_type}>")
        list_type = None
        list_items = []

    def flush_bq():
        nonlocal bq_items
        if bq_items:
            joined = "<br>".join(_format_inline(ln) for ln in bq_items)
            out.append(f"<blockquote>{joined}</blockquote>")
            bq_items = []

    for line in escaped_lines:
        if not line.strip():
            flush_para()
            flush_list()
            flush_bq()
            continue

        if _HR_RE.match(line):
            flush_para()
            flush_list()
            flush_bq()
            out.append("<hr>")
            continue

        hm = _HEADING_RE.match(line)
        if hm:
            flush_para()
            flush_list()
            flush_bq()
            out.append(f"<h4>{_format_inline(hm.group(2))}</h4>")
            continue

        bm = _BQ_RE.match(line)
        if bm:
            flush_para()
            flush_list()
            bq_items.append(bm.group(1))
            continue

        um = _UL_RE.match(line)
        if um:
            flush_para()
            flush_bq()
            if list_type != "ul":
                flush_list()
                list_type = "ul"
            list_items.append(um.group(1))
            continue

        om = _OL_RE.match(line)
        if om:
            flush_para()
            flush_bq()
            if list_type != "ol":
                flush_list()
                list_type = "ol"
            list_items.append(om.group(1))
            continue

        flush_list()
        flush_bq()
        para_buf.append(line.strip())

    flush_para()
    flush_list()
    flush_bq()
    return mark_safe("".join(out))


@register.filter(name="render_inline_md")
def render_inline_md(value):
    """Safely formats inline markdown (**bold**, *italic*, `code`) and strips # prefixes."""
    if value is None:
        return ""
    raw = str(value).replace("\x00", "").strip()
    if not raw:
        return ""
    return mark_safe(_format_inline(escape(raw)))


@register.filter(name="strip_md")
def strip_md(value):
    """Returns plain text with markdown symbols (#, **, *, `) removed."""
    if value is None:
        return ""
    text = str(value)
    text = re.sub(r"^\s*#{1,6}\s+", "", text, flags=re.MULTILINE)
    text = re.sub(r"\*\*(.+?)\*\*", r"\1", text)
    text = re.sub(r"__(.+?)__", r"\1", text)
    text = re.sub(r"(?<!\*)\*([^*\n]+?)\*(?!\*)", r"\1", text)
    text = re.sub(r"`([^`]+)`", r"\1", text)
    text = re.sub(r"\*{2,}", "", text)
    return text.strip()


@register.filter(name="fmt_int")
def fmt_int(value):
    """Formats an integer with thousands separators (e.g. 250000 -> 250,000)."""
    try:
        return f"{int(round(float(value))):,}"
    except (TypeError, ValueError):
        return str(value if value is not None else "")


@register.filter(name="safe_http_url")
def safe_http_url(value):
    """Returns value only if it uses an http:// or https:// scheme; otherwise empty string."""
    url = str(value or "").strip()
    if url.lower().startswith(("https://", "http://")):
        return url
    return ""
