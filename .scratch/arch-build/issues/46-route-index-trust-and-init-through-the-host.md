# 46: Route index trust and init through the host

**Status:** ready-for-agent
**Category:** enhancement

**What to build:** Keep adapters thin and preserve command notices and write
policy.

**Blocked by:**
[Keep trust and init predictable](25-keep-trust-and-init-predictable.md),
[Repair or bypass a damaged cache](29-repair-or-bypass-a-damaged-cache.md),
[Run list through the workspace host](42-run-list-through-the-workspace-host.md)

## Acceptance criteria

- [ ] BDD pins init and trust channels and explicit replacement failure.
- [ ] Integration checks repeated recovery and a directory at the store path.
