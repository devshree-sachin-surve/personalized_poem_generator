import io
from datetime import datetime
from typing import List
from xml.sax.saxutils import escape
from reportlab.lib.pagesizes import LETTER
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib import colors
from reportlab.lib.units import inch
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, HRFlowable


def build_poem_pdf(
    title: str,
    poem: str,
    character: str,
    poem_type: str,
    rhyme_scheme: str,
    figures_of_speech: List[str],
    tone: str,
    version: int,
) -> bytes:
    buffer = io.BytesIO()
    doc = SimpleDocTemplate(
        buffer,
        pagesize=LETTER,
        leftMargin=1.0 * inch,
        rightMargin=1.0 * inch,
        topMargin=0.95 * inch,
        bottomMargin=0.9 * inch,
        title=title,
    )

    base = getSampleStyleSheet()
    title_style = ParagraphStyle(
        "PoemTitle",
        parent=base["Title"],
        fontName="Times-Bold",
        fontSize=24,
        leading=29,
        textColor=colors.HexColor("#1F2937"),
        spaceAfter=6,
    )
    subtitle_style = ParagraphStyle(
        "PoemSubtitle",
        parent=base["Normal"],
        fontName="Times-Italic",
        fontSize=11,
        leading=15,
        textColor=colors.HexColor("#6B7280"),
        spaceAfter=14,
    )
    body_style = ParagraphStyle(
        "PoemBody",
        parent=base["Normal"],
        fontName="Times-Roman",
        fontSize=13,
        leading=20,
        textColor=colors.HexColor("#111827"),
        spaceAfter=12,
    )
    footer_style = ParagraphStyle(
        "PoemFooter",
        parent=base["Normal"],
        fontName="Helvetica",
        fontSize=8.5,
        leading=12,
        textColor=colors.HexColor("#6B7280"),
    )

    story = [
        Paragraph(escape(title), title_style),
        Paragraph(
            escape(f"A {tone} {poem_type.replace('_', ' ')} for {character} • {rhyme_scheme} • Draft v{version}"),
            subtitle_style,
        ),
        HRFlowable(width="100%", thickness=0.8, color=colors.HexColor("#D97757"), spaceAfter=18),
    ]

    for stanza in poem.strip().split("\n\n"):
        if stanza.strip():
            html_stanza = "<br/>".join(escape(line) for line in stanza.splitlines())
            story.append(Paragraph(html_stanza, body_style))

    story.extend([
        Spacer(1, 24),
        HRFlowable(width="100%", thickness=0.5, color=colors.HexColor("#E5E7EB"), spaceAfter=8),
        Paragraph(
            escape(
                f"Figures of speech: {', '.join(figures_of_speech) if figures_of_speech else 'N/A'}  |  "
                f"Exported: {datetime.now().strftime('%B %d, %Y')}"
            ),
            footer_style,
        ),
    ])

    doc.build(story)
    return buffer.getvalue()
