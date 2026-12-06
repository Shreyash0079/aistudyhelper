"""
POST /api/chat  -> timestamp-based RAG chat
"""
from __future__ import annotations

import logging
from typing import List

from fastapi import APIRouter, HTTPException

from app.models.schemas import ChatRequest, ChatResponse, Citation
from app.services.processing import load_transcript
from app.services.retrieval import retrieve
from app.services.llm import answer_question

router = APIRouter(prefix="/api/chat", tags=["chat"])
log = logging.getLogger(__name__)


@router.post("", response_model=ChatResponse)
async def chat(body: ChatRequest):
    transcript = load_transcript(body.video_id)
    if not transcript:
        raise HTTPException(status_code=404, detail="Transcript not found. Process the video first.")

    segments = transcript.get("segments", [])
    if not segments:
        raise HTTPException(status_code=422, detail="Transcript has no segments")

    # Retrieve relevant chunks
    chunks = retrieve(body.video_id, body.question, segments, top_k=5)

    # Pass history as list of dicts
    history = [m.model_dump() for m in body.history]

    result = answer_question(body.question, chunks, history=history)

    # Resolve source IDs to real timestamps
    seg_map = {s["id"]: s for s in segments}
    citations: List[Citation] = []
    for sid in result.get("source_ids", []):
        if isinstance(sid, int) and sid in seg_map:
            seg = seg_map[sid]
            citations.append(Citation(
                segment_id=sid,
                start=seg["start"],
                text_preview=seg["text"][:80],
            ))

    return ChatResponse(
        answer=result.get("answer", ""),
        citations=citations,
        insufficient_evidence=result.get("insufficient_evidence", False),
    )
