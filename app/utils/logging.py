"""Structured JSON logging."""

import json
import logging
import sys
import time
from typing import Any


def configure_logging(level: int = logging.INFO) -> None:
    root = logging.getLogger()
    root.setLevel(level)
    handler = logging.StreamHandler(sys.stdout)

    class JsonFormatter(logging.Formatter):
        def format(self, record: logging.LogRecord) -> str:
            payload: dict[str, Any] = {
                "timestamp": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime(record.created)),
                "level": record.levelname,
                "logger": record.name,
            }
            msg = record.getMessage()
            if msg.startswith("{") and msg.endswith("}"):
                try:
                    inner = json.loads(msg)
                    if isinstance(inner, dict):
                        payload.update(inner)
                        return json.dumps(payload, default=str)
                except json.JSONDecodeError:
                    pass
            payload["message"] = msg
            return json.dumps(payload, default=str)

    handler.setFormatter(JsonFormatter())
    root.handlers.clear()
    root.addHandler(handler)


def get_logger(name: str) -> logging.Logger:
    return logging.getLogger(name)


def log_event(logger: logging.Logger, **fields: Any) -> None:
    """Emit a single JSON log line (parsed by JsonFormatter)."""

    fields.setdefault(
        "timestamp",
        time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
    )
    logger.info(json.dumps(fields, default=str))
