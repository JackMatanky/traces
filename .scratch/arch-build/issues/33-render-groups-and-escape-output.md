# 33: Render groups and escape output

**Status:** ready-for-agent
**Category:** enhancement

**What to build:** Render group headings, null labels, and repeated task
headers.

**Blocked by:**
[Handle closed pipes at the output boundary](06-handle-closed-pipes-at-the-output-boundary.md),
[Define diagnostics and exits](07-define-diagnostics-and-exits.md),
[Group query rows and count results](32-group-query-rows-and-count-results.md)

## Acceptance criteria

- [ ] BDD pins display and counts. A property test checks Markdown headings and
      escapes.
- [ ] Keep ungrouped stdout stable and keep the writer in the CLI.
