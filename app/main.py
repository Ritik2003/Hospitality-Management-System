import logging

from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse

from app.api.v1.router import api_router
from app.core.config import settings
from app.core.exceptions import DuplicateResourceError, NotFoundError

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("hms")

app = FastAPI(
    title=settings.PROJECT_NAME,
    description="Production-style Hospital Management System API — FastAPI, PostgreSQL, Redis, Docker.",
    version="1.0.0",
)


@app.exception_handler(NotFoundError)
def not_found_handler(request: Request, exc: NotFoundError):
    return JSONResponse(status_code=404, content={"detail": exc.message})


@app.exception_handler(DuplicateResourceError)
def duplicate_handler(request: Request, exc: DuplicateResourceError):
    return JSONResponse(status_code=409, content={"detail": exc.message})


@app.get("/", tags=["Health"])
def root():
    return {"message": f"{settings.PROJECT_NAME} API is running"}


@app.get("/health", tags=["Health"])
def health_check():
    return {"status": "ok"}


app.include_router(api_router, prefix=settings.API_V1_PREFIX)
