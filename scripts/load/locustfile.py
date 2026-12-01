"""Load test for the Kavach API.

Run against a local server with rate limits and the LLM off, so the numbers measure
Kavach itself and not Groq's latency or our own 429s:

    KAVACH_AI_PROVIDER=none KAVACH_ONLINE_LINK_CHECKS=0 KAVACH_RATE_LIMITS=0 \
        uvicorn kavach.api:app --port 8000 --workers 1
    locust -f scripts/load/locustfile.py --host http://127.0.0.1:8000 \
        --headless -u 100 -r 20 -t 60s --csv scripts/load/results/local

Don't point this at the live site: it's a shared free instance and the rate limits would
answer most requests with 429 anyway.
"""

import json
import random
from pathlib import Path

from locust import HttpUser, between, task

SAMPLES = Path(__file__).resolve().parents[2] / "tests" / "data" / "samples.jsonl"
MESSAGES = [json.loads(line)["text"] for line in SAMPLES.read_text(encoding="utf-8").splitlines() if line.strip()]


class WebUser(HttpUser):
    # Someone pastes a message, reads the answer, maybe checks another one.
    wait_time = between(0.5, 2)

    @task(10)
    def check(self):
        self.client.post(
            "/check",
            json={"text": random.choice(MESSAGES), "lang": random.choice(["hi", "en"]), "source": "web"},
            name="/check",
        )

    @task(2)
    def home(self):
        self.client.get("/", name="/")

    @task(1)
    def guide(self):
        self.client.get("/api/guide?lang=hi", name="/api/guide")

    @task(1)
    def health(self):
        self.client.get("/health", name="/health")
