"""
Simple TF-IDF-based retrieval over transcript segments.
Keeps context scoped to a single video (video_id key).
"""
from __future__ import annotations

import math
import re
from collections import Counter
from typing import Dict, List, Any, Optional


# ---------------------------------------------------------------------------
# Text utils
# ---------------------------------------------------------------------------

def _tokenize(text: str) -> List[str]:
    return re.findall(r"\b\w+\b", text.lower())


def _tf(tokens: List[str]) -> Dict[str, float]:
    count = Counter(tokens)
    total = max(len(tokens), 1)
    return {w: c / total for w, c in count.items()}


# ---------------------------------------------------------------------------
# In-memory index (per video)
# ---------------------------------------------------------------------------

class TranscriptIndex:
    def __init__(self, segments: List[Dict[str, Any]]) -> None:
        self.segments = segments
        # Build TF-IDF index
        self._doc_tokens: List[List[str]] = []
        self._tfs: List[Dict[str, float]] = []
        for seg in segments:
            tokens = _tokenize(seg.get("text", ""))
            self._doc_tokens.append(tokens)
            self._tfs.append(_tf(tokens))

        # IDF
        N = len(segments)
        df: Dict[str, int] = {}
        for tokens in self._doc_tokens:
            for w in set(tokens):
                df[w] = df.get(w, 0) + 1
        self._idf: Dict[str, float] = {
            w: math.log((N + 1) / (n + 1)) + 1 for w, n in df.items()
        }

    def search(self, query: str, top_k: int = 5) -> List[Dict[str, Any]]:
        q_tokens = _tokenize(query)
        scores: List[float] = []
        for i, tf in enumerate(self._tfs):
            score = sum(
                tf.get(w, 0.0) * self._idf.get(w, 0.0) for w in q_tokens
            )
            scores.append(score)
        ranked = sorted(range(len(scores)), key=lambda i: scores[i], reverse=True)
        results = []
        for idx in ranked[:top_k]:
            if scores[idx] > 0:
                seg = self.segments[idx]
                results.append({
                    "id": seg["id"],
                    "start": seg["start"],
                    "end": seg["end"],
                    "text": seg["text"],
                    "score": scores[idx],
                })
        return results


# ---------------------------------------------------------------------------
# Index registry (keyed by video_id)
# ---------------------------------------------------------------------------

_indices: Dict[str, TranscriptIndex] = {}


def get_or_build_index(video_id: str, segments: List[Dict[str, Any]]) -> TranscriptIndex:
    if video_id not in _indices:
        _indices[video_id] = TranscriptIndex(segments)
    return _indices[video_id]


def invalidate_index(video_id: str) -> None:
    _indices.pop(video_id, None)


def retrieve(
    video_id: str,
    query: str,
    segments: List[Dict[str, Any]],
    top_k: int = 5,
) -> List[Dict[str, Any]]:
    idx = get_or_build_index(video_id, segments)
    return idx.search(query, top_k=top_k)
