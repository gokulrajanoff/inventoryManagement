"""System API routes."""
from fastapi import APIRouter
from src.config.settings import settings

router = APIRouter(tags=["system"])


@router.get("/")
async def read_root():
    return {
        "message": f"Welcome to {settings.APP_NAME}!",
        "version": settings.APP_VERSION,
    }


@router.get("/health")
async def health_check():
    return {"status": "healthy"}