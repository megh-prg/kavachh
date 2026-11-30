from datetime import UTC, datetime, timedelta

import httpx

from kavach.netlinks import LinkInspector, registrable_domain


def rdap(days_old: int) -> dict:
    created = (datetime.now(UTC) - timedelta(days=days_old)).isoformat().replace("+00:00", "Z")
    return {"events": [{"eventAction": "registration", "eventDate": created}]}


class FakeHttp:
    """Answers RDAP lookups and short-link HEAD requests; records every URL requested."""

    def __init__(self, ages=None, redirects=None):
        self.ages = ages or {}
        self.redirects = redirects or {}
        self.requested: list[str] = []

    def get(self, url, **kwargs):
        self.requested.append(url)
        domain = url.rsplit("/", 1)[-1]
        if domain in self.ages:
            return httpx.Response(200, json=rdap(self.ages[domain]))
        return httpx.Response(404)

    def head(self, url, **kwargs):
        self.requested.append(url)
        if url in self.redirects:
            return httpx.Response(301, headers={"location": self.redirects[url]})
        return httpx.Response(200)


def ids(signals):
    return {s.id for s in signals}


def test_registrable_domain():
    assert registrable_domain("secure.sbi-kyc.xyz") == "sbi-kyc.xyz"
    assert registrable_domain("www.onlinesbi.co.in") == "onlinesbi.co.in"
    assert registrable_domain("example.com") == "example.com"


def test_new_domain_is_flagged():
    http = FakeHttp(ages={"kyc-update.xyz": 3})
    signals = LinkInspector(http).run("Update KYC at https://kyc-update.xyz/login")
    assert "link_new_domain:kyc-update.xyz" in ids(signals)
    assert next(s for s in signals if s.id.startswith("link_new_domain")).weight == 4


def test_recent_and_old_domains():
    http = FakeHttp(ages={"recent-shop.com": 60, "oldsite.com": 4000})
    signals = ids(LinkInspector(http).run("see recent-shop.com and oldsite.com"))
    assert "link_recent_domain:recent-shop.com" in signals
    assert not any("oldsite.com" in s for s in signals)


def test_official_domains_are_not_looked_up():
    http = FakeHttp()
    LinkInspector(http).run("Login at https://www.onlinesbi.sbi and https://uidai.gov.in")
    assert http.requested == []


def test_short_link_is_expanded_and_destination_checked():
    http = FakeHttp(
        ages={"sbi-reward.top": 2},
        redirects={"https://bit.ly/abc": "https://sbi-reward.top/claim"},
    )
    signals = ids(LinkInspector(http).run("Claim now bit.ly/abc"))
    assert "link_expanded:sbi-reward.top" in signals
    assert "link_lookalike:sbi-reward.top" in signals
    assert "link_new_domain:sbi-reward.top" in signals
    # Only the shortener was contacted, never the scam site itself.
    assert "https://sbi-reward.top/claim" not in http.requested


def test_never_fetches_non_shortener_hosts():
    http = FakeHttp()
    LinkInspector(http).run("open http://192.168.1.1/admin and http://localhost:8000")
    assert all(u.startswith("https://rdap.org/") for u in http.requested)


def test_network_errors_give_no_signals():
    class Broken:
        def get(self, url, **kwargs):
            raise httpx.ConnectError("down")

        head = get

    assert LinkInspector(Broken()).run("visit scam-site.xyz or bit.ly/x") == []
