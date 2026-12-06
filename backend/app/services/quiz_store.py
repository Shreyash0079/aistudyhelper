"""
Quiz session store (in-memory).
Keeps answer keys server-side; prevents repeated-submission score inflation.
"""
from __future__ import annotations

import uuid
from typing import Dict, List, Any, Optional


class QuizSessionData:
    def __init__(
        self,
        session_id: str,
        video_id: str,
        questions: List[Dict[str, Any]],  # full question dicts with correct_answer
    ) -> None:
        self.session_id = session_id
        self.video_id = video_id
        self.questions = questions        # includes correct_answer, explanation, source_start
        self.submitted: bool = False
        self.answers: Optional[Dict[str, str]] = None  # question_id -> option_id

    def public_questions(self) -> List[Dict[str, Any]]:
        """Strip answer key before sending to client."""
        out = []
        for i, q in enumerate(self.questions):
            out.append({
                "id": i,
                "question": q["question"],
                "options": q["options"],
                "source_start": q.get("source_start"),
            })
        return out


_sessions: Dict[str, QuizSessionData] = {}


def create_session(video_id: str, questions: List[Dict[str, Any]]) -> QuizSessionData:
    sid = str(uuid.uuid4())
    session = QuizSessionData(sid, video_id, questions)
    _sessions[sid] = session
    return session


def get_session(session_id: str) -> Optional[QuizSessionData]:
    return _sessions.get(session_id)
