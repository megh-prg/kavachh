"""Link checks that need the network: domain age (RDAP) and expanding short links.

Safety:
- Short links are expanded by reading the redirect header only, never the page, and only
  while the host is a known URL shortener. The server never connects to the scammer's site
  or to an arbitrary host, so it can't be used to reach internal addresses.
- Domain age is looked up on rdap.org, which forwards to the registry for that TLD.
- Everything has a short timeout and is cached. Any failure just means no extra signal.
"""

from __future__ import annotations

import logging
import threading
import time
from concurrent.futures import ThreadPoolExecutor, wait
from datetime import UTC, datetime
from typing import Protocol
from urllib.parse import urljoin

import httpx

from . import links
from .models import Signal

log = logging.getLogger(__name__)

RDAP_URL = "https://rdap.org/domain/{}"
MAX_URLS = 3
MAX_HOPS = 4
NEW_DAYS = 30
RECENT_DAYS = 180

# Second-level suffixes where the registrable domain has three labels (sbi.co.in).
_TWO_PART_SUFFIXES = {
    "co.in", "net.in", "org.in", "firm.in", "gen.in", "ind.in", "ac.in", "edu.in", "res.in",
    "gov.in", "nic.in", "mil.in", "co.uk", "org.uk", "com.au", "co.za", "com.br",
}

# Domains so old and widely used that looking them up is a waste of time.
_SKIP = {"google.com", "youtube.com", "whatsapp.com", "facebook.com", "instagram.com", "wa.me", "t.me"}


def registrable_domain(host: str) -> str:
    parts = host.lower().strip(".").split(".")
    if len(parts) >= 3 and ".".join(parts[-2:]) in _TWO_PART_SUFFIXES:
        return ".".join(parts[-3:])
    return ".".join(parts[-2:])


def _is_trusted(domain: str) -> bool:
    if domain in _SKIP or domain.endswith((".gov.in", ".nic.in")) or domain in ("gov.in", "nic.in"):
        return True
    return any(
        links._is_under(domain, d) for _, official in links.OFFICIAL_DOMAINS.values() for d in official
    )


class Http(Protocol):
    def get(self, url: str, **kwargs) -> httpx.Response: ...
    def head(self, url: str, **kwargs) -> httpx.Response: ...


class _TTLCache:
    def __init__(self, ttl: float, size: int = 2000):
        self._ttl, self._size = ttl, size
        self._data: dict[str, tuple[float, object]] = {}
        self._lock = threading.Lock()

    def get(self, key: str) -> tuple[bool, object]:
        with self._lock:
            hit = self._data.get(key)
            if hit and hit[0] > time.monotonic():
                return True, hit[1]
            return False, None

    def put(self, key: str, value: object) -> None:
        with self._lock:
            if len(self._data) >= self._size:
                self._data.pop(next(iter(self._data)))
            self._data[key] = (time.monotonic() + self._ttl, value)


class LinkInspector:
    def __init__(self, http: Http | None = None, timeout: float = 3.0):
        self._http = http or httpx.Client(
            timeout=timeout, follow_redirects=False, headers={"User-Agent": "kavach-link-check"}
        )
        self._timeout = timeout
        self._ages = _TTLCache(ttl=24 * 3600)
        self._expanded = _TTLCache(ttl=6 * 3600)
        self._pool = ThreadPoolExecutor(max_workers=4, thread_name_prefix="netlinks")

    # ---- short links ----

    def expand(self, url: str) -> str | None:
        """Final URL behind a short link, or None if it isn't one or can't be expanded."""
        _, host, _ = links._host(url)
        if host not in links.SHORTENERS:
            return None
        found, cached = self._expanded.get(url)
        if found:
            return cached  # type: ignore[return-value]

        current = url if url.lower().startswith("http") else "https://" + url
        final = None
        for _ in range(MAX_HOPS):
            _, host, _ = links._host(current)
            if host not in links.SHORTENERS:
                final = current
                break
            try:
                r = self._http.head(current)
            except httpx.HTTPError:
                break
            location = r.headers.get("location")
            if not (300 <= r.status_code < 400 and location):
                break
            current = urljoin(current, location)
        else:
            _, host, _ = links._host(current)
            final = None if host in links.SHORTENERS else current
        self._expanded.put(url, final)
        return final

    # ---- domain age ----

    def domain_age_days(self, domain: str) -> int | None:
        found, cached = self._ages.get(domain)
        if found:
            return cached  # type: ignore[return-value]
        age = None
        try:
            r = self._http.get(RDAP_URL.format(domain), follow_redirects=True)
            if r.status_code == 200:
                age = _age_from_rdap(r.json())
        except (httpx.HTTPError, ValueError):
            pass
        self._ages.put(domain, age)
        return age

    # ---- combined ----

    def run(self, text: str) -> list[Signal]:
        urls = links.extract_urls(text)[:MAX_URLS]
        if not urls:
            return []
        signals: list[Signal] = []
        targets: list[str] = []

        for url, final in zip(urls, self._map(self.expand, urls), strict=True):
            if final:
                _, host, _ = links._host(final)
                signals.append(Signal(
                    id=f"link_expanded:{host}", category="link", weight=0,
                    reason_en=f"The short link actually goes to '{host}'.",
                    reason_hi=f"यह छोटा लिंक असल में '{host}' पर ले जाता है।",
                ))
                # The real destination gets the same offline checks as a visible link.
                signals += links.check_url(final)
                targets.append(final)
            else:
                targets.append(url)

        domains = []
        for url in targets:
            _, host, _ = links._host(url)
            if not host or host in links.SHORTENERS or host.replace(".", "").isdigit():
                continue
            domain = registrable_domain(host)
            if domain not in domains and not _is_trusted(domain):
                domains.append(domain)

        for domain, age in zip(domains, self._map(self.domain_age_days, domains), strict=True):
            if age is None:
                continue
            if age < NEW_DAYS:
                signals.append(Signal(
                    id=f"link_new_domain:{domain}", category="link", weight=4,
                    reason_en=f"The website '{domain}' was created only {age} days ago. "
                    "Scam sites are usually brand new.",
                    reason_hi=f"वेबसाइट '{domain}' सिर्फ़ {age} दिन पहले बनी है। ठगी वाली साइटें अक्सर बिल्कुल नई होती हैं।",
                ))
            elif age < RECENT_DAYS:
                signals.append(Signal(
                    id=f"link_recent_domain:{domain}", category="link", weight=2,
                    reason_en=f"The website '{domain}' is only a few months old.",
                    reason_hi=f"वेबसाइट '{domain}' कुछ ही महीने पुरानी है।",
                ))
        return signals

    def _map(self, fn, items: list[str]) -> list:
        # Run lookups in parallel with one overall time budget.
        futures = [self._pool.submit(fn, item) for item in items]
        wait(futures, timeout=self._timeout + 1)
        return [f.result() if f.done() and not f.exception() else None for f in futures]


def _age_from_rdap(data: dict) -> int | None:
    for event in data.get("events", []):
        if event.get("eventAction") == "registration" and event.get("eventDate"):
            try:
                created = datetime.fromisoformat(event["eventDate"].replace("Z", "+00:00"))
            except ValueError:
                return None
            if created.tzinfo is None:
                created = created.replace(tzinfo=UTC)
            return max(0, (datetime.now(UTC) - created).days)
    return None
