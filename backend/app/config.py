import os
from pathlib import Path
from dotenv import load_dotenv

load_dotenv()

BASE_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = Path(os.getenv("DATA_DIR", str(BASE_DIR / "data")))
TRANSCRIPTS_DIR = DATA_DIR / "transcripts"
AUDIO_DIR       = DATA_DIR / "audio"
PDFS_DIR        = DATA_DIR / "pdfs"

# ── LLM ──────────────────────────────────────────────────────────────
LLM_PROVIDER: str  = os.getenv("LLM_PROVIDER", "groq")          # "groq" | "ollama"
GROQ_API_KEY: str  = os.getenv("GROQ_API_KEY", "")
GROQ_MODEL: str    = os.getenv("GROQ_MODEL", "llama-3.3-70b-versatile")

OLLAMA_BASE_URL: str = os.getenv("OLLAMA_BASE_URL", "http://localhost:11434")
OLLAMA_MODEL: str    = os.getenv("OLLAMA_MODEL", "llama3.2")

# ── Whisper ───────────────────────────────────────────────────────────
WHISPER_MODEL: str = os.getenv("WHISPER_MODEL", "base")

# ── Storage ───────────────────────────────────────────────────────────
TRANSCRIPT_RETENTION_HOURS: int = int(os.getenv("TRANSCRIPT_RETENTION_HOURS", "24"))
STORAGE_CAP_GB: float           = float(os.getenv("STORAGE_CAP_GB", "5"))

FRONTEND_ORIGIN: str = os.getenv("FRONTEND_ORIGIN", "http://localhost:5173")

for _dir in (TRANSCRIPTS_DIR, AUDIO_DIR, PDFS_DIR):
    _dir.mkdir(parents=True, exist_ok=True)
