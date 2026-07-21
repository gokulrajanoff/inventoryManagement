"""Routes package."""
from src.routes.items import router as items_router
from src.routes.system import router as system_router

__all__ = ["items_router", "system_router"]