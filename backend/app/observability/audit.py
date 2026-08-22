import json
import logging
from datetime import datetime, timezone
from logging.handlers import RotatingFileHandler
from pathlib import Path


LOG_DIR = Path("logs")
LOG_DIR.mkdir(exist_ok=True)

AUDIT_LOG_FILE = LOG_DIR / "audit.log"

# Rotate at 5 MB, keep 5 old files (audit.log.1 ... audit.log.5) instead of
# growing forever.
MAX_BYTES = 5 * 1024 * 1024
BACKUP_COUNT = 5


class JsonFormatter(logging.Formatter):
    def format(self, record):
        log_data = {
            "timestamp": datetime.now(timezone.utc).isoformat(),
            "level": record.levelname,
            **record.msg,
        }
        return json.dumps(log_data)


audit_logger = logging.getLogger("security_audit")
audit_logger.setLevel(logging.INFO)

if not audit_logger.handlers:
    file_handler = RotatingFileHandler(
        AUDIT_LOG_FILE, maxBytes=MAX_BYTES, backupCount=BACKUP_COUNT
    )
    file_handler.setFormatter(JsonFormatter())
    audit_logger.addHandler(file_handler)


def log_security_event(
    request_id: str,
    detector: str,
    action: str,
    latency_ms: float,
    status: str,
    stage: str = None,
    method: str = None,
    reason: str = None,
):
    """
    Record a security-related audit event.

    stage  — which pipeline stage this happened at (input_guard / llm / output_guard)
    method — how it was detected (regex / llm_judge), when applicable
    reason — short human-readable reason, truncated to avoid logging
             large payloads or user content verbatim
    """

    audit_logger.info(
        {
            "request_id": request_id,
            "stage": stage,
            "detector": detector,
            "method": method,
            "action": action,
            "latency_ms": round(latency_ms, 2),
            "status": status,
            "reason": (reason[:200] if reason else None),
        }
    )


def get_recent_events(limit: int = 20) -> list[dict]:
    """
    Read the most recent audit events from the log file, newest first.
    Powers a lightweight "recent activity" API without a database.
    """

    if not AUDIT_LOG_FILE.exists():
        return []

    with open(AUDIT_LOG_FILE, "r", encoding="utf-8") as f:
        lines = f.readlines()

    events = []
    for line in reversed(lines):
        line = line.strip()
        if not line:
            continue
        try:
            events.append(json.loads(line))
        except json.JSONDecodeError:
            continue
        if len(events) >= limit:
            break

    return events