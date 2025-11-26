import time
import uuid

from fastapi import Request
from starlette.middleware.base import BaseHTTPMiddleware, RequestResponseEndpoint
from starlette.responses import Response

from .logging_config import correlation_id_var, logger
from .observability import REQUEST_COUNT


class CorrelationIdMiddleware(BaseHTTPMiddleware):
    """
    Middleware to inject a correlation ID into each request/response
    and to emit basic structured request logs and metrics.
    """

    async def dispatch(self, request: Request, call_next: RequestResponseEndpoint) -> Response:
        correlation_id = request.headers.get("X-Request-Id") or str(uuid.uuid4())
        token = correlation_id_var.set(correlation_id)
        start = time.perf_counter()

        try:
            response = await call_next(request)
        except Exception as exc:
            duration = time.perf_counter() - start
            REQUEST_COUNT.labels(
                method=request.method,
                endpoint=request.url.path,
                http_status="500",
            ).inc()
            logger.exception(
                "request_failed",
                extra={
                    "path": request.url.path,
                    "method": request.method,
                    "duration_ms": duration * 1000.0,
                },
            )
            correlation_id_var.reset(token)
            raise exc

        duration = time.perf_counter() - start

        REQUEST_COUNT.labels(
            method=request.method,
            endpoint=request.url.path,
            http_status=str(response.status_code),
        ).inc()

        logger.info(
            "request_completed",
            extra={
                "path": request.url.path,
                "method": request.method,
                "status_code": response.status_code,
                "duration_ms": duration * 1000.0,
            },
        )

        response.headers["X-Request-Id"] = correlation_id
        correlation_id_var.reset(token)

        return response
