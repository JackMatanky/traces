# 15: Parse natural-language dates and periods

**Status:** ready-for-agent
**Category:** enhancement

**What to build:** Share one closed English grammar across queries and
templates.

**Blocked by:**
[Record performance baselines](03-record-performance-baselines.md),
[Define relations and ordering](13-define-relations-and-ordering.md),
[Unify date format parsing](14-unify-date-format-parsing.md)

## Acceptance criteria

- [ ] BDD covers offsets, week rules, half-open boundaries, and composed calls.
- [ ] Name the accepted grammar and its invalid phrases. Check query and
      template parity for composed calls and both period edges.
- [ ] Prove period containment in Verus. Benchmark representative and adverse
      inputs.
