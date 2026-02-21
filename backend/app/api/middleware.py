"""Request timing, error handling, and observability middleware."""

from __future__ import annotations

import logging
import time
from typing import Callable

from fastapi import Request, Response
from fastapi.responses import JSONResponse
from starlette.middleware.base import BaseHTTPMiddleware

logger = logging.getLogger("pomodorino.api")


class TimingMiddleware(BaseHTTPMiddleware):
    """Log request duration and add X-Process-Time header."""

    async def dispatch(self, request: Request, call_next: Callable) -> Response:
        start = time.perf_counter()
        response: Response | None = None
        try:
            response = await call_next(request)
        except Exception as exc:
            duration_ms = (time.perf_counter() - start) * 1000
            logger.error(
                "%s %s failed after %.1fms: %s",
                request.method,
                request.url.path,
                duration_ms,
                exc,
            )
            response = JSONResponse(
                status_code=500,
                content={
                    "error": "internal_server_error",
                    "message": "An unexpected error occurred. Please try again.",
                },
            )
        finally:
            duration_ms = (time.perf_counter() - start) * 1000
            if response is not None:
                response.headers["X-Process-Time"] = f"{duration_ms:.1f}ms"
            logger.info(
                "%s %s %s %.1fms",
                request.method,
                request.url.path,
                response.status_code if response else "ERR",
                duration_ms,
            )

        # Report to Datadog custom metrics if available
        try:
            from app.api.metrics import record_request
            record_request(
                method=request.method,
                path=request.url.path,
                status=response.status_code if response else 500,
                duration_ms=duration_ms,
            )
        except Exception:
            pass  # Metrics are best-effort

        return response


class ErrorHandlingMiddleware(BaseHTTPMiddleware):
    """Catch unhandled exceptions and return consistent JSON error responses."""

    async def dispatch(self, request: Request, call_next: Callable) -> Response:
        try:
            return await call_next(request)
        except ValueError as exc:
            logger.warning("Validation error on %s: %s", request.url.path, exc)
            return JSONResponse(
                status_code=400,
                content={"error": "bad_request", "message": str(exc)},
            )
        except LookupError as exc:
            logger.warning("Not found on %s: %s", request.url.path, exc)
            return JSONResponse(
                status_code=404,
                content={"error": "not_found", "message": str(exc)},
            )
        except RuntimeError as exc:
            logger.error("Runtime error on %s: %s", request.url.path, exc)
            return JSONResponse(
                status_code=500,
                content={"error": "agent_error", "message": str(exc)},
            )
        except Exception as exc:
            logger.exception("Unhandled error on %s", request.url.path)
            return JSONResponse(
                status_code=500,
                content={
                    "error": "internal_server_error",
                    "message": "An unexpected error occurred.",
                },
            )
