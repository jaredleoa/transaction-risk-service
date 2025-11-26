import time
from typing import Callable

from fastapi import APIRouter, Response, Request
from prometheus_client import Counter, Histogram, generate_latest, CONTENT_TYPE_LATEST

router = APIRouter()

# HTTP-level metrics
REQUEST_COUNT = Counter(
    "http_requests_total",
    "Total HTTP requests",
    ["method", "endpoint", "http_status"],
)

REQUEST_LATENCY = Histogram(
    "http_request_latency_seconds",
    "HTTP request latency in seconds",
    ["method", "endpoint"],
)

# Risk-scoring specific metrics
RISK_SCORE_HISTOGRAM = Histogram(
    "risk_score",
    "Distribution of computed risk scores",
)

RULE_HIT_COUNTER = Counter(
    "risk_rule_hits_total",
    "Number of times a given risk rule was triggered",
    ["rule_name"],
)


@router.get("/metrics")
def metrics() -> Response:
    return Response(generate_latest(), media_type=CONTENT_TYPE_LATEST)


def timing_wrapper(
    request: Request, handler: Callable[[], Response]
) -> Response:
    start = time.perf_counter()
    try:
        response = handler()
    finally:
        duration = time.perf_counter() - start
        REQUEST_LATENCY.labels(
            method=request.method,
            endpoint=request.url.path,
        ).observe(duration)
    return response
