"""
POST /api/quiz/generate  -> create quiz session
POST /api/quiz/submit    -> grade submission (idempotent on duplicate)
GET  /api/quiz/{session_id} -> get current session (questions only, no answers)
"""
from __future__ import annotations

import logging

from fastapi import APIRouter, HTTPException

from app.models.schemas import (
    QuizSession, QuizSubmitRequest, QuizResult, QuizReviewItem, QuizQuestion, QuizOption
)
from app.services.processing import load_transcript
from app.services.llm import generate_quiz
from app.services.quiz_store import create_session, get_session

router = APIRouter(prefix="/api/quiz", tags=["quiz"])
log = logging.getLogger(__name__)


@router.post("/generate", response_model=QuizSession)
async def generate(video_id: str, num_questions: int = 5):
    transcript = load_transcript(video_id)
    if not transcript:
        raise HTTPException(status_code=404, detail="Transcript not found.")

    segments = transcript.get("segments", [])
    plain = transcript.get("plain_text", "")
    if not plain.strip():
        raise HTTPException(status_code=422, detail="Transcript is empty")

    questions = generate_quiz(plain, segments, num_questions=num_questions)
    session = create_session(video_id, questions)

    public_qs = [
        QuizQuestion(
            id=i,
            question=q["question"],
            options=[QuizOption(id=o["id"], text=o["text"]) for o in q["options"]],
            source_start=q.get("source_start"),
        )
        for i, q in enumerate(session.questions)
    ]

    return QuizSession(
        session_id=session.session_id,
        video_id=video_id,
        questions=public_qs,
    )


@router.get("/{session_id}", response_model=QuizSession)
async def get_quiz(session_id: str):
    session = get_session(session_id)
    if not session:
        raise HTTPException(status_code=404, detail="Quiz session not found")

    public_qs = [
        QuizQuestion(
            id=i,
            question=q["question"],
            options=[QuizOption(id=o["id"], text=o["text"]) for o in q["options"]],
            source_start=q.get("source_start"),
        )
        for i, q in enumerate(session.questions)
    ]
    return QuizSession(
        session_id=session.session_id,
        video_id=session.video_id,
        questions=public_qs,
    )


@router.post("/submit", response_model=QuizResult)
async def submit_quiz(body: QuizSubmitRequest):
    session = get_session(body.session_id)
    if not session:
        raise HTTPException(status_code=404, detail="Quiz session not found")

    # Idempotency: if already submitted, return same result with stored answers
    if session.submitted and session.answers is not None:
        answers = session.answers
    else:
        answers = {str(k): v for k, v in body.answers.items()}
        session.answers = answers
        session.submitted = True

    correct = 0
    review = []
    for i, q in enumerate(session.questions):
        qid = str(i)
        correct_ans = q.get("correct_answer", "")
        student_ans = answers.get(qid)
        is_correct = student_ans == correct_ans
        if is_correct:
            correct += 1
        review.append(
            QuizReviewItem(
                question_id=i,
                question=q["question"],
                your_answer=student_ans,
                correct_answer=correct_ans,
                explanation=q.get("explanation", ""),
                source_start=q.get("source_start"),
                is_correct=is_correct,
            )
        )

    total = len(session.questions)
    pct = round(correct / total * 100, 1) if total > 0 else 0.0

    return QuizResult(
        session_id=body.session_id,
        correct=correct,
        total=total,
        percentage=pct,
        review=review,
    )
