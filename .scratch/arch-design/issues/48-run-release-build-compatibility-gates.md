# 48: Run release-build compatibility gates

**Status:** ready-for-agent
**Category:** enhancement

**What to build:** Run link, pipe, cache repair, and restored-mtime checks
before the CLI split.

**Blocked by:**

- [Run table and task through the host](43-run-table-and-task-through-the-host.md)
- [Run templates through the host](44-run-templates-through-the-host.md)
- [Expose check flags and JSON](45-expose-check-flags-and-json.md)
- [Route index trust and init through the host](46-route-index-trust-and-init-through-the-host.md)

## Acceptance criteria

- [ ] Compare indexed, fresh, and pinned output, diagnostics, exit, and files.
- [ ] List each mandatory gate fixture and expected result. Include link
      addition, a closed pipe during a check violation, a held writer, restored
      mtime, and repeated recovery.
- [ ] Record fixture, commit, and failure action. Block the split on mandatory
      gates.
