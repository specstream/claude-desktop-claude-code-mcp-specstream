"""Check the SpecStream MCP server from this machine, the way your editor or CLI will reach it. Free: no tool runs.

    python check_mcp.py                    no key: the server answers and offers OAuth sign-in
    SPECSTREAM_API_KEY=... python check_mcp.py              with a key: initialize, then list the tools your key gets
    SPECSTREAM_API_KEY=... python check_mcp.py --preset search      only the search tools

Standard library only, Python 3.9+.
"""

from __future__ import annotations

import argparse
import json
import os
import sys
import urllib.error
import urllib.request

MCP = os.environ.get("SPECSTREAM_MCP_URL", "https://api.specstream.ai/mcp")
PROTOCOL = "2025-06-18"


def _rpc_body(raw: bytes, content_type: str) -> dict:
    text = raw.decode("utf-8", "replace")
    if "text/event-stream" in content_type:
        for line in text.splitlines():
            if line.startswith("data:") and line[5:].strip():
                return json.loads(line[5:].strip())
        return {}
    return json.loads(text) if text.strip() else {}


def post(url: str, message: dict, key: str = "", session: str = "") -> tuple[int, dict, dict]:
    headers = {"Content-Type": "application/json", "Accept": "application/json, text/event-stream",
               "MCP-Protocol-Version": PROTOCOL, "User-Agent": "specstream-mcp-check/1.0"}
    if key:
        headers["Authorization"] = f"Bearer {key}"
    if session:
        headers["Mcp-Session-Id"] = session
    request = urllib.request.Request(url, data=json.dumps(message).encode(), headers=headers, method="POST")
    try:
        with urllib.request.urlopen(request, timeout=60) as reply:
            return reply.status, dict(reply.headers), _rpc_body(reply.read(), reply.headers.get("Content-Type", ""))
    except urllib.error.HTTPError as error:
        raw = error.read()
        error.close()
        try:
            body = json.loads(raw)
        except ValueError:
            body = {"text": raw.decode("utf-8", "replace")[:200]}
        return error.code, dict(error.headers), body


def get_json(url: str) -> dict:
    with urllib.request.urlopen(urllib.request.Request(url, headers={"Accept": "application/json"}), timeout=30) as reply:
        return json.load(reply)


def header(headers: dict, name: str) -> str:
    return next((v for k, v in headers.items() if k.lower() == name.lower()), "")


def check(url: str, key: str) -> int:
    hello = {"jsonrpc": "2.0", "id": 1, "method": "initialize",
             "params": {"protocolVersion": PROTOCOL, "capabilities": {}, "clientInfo": {"name": "specstream-mcp-check", "version": "1.0"}}}
    status, headers, body = post(url, hello, key)
    if not key:
        challenge = header(headers, "WWW-Authenticate")
        if status != 401 or "resource_metadata=" not in challenge:
            print(f"BAD {url} answered {status} without a key; expected 401 with OAuth metadata")
            return 1
        metadata_url = challenge.split('resource_metadata="', 1)[1].split('"', 1)[0]
        metadata = get_json(metadata_url)
        print(f"ok  {url} is up and asks for sign-in (HTTP 401)")
        print(f"ok  OAuth: {metadata.get('resource')} signs in at {', '.join(metadata.get('authorization_servers') or [])}")
        print("    Your client opens that sign-in when you connect, or send SPECSTREAM_API_KEY as a Bearer token.")
        return 0
    if status != 200 or "result" not in body:
        print(f"BAD initialize answered {status}: {json.dumps(body)[:200]}")
        return 1
    info = body["result"].get("serverInfo") or {}
    session = header(headers, "Mcp-Session-Id")
    print(f"ok  initialize: {info.get('title') or info.get('name')} {info.get('version', '')}, protocol {body['result'].get('protocolVersion')}")
    post(url, {"jsonrpc": "2.0", "method": "notifications/initialized"}, key, session)
    status, _, body = post(url, {"jsonrpc": "2.0", "id": 2, "method": "tools/list"}, key, session)
    tools = [t.get("name") for t in (body.get("result") or {}).get("tools") or []]
    if status != 200 or not tools:
        print(f"BAD tools/list answered {status}: {json.dumps(body)[:200]}")
        return 1
    print(f"ok  tools/list: {len(tools)} tools, among them {', '.join(t for t in ('search_web', 'read_pages', 'compile', 'quote_capacity_work') if t in tools) or ', '.join(tools[:4])}")
    return 0


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Check the SpecStream MCP server, free")
    parser.add_argument("--preset", default="", help="search, extract, research, browser or lists")
    args = parser.parse_args(argv)
    url = MCP + (f"?tools={args.preset}" if args.preset else "")
    try:
        return check(url, os.environ.get("SPECSTREAM_API_KEY", ""))
    except (urllib.error.URLError, TimeoutError) as error:
        print(f"BAD could not reach {url}: {error}")
        return 1


if __name__ == "__main__":
    sys.exit(main())
