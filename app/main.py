from fastapi import Depends, FastAPI

from .config import get_settings, Settings
from .dependencies import get_risk_engine, validate_api_key
from .logging_config import configure_logging
from .middleware import CorrelationIdMiddleware
from .observability import router as metrics_router
from .risk_engine import RiskEngine
from .schemas import ScoreRequest, ScoreResponse

# Configure logging once at import
configure_logging()

app = FastAPI(
    title="Transaction Risk Scoring Service",
    description="Minimal FinTech-themed platform service for transaction risk scoring.",
    version="0.2.0",
)


# Middleware and routers
app.add_middleware(CorrelationIdMiddleware)
app.include_router(metrics_router)


@app.get("/health")
def health(settings: Settings = Depends(get_settings)):
    return {"status": "ok", "environment": settings.environment}


@app.post("/score", response_model=ScoreResponse, dependencies=[Depends(validate_api_key)])
def score(
    request: ScoreRequest,
    risk_engine: RiskEngine = Depends(get_risk_engine),
) -> ScoreResponse:
    risk_score, _rules = risk_engine.score(request)
    return ScoreResponse(risk_score=risk_score)
