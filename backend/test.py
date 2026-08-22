from app.observability.audit import log_security_event


log_security_event(
    request_id="test-123",
    detector="pii",
    action="block",
    latency_ms=15.37,
    status="blocked"
)

print("Audit event logged successfully!")