# SpecStream MCP for Claude Desktop and Claude Code

Ready setup that connects Claude Desktop and Claude Code to [SpecStream](https://specstream.ai/docs/mcp/claude?src=gh-claude-mcp), the live web data engine, plus three slash commands for the work it does best: answers from the live web with a source on every fact, reading any page or PDF, and complete datasets priced before they run.

**Server:** `https://api.specstream.ai/mcp` (Streamable HTTP). Sign in with OAuth, or send your SpecStream API key as a Bearer token. Get a key under Agents & API at [specstream.ai/workspace](https://specstream.ai/workspace); new accounts get $2 of free credit, which is 2,000 fast searches, with no card.

## Claude Code

This repo is itself a ready project: its [`.mcp.json`](.mcp.json) connects SpecStream, [`CLAUDE.md`](CLAUDE.md) tells Claude when to use it, and [`.claude/commands`](.claude/commands) adds the slash commands.

```bash
git clone https://github.com/specstream/claude-desktop-claude-code-mcp-specstream
cd claude-desktop-claude-code-mcp-specstream
export SPECSTREAM_API_KEY=your_key
claude                                    # approve the specstream server when Claude Code asks
```

Claude Code fills `${SPECSTREAM_API_KEY}` in `.mcp.json` from your environment, so the file holds no key and can be committed. Copy `.mcp.json`, `CLAUDE.md` and `.claude/commands` into any project to bring the same setup there.

For every project at once, add it at user scope instead:

```bash
claude mcp add --transport http --scope user specstream https://api.specstream.ai/mcp      # then /mcp to sign in with OAuth
claude mcp add --transport http --scope user specstream https://api.specstream.ai/mcp \
  --header "Authorization: Bearer $SPECSTREAM_API_KEY"                                    # or with a key
```

| Command | What it does |
|---|---|
| `/web-facts <question>` | `search_web`, then `read_pages` on the best results; each fact with its URL |
| `/read <url> [url ...]` | `read_pages` on up to 20 URLs, and works only from their text |
| `/dataset <what the list holds>` | `compile`, then `quote_capacity_work`; stops for your yes on the maximum, then reads every row to a CSV with a source URL per value |

No command may call `authorize_capacity_work` on its own: a paid list starts only after you approve the quoted maximum.

## Claude Desktop

**With a connector (OAuth).** Settings, Connectors, Add custom connector, then paste `https://api.specstream.ai/mcp` and sign in with your SpecStream account.

**With the config file (API key).** Merge [`claude-desktop/claude_desktop_config.json`](claude-desktop/claude_desktop_config.json) into Claude Desktop's config (Settings, Developer, Edit Config), put your key in place of `your_specstream_key`, and restart Claude Desktop.

| System | Config file |
|---|---|
| macOS | `~/Library/Application Support/Claude/claude_desktop_config.json` |
| Windows | `%APPDATA%\Claude\claude_desktop_config.json` |

It runs `specstream-mcp-stdio` with `uvx` ([install uv](https://docs.astral.sh/uv/getting-started/installation/)): a small bridge from Claude Desktop's local stdio to SpecStream's server. `claude mcp add-from-claude-desktop` brings the same entry into Claude Code.

## Check the connection

```bash
python check_mcp.py                                   # live, no key: the server answers and offers OAuth sign-in
SPECSTREAM_API_KEY=your_key python check_mcp.py       # initialize, then list the tools your key gets
python tests/desktop_bridge_check.py                  # live, no key: the Claude Desktop bridge starts and lists the tools
bash tests/claude_code_check.sh                       # Claude Code reads .mcp.json and connects to a local test server
python -m unittest discover -s tests -v               # offline tests of the configs and commands
```

Listing tools is free; nothing runs until Claude calls a tool. On December 2, 2026, the bridge (`specstream-mcp-stdio` 1.2.8) listed 137 tools with no key, and Claude Code 2.1.333 filled the key from `.mcp.json` and connected to the local test server.

## Search tools only

`https://api.specstream.ai/mcp?tools=search` gives Claude only `search_web`, `read_pages`, `list_web_searches` and `get_web_search`, in 17 KB of tool definitions. Other presets: `extract`, `research`, `browser`, `lists`.

## Prices

Searches through MCP cost what the Search API costs: $1 per 1,000 on the fast tier at a 937 ms median, $5 per 1,000 for the default search, and $0.80 per 1,000 pages read. The search is first on WideSearch and scores 99 on SimpleQA Verified ([benchmarks](https://specstream.ai/benchmarks)). The [Monthly Pro Pass](https://specstream.ai/v1/billing/credit-plans/checkout?plan=starter) is $49 a month: 5,000 ready list rows a month and $49 of API credit. [specstream.ai/pricing](https://specstream.ai/pricing)

## Links

* MCP docs: [specstream.ai/docs/mcp](https://specstream.ai/docs/mcp), [for Claude](https://specstream.ai/docs/mcp/claude), [for Claude Code](https://specstream.ai/docs/mcp/claude-code)
* Cursor, Windsurf, Cline, Roo Code and Continue: [cursor-windsurf-cline-mcp-specstream](https://github.com/specstream/cursor-windsurf-cline-mcp-specstream)
* Codex CLI and Gemini CLI: [codex-gemini-cli-mcp-specstream](https://github.com/specstream/codex-gemini-cli-mcp-specstream)

## Related data and plans

* Side by side: [SerpApi alternative](https://specstream.ai/alternatives/serpapi), [Exa alternative](https://specstream.ai/alternatives/exa), [Tavily alternative](https://specstream.ai/alternatives/tavily), [Firecrawl alternative](https://specstream.ai/alternatives/firecrawl)
* Open samples with DOIs: [SpecStream tools](https://zenodo.org/records/23904369) and [Open Web Authority 100K](https://zenodo.org/records/24798026)
* API reference, quickstarts and the MCP server: [specstream.ai/docs](https://specstream.ai/docs)
* Every request ready to run in Postman: [SpecStream API collection](https://www.postman.com/specstream-9463290/specstream/collection/b1o0cmn/specstream-api)
* Ready datasets searched in plain words: [dataset finder](https://specstream.ai/tools/dataset-finder)
* Current offers: [specstream.ai/deals](https://specstream.ai/deals)
* Monthly plans: Starter $49, Growth $199 and Scale $499, each fee paid back as API credit; Enterprise from $2,500 a month. Every new account starts with $2 of credit, no card: [specstream.ai/pricing](https://specstream.ai/pricing)

## License

MIT
