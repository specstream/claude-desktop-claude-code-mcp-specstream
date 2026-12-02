---
description: Answer from the live web with SpecStream, citing each page
argument-hint: <question>
allowed-tools: mcp__specstream__search_web, mcp__specstream__read_pages
---

Answer this from the web as it is today: $ARGUMENTS

1. Call `search_web` with the question in plain words.
2. If the answer is not in the results' snippets, call `read_pages` on the two or three best results.
3. Answer in a few sentences. After each fact, put the URL of the page it came from. Give dates and numbers exactly as the page prints them, and say when a page was published or read if it matters.
4. If no page answers it, say so and name the pages you read.
