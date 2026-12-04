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

- [ ] Property tests check membership and null-first order in both directions.
      Benchmark dense groups.
- [ ] BDD covers list, table, task, grouped counts, and the frozen bare count
      shape.
