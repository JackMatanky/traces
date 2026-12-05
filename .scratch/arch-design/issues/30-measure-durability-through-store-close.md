# 30: Measure durability through store close

**Status:** ready-for-human
**Category:** enhancement

**What to build:** Compare None and Immediate through store close on one vault.

**Blocked by:**
[Record performance baselines](03-record-performance-baselines.md),
[Repair or bypass a damaged cache](29-repair-or-bypass-a-damaged-cache.md)

## Acceptance criteria

- [ ] Report median, p95, peak memory, reopen behavior, and fresh-parse parity
      on identical workloads in None and Immediate.
- [ ] This issue produces evidence only. The durability default stays
      provisional and moves to the LSP recovery decision. It must not block the
      CLI slice.
