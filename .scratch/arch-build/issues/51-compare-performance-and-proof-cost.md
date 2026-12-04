# 51: Compare performance and proof cost

**Status:** ready-for-agent
**Category:** enhancement

**What to build:** Compare release latency and peak memory with the baseline
before the split.

**Blocked by:**

- [Record performance baselines](03-record-performance-baselines.md)
- [Define relations and ordering](13-define-relations-and-ordering.md)
- [Measure durability through store close](30-measure-durability-through-store-close.md)
- [Test generation parity and measure descendants](37-test-generation-parity-and-measure-descendants.md)
- [Set wait budgets and prepare recovery](41-set-wait-budgets-and-prepare-recovery.md)
- [Run release-build compatibility gates](48-run-release-build-compatibility-gates.md)

## Acceptance criteria

- [ ] Inspect flamegraphs for hot-path changes. Check proof changes on the same
      fixture.
- [ ] Report missing budgets. Keep baseline storage unless parity and
      measurements justify a change.
