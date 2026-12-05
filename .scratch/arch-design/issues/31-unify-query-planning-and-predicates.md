# 31: Unify query planning and predicates

**Status:** ready-for-agent
**Category:** enhancement

**What to build:** Plan sources and predicates before reading. Expand classes
and paths at their boundaries.

**Blocked by:**
[Record performance baselines](03-record-performance-baselines.md),
[Define relations and ordering](13-define-relations-and-ordering.md),
[Parse natural-language dates and periods](15-parse-natural-language-dates-and-periods.md),
[Resolve class bindings](21-resolve-class-bindings.md),
[Store facets and expose snapshot reads](28-store-facets-and-expose-snapshot-reads.md)

## Acceptance criteria

- [ ] BDD covers invalid plans, sources, null, lists, and date relations.
- [ ] Name source-less and negated scan behavior. Specify legal pushdown and
      typed comparison.
- [ ] Test candidate parity against a reference query. Fallback snapshots get
      distinct generation ids.
- [ ] Test memo keys across frames and generations. Benchmark representative and
      adverse plans.
