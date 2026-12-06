"""
POST /api/summary  -> generate summary in requested language
"""
from __future__ import annotations

from fastapi import APIRouter, HTTPException

from app.models.schemas import SummaryRequest, SummaryResponse, Language
from app.services.processing import load_transcript
from app.services.llm import summarise_transcript

router = APIRouter(prefix="/api/summary", tags=["summary"])


@router.post("", response_model=SummaryResponse)
async def get_summary(body: SummaryRequest):
    transcript = load_transcript(body.video_id)
    if not transcript:
        raise HTTPException(status_code=404, detail="Transcript not found. Process the video first.")

    plain = transcript.get("plain_text", "")
    if not plain.strip():
        raise HTTPException(status_code=422, detail="Transcript is empty")

    result = summarise_transcript(plain, language=body.language.value)

    # Normalise key_concepts to list of strings
    raw_concepts = result.get("key_concepts", [])
    if isinstance(raw_concepts, list):
        concepts = [
            (c if isinstance(c, str) else f"{c.get('term', '')}: {c.get('explanation', '')}")
            for c in raw_concepts
        ]
    else:
        concepts = []

    revision = result.get("revision_notes", "")
    if isinstance(revision, list):
        revision = "\n".join(f"• {r}" for r in revision)

    return SummaryResponse(
        video_id=body.video_id,
        language=body.language,
        summary=result.get("summary", ""),
        key_concepts=concepts,
        revision_notes=revision,
    )
