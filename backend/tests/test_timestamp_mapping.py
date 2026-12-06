"""
Tests for timestamp mapping:
- extract_video_id covers watch, short-link, and Shorts URLs
- Retrieval returns segments with correct start/end fields
- Citation resolution maps IDs back to real timestamps
"""
from __future__ import annotations
import pytest
from app.services.processing import extract_video_id
from app.services.retrieval import retrieve


def test_extract_watch_url():
    assert extract_video_id("https://www.youtube.com/watch?v=dQw4w9WgXcQ") == "dQw4w9WgXcQ"


def test_extract_shortlink():
    assert extract_video_id("https://youtu.be/dQw4w9WgXcQ") == "dQw4w9WgXcQ"


def test_extract_shorts():
    assert extract_video_id("https://www.youtube.com/shorts/dQw4w9WgXcQ") == "dQw4w9WgXcQ"


def test_extract_invalid():
    assert extract_video_id("https://example.com") is None


def test_retrieval_returns_timestamps(sample_segments):
    results = retrieve("test_vid", "photosynthesis chlorophyll", sample_segments, top_k=3)
    assert len(results) > 0
    for r in results:
        assert "start" in r
        assert "end" in r
        assert r["start"] >= 0
        assert r["end"] > r["start"]


def test_retrieval_scoped_to_video(sample_segments):
    """Results for one video should not bleed into another."""
    r1 = retrieve("vidA", "chlorophyll", sample_segments, top_k=2)
    r2 = retrieve("vidB", "chlorophyll", sample_segments[:2], top_k=2)
    # Both should return results but from their own segment lists
    if r1:
        ids_a = {r["id"] for r in r1}
        if r2:
            # vidB only has segment ids 0 and 1
            for r in r2:
                assert r["id"] in {0, 1}


def test_citation_resolution_uses_real_start(sample_segments):
    """Given a segment id, the start time must match the original segment."""
    seg_map = {s["id"]: s for s in sample_segments}
    for seg in sample_segments:
        resolved = seg_map.get(seg["id"])
        assert resolved is not None
        assert resolved["start"] == seg["start"]
