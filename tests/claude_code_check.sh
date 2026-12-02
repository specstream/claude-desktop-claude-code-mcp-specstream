#!/usr/bin/env bash
# Claude Code itself reads this repo's .mcp.json, fills ${SPECSTREAM_API_KEY} and connects to a local MCP server
# that answers like SpecStream's. It runs in a temporary copy with its own CLAUDE_CONFIG_DIR, so your setup is untouched.
#   bash tests/claude_code_check.sh
set -euo pipefail
here="$(cd "$(dirname "$0")/.." && pwd)"
work="$(mktemp -d)"
trap 'kill $(jobs -p) 2>/dev/null; rm -rf "${work:?}"' EXIT
port=$((20000 + RANDOM % 20000))
python3 "$here/tests/fake_mcp.py" "$port" "$work/seen.json" >/dev/null 2>&1 &
sleep 1
mkdir -p "$work/project" "$work/config"
sed "s#https://api.specstream.ai/mcp#http://127.0.0.1:$port/mcp#" "$here/.mcp.json" > "$work/project/.mcp.json"
echo '{"enableAllProjectMcpServers": true}' > "$work/config/settings.json"
cd "$work/project"
out="$(SPECSTREAM_API_KEY=test_key_placeholder CLAUDE_CONFIG_DIR="$work/config" claude mcp list 2>&1)"
claude --version
echo "$out" | grep specstream
sleep 1
python3 - "$work/seen.json" <<'PY'
import json, sys
seen = json.load(open(sys.argv[1]))
rpc = [s.get("rpc") for s in seen if s.get("method") == "POST"]
auth = {s.get("auth") for s in seen if s.get("method") == "POST"}
assert "initialize" in rpc and "tools/list" in rpc, rpc
assert auth == {"Bearer test_key_placeholder"}, auth
print("ok  Claude Code sent initialize and tools/list with the key from ${SPECSTREAM_API_KEY}")
PY
echo "$out" | grep -q "Connected"
