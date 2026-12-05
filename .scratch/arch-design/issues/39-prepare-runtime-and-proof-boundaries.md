# 39: Prepare runtime and proof boundaries

**Status:** ready-for-agent
**Category:** enhancement

**What to build:** Add the runtime shell, no-op change source, and typed proof
capability.

**Blocked by:**
[Record performance baselines](03-record-performance-baselines.md),
[Store facets and expose snapshot reads](28-store-facets-and-expose-snapshot-reads.md),
[Admit requests through the workspace host](38-admit-requests-through-the-workspace-host.md)

## Acceptance criteria

- [ ] Test proven, bounded Busy, and typed failure against byte and clock
      predicates. Ordinary reads never wait for proof and succeed from their
      valid pin.
- [ ] Name the no-op change source and runtime shell that ship.
- [ ] Prepare restart fixtures. Production proof scheduling, installation, and
      restart acceptance stay with LSP.
