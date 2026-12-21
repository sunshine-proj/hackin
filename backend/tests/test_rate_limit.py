from hackin_api.rate_limit import RateLimiter


def test_attempts_are_allowed_again_after_the_window() -> None:
    now = 0.0
    limiter = RateLimiter(limit=2, window=10, clock=lambda: now)

    assert [limiter.attempt("a") for _ in range(3)] == [True, True, False]
    assert limiter.attempt("b")

    now = 10.0
    assert limiter.attempt("a")
