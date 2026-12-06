"""
Storage cleanup service.
- Deletes expired transcripts (configurable retention)
- Enforces storage cap
- Skips video_ids that are actively being processed
"""
from __future__ import annotations

import logging
import time
from pathlib import Path
from typing import Set

from app.config import (
    TRANSCRIPTS_DIR,
    AUDIO_DIR,
    PDFS_DIR,
    TRANSCRIPT_RETENTION_HOURS,
    STORAGE_CAP_GB,
)

log = logging.getLogger(__name__)


# Active jobs registry (populated by job manager)
_active_video_ids: Set[str] = set()


def mark_active(video_id: str) -> None:
    _active_video_ids.add(video_id)


def mark_inactive(video_id: str) -> None:
    _active_video_ids.discard(video_id)


def _dir_size_gb(*dirs: Path) -> float:
    total = 0
    for d in dirs:
        for f in d.rglob("*"):
            if f.is_file():
                total += f.stat().st_size
    return total / (1024 ** 3)


def cleanup_expired_transcripts() -> int:
    """Remove transcript JSON files older than TRANSCRIPT_RETENTION_HOURS. Returns count removed."""
    cutoff = time.time() - TRANSCRIPT_RETENTION_HOURS * 3600
    removed = 0
    for path in TRANSCRIPTS_DIR.glob("*.json"):
        vid = path.stem
        if vid in _active_video_ids:
            continue
        try:
            if path.stat().st_mtime < cutoff:
                path.unlink()
                removed += 1
                log.info("Expired transcript removed: %s", path.name)
        except Exception as e:
            log.warning("Could not remove %s: %s", path, e)
    return removed


def cleanup_audio_files(skip_ids: Set[str] | None = None) -> int:
    """Remove WAV and partial audio files for non-active jobs."""
    skip = (skip_ids or set()) | _active_video_ids
    removed = 0
    for path in AUDIO_DIR.glob("*.wav"):
        if path.stem in skip:
            continue
        try:
            path.unlink()
            removed += 1
        except Exception as e:
            log.warning("Could not remove audio %s: %s", path, e)
    for path in AUDIO_DIR.glob("*.part"):
        if path.stem.rstrip(".part") in skip:
            continue
        try:
            path.unlink()
            removed += 1
        except Exception as e:
            log.warning("Could not remove partial %s: %s", path, e)
    return removed


def enforce_storage_cap() -> int:
    """
    If total data size exceeds STORAGE_CAP_GB, delete oldest transcripts
    (skipping active jobs) until under the cap.
    Returns number of files removed.
    """
    removed = 0
    while _dir_size_gb(TRANSCRIPTS_DIR, AUDIO_DIR, PDFS_DIR) > STORAGE_CAP_GB:  # noqa: E501
        # Find oldest non-active transcript
        candidates = [
            p for p in TRANSCRIPTS_DIR.glob("*.json")
            if p.stem not in _active_video_ids
        ]
        if not candidates:
            log.warning("Storage cap exceeded but all transcripts are active")
            break
        oldest = min(candidates, key=lambda p: p.stat().st_mtime)
        oldest.unlink()
        removed += 1
        log.info("Storage cap: removed oldest transcript %s", oldest.name)
    return removed


def run_full_cleanup() -> None:
    n1 = cleanup_expired_transcripts()
    n2 = enforce_storage_cap()
    n3 = cleanup_audio_files()
    log.info("Cleanup complete: %d expired, %d cap-enforced, %d audio removed", n1, n2, n3)
