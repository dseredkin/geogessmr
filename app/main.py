import logging
from contextlib import asynccontextmanager
from typing import Dict

import uvicorn
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from adapter.model.base import Base
from di.dependencies import get_engine, get_settings
from api.routers import auth, balance, prediction, admin
from api.middleware.logging import LoggingMiddleware
from api.exceptions.handlers import register_exception_handlers

logging.basicConfig(level=logging.INFO, format="%(asctime)s — %(name)s — %(levelname)s — %(message)s")
logger = logging.getLogger(__name__)


@asynccontextmanager
async def lifespan(app: FastAPI):
    try:
        Base.metadata.create_all(get_engine())
        logger.info("Database tables created successfully")
    except Exception as e:
        logger.exception("Failed to initialize database")
    yield


app = FastAPI(
    title="ML Service API",
    description="API for machine learning service with geo-recognition",
    version="1.0.0",
    lifespan=lifespan
)

app.add_middleware(LoggingMiddleware)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

register_exception_handlers(app)
api_prefix = "/api/v1"
app.include_router(auth.router, prefix=api_prefix)
app.include_router(balance.router, prefix=api_prefix)
app.include_router(prediction.router, prefix=api_prefix)
app.include_router(admin.router, prefix=api_prefix)


@app.get("/health")
async def health_check() -> Dict[str, str]:
    logger.info("Health check requested")
    return {"status": "healthy"}


@app.get("/")
async def root():
    return {
        "message": "ML Service API",
        "version": "1.0.0",
        "docs": "/docs",
        "health": "/health"
    }


if __name__ == "__main__":
    s = get_settings()
    uvicorn.run(
        "main:app",
        host=s.app_host or "0.0.0.0",
        port=s.app_port or 8000,
        reload=s.app_reload or True
    )
