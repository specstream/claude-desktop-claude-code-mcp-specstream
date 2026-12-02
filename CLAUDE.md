# Live web through SpecStream

This project connects Claude Code to the SpecStream MCP server (`.mcp.json`).

* For anything that may have changed since training (a library's newest version, release notes, an API's fields, a price, a date, a law in force), call `search_web`, then `read_pages` on the official page, and cite its URL.
* For a URL the user gives, call `read_pages`; never infer a page's content from its address.
* For a complete list, use `/dataset`: `compile`, then `quote_capacity_work`. Never call `authorize_capacity_work` before the user approves the quoted maximum.
