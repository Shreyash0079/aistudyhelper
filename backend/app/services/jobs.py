"""
In-memory job store + background worker.
Jobs keyed by job_id (UUID).  video_id -> job_id index allows reuse.

WAV deletion guarantee
----------------------
The WAV file is deleted *immediately* after Whisper finishes transcribing,
inside _run_job, before the transcript is saved. This ensures disk space is
freed even if save_transcript or any later step raises an exception.
"""
from __future__ import annotations

import asyncio
import logging
import uuid
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from typing import Dict, Optional, Any

from app.models.schemas import JobStatus
from app.services import cleanup as svc_cleanup

log = logging.getLogger(__name__)

_executor = ThreadPoolExecutor(max_workers=4)


class Job:
    def __init__(self, job_id: str, video_id: str, url: str) -> None:
        self.job_id  = job_id
        self.video_id = video_id
        self.url      = url
        self.status: JobStatus        = JobStatus.queued
        self.error: Optional[str]     = None
        self.transcript: Optional[Dict[str, Any]] = None

    def to_dict(self) -> Dict[str, Any]:
        return {
            "job_id":     self.job_id,
            "video_id":   self.video_id,
            "status":     self.status,
            "error":      self.error,
            "transcript": self.transcript,
        }


_jobs: Dict[str, Job]        = {}   # job_id  → Job
_video_to_job: Dict[str, str] = {}  # video_id → job_id


def get_job(job_id: str) -> Optional[Job]:
    return _jobs.get(job_id)


def get_job_for_video(video_id: str) -> Optional[Job]:
    jid = _video_to_job.get(video_id)
    return _jobs.get(jid) if jid else None


def create_job(video_id: str, url: str) -> Job:
    existing = get_job_for_video(video_id)
    if existing and existing.status in (
        JobStatus.ready, JobStatus.queued,
        JobStatus.downloading, JobStatus.transcribing,
    ):
        return existing
    job_id = str(uuid.uuid4())
    job = Job(job_id, video_id, url)
    _jobs[job_id]          = job
    _video_to_job[video_id] = job_id
    return job


async def submit_job(job: Job, loop: asyncio.AbstractEventLoop) -> None:
    svc_cleanup.mark_active(job.video_id)
    loop.run_in_executor(_executor, _run_job, job)


# ---------------------------------------------------------------------------
# Worker
# ---------------------------------------------------------------------------

def _delete_audio(video_id: str) -> None:
    """Delete WAV and any raw/partial audio for video_id. Logs result."""
    from app.config import AUDIO_DIR
    deleted = []
    for pattern in (f"{video_id}.wav", f"{video_id}.part"):
        p = Path(AUDIO_DIR) / pattern
        if p.exists():
            try:
                p.unlink()
                deleted.append(p.name)
            except Exception as e:
                log.warning("Could not delete %s: %s", p, e)
    for f in Path(AUDIO_DIR).glob(f"{video_id}_raw.*"):
        try:
            f.unlink()
            deleted.append(f.name)
        except Exception as e:
            log.warning("Could not delete %s: %s", f, e)
    if deleted:
        log.info("🗑  Deleted audio files for %s: %s", video_id, deleted)


def _run_job(job: Job) -> None:
    from app.services.processing import (
        load_transcript, fetch_metadata,
        download_audio, transcribe, save_transcript,
    )

    wav: Optional[Path] = None
    try:
        # ── 1. cache hit ──────────────────────────────────────────────
        cached = load_transcript(job.video_id)
        if cached:
            job.status     = JobStatus.ready
            job.transcript = cached
            log.info("Reusing cached transcript for %s", job.video_id)
            return

        # ── 2. fetch metadata ─────────────────────────────────────────
        log.info("Job %s: fetching metadata", job.job_id)
        metadata = fetch_metadata(job.url)

        # ── 3. download audio ─────────────────────────────────────────
        job.status = JobStatus.downloading
        log.info("Job %s: downloading audio", job.job_id)
        wav = download_audio(job.url, job.video_id)

        # ── 4. transcribe ─────────────────────────────────────────────
        job.status = JobStatus.transcribing
        log.info("Job %s: transcribing", job.job_id)
        segments = transcribe(wav, job.video_id)

        # ── 5. DELETE WAV immediately after transcription ─────────────
        #    Done here (not in a finally) so it runs before save_transcript.
        #    If save_transcript fails, the WAV is still gone — disk is freed.
        _delete_audio(job.video_id)
        wav = None   # signal that deletion is complete

        # ── 6. persist transcript ─────────────────────────────────────
        save_transcript(job.video_id, metadata, segments)
        job.transcript = load_transcript(job.video_id)
        job.status     = JobStatus.ready
        log.info("Job %s complete", job.job_id)

    except Exception as exc:
        job.status = JobStatus.failed
        job.error  = str(exc)
        log.exception("Job %s failed: %s", job.job_id, exc)
        # Still try to clean up audio on failure
        _delete_audio(job.video_id)

    finally:
        # Safety net: if wav was set but deletion above didn't fire
        if wav is not None:
            _delete_audio(job.video_id)
        svc_cleanup.mark_inactive(job.video_id)
