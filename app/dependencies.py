import time
from functools import lru_cache
from typing import Dict, List, Tuple

from fastapi import Depends, HTTPException, Request, status

from .config import Settings, get_settings
from .risk_engine import RiskEngine

# In-memory rate limiting store: (client_ip, endpoint) -> list[timestamps]
_rate_limit_store: Dict[Tuple[str, str], List[float]] = {}


@lru_cache
def get_risk_engine() -> RiskEngine:
    settings: Settings = get_settings()
    countries = {c.strip() for c in settings.high_risk_countries.split(",") if c.strip()}
    merchants = {m.strip() for m in settings.high_risk_merchants.split(",") if m.strip()}
    return RiskEngine(high_risk_countries=countries, high_risk_merchants=merchants)


async def validate_api_key(
    request: Request,
    settings: Settings = Depends(get_settings),
) -> None:
    """
    Minimal API key and rate limiting guard for /score.
    - Checks X-API-Key header matches configured key.
    - Applies naive, per-minute rate limit per client IP and endpoint.
    """
    api_key = request.headers.get("X-API-Key")
    if api_key != settings.api_key:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid API key",
        )

    client_ip = request.client.host if request.client else "unknown"
    endpoint = request.url.path
    key = (client_ip, endpoint)

    now = time.time()
    window_start = now - 60.0

    timestamps = _rate_limit_store.get(key, [])
    # Remove events outside the 60-second window
    timestamps = [ts for ts in timestamps if ts >= window_start]

    if len(timestamps) >= settings.rate_limit_per_minute:
        raise HTTPException(
            status_code=status.HTTP_429_TOO_MANY_REQUESTS,
            detail="Rate limit exceeded",
        )

    timestamps.append(now)
    _rate_limit_store[key] = timestamps
