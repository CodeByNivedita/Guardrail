import time

from app.gateway.rate_limiter import SlidingWindowRateLimiter


def test_allows_requests_up_to_limit():
    limiter = SlidingWindowRateLimiter(max_requests=3, window_seconds=60)
    for _ in range(3):
        allowed, _ = limiter.check("client-a")
        assert allowed is True


def test_blocks_once_limit_exceeded():
    limiter = SlidingWindowRateLimiter(max_requests=3, window_seconds=60)
    for _ in range(3):
        limiter.check("client-a")

    allowed, retry_after = limiter.check("client-a")
    assert allowed is False
    assert retry_after > 0


def test_different_clients_are_tracked_independently():
    limiter = SlidingWindowRateLimiter(max_requests=1, window_seconds=60)
    allowed_a, _ = limiter.check("client-a")
    allowed_b, _ = limiter.check("client-b")
    assert allowed_a is True
    assert allowed_b is True


def test_window_expiry_allows_new_requests():
    limiter = SlidingWindowRateLimiter(max_requests=1, window_seconds=0.1)
    limiter.check("client-a")
    time.sleep(0.15)
    allowed, _ = limiter.check("client-a")
    assert allowed is True