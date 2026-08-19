from __future__ import annotations

from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

from app.api.routes import router
from app.config import ConfigError, get_settings
from app.database import DatabaseConnectionError, Neo4jDatabase
from app.repositories.graph_repository import GraphRepository
from app.services.investigation_service import InvestigationService, NotFoundError


def create_app(service_override: InvestigationService | None = None) -> FastAPI:
    @asynccontextmanager
    async def lifespan(app: FastAPI):
        if service_override is not None:
            yield
            return

        db: Neo4jDatabase | None = None
        try:
            settings = get_settings()
            db = Neo4jDatabase(settings)
            db.verify()
            app.state.investigation_service = InvestigationService(GraphRepository(db))
            yield
        except ConfigError as exc:
            app.state.startup_error = str(exc)
            yield
        except DatabaseConnectionError as exc:
            app.state.startup_error = str(exc)
            yield
        finally:
            if db is not None:
                db.close()

    app = FastAPI(title="IncidentGraph API", lifespan=lifespan)
    if service_override is not None:
        app.state.investigation_service = service_override
    app.add_middleware(
        CORSMiddleware,
        allow_origins=["*"],
        allow_methods=["*"],
        allow_headers=["*"],
    )

    @app.middleware("http")
    async def guard_startup_errors(request, call_next):
        startup_error = getattr(request.app.state, "startup_error", None)
        if startup_error:
            return JSONResponse(status_code=503, content={"detail": startup_error})
        return await call_next(request)

    @app.exception_handler(NotFoundError)
    async def handle_not_found(_, exc: NotFoundError):
        return JSONResponse(status_code=404, content={"detail": str(exc)})

    @app.exception_handler(DatabaseConnectionError)
    async def handle_database_error(_, exc: DatabaseConnectionError):
        return JSONResponse(status_code=503, content={"detail": str(exc)})

    @app.exception_handler(ConfigError)
    async def handle_config_error(_, exc: ConfigError):
        return JSONResponse(status_code=503, content={"detail": str(exc)})

    app.include_router(router)
    return app


app = create_app()
