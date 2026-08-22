import threading


class SecurityMetrics:
    """
    Store and calculate security gateway metrics.
    """

    def __init__(self):
        self.total_requests = 0
        self.successful_requests = 0
        self.blocked_requests = 0
        self.llm_errors = 0
        self.rate_limited_requests = 0

        self.pii_detections = 0
        self.jailbreak_attempts = 0
        self.secret_detections = 0

        self.total_latency_ms = 0.0

        # Prevent race conditions when multiple requests
        # update metrics at the same time.
        self.lock = threading.Lock()

    def record_event(
        self,
        detector: str,
        action: str,
        status: str,
        latency_ms: float
    ):
        """
        Record one security gateway event.
        """

        with self.lock:

            self.total_requests += 1

            self.total_latency_ms += latency_ms

            # Request status
            if status == "success":
                self.successful_requests += 1

            elif status == "blocked":
                self.blocked_requests += 1

            elif status == "error":
                self.llm_errors += 1

            elif status == "rate_limited":
                self.rate_limited_requests += 1

            # Detector counts
            if detector == "pii":
                self.pii_detections += 1

            elif detector == "jailbreak":
                self.jailbreak_attempts += 1

            elif detector == "secret":
                self.secret_detections += 1

    def get_metrics(self) -> dict:
        """
        Return current gateway metrics.
        """

        with self.lock:

            average_latency = (
                self.total_latency_ms / self.total_requests
                if self.total_requests > 0
                else 0.0
            )

            return {
                "total_requests": self.total_requests,
                "successful_requests": self.successful_requests,
                "blocked_requests": self.blocked_requests,
                "llm_errors": self.llm_errors,
                "rate_limited_requests": self.rate_limited_requests,
                "pii_detections": self.pii_detections,
                "jailbreak_attempts": self.jailbreak_attempts,
                "secret_detections": self.secret_detections,
                "average_latency_ms": round(average_latency, 2)
            }


# Global metrics instance
metrics = SecurityMetrics()