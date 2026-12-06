"""
POST /api/pdf  -> generate and return PDF study guide
"""
from __future__ import annotations

import uuid
from pathlib import Path

from fastapi import APIRouter, HTTPException
from fastapi.responses import FileResponse

from app.models.schemas import PDFRequest
from app.services.processing import load_transcript
from app.services.llm import summarise_transcript
from app.services.quiz_store import get_session
from app.services.export import generate_pdf
from app.config import PDFS_DIR

router = APIRouter(prefix="/api/pdf", tags=["pdf"])


@router.post("")
async def create_pdf(body: PDFRequest):
    transcript = load_transcript(body.video_id)
    if not transcript:
        raise HTTPException(status_code=404, detail="Transcript not found")

    plain = transcript.get("plain_text", "")
    summary_data = summarise_transcript(plain, language=body.language.value)

    raw_concepts = summary_data.get("key_concepts", [])
    if isinstance(raw_concepts, list):
        concepts = [
            (c if isinstance(c, str) else f"{c.get('term', '')}: {c.get('explanation', '')}")
            for c in raw_concepts
        ]
    else:
        concepts = []

    revision = summary_data.get("revision_notes", "")
    if isinstance(revision, list):
        revision = "\n".join(f"• {r}" for r in revision)

    quiz_qs = None
    answer_key = None
    if body.include_quiz_session_id:
        session = get_session(body.include_quiz_session_id)
        if session:
            quiz_qs = session.public_questions()
            answer_key = {str(i): q.get("correct_answer", "") for i, q in enumerate(session.questions)}

    out_path = PDFS_DIR / f"{body.video_id}_{body.language.value}_{uuid.uuid4().hex[:8]}.pdf"

    source_url = f"https://www.youtube.com/watch?v={body.video_id}"
    generate_pdf(
        output_path=out_path,
        title=transcript.get("title", "Study Guide"),
        language=body.language.value,
        summary=summary_data.get("summary", ""),
        key_concepts=concepts,
        revision_notes=revision,
        source_url=source_url,
        quiz_questions=quiz_qs,
        answer_key=answer_key,
    )

    return FileResponse(
        path=str(out_path),
        media_type="application/pdf",
        filename=f"study_guide_{body.video_id}_{body.language.value}.pdf",
    )
