"""Pure site-health checks: HTTP reachability, SSL expiry, DNS resolution.

No third-party deps and no credentials. Each function returns a plain dict and
never raises, so failures come back as {"ok": False, "error": ...} and an MCP
tool can hand the result straight to the model.
"""
from __future__ import annotations

import socket
import ssl
import time
import urllib.error
import urllib.request
from datetime import datetime, timezone

DEFAULT_TIMEOUT = 10.0


def check_url(url: str, timeout: float = DEFAULT_TIMEOUT) -> dict:
    """Fetch a URL and report whether it is up, its status code and latency."""
    if not url.startswith(("http://", "https://")):
        return {"url": url, "ok": False, "error": "url must start with http:// or https://"}
    req = urllib.request.Request(url, method="GET", headers={"User-Agent": "mcp-uptime/1.0"})
    start = time.perf_counter()
    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            latency_ms = round((time.perf_counter() - start) * 1000, 1)
            return {"url": url, "ok": 200 <= resp.status < 400, "status": resp.status, "latency_ms": latency_ms}
    except urllib.error.HTTPError as e:
        # Reachable, but the server answered with an error status.
        latency_ms = round((time.perf_counter() - start) * 1000, 1)
        return {"url": url, "ok": False, "status": e.code, "latency_ms": latency_ms}
    except Exception as e:  # URLError, timeout, bad host, refused
        return {"url": url, "ok": False, "error": str(e)}


def ssl_expiry(hostname: str, port: int = 443, timeout: float = DEFAULT_TIMEOUT) -> dict:
    """Report how many days until the host's TLS certificate expires."""
    ctx = ssl.create_default_context()
    try:
        with socket.create_connection((hostname, port), timeout=timeout) as sock:
            with ctx.wrap_socket(sock, server_hostname=hostname) as ssock:
                cert = ssock.getpeercert()
    except Exception as e:
        return {"hostname": hostname, "ok": False, "error": str(e)}
    # notAfter looks like "Jun  1 12:00:00 2027 GMT"
    expires = datetime.strptime(cert["notAfter"], "%b %d %H:%M:%S %Y %Z").replace(tzinfo=timezone.utc)
    days_left = (expires - datetime.now(timezone.utc)).days
    return {"hostname": hostname, "ok": days_left > 0, "expires": expires.date().isoformat(), "days_left": days_left}


def dns_lookup(hostname: str) -> dict:
    """Resolve a hostname to its IP addresses."""
    try:
        infos = socket.getaddrinfo(hostname, None)
    except Exception as e:
        return {"hostname": hostname, "ok": False, "error": str(e)}
    addresses = sorted({info[4][0] for info in infos})
    return {"hostname": hostname, "ok": bool(addresses), "addresses": addresses}
