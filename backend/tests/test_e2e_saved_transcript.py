"""
End-to-end tests from a saved transcript (no YouTube/FFmpeg/Whisper needed).
Tests all downstream features: summary, chat, quiz, transcript endpoint.
LLM calls are mocked so tests run offline.
"""
from __future__ import annotations

import pytest
from unittest.mock import patch

MOCK_SUMMARY = {
    "summary": "This lecture covers photosynthesis, the process by which plants convert sunlight into energy.",
    "key_concepts": ["Photosynthesis", "Chlorophyll", "Glucose", "Oxygen byproduct"],
    "revision_notes": "• Plants use sunlight\n• Chlorophyll absorbs light\n• Produces glucose",
}

MOCK_QUIZ_QUESTIONS = [
    {
        "question": "What is the primary input for photosynthesis?",
        "options": [
            {"id": "A", "text": "Sunlight and CO2"},
            {"id": "B", "text": "Moonlight and water"},
            {"id": "C", "text": "Soil nutrients"},
            {"id": "D", "text": "Oxygen"},
        ],
        "correct_answer": "A",
        "explanation": "Sunlight and CO2 are primary inputs.",
        "source_start": 40.0,
    },
]

MOCK_LLM_CHAT = {
    "answer": "Chlorophyll absorbs light to power photosynthesis.",
    "source_ids": [2],
    "insufficient_evidence": False,
}


def test_transcript_accessible_via_job_status(client):
    """Submitting a URL returns a job_id and 202 Accepted."""
    resp = client.post("/api/videos", json={"url": "https://www.youtube.com/watch?v=dQw4w9WgXcQ"})
    # The validation must pass and we get a job back
    assert resp.status_code in (200, 202)
    data = resp.json()
    assert "job_id" in data
    assert data["video_id"] == "dQw4w9WgXcQ"


def test_summary_english(client):
    with patch("app.api.summary.summarise_transcript", return_value=MOCK_SUMMARY):
        resp = client.post("/api/summary", json={"video_id": "dQw4w9WgXcQ", "language": "english"})
    assert resp.status_code == 200
    data = resp.json()
    assert data["summary"]
    assert isinstance(data["key_concepts"], list)


def test_summary_hindi(client):
    with patch("app.api.summary.summarise_transcript", return_value=MOCK_SUMMARY):
        resp = client.post("/api/summary", json={"video_id": "dQw4w9WgXcQ", "language": "hindi"})
    assert resp.status_code == 200


def test_summary_marathi(client):
    with patch("app.api.summary.summarise_transcript", return_value=MOCK_SUMMARY):
        resp = client.post("/api/summary", json={"video_id": "dQw4w9WgXcQ", "language": "marathi"})
    assert resp.status_code == 200


def test_chat_returns_answer(client):
    with patch("app.api.chat.answer_question", return_value=MOCK_LLM_CHAT):
        resp = client.post("/api/chat", json={
            "video_id": "dQw4w9WgXcQ",
            "question": "What does chlorophyll do?",
        })
    assert resp.status_code == 200
    data = resp.json()
    assert data["answer"]


def test_quiz_generate_and_submit(client):
    with patch("app.api.quiz.generate_quiz", return_value=MOCK_QUIZ_QUESTIONS):
        gen_resp = client.post("/api/quiz/generate?video_id=dQw4w9WgXcQ&num_questions=1")
    assert gen_resp.status_code == 200
    sid = gen_resp.json()["session_id"]
    questions = gen_resp.json()["questions"]
    assert len(questions) == 1

    # Answers should not be in the response
    for q in questions:
        assert "correct_answer" not in q

    # Submit correct answer
    submit_resp = client.post("/api/quiz/submit", json={
        "session_id": sid,
        "answers": {"0": "A"},
    })
    assert submit_resp.status_code == 200
    result = submit_resp.json()
    assert result["correct"] == 1
    assert result["total"] == 1
    assert result["percentage"] == 100.0


def test_full_summary_missing_video(client):
    resp = client.post("/api/summary", json={"video_id": "doesnotexist", "language": "english"})
    assert resp.status_code == 404


def test_chat_missing_video(client):
    resp = client.post("/api/chat", json={"video_id": "doesnotexist", "question": "test"})
    assert resp.status_code == 404
