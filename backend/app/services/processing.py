"""
Audio download + Whisper transcription service.

pipeline:
  YouTube URL  ->  yt-dlp (best audio)  ->  ffmpeg (WAV 16kHz mono)  ->  Whisper  ->  segments
"""
from __future__ import annotations

import json
import logging
import os
import re
import subprocess
import time
from pathlib import Path
from typing import Optional, List, Dict, Any

from app.config import AUDIO_DIR, TRANSCRIPTS_DIR, WHISPER_MODEL

log = logging.getLogger(__name__)

# yt-dlp tries increasingly conservative formats when the best one fails
YT_FORMAT_PREFERENCE = "bestaudio/best"


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

def extract_video_id(url: str) -> Optional[str]:
    patterns = [
        r"(?:v=)([\w-]{11})",
        r"youtu\.be/([\w-]{11})",
        r"shorts/([\w-]{11})",
    ]
    for p in patterns:
        m = re.search(p, url)
        if m:
            return m.group(1)
    return None


def transcript_path(video_id: str) -> Path:
    return TRANSCRIPTS_DIR / f"{video_id}.json"


def audio_path(video_id: str) -> Path:
    return AUDIO_DIR / f"{video_id}.wav"


def partial_audio_path(video_id: str) -> Path:
    return AUDIO_DIR / f"{video_id}.part"


# ---------------------------------------------------------------------------
# Metadata fetch (no download)
# ---------------------------------------------------------------------------

def fetch_metadata(url: str) -> Dict[str, Any]:
    cmd = [
        "yt-dlp",
        "--dump-json",
        "--no-playlist",
        "--no-warnings",
        url,
    ]
    result = subprocess.run(cmd, capture_output=True, text=True, timeout=30)
    if result.returncode != 0:
        raise RuntimeError(f"yt-dlp metadata error: {result.stderr.strip()}")
    info = json.loads(result.stdout)
    return {
        "video_id": info.get("id", ""),
        "title": info.get("title", "Unknown"),
        "channel": info.get("uploader") or info.get("channel") or "Unknown",
        "duration": int(info.get("duration") or 0),
        "thumbnail": info.get("thumbnail"),
    }


# ---------------------------------------------------------------------------
# Download audio
# ---------------------------------------------------------------------------

def download_audio(url: str, video_id: str) -> Path:
    """Download best audio stream and convert to 16-kHz mono WAV via ffmpeg."""
    wav_file = audio_path(video_id)
    if wav_file.exists():
        return wav_file

    raw_audio = AUDIO_DIR / f"{video_id}_raw"
    cmd = [
        "yt-dlp",
        "--no-playlist",
        "--no-warnings",
        "-f", YT_FORMAT_PREFERENCE,
        "-o", str(raw_audio) + ".%(ext)s",
        url,
    ]
    log.info("Downloading audio for %s", video_id)
    result = subprocess.run(cmd, capture_output=True, text=True, timeout=600)
    if result.returncode != 0:
        raise RuntimeError(f"yt-dlp download failed: {result.stderr.strip()}")

    # Find what yt-dlp saved
    candidates = list(AUDIO_DIR.glob(f"{video_id}_raw.*"))
    if not candidates:
        raise RuntimeError("yt-dlp produced no output file")
    raw_file = candidates[0]

    # Convert to WAV
    ffmpeg_cmd = [
        "ffmpeg", "-y",
        "-i", str(raw_file),
        "-ar", "16000",
        "-ac", "1",
        "-c:a", "pcm_s16le",
        str(wav_file),
    ]
    log.info("Converting to WAV for %s", video_id)
    ff = subprocess.run(ffmpeg_cmd, capture_output=True, text=True, timeout=600)
    raw_file.unlink(missing_ok=True)
    if ff.returncode != 0:
        raise RuntimeError(f"ffmpeg conversion failed: {ff.stderr[-500:]}")

    return wav_file


# ---------------------------------------------------------------------------
# Whisper transcription
# ---------------------------------------------------------------------------

def transcribe(wav_file: Path, video_id: str) -> List[Dict[str, Any]]:
    """Run Whisper on the WAV file and return a list of segment dicts."""
    try:
        import whisper  # type: ignore
    except ImportError:
        raise RuntimeError(
            "openai-whisper is not installed. "
            "Run: pip install openai-whisper"
        )

    log.info("Loading Whisper model '%s'", WHISPER_MODEL)
    model = whisper.load_model(WHISPER_MODEL)
    log.info("Transcribing %s", wav_file)
    result = model.transcribe(str(wav_file), verbose=False)
    segments = []
    for i, seg in enumerate(result.get("segments", [])):
        segments.append({
            "id": i,
            "start": round(float(seg["start"]), 2),
            "end": round(float(seg["end"]), 2),
            "text": seg["text"].strip(),
        })
    return segments


# ---------------------------------------------------------------------------
# Save / load transcript
# ---------------------------------------------------------------------------

def save_transcript(
    video_id: str,
    metadata: Dict[str, Any],
    segments: List[Dict[str, Any]],
) -> None:
    plain = " ".join(s["text"] for s in segments)
    record = {
        "video_id": video_id,
        "title": metadata.get("title", ""),
        "channel": metadata.get("channel", ""),
        "duration": metadata.get("duration", 0),
        "thumbnail": metadata.get("thumbnail"),
        "segments": segments,
        "plain_text": plain,
        "created_at": time.time(),
    }
    path = transcript_path(video_id)
    path.write_text(json.dumps(record, ensure_ascii=False, indent=2), encoding="utf-8")
    log.info("Saved transcript to %s", path)


def load_transcript(video_id: str) -> Optional[Dict[str, Any]]:
    path = transcript_path(video_id)
    if not path.exists():
        return None
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except Exception:
        return None


# ---------------------------------------------------------------------------
# Full pipeline  (WAV deletion is handled by jobs.py right after transcribe)
# ---------------------------------------------------------------------------

def process_video(url: str, video_id: str) -> Dict[str, Any]:
    """
    Download + transcribe + save.  Returns the transcript record dict.
    NOTE: WAV cleanup is the caller's responsibility (see jobs._run_job).
    """
    metadata  = fetch_metadata(url)
    wav       = download_audio(url, video_id)
    segments  = transcribe(wav, video_id)
    save_transcript(video_id, metadata, segments)
    transcript = load_transcript(video_id)
    return transcript  # type: ignore[return-value]
