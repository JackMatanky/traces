# 52: Align help migration docs and vocabulary

**Status:** ready-for-agent
**Category:** enhancement

**What to build:** Document shipped CLI, config, schema, and storage changes
before the split.

**Blocked by:**

- [Run table and task through the host](43-run-table-and-task-through-the-host.md)
- [Run templates through the host](44-run-templates-through-the-host.md)
- [Expose check flags and JSON](45-expose-check-flags-and-json.md)
- [Route index trust and init through the host](46-route-index-trust-and-init-through-the-host.md)
- [Add release checks and tag tasks](49-add-release-checks-and-tag-tasks.md)

## Acceptance criteria

- [ ] Check help and examples against BDD. Link each compatibility change to a
      migration or pin.
- [ ] Align glossary edits with the cutover. Separate deferred host and release
      work.
