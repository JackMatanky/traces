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
- [Set wait budgets and prepare recovery](41-set-wait-budgets-before-the-first-slice.md)
- [Run release-build compatibility gates](48-run-release-build-compatibility-gates.md)

## Acceptance criteria

- [ ] Inspect flamegraphs for hot-path changes. Check proof changes on the same
      fixture.
- [ ] Add and run a release size comparison for ICU and the simpler sort
      candidate. Use the same target, toolchain, build flags and package form.
      Report stripped binary bytes and compressed package bytes.
- [ ] Record the commands, fixtures, commits and results. Review the sort
      benchmark and output tests before the collation choice. Keep frozen
      output unless the maintainer approves an exception.
- [ ] Report missing budgets. Keep baseline storage unless parity and
      measurements justify a change.
