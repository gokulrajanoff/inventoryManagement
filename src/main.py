"""Main application entry point."""
import importlib
import logging
import pkgutil
from fastapi import FastAPI
from src.config.settings import settings
from src.middleware.cors import setup_cors
from src.middleware.error_handler import setup_error_handlers
from src.database.mongodb import db

logger = logging.getLogger(__name__)


def _discover_routers() -> list:
    """Auto-discover and collect all routers from the routes package.

    Each router module must expose a variable named `router` (an APIRouter instance).
    """
    import src.routes as routes_pkg

    routers = []
    for importer, modname, ispkg in pkgutil.walk_packages(
        routes_pkg.__path__, prefix=f"{routes_pkg.__name__}."
    ):
        if ispkg:
            continue
        module = importlib.import_module(modname)
        router = getattr(module, "router", None)
        if router is not None:
            routers.append(router)
    return routers


def create_app() -> FastAPI:
    """Create and configure the FastAPI application."""
    app = FastAPI(
        title=settings.APP_NAME,
        version=settings.APP_VERSION,
        debug=settings.DEBUG,
    )

    @app.on_event("startup")
    async def startup():
        try:
            await db.connect()
        except Exception as exc:
            logger.warning("MongoDB connection unavailable during startup: %s", exc)

    @app.on_event("shutdown")
    async def shutdown():
        try:
            await db.close()
        except Exception as exc:
            logger.warning("MongoDB shutdown error: %s", exc)

    # Setup middleware
    setup_cors(app)
    setup_error_handlers(app)

    # Auto-discover and register all routers
    for router in _discover_routers():
        app.include_router(router)

    return app


app = create_app()


if __name__ == "__main__":
    import uvicorn

    uvicorn.run(
        "src.main:app",
        host=settings.HOST,
        port=settings.PORT,
        reload=settings.DEBUG,
    )