# 37: Test generation parity and measure descendants

**Status:** ready-for-agent
**Category:** enhancement

**What to build:** Hold a render open during publication. Compare validation,
includes, and queries on the pinned generation.

**Blocked by:**
[Record performance baselines](03-record-performance-baselines.md),
[Validate hierarchy and publish generations](22-validate-hierarchy-and-publish-generations.md),
[Pass typed values to templates](35-pass-typed-values-to-templates.md),
[Plan template writes and dry runs once](36-plan-template-writes-and-dry-runs-once.md)

## Acceptance criteria

- [ ] Hold a render open across publication on a deterministic schedule. The
      active render keeps its metadata, includes, children, and hierarchy. The
      next render uses the new generation. The checker accepts its own
      snapshot and rejects other snapshots.
- [ ] Publish success and failure completion orders both keep these promises.
- [ ] Add and smoke-test release benchmarks for hierarchy construction and
      descendant queries. Run them on shallow, deep and dense graphs. Measure
      direct edges apart from descendant storage. Include peak memory with
      two live generations.
- [ ] Compare dense adjacency and bit vectors against the same baseline.
      Change one variable at a time. Record the commit, fixtures, commands
      and results.
- [ ] Keep direct edges unless the benchmark shows a benefit on the target
      workload and parity tests pass. Record the cutoff before any storage
      change. The storage change is optional.
