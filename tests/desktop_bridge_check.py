"""The stdio bridge Claude Desktop runs (specstream-mcp-stdio), live and with no key: it starts, says hello and lists
SpecStream's tools. Free: no tool runs.

    python tests/desktop_bridge_check.py                       runs `uvx specstream-mcp-stdio`, as the config does
    python tests/desktop_bridge_check.py specstream-mcp-stdio  runs an installed bridge (pip install specstream-mcp-stdio)
"""

import json
import os
import subprocess
import sys

command = sys.argv[1:] or ["uvx", "specstream-mcp-stdio"]
messages = [
    {"jsonrpc": "2.0", "id": 1, "method": "initialize",
     "params": {"protocolVersion": "2025-06-18", "capabilities": {}, "clientInfo": {"name": "desktop-bridge-check", "version": "1.0"}}},
    {"jsonrpc": "2.0", "method": "notifications/initialized"},
    {"jsonrpc": "2.0", "id": 2, "method": "tools/list"},
]
env = {k: v for k, v in os.environ.items() if k != "SPECSTREAM_API_KEY"}
done = subprocess.run(command, input="".join(json.dumps(m) + "\n" for m in messages), capture_output=True, text=True, env=env, timeout=120)
replies = {r.get("id"): r for r in (json.loads(line) for line in done.stdout.splitlines() if line.strip())}
server = (replies.get(1, {}).get("result") or {}).get("serverInfo") or {}
tools = [t["name"] for t in (replies.get(2, {}).get("result") or {}).get("tools") or []]
print(f"{'ok ' if server else 'BAD'} initialize: {server.get('title') or server.get('name')} {server.get('version', '')}")
print(f"{'ok ' if tools else 'BAD'} tools/list: {len(tools)} tools, search_web {'listed' if 'search_web' in tools else 'missing'}")
print("    " + (done.stderr.strip().splitlines() or [""])[-1][:160])
sys.exit(0 if server and "search_web" in tools else 1)
