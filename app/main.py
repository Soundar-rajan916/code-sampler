import logging

from fastapi import FastAPI, Request, status
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from starlette.exceptions import HTTPException as StarletteHTTPException

from app.api import router
from app.config import get_settings
from app.groq_service import GroqTimeoutException, InvalidLLMResponseException
from app.utils import configure_logging


settings = get_settings()
configure_logging(settings.log_level)
logger = logging.getLogger(__name__)

app = FastAPI(
    title=settings.app_name,
    version=settings.app_version,
    description="Accepts scraped documentation JSON and returns only extracted executable code examples using Groq.",
)

app.include_router(router)


@app.get("/", tags=["meta"], summary="API entrypoint")
async def root() -> dict[str, str]:
    # ponytail: cheap hint for the common wrong-path case.
    return {
        "message": "Use POST /extract-code or open /docs.",
        "docs": "/docs",
    }


@app.get("/health", tags=["health"], summary="Health check")
async def health_check() -> dict[str, str]:
    return {"status": "ok"}


@app.exception_handler(RequestValidationError)
async def request_validation_exception_handler(
    request: Request,
    exc: RequestValidationError,
) -> JSONResponse:
    has_json_error = any(error.get("type") == "json_invalid" for error in exc.errors())
    status_code = 400 if has_json_error else 422
    detail = "Invalid JSON" if has_json_error else exc.errors()
    return JSONResponse(status_code=status_code, content={"detail": detail})


@app.exception_handler(GroqTimeoutException)
async def groq_timeout_exception_handler(
    request: Request,
    exc: GroqTimeoutException,
) -> JSONResponse:
    return JSONResponse(status_code=504, content={"detail": str(exc)})


@app.exception_handler(InvalidLLMResponseException)
async def invalid_llm_response_exception_handler(
    request: Request,
    exc: InvalidLLMResponseException,
) -> JSONResponse:
    return JSONResponse(status_code=500, content={"detail": str(exc)})


@app.exception_handler(StarletteHTTPException)
async def http_exception_handler(request: Request, exc: StarletteHTTPException) -> JSONResponse:
    if exc.status_code == status.HTTP_404_NOT_FOUND:
        return JSONResponse(
            status_code=404,
            content={
                "detail": "Not Found. Use POST /extract-code or open /docs.",
            },
        )
    return JSONResponse(status_code=exc.status_code, content={"detail": exc.detail})


@app.exception_handler(Exception)
async def unhandled_exception_handler(request: Request, exc: Exception) -> JSONResponse:
    logger.exception("Unhandled server error", exc_info=exc)
    return JSONResponse(status_code=500, content={"detail": "Internal server error"})
