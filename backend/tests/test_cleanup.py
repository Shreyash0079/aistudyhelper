"""
Tests for cleanup service:
- expired transcripts are removed
- active jobs are skipped
- storage cap is enforced
- audio files are removed after processing
"""
from __future__ import annotations

import json
import time
from pathlib import Path

import pytest

import app.services.cleanup as cleanup_svc


@pytest.fixture(autouse=True)
def reset_active(monkeypatch):
    """Ensure active_video_ids is reset between tests."""
    monkeypatch.setattr(cleanup_svc, "_active_video_ids", set())
    yield
    cleanup_svc._active_video_ids.clear()


def _write_transcript(directory: Path, video_id: str, age_hours: float = 0) -> Path:
    path = directory / f"{video_id}.json"
    record = {
        "video_id": video_id,
        "plain_text": "test",
        "segments": [],
        "created_at": time.time() - age_hours * 3600,
    }
    path.write_text(json.dumps(record), encoding="utf-8")
    # Set mtime to simulate age
    mtime = time.time() - age_hours * 3600
    import os
    os.utime(path, (mtime, mtime))
    return path


def test_expired_transcript_removed(tmp_path, monkeypatch):
    monkeypatch.setattr(cleanup_svc, "TRANSCRIPTS_DIR", tmp_path)
    monkeypatch.setattr(cleanup_svc, "TRANSCRIPT_RETENTION_HOURS", 24)

    old = _write_transcript(tmp_path, "old_video", age_hours=25)
    fresh = _write_transcript(tmp_path, "fresh_video", age_hours=1)

    removed = cleanup_svc.cleanup_expired_transcripts()

    assert removed == 1
    assert not old.exists()
    assert fresh.exists()


def test_active_job_skipped_during_cleanup(tmp_path, monkeypatch):
    monkeypatch.setattr(cleanup_svc, "TRANSCRIPTS_DIR", tmp_path)
    monkeypatch.setattr(cleanup_svc, "TRANSCRIPT_RETENTION_HOURS", 24)

    active = _write_transcript(tmp_path, "active_video", age_hours=48)
    cleanup_svc.mark_active("active_video")

    removed = cleanup_svc.cleanup_expired_transcripts()

    assert removed == 0
    assert active.exists()


def test_audio_cleanup_skips_active(tmp_path, monkeypatch):
    audio_dir = tmp_path / "audio"
    audio_dir.mkdir()
    monkeypatch.setattr(cleanup_svc, "AUDIO_DIR", audio_dir)

    active_wav = audio_dir / "active.wav"
    inactive_wav = audio_dir / "inactive.wav"
    active_wav.write_bytes(b"fake")
    inactive_wav.write_bytes(b"fake")

    cleanup_svc.mark_active("active")

    removed = cleanup_svc.cleanup_audio_files()
    assert removed == 1
    assert active_wav.exists()
    assert not inactive_wav.exists()


def test_storage_cap_removes_oldest(tmp_path, monkeypatch):
    monkeypatch.setattr(cleanup_svc, "TRANSCRIPTS_DIR", tmp_path)
    audio_dir = tmp_path / "audio"
    audio_dir.mkdir()
    pdfs_dir = tmp_path / "pdfs"
    pdfs_dir.mkdir()
    monkeypatch.setattr(cleanup_svc, "AUDIO_DIR", audio_dir)
    monkeypatch.setattr(cleanup_svc, "PDFS_DIR", pdfs_dir)

    old = _write_transcript(tmp_path, "oldest", age_hours=50)
    new = _write_transcript(tmp_path, "newest", age_hours=1)

    # Set cap below the actual size of the two files
    actual_size_gb = (old.stat().st_size + new.stat().st_size) / (1024 ** 3)
    monkeypatch.setattr(cleanup_svc, "STORAGE_CAP_GB", actual_size_gb * 0.4)

    cleanup_svc.enforce_storage_cap()

    # At least the oldest should be removed (we're still over cap after removing one)
    assert not old.exists()


def test_cleanup_full_run_does_not_crash(tmp_path, monkeypatch):
    monkeypatch.setattr(cleanup_svc, "TRANSCRIPTS_DIR", tmp_path)
    audio_dir = tmp_path / "audio"
    audio_dir.mkdir()
    pdfs_dir = tmp_path / "pdfs"
    pdfs_dir.mkdir()
    monkeypatch.setattr(cleanup_svc, "AUDIO_DIR", audio_dir)
    monkeypatch.setattr(cleanup_svc, "PDFS_DIR", pdfs_dir)

    cleanup_svc.run_full_cleanup()  # should not raise
