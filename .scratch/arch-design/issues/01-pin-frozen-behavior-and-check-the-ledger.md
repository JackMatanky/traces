# 01: Pin frozen behavior and check the ledger

**Status:** ready-for-agent
**Category:** enhancement

**What to build:** Pin existing CLI behavior and check the compatibility ledger.

**Blocked by:** None

## Acceptance criteria

- [ ] BDD pins stdout, stderr, exits, and writes. E2E pins process behavior.
- [ ] Each ledger row names its behavior owner and a scenario or an executable
      check. The gate fails on missing rows and on stale or unresolved links.
- [ ] Current-behavior pins stay separate from target tests for named repairs.
