# 30: Measure durability through store close

**Status:** ready-for-human
**Category:** enhancement

**What to build:** Compare None and Immediate through store close on one vault.

**Blocked by:**
[Record performance baselines](03-record-performance-baselines.md),
[Repair or bypass a damaged cache](29-repair-or-bypass-a-damaged-cache.md)

## Acceptance criteria

- [ ] Add and smoke-test a Criterion benchmark for the real adapter. Run it
      in release mode through store close for both modes on the same vault.
      Report median, p95 and peak memory. Record the commit, fixture and
      command.
- [ ] Test reopen and fresh-parse parity separately. Use the restart results
      from [Prepare recovery](41-set-wait-budgets-and-prepare-recovery.md)
      with the store-close results before the human chooses a default.
- [ ] Keep `Immediate` as the candidate for durability. The fault probe shows
      that `None` can lose acknowledged rows. Do not block the CLI slice on
      the choice.
