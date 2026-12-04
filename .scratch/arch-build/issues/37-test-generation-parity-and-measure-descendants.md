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

- [ ] Measure direct edges and descendant storage on shallow, deep, and dense
      graphs. Hold old pins for peak memory.
- [ ] Compare dense adjacency and bit vectors independently. Change no storage
      without parity and a measured cutoff.
