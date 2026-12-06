"""Offline self-check. Run: python3 test_checks.py  (hits no external network)."""
from checks import check_url, dns_lookup, ssl_expiry


def test_check_url_rejects_non_http():
    r = check_url("ftp://example.com")
    assert r["ok"] is False and "http" in r["error"], r


def test_dns_lookup_localhost():
    r = dns_lookup("localhost")
    assert r["ok"] is True, r
    assert any(a in ("127.0.0.1", "::1") for a in r["addresses"]), r


def test_dns_lookup_bad_host():
    r = dns_lookup("does-not-exist.invalid")
    assert r["ok"] is False and "error" in r, r


def test_ssl_expiry_bad_host():
    r = ssl_expiry("does-not-exist.invalid", timeout=2.0)
    assert r["ok"] is False and "error" in r, r


if __name__ == "__main__":
    for name, fn in sorted(globals().items()):
        if name.startswith("test_") and callable(fn):
            fn()
            print(f"ok  {name}")
    print("all checks passed")
