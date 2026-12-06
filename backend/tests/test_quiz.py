"""
Tests for quiz scoring and duplicate-submission idempotency.
"""
from __future__ import annotations

import pytest
from unittest.mock import patch

from app.services.quiz_store import create_session, get_session
from fastapi.testclient import TestClient


MOCK_QUESTIONS = [
    {
        "question": "What is photosynthesis?",
        "options": [
            {"id": "A", "text": "Energy from sunlight"},
            {"id": "B", "text": "Cellular respiration"},
            {"id": "C", "text": "Protein synthesis"},
            {"id": "D", "text": "DNA replication"},
        ],
        "correct_answer": "A",
        "explanation": "Photosynthesis converts sunlight to chemical energy.",
        "source_start": 0.0,
    },
    {
        "question": "What does chlorophyll do?",
        "options": [
            {"id": "A", "text": "Absorbs water"},
            {"id": "B", "text": "Produces oxygen directly"},
            {"id": "C", "text": "Absorbs light"},
            {"id": "D", "text": "Stores glucose"},
        ],
        "correct_answer": "C",
        "explanation": "Chlorophyll absorbs light to power photosynthesis.",
        "source_start": 20.0,
    },
]


def _make_session():
    return create_session("dQw4w9WgXcQ", MOCK_QUESTIONS)


def test_correct_scoring():
    session = _make_session()
    answers = {"0": "A", "1": "C"}  # both correct
    session.answers = answers
    session.submitted = True

    correct = sum(
        1 for i, q in enumerate(session.questions)
        if answers.get(str(i)) == q["correct_answer"]
    )
    assert correct == 2


def test_partial_scoring():
    session = _make_session()
    answers = {"0": "B", "1": "C"}  # first wrong
    correct = sum(
        1 for i, q in enumerate(session.questions)
        if answers.get(str(i)) == q["correct_answer"]
    )
    assert correct == 1


def test_duplicate_submission_does_not_increase_score(client):
    """Submitting twice with different (worse) answers should not change the score."""
    with patch("app.api.quiz.generate_quiz", return_value=MOCK_QUESTIONS):
        resp = client.post("/api/quiz/generate?video_id=dQw4w9WgXcQ&num_questions=2")
    assert resp.status_code == 200
    sid = resp.json()["session_id"]

    # First submission: all correct
    r1 = client.post("/api/quiz/submit", json={
        "session_id": sid,
        "answers": {"0": "A", "1": "C"},
    })
    assert r1.status_code == 200
    score1 = r1.json()["correct"]

    # Second submission: different answers
    r2 = client.post("/api/quiz/submit", json={
        "session_id": sid,
        "answers": {"0": "B", "1": "B"},  # would score 0
    })
    assert r2.status_code == 200
    score2 = r2.json()["correct"]

    # Second attempt must return the same score as the first (idempotent)
    assert score2 == score1


def test_quiz_missing_session():
    from app.main import app
    with TestClient(app) as c:
        resp = c.post("/api/quiz/submit", json={
            "session_id": "nonexistent-uuid",
            "answers": {"0": "A"},
        })
    assert resp.status_code == 404


def test_quiz_review_has_explanation(client):
    with patch("app.api.quiz.generate_quiz", return_value=MOCK_QUESTIONS):
        resp = client.post("/api/quiz/generate?video_id=dQw4w9WgXcQ&num_questions=2")
    sid = resp.json()["session_id"]

    r = client.post("/api/quiz/submit", json={
        "session_id": sid,
        "answers": {"0": "B", "1": "B"},
    })
    data = r.json()
    for item in data["review"]:
        assert "explanation" in item
        assert item["explanation"]


def test_quiz_percentage_calculation(client):
    with patch("app.api.quiz.generate_quiz", return_value=MOCK_QUESTIONS):
        resp = client.post("/api/quiz/generate?video_id=dQw4w9WgXcQ&num_questions=2")
    sid = resp.json()["session_id"]

    r = client.post("/api/quiz/submit", json={
        "session_id": sid,
        "answers": {"0": "A", "1": "B"},
    })
    data = r.json()
    assert data["correct"] == 1
    assert data["total"] == 2
    assert data["percentage"] == 50.0
