# 43: Run table and task through the host

**Status:** ready-for-agent
**Category:** enhancement

**What to build:** Connect table and task to the same admitted query and output
path.

**Blocked by:**
[Correct orphan task display depth](34-correct-orphan-task-display-depth.md),
[Run list through the workspace host](42-run-list-through-the-workspace-host.md)

## Acceptance criteria

- [ ] BDD covers groups, sorts, counts, statuses, and unchanged ungrouped
      output.
- [ ] Compare table and task facts across fresh and pinned reads. Keep machine
      output frozen or name an exception in the ledger.
- [ ] E2E closes a large table pipe. Compare fresh and indexed results.
