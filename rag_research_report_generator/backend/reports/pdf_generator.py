"""
FIX: ReportLab's Paragraph() parses input as XML.
Unescaped &, <, > in AI reports caused ParseError crashes on PDF download.
Fixed with html.escape() + Markdown bold/italic conversion.
"""

import html
import re

from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib import colors


def _md_to_rl(text: str) -> str:
    """Convert Markdown bold/italic to ReportLab tags, then escape the rest."""
    bold_spans, italic_spans = [], []

    def store_bold(m):
        bold_spans.append(m.group(1))
        return f"\x00B{len(bold_spans)-1}\x00"

    def store_italic(m):
        italic_spans.append(m.group(1))
        return f"\x00I{len(italic_spans)-1}\x00"

    text = re.sub(r'\*\*(.+?)\*\*', store_bold, text)
    text = re.sub(r'\*(.+?)\*', store_italic, text)
    text = html.escape(text)

    for i, span in enumerate(bold_spans):
        text = text.replace(f"\x00B{i}\x00", f"<b>{html.escape(span)}</b>")
    for i, span in enumerate(italic_spans):
        text = text.replace(f"\x00I{i}\x00", f"<i>{html.escape(span)}</i>")

    return text


def create_pdf(report_text: str, output_path: str) -> str:
    doc = SimpleDocTemplate(output_path)
    styles = getSampleStyleSheet()

    title_style = ParagraphStyle("ReportTitle",  parent=styles["Heading1"], textColor=colors.darkblue)
    heading_style = ParagraphStyle("ReportH2",   parent=styles["Heading2"], textColor=colors.darkgreen)
    body_style = styles["BodyText"]

    story = []

    for line in report_text.split("\n"):
        line = line.rstrip()
        if not line:
            story.append(Spacer(1, 10))
        elif line.startswith("# "):
            story.append(Paragraph(_md_to_rl(line[2:]), title_style))
            story.append(Spacer(1, 12))
        elif line.startswith("## "):
            story.append(Paragraph(_md_to_rl(line[3:]), heading_style))
            story.append(Spacer(1, 8))
        elif line.startswith("### "):
            story.append(Paragraph(_md_to_rl(line[4:]), styles["Heading3"]))
            story.append(Spacer(1, 6))
        else:
            story.append(Paragraph(_md_to_rl(line), body_style))
            story.append(Spacer(1, 4))

    doc.build(story)
    return output_path