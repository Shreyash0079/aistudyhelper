from __future__ import annotations
from typing import List, Optional, Any, Dict
from enum import Enum
from pydantic import BaseModel, HttpUrl, field_validator
import re


# ---------------------------------------------------------------------------
# Job status
# ---------------------------------------------------------------------------

class JobStatus(str, Enum):
    queued = "queued"
    downloading = "downloading"
    transcribing = "transcribing"
    ready = "ready"
    failed = "failed"


# ---------------------------------------------------------------------------
# Transcript
# ---------------------------------------------------------------------------

class TranscriptSegment(BaseModel):
    id: int
    start: float   # seconds
    end: float     # seconds
    text: str


class TranscriptResponse(BaseModel):
    video_id: str
    title: str
    channel: str
    duration: int           # seconds
    thumbnail: Optional[str] = None
    segments: List[TranscriptSegment]
    plain_text: str


# ---------------------------------------------------------------------------
# Job
# ---------------------------------------------------------------------------

class JobResponse(BaseModel):
    job_id: str
    video_id: str
    status: JobStatus
    error: Optional[str] = None
    transcript: Optional[TranscriptResponse] = None


# ---------------------------------------------------------------------------
# Summary / Notes
# ---------------------------------------------------------------------------

class Language(str, Enum):
    english = "english"
    marathi = "marathi"
    hindi = "hindi"


class SummaryRequest(BaseModel):
    video_id: str
    language: Language = Language.english


class SummaryResponse(BaseModel):
    video_id: str
    language: Language
    summary: str
    key_concepts: List[str]
    revision_notes: str


# ---------------------------------------------------------------------------
# Chat
# ---------------------------------------------------------------------------

class ChatMessage(BaseModel):
    role: str   # "user" | "assistant"
    content: str


class ChatRequest(BaseModel):
    video_id: str
    question: str
    history: List[ChatMessage] = []


class Citation(BaseModel):
    segment_id: int
    start: float
    text_preview: str


class ChatResponse(BaseModel):
    answer: str
    citations: List[Citation]
    insufficient_evidence: bool = False


# ---------------------------------------------------------------------------
# Quiz
# ---------------------------------------------------------------------------

class QuizOption(BaseModel):
    id: str    # "A" | "B" | "C" | "D"
    text: str


class QuizQuestion(BaseModel):
    id: int
    question: str
    options: List[QuizOption]
    # source_segment kept server-side, but returned in review
    source_start: Optional[float] = None


class QuizSession(BaseModel):
    session_id: str
    video_id: str
    questions: List[QuizQuestion]


class QuizSubmitRequest(BaseModel):
    session_id: str
    answers: Dict[str, str]   # question_id (str) -> option_id


class QuizResult(BaseModel):
    session_id: str
    correct: int
    total: int
    percentage: float
    review: List[QuizReviewItem]


class QuizReviewItem(BaseModel):
    question_id: int
    question: str
    your_answer: Optional[str]
    correct_answer: str
    explanation: str
    source_start: Optional[float] = None
    is_correct: bool


# ---------------------------------------------------------------------------
# PDF export
# ---------------------------------------------------------------------------

class PDFRequest(BaseModel):
    video_id: str
    language: Language = Language.english
    include_quiz_session_id: Optional[str] = None


# ---------------------------------------------------------------------------
# URL submission
# ---------------------------------------------------------------------------

class SubmitURLRequest(BaseModel):
    url: str

    @field_validator("url")
    @classmethod
    def validate_youtube(cls, v: str) -> str:
        patterns = [
            r"(?:https?://)?(?:www\.)?youtube\.com/watch\?.*v=([\w-]{11})",
            r"(?:https?://)?youtu\.be/([\w-]{11})",
            r"(?:https?://)?(?:www\.)?youtube\.com/shorts/([\w-]{11})",
        ]
        for p in patterns:
            if re.search(p, v):
                return v
        raise ValueError("Not a recognised YouTube URL")
