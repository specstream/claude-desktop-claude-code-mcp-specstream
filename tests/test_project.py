"""Offline tests: the Claude Code and Claude Desktop configs, the slash commands, and check_mcp.py against a local
MCP server that answers like SpecStream's.

    python -m unittest discover -s tests -v
"""

import contextlib
import io
import json
import pathlib
import re
import sys
import unittest

ROOT = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "tests"))

import check_mcp  # noqa: E402
import fake_mcp  # noqa: E402

LIVE = "https://api.specstream.ai/mcp"
KEY = "test_key_placeholder"


def expand(value, env):
    """Claude Code's ${VAR} and ${VAR:-default} expansion in .mcp.json."""
    return re.sub(r"\$\{(\w+)(?::-([^}]*))?\}", lambda m: env.get(m.group(1), m.group(2) or ""), value)


class ProjectTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.server, cls.url = fake_mcp.start()

    @classmethod
    def tearDownClass(cls):
        cls.server.shutdown()
        cls.server.server_close()

    def setUp(self):
        fake_mcp.FakeMCP.seen.clear()

    def test_claude_code_project_config(self):
        entry = json.loads((ROOT / ".mcp.json").read_text())["mcpServers"]["specstream"]
        self.assertEqual((entry["type"], entry["url"]), ("http", LIVE))
        auth = expand(entry["headers"]["Authorization"], {"SPECSTREAM_API_KEY": KEY})
        self.assertEqual(auth, f"Bearer {KEY}")
        with contextlib.redirect_stdout(io.StringIO()):
            self.assertEqual(check_mcp.check(self.url, auth[len("Bearer "):]), 0)
        self.assertEqual({s["auth"] for s in fake_mcp.FakeMCP.seen}, {auth})

    def test_claude_desktop_config_runs_the_stdio_bridge(self):
        entry = json.loads((ROOT / "claude-desktop/claude_desktop_config.json").read_text())["mcpServers"]["specstream"]
        self.assertEqual((entry["command"], entry["args"]), ("uvx", ["specstream-mcp-stdio"]))
        self.assertEqual(entry["env"], {"SPECSTREAM_API_KEY": "your_specstream_key"})

    def test_slash_commands(self):
        commands = {p.stem: p.read_text(encoding="utf-8") for p in (ROOT / ".claude/commands").glob("*.md")}
        self.assertEqual(set(commands), {"web-facts", "read", "dataset"})
        for name, text in commands.items():
            front = text.split("---")[1]
            self.assertIn("description:", front, name)
            self.assertIn("$ARGUMENTS", text, name)
            allowed = re.search(r"allowed-tools: (.*)", front).group(1)
            self.assertNotIn("authorize_capacity_work", allowed, name)
            self.assertTrue(all(t.strip().startswith("mcp__specstream__") for t in allowed.split(",")), name)
        self.assertIn("Do not call `authorize_capacity_work` yourself", commands["dataset"])

    def test_check_mcp_without_key(self):
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            self.assertEqual(check_mcp.check(self.url, ""), 0)
        self.assertIn("asks for sign-in", out.getvalue())

    def test_no_key_in_the_repo(self):
        for path in ROOT.rglob("*"):
            if path.is_file() and ".git" not in path.parts and path.suffix in {".py", ".md", ".json", ".sh", ".example"}:
                text = path.read_text(encoding="utf-8").replace(KEY, "")
                self.assertNotRegex(text, r"ss_(live|test)_[A-Za-z0-9]{16,}", path)


if __name__ == "__main__":
    unittest.main()
