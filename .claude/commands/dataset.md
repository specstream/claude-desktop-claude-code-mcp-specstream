---
description: Build a complete list from the live web with SpecStream, priced before it runs
argument-hint: <what the list holds and the facts on each row>
allowed-tools: mcp__specstream__compile, mcp__specstream__edit_spec, mcp__specstream__quote_capacity_work, mcp__specstream__get_find, mcp__specstream__list_find_rows, mcp__specstream__export_find
---

Build this list: $ARGUMENTS

1. Call `compile` with the request in plain words. Show me the reading it returns: the conditions each row must meet and the facts it brings back. Fix it with `edit_spec` if I ask.
2. Call `quote_capacity_work` with the reading's `ast_hash`. Show me the quote: how many rows, and the maximum it may cost.
3. Stop and ask me to approve that maximum. Do not call `authorize_capacity_work` yourself; when I say yes, I run it or tell you the exact maximum to use.
4. Once it runs, follow it with `get_find`, then read every row with `list_find_rows`, following `next_cursor` until it is null.
5. Write the rows to a CSV in this folder, one column per fact plus a source URL column for each value, and tell me how many rows met every condition.
