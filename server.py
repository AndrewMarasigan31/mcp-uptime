"""mcp-uptime: an MCP server that gives an AI agent live site-health checks.

Tools exposed to the model:
  check_url(url)        HTTP reachability, status code and latency
  check_sites(urls)     the same across a list of URLs
  ssl_expiry(hostname)  days until the TLS certificate expires
  dns_lookup(hostname)  resolve a hostname to its IP addresses

Run it:
  pip install "mcp[cli]"
  python server.py        # run as a stdio server (Claude Desktop / Claude Code)

Needs mcp >= 2.0 (the MCPServer API). On mcp 1.x the class is FastMCP.
"""
from mcp.server.mcpserver import MCPServer

import checks

mcp = MCPServer("uptime")


@mcp.tool()
def check_url(url: str) -> dict:
    """Check a single URL: is it up, what status code, how fast it responds."""
    return checks.check_url(url)


@mcp.tool()
def check_sites(urls: list[str]) -> list[dict]:
    """Check several URLs at once and return one result per URL."""
    return [checks.check_url(u) for u in urls]


@mcp.tool()
def ssl_expiry(hostname: str, port: int = 443) -> dict:
    """Report how many days until a host's TLS certificate expires."""
    return checks.ssl_expiry(hostname, port)


@mcp.tool()
def dns_lookup(hostname: str) -> dict:
    """Resolve a hostname to its IP addresses."""
    return checks.dns_lookup(hostname)


def main() -> None:
    mcp.run()


if __name__ == "__main__":
    main()
