# 42: Run list through the workspace host

**Status:** ready-for-agent
**Category:** enhancement

**What to build:** Route list through the host and its diagnostic exit path
before the CLI split.

**Blocked by:**

- [Handle closed pipes at the output boundary](06-handle-closed-pipes-at-the-output-boundary.md)
- [Unify query planning and predicates](31-unify-query-planning-and-predicates.md)
- [Render groups and escape output](33-render-groups-and-escape-output.md)
- [Admit requests through the workspace host](38-admit-requests-through-the-workspace-host.md)
- [Set wait budgets and prepare recovery](41-set-wait-budgets-and-prepare-recovery.md)

## Acceptance criteria

- [ ] BDD compares stdout, stderr, exit, and file effects with existing pins.
- [ ] Integration covers trust failure and read fallback. Keep the old path as
      the rollback point.
