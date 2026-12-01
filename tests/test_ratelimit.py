from starlette.requests import Request

from kavach.ratelimit import RateLimiter, client_ip


def _request(headers: dict[str, str]) -> Request:
    raw = [(k.lower().encode(), v.encode()) for k, v in headers.items()]
    return Request({"type": "http", "headers": raw, "client": ("127.0.0.1", 5000)})


def test_cloudflare_header_wins_over_forwarded_for():
    req = _request({"CF-Connecting-IP": "203.0.113.7", "X-Forwarded-For": "1.2.3.4, 203.0.113.7"})
    assert client_ip(req) == "203.0.113.7"


def test_falls_back_to_forwarded_for_then_socket():
    assert client_ip(_request({"X-Forwarded-For": "198.51.100.2, 10.0.0.1"})) == "198.51.100.2"
    assert client_ip(_request({})) == "127.0.0.1"


def test_limiter_window():
    limiter = RateLimiter(limit=2, window_seconds=60)
    assert limiter.check("a", now=0) and limiter.check("a", now=1)
    assert not limiter.check("a", now=2)
    assert limiter.check("b", now=2)
    assert limiter.check("a", now=61.5)
