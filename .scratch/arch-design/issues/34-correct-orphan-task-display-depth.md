# 34: Correct orphan task display depth

**Status:** ready-for-agent
**Category:** enhancement

**What to build:** Display an orphan task at depth zero.

**Blocked by:**
[Pin frozen behavior and check the ledger](01-pin-frozen-behavior-and-check-the-ledger.md),
[Unify field, link, and task facts](18-unify-field-link-and-task-facts.md),
[Group query rows and count results](32-group-query-rows-and-count-results.md)

## Acceptance criteria

- [ ] BDD covers flat and grouped output with and without its parent.
- [ ] Use nested tasks with present, filtered-out, and absent parents.
- [ ] Link the named repair to the ledger. Preserve sort, status, and summary
      semantics.
