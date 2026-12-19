import logging
from contextlib import asynccontextmanager

from fastapi import Depends, FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

from backend.config import get_settings
from backend.database import store
from backend.routes import analytics, auth as auth_routes, events, investigations, memories
from backend.services import auth
from backend.services.provider_errors import ProviderUnavailable

logging.basicConfig(level=logging.INFO)


@asynccontextmanager
async def lifespan(_: FastAPI):
    store.initialize()
    auth.initialize_users()
    yield


app = FastAPI(
    title="CyberSentinel AI API",
    description="Synthetic login investigation with human-reviewed persistent memory.",
    version="1.0.0",
    lifespan=lifespan,
)
app.add_middleware(
    CORSMiddleware,
    allow_origins=get_settings().cors_origins,
    allow_credentials=True,
    allow_methods=["GET", "POST"],
    allow_headers=["Content-Type", "Authorization"],
)


@app.exception_handler(ProviderUnavailable)
async def provider_error(_: Request, error: ProviderUnavailable) -> JSONResponse:
    return JSONResponse(status_code=503, content={"detail": str(error)})


@app.get("/api/health")
def health() -> dict:
    settings = get_settings()
    return {
        "status": "ok",
        "providers": {
            "groq_configured": bool(settings.groq_api_key),
            "hindsight_configured": bool(
                settings.hindsight_api_key
                and settings.hindsight_api_url
                and settings.hindsight_bank_id
            ),
        },
    }


app.include_router(events.router, dependencies=[Depends(auth.require_user)])
app.include_router(investigations.router, dependencies=[Depends(auth.require_user)])
app.include_router(memories.router, dependencies=[Depends(auth.require_user)])
app.include_router(analytics.router, dependencies=[Depends(auth.require_user)])
app.include_router(auth_routes.router)