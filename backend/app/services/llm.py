"""
LLM service — Ollama (local llama3.2) with automatic Groq fallback.

Priority:
  1. If LLM_PROVIDER=ollama  → try Ollama first, fall back to Groq on error
  2. If LLM_PROVIDER=groq    → use Groq directly
  3. If both fail             → raise with a clear message

Ollama health is checked once per request (fast /api/tags ping).
If Ollama is unreachable, Groq is used automatically — no restart needed.
"""
from __future__ import annotations

import json
import logging
import re
from typing import Any, Dict, List, Optional

from app.config import (
    LLM_PROVIDER,
    GROQ_API_KEY, GROQ_MODEL,
    OLLAMA_BASE_URL, OLLAMA_MODEL,
)

log = logging.getLogger(__name__)

# ── provider selection ─────────────────────────────────────────────────────

def _generate(prompt: str, system: str = "", temperature: float = 0.3) -> str:
    """
    Generate text.
    groq  → Groq cloud first, fall back to Ollama on error
    ollama → Ollama first, fall back to Groq on error
    """
    if LLM_PROVIDER == "groq":
        try:
            return _generate_groq(prompt, system, temperature)
        except Exception as e:
            log.warning("Groq failed (%s), trying Ollama fallback", e)
            if _ollama_alive():
                return _generate_ollama(prompt, system, temperature)
            raise

    # ollama mode
    if _ollama_alive():
        try:
            return _generate_ollama(prompt, system, temperature)
        except Exception as e:
            log.warning("Ollama failed (%s), falling back to Groq", e)
    else:
        log.warning("Ollama not reachable, using Groq fallback")
    return _generate_groq(prompt, system, temperature)


def is_llm_available() -> bool:
    if _ollama_alive():
        return True
    return bool(GROQ_API_KEY and GROQ_API_KEY not in ("", "your_groq_api_key_here"))


def get_active_provider() -> str:
    if LLM_PROVIDER == "groq" and GROQ_API_KEY and GROQ_API_KEY not in ("", "your_groq_api_key_here"):
        # strip vendor prefix for display: "qwen/qwen3.8-27b" -> "qwen3.8-27b"
        display = GROQ_MODEL.split("/")[-1]
        return f"groq/{display}"
    if _ollama_alive():
        return f"ollama/{OLLAMA_MODEL}"
    return "none"


# ── Ollama ─────────────────────────────────────────────────────────────────

def _ollama_alive() -> bool:
    try:
        import httpx
        with httpx.Client(timeout=httpx.Timeout(4.0)) as c:
            return c.get(f"{OLLAMA_BASE_URL}/api/tags").status_code == 200
    except Exception:
        return False


def _generate_ollama(prompt: str, system: str, temperature: float) -> str:
    import httpx
    payload: Dict[str, Any] = {
        "model": OLLAMA_MODEL,
        "prompt": prompt,
        "stream": False,
        "options": {"temperature": temperature},
    }
    if system:
        payload["system"] = system
    with httpx.Client(timeout=httpx.Timeout(300.0)) as client:
        resp = client.post(f"{OLLAMA_BASE_URL}/api/generate", json=payload)
    resp.raise_for_status()
    return resp.json().get("response", "").strip()


# ── Groq ───────────────────────────────────────────────────────────────────

def _generate_groq(prompt: str, system: str, temperature: float) -> str:
    try:
        from groq import Groq
    except ImportError:
        raise RuntimeError("groq package not installed. Run: pip install groq")

    if not GROQ_API_KEY or GROQ_API_KEY in ("", "your_groq_api_key_here"):
        raise RuntimeError(
            "Neither Ollama nor Groq is available.\n"
            "• Start Ollama: ollama serve\n"
            "• Or set GROQ_API_KEY in backend/.env (free at https://console.groq.com)"
        )

    client = Groq(api_key=GROQ_API_KEY)
    messages: List[Dict[str, str]] = []
    if system:
        messages.append({"role": "system", "content": system})
    messages.append({"role": "user", "content": prompt})

    resp = client.chat.completions.create(
        model=GROQ_MODEL,
        messages=messages,
        temperature=temperature,
        max_tokens=900,   # stay under free-tier output limits
    )
    return resp.choices[0].message.content.strip()


# ── chunking ───────────────────────────────────────────────────────────────

CHUNK_SIZE    = 3000
CHUNK_OVERLAP = 200

LANGUAGE_INSTRUCTION = {
    "english": "Respond entirely in English.",
    "marathi": "Respond entirely in Marathi (मराठी).",
    "hindi":   "Respond entirely in Hindi (हिंदी).",
}


def _chunk_text(text: str) -> List[str]:
    if len(text) <= CHUNK_SIZE:
        return [text]
    chunks: List[str] = []
    start = 0
    while start < len(text):
        chunks.append(text[start: start + CHUNK_SIZE])
        start += CHUNK_SIZE - CHUNK_OVERLAP
    return chunks


# ── summary ────────────────────────────────────────────────────────────────

def summarise_transcript(plain_text: str, language: str = "english") -> Dict[str, Any]:
    lang_instr = LANGUAGE_INSTRUCTION.get(language, LANGUAGE_INSTRUCTION["english"])
    chunks = _chunk_text(plain_text)

    if len(chunks) == 1:
        combined = plain_text
    else:
        parts = []
        for i, chunk in enumerate(chunks):
            log.info("Summarising chunk %d/%d", i + 1, len(chunks))
            p = (
                f"Summarise this lecture excerpt in 2-4 sentences. "
                f"{lang_instr}\n\n{chunk}"
            )
            parts.append(_generate(p))
        combined = "\n\n".join(parts)

    system = (
        "You are an expert educational content analyser. "
        "Always ground your output strictly in the provided transcript. "
        f"{lang_instr}"
    )
    prompt = f"""Given the following lecture content, produce a JSON object with these exact keys:
- "summary": a concise paragraph summary (4-6 sentences)
- "key_concepts": a JSON array of 5-8 strings, each "<Term>: <brief explanation>"
- "revision_notes": a single string with bullet points separated by newlines, minimum 5 points

Transcript:
{combined}

Return ONLY valid JSON. No markdown fences, no extra text."""

    raw = _generate(prompt, system=system)
    parsed = _parse_json_flexible(raw)

    # parsed might be a dict (correct) or a list (model mistake) or None
    if isinstance(parsed, list):
        # sometimes model returns [{...}]
        parsed = parsed[0] if parsed and isinstance(parsed[0], dict) else {}
    if not isinstance(parsed, dict):
        parsed = {}

    result: Dict[str, Any] = {
        "summary":        parsed.get("summary", combined[:600]),
        "key_concepts":   parsed.get("key_concepts", []),
        "revision_notes": parsed.get("revision_notes", ""),
    }

    # normalise key_concepts → list[str]
    kc = result["key_concepts"]
    if isinstance(kc, list):
        result["key_concepts"] = [
            c if isinstance(c, str) else f"{c.get('term','')}: {c.get('explanation','')}"
            for c in kc
        ]
    else:
        result["key_concepts"] = []

    # normalise revision_notes → str
    rn = result["revision_notes"]
    if isinstance(rn, list):
        result["revision_notes"] = "\n".join(f"• {r}" for r in rn)
    elif not isinstance(rn, str):
        result["revision_notes"] = str(rn)

    return result


# ── quiz ───────────────────────────────────────────────────────────────────

def generate_quiz(
    plain_text: str,
    segments: List[Dict],
    num_questions: int = 5,
) -> List[Dict[str, Any]]:
    excerpt = plain_text[:6000]
    system = (
        "You are an expert quiz author for educational videos. "
        "Generate questions strictly grounded in the provided transcript."
    )
    prompt = f"""Create exactly {num_questions} multiple-choice questions from this lecture transcript.

Rules:
- Each question has exactly 4 options: A, B, C, D
- Exactly one correct answer
- Include a brief explanation for the correct answer

Return a JSON array ONLY. Each element:
{{
  "question": "...",
  "options": [{{"id":"A","text":"..."}},{{"id":"B","text":"..."}},{{"id":"C","text":"..."}},{{"id":"D","text":"..."}}],
  "correct_answer": "A",
  "explanation": "..."
}}

Transcript:
{excerpt}

Return ONLY the JSON array, no markdown, no extra text."""

    for attempt in range(2):
        raw = _generate(prompt, system=system, temperature=0.4)
        questions = _parse_json_array(raw)
        validated = _validate_quiz(questions)
        if validated:
            return _attach_timestamps(validated, segments)
        log.warning("Quiz attempt %d invalid, retrying", attempt + 1)

    raise ValueError("Failed to generate valid quiz after 2 attempts.")


def _validate_quiz(questions: List) -> Optional[List[Dict]]:
    if not isinstance(questions, list) or not questions:
        return None
    out = []
    for q in questions:
        if not isinstance(q, dict):
            continue
        if not all(k in q for k in ("question", "options", "correct_answer")):
            continue
        opts = q.get("options", [])
        if not isinstance(opts, list) or len(opts) != 4:
            continue
        ids = {o.get("id") for o in opts if isinstance(o, dict)}
        if ids != {"A", "B", "C", "D"}:
            continue
        if q.get("correct_answer") not in {"A", "B", "C", "D"}:
            continue
        out.append(q)
    return out or None


def _attach_timestamps(questions: List[Dict], segments: List[Dict]) -> List[Dict]:
    for q in questions:
        q["source_start"] = None
        words = set(re.findall(r"\w+", q.get("question", "").lower()))
        best_score, best_seg = 0, None
        for seg in segments:
            seg_words = set(re.findall(r"\w+", seg.get("text", "").lower()))
            score = len(words & seg_words)
            if score > best_score:
                best_score, best_seg = score, seg
        if best_seg and best_score >= 2:
            q["source_start"] = best_seg.get("start")
    return questions


# ── chat ───────────────────────────────────────────────────────────────────

def answer_question(
    question: str,
    retrieved_chunks: List[Dict[str, Any]],
    history: Optional[List[Dict]] = None,
) -> Dict[str, Any]:
    if not retrieved_chunks:
        return {
            "answer": "I don't have enough information in the transcript to answer that.",
            "source_ids": [],
            "insufficient_evidence": True,
        }

    context = "\n".join(
        f"[{c['start']:.1f}s-{c['end']:.1f}s] (id={c['id']}): {c['text']}"
        for c in retrieved_chunks
    )
    history_text = ""
    if history:
        for m in history[-6:]:
            role = "Student" if m.get("role") == "user" else "Assistant"
            history_text += f"{role}: {m.get('content', '')}\n"

    system = (
        "You are a knowledgeable teaching assistant. "
        "Answer ONLY using the provided transcript excerpts. "
        "If not enough information exists, say so explicitly."
    )
    prompt = f"""Use the transcript excerpts to answer the student's question.

Transcript excerpts:
{context}

{f"Previous conversation:{chr(10)}{history_text}" if history_text else ""}
Student question: {question}

Respond with ONLY a JSON object:
{{
  "answer": "your detailed answer",
  "source_ids": [list of integer chunk ids used],
  "insufficient_evidence": false
}}

If not enough evidence, set "insufficient_evidence": true.
Return ONLY valid JSON."""

    raw = _generate(prompt, system=system)
    return _parse_json_response(raw, {
        "answer": raw,
        "source_ids": [],
        "insufficient_evidence": False,
    })


# ── JSON helpers ───────────────────────────────────────────────────────────

def _extract_json(text: str) -> str:
    """Strip markdown fences and extract first JSON object or array.
    Prefers arrays over objects when both appear at the same nesting level."""
    text = re.sub(r"```(?:json)?", "", text).replace("```", "").strip()
    # Strip <think>...</think> reasoning blocks
    text = re.sub(r"<think>.*?</think>", "", text, flags=re.DOTALL).strip()

    # Find positions of first [ and {
    arr_pos = text.find("[")
    obj_pos = text.find("{")

    # Decide which to try first
    if arr_pos == -1 and obj_pos == -1:
        return text
    if arr_pos == -1:
        candidates = [("{", "}")]
    elif obj_pos == -1:
        candidates = [("[", "]")]
    elif arr_pos < obj_pos:
        candidates = [("[", "]"), ("{", "}")]
    else:
        candidates = [("{", "}"), ("[", "]")]

    for s_ch, e_ch in candidates:
        s = text.find(s_ch)
        if s == -1:
            continue
        depth = 0
        for i, ch in enumerate(text[s:], s):
            if ch == s_ch:
                depth += 1
            elif ch == e_ch:
                depth -= 1
                if depth == 0:
                    return text[s: i + 1]
    return text


def _parse_json_flexible(raw: str):
    """Parse JSON — returns dict, list, or None. Never raises."""
    try:
        return json.loads(_extract_json(raw))
    except Exception:
        log.warning("LLM JSON parse failed: %s", raw[:300])
        return None


def _parse_json_response(raw: str, default: Dict) -> Dict:
    result = _parse_json_flexible(raw)
    if isinstance(result, dict):
        return result
    if isinstance(result, list) and result and isinstance(result[0], dict):
        return result[0]
    return default


def _parse_json_array(raw: str) -> List:
    result = _parse_json_flexible(raw)
    if isinstance(result, list):
        return result
    if isinstance(result, dict):
        for v in result.values():
            if isinstance(v, list):
                return v
    return []
