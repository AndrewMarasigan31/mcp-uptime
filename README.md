# mcp-uptime

An [MCP](https://modelcontextprotocol.io) server that gives an AI agent live site-health checks. Point Claude at it and you can ask things like "is the client's site up and when does its SSL cert expire?" and it runs the real checks instead of guessing.

Built for the kind of work an MSP does every day: knowing a site is down before the client calls, catching a certificate that is about to lapse, confirming DNS resolves where it should.

## Tools

| Tool | What it does |
|------|--------------|
| `check_url(url)` | Fetches a URL and reports up/down, the HTTP status code and response latency |
| `check_sites(urls)` | Runs `check_url` across a list of URLs, one result each |
| `ssl_expiry(hostname)` | How many days until the host's TLS certificate expires |
| `dns_lookup(hostname)` | Resolves a hostname to its IP addresses |

Every tool returns a plain object and never throws. A failure comes back as `{"ok": false, "error": "..."}`, so the model always gets something it can reason about.

## Install and run

```bash
pip install "mcp[cli]"   # needs mcp >= 2.0
python server.py         # run as a stdio server for a client to connect to
```

To poke at the tools by hand, point the [MCP inspector](https://github.com/modelcontextprotocol/inspector) at the server:

```bash
npx @modelcontextprotocol/inspector python server.py
```

### Connect it to Claude

Add it to your client config (Claude Desktop shown; Claude Code takes the same shape):

```json
{
  "mcpServers": {
    "uptime": {
      "command": "python",
      "args": ["/absolute/path/to/mcp-uptime/server.py"]
    }
  }
}
```

Then ask, for example: *"Check uptime for https://example.com and tell me when its cert expires."*

## Example results

```jsonc
check_url("https://example.com")
// {"url": "https://example.com", "ok": true, "status": 200, "latency_ms": 118.4}

ssl_expiry("example.com")
// {"hostname": "example.com", "ok": true, "expires": "2027-03-01", "days_left": 84}

dns_lookup("example.com")
// {"hostname": "example.com", "ok": true, "addresses": ["93.184.216.34"]}
```

## Design

`checks.py` holds the three checks as plain functions with no dependencies. `server.py` is a thin wrapper over the [MCP Python SDK](https://github.com/modelcontextprotocol/python-sdk) (`MCPServer`) that exposes them as tools. Splitting it this way keeps the logic testable without the MCP runtime, and keeps the server file boring on purpose.

## Tests

```bash
python3 test_checks.py
```

The checks run offline (localhost resolution and error paths), so the suite needs no internet and nothing external to be up.

## License

MIT. See [LICENSE](LICENSE).
