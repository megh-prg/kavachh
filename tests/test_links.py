from kavach import links


def kinds(text: str) -> set[str]:
    return {s.id.split(":")[0] for s in links.run(text)}


def test_extracts_urls_with_and_without_scheme():
    urls = links.extract_urls("go to http://a.com/x, or www.b.in. Also sbi-kyc.xyz!")
    assert urls == ["http://a.com/x", "www.b.in", "sbi-kyc.xyz"]


def test_brand_lookalike():
    assert "link_lookalike" in kinds("http://sbi-kyc-update.xyz/login")


def test_official_bank_domain_not_flagged():
    assert kinds("https://www.onlinesbi.sbi/") == set()
    assert kinds("https://retail.onlinesbi.sbi/") == set()
    assert kinds("https://www.hdfcbank.com/") == set()


def test_fake_government():
    assert "link_fake_gov" in kinds("pmkisan-gov.in")
    assert "link_fake_gov" not in kinds("https://pmkisan.gov.in")


def test_apk_ip_shortener_tld_http():
    found = kinds("http://103.24.11.9/app.apk bit.ly/abc offers.xyz")
    assert {"link_apk", "link_ip", "link_shortener", "link_cheap_tld", "link_no_https"} <= found


def test_punycode():
    assert "link_punycode" in kinds("https://xn--sb-abc.com")


def test_plain_text_has_no_links():
    assert links.run("Rs.500 paid. e.g. tomorrow") == []
