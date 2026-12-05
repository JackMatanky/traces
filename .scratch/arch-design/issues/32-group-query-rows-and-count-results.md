# 32: Group query rows and count results

**Status:** ready-for-agent
**Category:** enhancement

**What to build:** Group after filter, sort, and limit. Use typed keys and
distinct list elements.

**Blocked by:**
[Record performance baselines](03-record-performance-baselines.md),
[Define relations and ordering](13-define-relations-and-ordering.md),
[Unify query planning and predicates](31-unify-query-planning-and-predicates.md)

## Acceptance criteria

- [ ] State that grouping runs after filter, sort, and limit.
- [ ] Property tests check typed keys, deduped list fanout, membership, and
      null-first order in both directions. Row order stays stable.
- [ ] Benchmark dense groups.
- [ ] CLI output shapes belong to 33 and 43. This issue owns the result
      structure and counts.
