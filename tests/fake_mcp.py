"""A local MCP server over Streamable HTTP that behaves like https://api.specstream.ai/mcp at the protocol level:
401 with OAuth metadata without a key, then initialize, a session id and tools/list. It records each request."""

from __future__ import annotations

import json
import threading
import urllib.parse
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

TOOLS = ["search_web", "read_pages", "list_web_searches", "get_web_search", "compile", "quote_capacity_work", "authorize_capacity_work", "get_find", "list_find_rows"]
SEARCH = TOOLS[:4]


class FakeMCP(BaseHTTPRequestHandler):
    seen: list = []
    sse = False

    def log_message(self, *args):
        pass

    def _send(self, status, body=None, headers=None, sse=False):
        raw = b"" if body is None else (f"event: message\ndata: {json.dumps(body)}\n\n" if sse else json.dumps(body)).encode()
        self.send_response(status)
        self.send_header("Content-Type", "text/event-stream" if sse else "application/json")
        for k, v in (headers or {}).items():
            self.send_header(k, v)
        self.send_header("Content-Length", str(len(raw)))
        self.end_headers()
        self.wfile.write(raw)

    def do_GET(self):
        FakeMCP.seen.append({"method": "GET", "path": self.path, "auth": self.headers.get("Authorization")})
        if self.path.startswith("/.well-known/oauth-protected-resource"):
            host = f"http://{self.headers.get('Host')}"
            return self._send(200, {"resource": f"{host}/mcp", "authorization_servers": [host], "bearer_methods_supported": ["header"]})
        return self._send(405, {"error": "use POST"})

    def do_DELETE(self):
        return self._send(204)

    def do_POST(self):
        url = urllib.parse.urlsplit(self.path)
        message = json.loads(self.rfile.read(int(self.headers.get("Content-Length") or 0)) or b"{}")
        FakeMCP.seen.append({"method": "POST", "path": url.path, "query": url.query, "auth": self.headers.get("Authorization"),
                             "session": self.headers.get("Mcp-Session-Id"), "rpc": message.get("method"), "accept": self.headers.get("Accept")})
        if (self.headers.get("Authorization") or "") != "Bearer test_key_placeholder":
            host = f"http://{self.headers.get('Host')}"
            return self._send(401, {"error": "invalid_token", "error_description": "Supply a current Specstream API key or an OAuth token issued for this MCP resource."},
                              {"WWW-Authenticate": f'Bearer resource_metadata="{host}/.well-known/oauth-protected-resource/mcp"'})
        if message.get("method") == "initialize":
            result = {"protocolVersion": message["params"].get("protocolVersion", "2025-06-18"), "capabilities": {"tools": {"listChanged": False}},
                      "serverInfo": {"name": "specstream", "title": "SpecStream", "version": "test"}}
            return self._send(200, {"jsonrpc": "2.0", "id": message["id"], "result": result}, {"Mcp-Session-Id": "session-1"}, sse=FakeMCP.sse)
        if "id" not in message:
            return self._send(202)
        if message.get("method") == "tools/list":
            names = SEARCH if "tools=search" in url.query else TOOLS
            tools = [{"name": n, "description": f"{n} (test)", "inputSchema": {"type": "object", "properties": {}}} for n in names]
            return self._send(200, {"jsonrpc": "2.0", "id": message["id"], "result": {"tools": tools}}, sse=FakeMCP.sse)
        return self._send(200, {"jsonrpc": "2.0", "id": message["id"], "result": {}}, sse=FakeMCP.sse)


def start(host: str = "127.0.0.1"):
    FakeMCP.seen, FakeMCP.sse = [], False
    server = ThreadingHTTPServer((host, 0), FakeMCP)
    threading.Thread(target=server.serve_forever, daemon=True).start()
    return server, f"http://127.0.0.1:{server.server_address[1]}/mcp"


if __name__ == "__main__":
    import sys
    import time
    srv = ThreadingHTTPServer(("127.0.0.1", int(sys.argv[1]) if len(sys.argv) > 1 else 8765), FakeMCP)
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    print(f"fake MCP on http://127.0.0.1:{srv.server_address[1]}/mcp", flush=True)
    log = sys.argv[2] if len(sys.argv) > 2 else ""
    while True:
        time.sleep(0.5)
        if log:
            with open(log, "w") as handle:
                json.dump(FakeMCP.seen, handle)
