from fastapi import APIRouter
from app.services.llm import is_llm_available, get_active_provider

router = APIRouter(prefix="/api/health", tags=["health"])


@router.get("")
async def health():
    return {
        "status": "ok",
        "llm_available": is_llm_available(),
        "active_provider": get_active_provider(),
    }
