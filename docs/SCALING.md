# Performance and scaling

What one instance can handle today, where it breaks first, and what I'd change to go from a
free-tier demo to something like a million checks a day.

## Load test

`scripts/load/locustfile.py` simulates people using the web app: mostly `POST /check` with
the 32 sample messages (Hindi and English), plus page loads, the scam guide and `/health`.
Each simulated user waits 0.5–2 s between actions.

Setup: one uvicorn worker on a laptop (8-core Intel i5, Windows), locust on the same machine.
LLM, online link checks, database and rate limits off, so the numbers measure Kavach itself.

| Users | Requests/s | `/check` p50 | `/check` p95 | `/check` p99 | Failures |
|---|---|---|---|---|---|
| 50 | 41 | 6 ms | 16 ms | 220 ms | 0 / 1,760 |
| 200 | 154 | 9 ms | 42 ms | 200 ms | 0 / 6,809 |
| 500 | 322 | 130 ms | 540 ms | 660 ms | 0 / 13,985 |

Raw results: `scripts/load/results/`. One worker stays fast up to about 150 requests/s and
starts queueing around 300 requests/s. Locust ran on the same CPU, so the real limit is a bit
higher.

Inside the server, the checks themselves (36 rules and the offline link checks) take **0.4 ms**
(median; p95 0.7 ms) per message. Almost all of the time above is HTTP and JSON handling.

### The real bottleneck is the LLM, not the code

| Step | Typical time |
|---|---|
| rules + offline link checks | 0.4 ms |
| domain age lookup (RDAP), uncached | 0.3–1.5 s, capped at ~4 s, cached 24 h |
| LLM explanation (Groq) | 1.3–2 s |
| screenshot reading (Groq vision) | ~1 s |

`/check` is a plain `def` endpoint, so FastAPI runs it in a thread pool (40 threads by
default). With a 1.5 s LLM call, one worker can serve about 40 / 1.5 ≈ **25 checks/s with
the LLM on**, compared to 300+ without it. Groq's free tier is the tighter limit: each model
gets 30 requests and 8,000 tokens per minute and 1,000 requests and 200,000 tokens per day. One
check uses roughly 1,500–2,500 tokens, so that's about 4 AI checks a minute and 100 a day per
model. Running the evaluation benchmark used up a whole day's quota.

What's in place for that:

- **Answer cache** (`CachedExplainer`): identical messages (same masked text, language,
  country and red flags) reuse the LLM answer for 12 hours. Scam campaigns send the same
  text to thousands of people, so during a campaign most checks are cache hits.
- **Fallback model with cooldown** (`GroqExplainer`): when `gpt-oss-120b` is rate-limited,
  it's skipped until Groq's `retry-after` time passes and `gpt-oss-20b` (its own separate
  limits) answers meanwhile. No calls are wasted on a model that's known to be limited.
- `/health` shows cache hits and misses, and which models are usable right now.

That's why the design puts rules first. If the LLM is slow, rate-limited or down, every
user still gets an answer in milliseconds.

How to run it:

```
pip install -e ".[load]"
KAVACH_AI_PROVIDER=none KAVACH_ONLINE_LINK_CHECKS=0 KAVACH_RATE_LIMITS=0 \
    uvicorn kavach.api:app --app-dir src --port 8000
locust -f scripts/load/locustfile.py --host http://127.0.0.1:8000 \
    --headless -u 200 -r 50 -t 45s --csv scripts/load/results/local_u200
```

`KAVACH_RATE_LIMITS=0` is for local load tests only. Don't run this against the live site.

## What's stateful today

| State | Where it lives now | Problem with more than one instance |
|---|---|---|
| rate-limit counters | memory, per process | each instance counts separately, so limits multiply |
| domain-age / short-link caches | memory, per process | each instance looks up the same domain again |
| Telegram webhook | registered on startup | fine: Telegram sends each update once, any instance can answer |
| stats and feedback | PostgreSQL | fine: shared already |

Everything else is stateless, so the API can run as several copies behind a load balancer
once the first two rows move to a shared store.

## Getting to ~1M checks/day

1M/day is about 12 checks/s on average, or roughly 60/s at an evening peak. Rules alone
could take that on one instance. The work is in the LLM and in making several instances
behave as one.

```
           Cloudflare (static files, TLS, basic DDoS protection)
                               │
                      load balancer
              ┌────────────────┼────────────────┐
           API #1           API #2           API #3     (stateless, autoscaled)
              └───────┬────────┴───────┬────────┘
                    Redis           PostgreSQL
          rate limits, link caches,   stats, feedback
          LLM answer cache            (+ read replica for /stats)
                      │
             queue + LLM workers ── Groq / Claude (paid tier, with fallback)
```

1. **Redis for rate limits and caches.** A shared counter (`INCR` with `EXPIRE`, or a
   sliding window in a sorted set) so limits hold across instances, and shared domain-age and
   short-link caches.
2. **Share the LLM answer cache.** Done in memory per process (see above); with several
   instances it moves to Redis so they share hits.
3. **Return the rule verdict first, the explanation second.** Answer in milliseconds with the
   rule-based result, put the LLM call on a queue, and push the explanation when it's ready
   (polling or server-sent events). The page stays fast even when the LLM is slow.
4. **Async I/O.** Switch the LLM, vision and RDAP calls to async clients, so a worker isn't
   holding a thread while it waits on the network.
5. **More than one LLM provider.** Fallback between Groq models is done; next is falling back
   to a different provider (Claude) when all Groq models are limited or Groq is down.
6. **Database.** Writes are one small insert per check: about 12/s on average, easy for
   PostgreSQL. Add an index on `created_at`, run `/stats` from a read replica or a
   materialised view refreshed every few minutes, and delete old rows automatically (also
   needed under India's DPDP Act).
7. **Observability.** Structured logs, request metrics (p95 by endpoint, LLM error rate, cache
   hit rate) and alerts. Without numbers you can't tell which of the above to do first.

## Security fix found during this work

The rate limiter used the first `X-Forwarded-For` address. A client can set that header
itself, and a test against the live site confirmed it: 33 requests with a different made-up
address each never got a 429. `ratelimit.client_ip()` now prefers `CF-Connecting-IP`, which
Cloudflare (in front of Render) overwrites with the real address. `X-Forwarded-For` is only a
fallback. Covered by `tests/test_ratelimit.py`.

Checked after deploying: the same 33 requests with made-up `X-Forwarded-For` addresses now get
429 after the 30th. Requests that try to set `CF-Connecting-IP` themselves are rejected by
Cloudflare with 403, so that header can't be faked either.
