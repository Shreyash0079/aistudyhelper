"""
Tests for the chat API:
- Returns 404 when transcript is absent
- insufficient_evidence is true when no chunks match
- Citations are real timestamps from the transcript
"""
from __future__ import annotations

import json
import pytest
from unittest.mock import patch

from fastapi.testclient import TestClient


def test_chat_404_no_transcript():
    from app.main import app
    with TestClient(app) as c:
        resp = c.post("/api/chat", json={"video_id": "nonexistent", "question": "What is photosynthesis?"})
    assert resp.status_code == 404


def test_chat_insufficient_evidence(client):
    """When LLM says insufficient evidence, field is reflected in response."""
    mock_result = {
        "answer": "The transcript does not contain information about quantum physics.",
        "source_ids": [],
        "insufficient_evidence": True,
    }
    with patch("app.api.chat.answer_question", return_value=mock_result):
        resp = client.post(
            "/api/chat",
            json={"video_id": "dQw4w9WgXcQ", "question": "What is quantum entanglement?"},
        )
    assert resp.status_code == 200
    data = resp.json()
    assert data["insufficient_evidence"] is True
    assert data["citations"] == []


def test_chat_citations_have_valid_timestamps(client):
    """Source IDs in LLM response map to real segment timestamps."""
    mock_result = {
        "answer": "Chlorophyll absorbs light.",
        "source_ids": [2],
        "insufficient_evidence": False,
    }
    with patch("app.api.chat.answer_question", return_value=mock_result):
        resp = client.post(
            "/api/chat",
            json={"video_id": "dQw4w9WgXcQ", "question": "What does chlorophyll do?"},
        )
    assert resp.status_code == 200
    data = resp.json()
    assert len(data["citations"]) == 1
    assert data["citations"][0]["start"] == 20.0  # segment id=2 starts at 20.0
    assert data["citations"][0]["segment_id"] == 2


def test_chat_ignores_unknown_source_ids(client):
    """Unknown source IDs (not in segments) are silently dropped."""
    mock_result = {
        "answer": "Some answer.",
        "source_ids": [999, 1000],   # nonexistent
        "insufficient_evidence": False,
    }
    with patch("app.api.chat.answer_question", return_value=mock_result):
        resp = client.post(
            "/api/chat",
            json={"video_id": "dQw4w9WgXcQ", "question": "Tell me something."},
        )
    assert resp.status_code == 200
    data = resp.json()
    assert data["citations"] == []
