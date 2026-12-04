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

- [ ] Test proven, bounded Busy, and typed failure. Ordinary reads never wait
      for proof.
- [ ] Prepare restart fixtures. Defer watchers, proof scheduling, and restart
      acceptance to LSP.
