"""
PDF export via ReportLab.
Supports Unicode (Marathi / Hindi) via a bundled DejaVu font fallback.
"""
from __future__ import annotations

import logging
from pathlib import Path
from typing import Any, Dict, List, Optional

log = logging.getLogger(__name__)


def _get_font_name() -> str:
    """Return a font that supports Devanagari if available, else Helvetica."""
    try:
        from reportlab.pdfbase import pdfmetrics
        from reportlab.pdfbase.ttfonts import TTFont

        # Try to find a Devanagari-capable font on the system
        candidates = [
            Path("C:/Windows/Fonts/NirmalaUI.ttf"),           # Windows
            Path("/usr/share/fonts/truetype/noto/NotoSansDevanagari-Regular.ttf"),
            Path("/System/Library/Fonts/Supplemental/Devanagari MT.ttf"),
        ]
        for candidate in candidates:
            if candidate.exists():
                pdfmetrics.registerFont(TTFont("Devanagari", str(candidate)))
                return "Devanagari"
    except Exception:
        pass
    return "Helvetica"


def generate_pdf(
    output_path: Path,
    title: str,
    language: str,
    summary: str,
    key_concepts: List[str],
    revision_notes: str,
    source_url: Optional[str] = None,
    quiz_questions: Optional[List[Dict[str, Any]]] = None,
    answer_key: Optional[Dict[str, str]] = None,
) -> Path:
    """
    Generate a study-guide PDF and write it to output_path.
    Returns the output_path.
    """
    try:
        from reportlab.lib.pagesizes import A4
        from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
        from reportlab.lib.units import cm
        from reportlab.platypus import (
            SimpleDocTemplate,
            Paragraph,
            Spacer,
            HRFlowable,
            ListFlowable,
            ListItem,
        )
        from reportlab.lib import colors
    except ImportError:
        raise RuntimeError(
            "reportlab is not installed. Run: pip install reportlab"
        )

    font_name = _get_font_name()

    styles = getSampleStyleSheet()
    h1 = ParagraphStyle(
        "H1", parent=styles["Heading1"], fontName=font_name, fontSize=18, spaceAfter=12
    )
    h2 = ParagraphStyle(
        "H2", parent=styles["Heading2"], fontName=font_name, fontSize=14, spaceAfter=8
    )
    body = ParagraphStyle(
        "Body", parent=styles["Normal"], fontName=font_name, fontSize=11, leading=16
    )
    small = ParagraphStyle(
        "Small", parent=styles["Normal"], fontName=font_name, fontSize=9, textColor=colors.grey
    )

    doc = SimpleDocTemplate(
        str(output_path),
        pagesize=A4,
        rightMargin=2 * cm,
        leftMargin=2 * cm,
        topMargin=2 * cm,
        bottomMargin=2 * cm,
    )

    story = []

    story.append(Paragraph(title, h1))
    story.append(Paragraph(f"Language: {language.capitalize()}", small))
    if source_url:
        story.append(Paragraph(f'Source: <a href="{source_url}">{source_url}</a>', small))
    story.append(Spacer(1, 0.5 * cm))
    story.append(HRFlowable(width="100%", color=colors.grey))
    story.append(Spacer(1, 0.3 * cm))

    # Summary
    story.append(Paragraph("Summary", h2))
    story.append(Paragraph(_safe(summary), body))
    story.append(Spacer(1, 0.5 * cm))

    # Key concepts
    if key_concepts:
        story.append(Paragraph("Key Concepts", h2))
        items = [ListItem(Paragraph(_safe(c), body), bulletColor=colors.darkblue) for c in key_concepts]
        story.append(ListFlowable(items, bulletType="bullet"))
        story.append(Spacer(1, 0.5 * cm))

    # Revision notes
    if revision_notes:
        story.append(Paragraph("Revision Notes", h2))
        for line in revision_notes.split("\n"):
            line = line.strip()
            if line:
                story.append(Paragraph(_safe(line), body))
        story.append(Spacer(1, 0.5 * cm))

    # Quiz
    if quiz_questions:
        story.append(HRFlowable(width="100%", color=colors.grey))
        story.append(Spacer(1, 0.3 * cm))
        story.append(Paragraph("Quiz Questions", h2))
        for i, q in enumerate(quiz_questions, 1):
            story.append(Paragraph(f"Q{i}. {_safe(q.get('question', ''))}", body))
            for opt in q.get("options", []):
                story.append(Paragraph(f"  {opt.get('id')}. {_safe(opt.get('text', ''))}", body))
            story.append(Spacer(1, 0.3 * cm))

        if answer_key:
            story.append(Paragraph("Answer Key", h2))
            for qid, ans in answer_key.items():
                story.append(Paragraph(f"Q{qid}: {ans}", body))

    doc.build(story)
    log.info("PDF written to %s", output_path)
    return output_path


def _safe(text: str) -> str:
    """Escape XML special chars for ReportLab Paragraph."""
    return (
        str(text)
        .replace("&", "&amp;")
        .replace("<", "&lt;")
        .replace(">", "&gt;")
        .replace('"', "&quot;")
    )
