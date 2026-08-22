import json
import logging
from datetime import datetime, timezone
from pathlib import Path


# Create logs directory
LOG_DIR = Path("logs")
LOG_DIR.mkdir(exist_ok=True)

AUDIT_LOG_FILE = LOG_DIR / "audit.log"


class JsonFormatter(logging.Formatter):
    def format(self, record):
        log_data = {
            "timestamp": datetime.now(timezone.utc).isoformat(),
            "level": record.levelname,
            **record.msg
        }

        return json.dumps(log_data)


# Create logger
audit_logger = logging.getLogger("security_audit")
audit_logger.setLevel(logging.INFO)

# Prevent duplicate handlers
if not audit_logger.handlers:
    file_handler = logging.FileHandler(AUDIT_LOG_FILE)

    file_handler.setFormatter(JsonFormatter())

    audit_logger.addHandler(file_handler)


def log_security_event(
    request_id: str,
    detector: str,
    action: str,
    latency_ms: float,
    status: str
):
    """
    Record a security-related event.
    """

    audit_logger.info({
        "request_id": request_id,
        "detector": detector,
        "action": action,
        "latency_ms": round(latency_ms, 2),
        "status": status
    })