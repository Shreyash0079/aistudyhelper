"""
Video submission and job status endpoints.
POST /api/videos          -> submit URL, returns job_id
GET  /api/videos/{job_id} -> job status + transcript when ready
"""
from __future__ import annotations

import asyncio
import logging

from fastapi import APIRouter, HTTPException

from app.models.schemas import SubmitURLRequest, JobResponse, JobStatus
from app.services.processing import extract_video_id, load_transcript
from app.services.jobs import create_job, get_job, submit_job

router = APIRouter(prefix="/api/videos", tags=["videos"])
log = logging.getLogger(__name__)


@router.post("", response_model=JobResponse, status_code=202)
async def submit_video(body: SubmitURLRequest):
    video_id = extract_video_id(body.url)
    if not video_id:
        raise HTTPException(status_code=422, detail="Cannot extract video ID from URL")

    job = create_job(video_id, body.url)

    # If job is already running or finished, don't resubmit
    if job.status in (JobStatus.ready,):
        # Already done – return immediately
        return JobResponse(**job.to_dict())

    if job.status not in (JobStatus.downloading, JobStatus.transcribing):
        # Queue it
        loop = asyncio.get_event_loop()
        await submit_job(job, loop)

    return JobResponse(**job.to_dict())


@router.get("/{job_id}", response_model=JobResponse)
async def get_job_status(job_id: str):
    job = get_job(job_id)
    if not job:
        raise HTTPException(status_code=404, detail="Job not found")
    return JobResponse(**job.to_dict())
