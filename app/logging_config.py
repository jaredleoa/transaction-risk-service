import json
import logging
import sys
from typing import Any, Dict, Optional

import contextvars

# Context variable to hold correlation ID for structured logs
correlation_id_var: contextvars.ContextVar[Optional[str]] = contextvars.ContextVar(
    "correlation_id", default=None
)


class JsonFormatter(logging.Formatter):
    def format(self, record: logging.LogRecord) -> str:  # type: ignore[override]
        log_record: Dict[str, Any] = {
            "message": record.getMessage(),
            "level": record.levelname,
            "logger": record.name,
            "timestamp": self.formatTime(record, datefmt="%Y-%m-%dT%H:%M:%S"),
        }

        correlation_id = correlation_id_var.get()
        if correlation_id:
            log_record["correlation_id"] = correlation_id

        # Attach extra fields if present
        for key, value in record.__dict__.items():
            if key.startswith("_"):
                continue
            if key in ("message", "args", "levelname", "levelno", "pathname",
                       "filename", "module", "exc_info", "exc_text", "stack_info",
                       "lineno", "funcName", "created", "msecs", "relativeCreated",
                       "thread", "threadName", "processName", "process"):
                continue
            if key not in log_record:
                log_record[key] = value

        return json.dumps(log_record)


def configure_logging() -> logging.Logger:
    logger = logging.getLogger("transaction-risk-service")
    logger.setLevel(logging.INFO)

    # Avoid duplicate handlers if configure_logging is called multiple times
    if not logger.handlers:
        handler = logging.StreamHandler(sys.stdout)
        formatter = JsonFormatter()
        handler.setFormatter(formatter)
        logger.addHandler(handler)
        logger.propagate = False

    return logger


logger = logging.getLogger("transaction-risk-service")
