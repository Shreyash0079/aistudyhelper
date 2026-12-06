"""Shared pytest fixtures."""
from __future__ import annotations

import json
import time
from pathlib import Path
import pytest
from fastapi.testclient import TestClient


SAMPLE_SEGMENTS = [
    {"id": 0, "start": 0.0,  "end": 10.0, "text": "Welcome to this lecture on photosynthesis."},
    {"id": 1, "start": 10.0, "end": 20.0, "text": "Plants convert sunlight into chemical energy."},
    {"id": 2, "start": 20.0, "end": 30.0, "text": "Chlorophyll absorbs light and powers the reaction."},
    {"id": 3, "start": 30.0, "end": 40.0, "text": "Glucose is produced as a result of the process."},
    {"id": 4, "start": 40.0, "end": 50.0, "text": "Water and carbon dioxide are the inputs."},
    {"id": 5, "start": 50.0, "end": 60.0, "text": "Oxygen is released as a byproduct."},
]

SAMPLE_TRANSCRIPT = {
    "video_id": "dQw4w9WgXcQ",
    "title": "Introduction to Photosynthesis",
    "channel": "EduChannel",
    "duration": 60,
    "thumbnail": None,
    "segments": SAMPLE_SEGMENTS,
    "plain_text": " ".join(s["text"] for s in SAMPLE_SEGMENTS),
    "created_at": time.time(),
}


@pytest.fixture
def sample_transcript():
    return SAMPLE_TRANSCRIPT


@pytest.fixture
def sample_segments():
    return SAMPLE_SEGMENTS


@pytest.fixture
def transcript_on_disk(tmp_path, monkeypatch):
    """Write a sample transcript to a temp dir and patch the config paths."""
    trans_dir = tmp_path / "transcripts"
    trans_dir.mkdir()
    audio_dir = tmp_path / "audio"
    audio_dir.mkdir()
    pdfs_dir = tmp_path / "pdfs"
    pdfs_dir.mkdir()

    path = trans_dir / "dQw4w9WgXcQ.json"
    path.write_text(json.dumps(SAMPLE_TRANSCRIPT), encoding="utf-8")

    import app.config as cfg
    monkeypatch.setattr(cfg, "TRANSCRIPTS_DIR", trans_dir)
    monkeypatch.setattr(cfg, "AUDIO_DIR", audio_dir)
    monkeypatch.setattr(cfg, "PDFS_DIR", pdfs_dir)

    # Patch processing module paths too
    import app.services.processing as proc
    monkeypatch.setattr(proc, "TRANSCRIPTS_DIR", trans_dir)
    monkeypatch.setattr(proc, "AUDIO_DIR", audio_dir)

    return path, SAMPLE_TRANSCRIPT


@pytest.fixture
def client(transcript_on_disk):
    from app.main import app
    with TestClient(app) as c:
        yield c
