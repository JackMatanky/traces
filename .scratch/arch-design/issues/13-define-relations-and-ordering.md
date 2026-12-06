# 13: Define relations and ordering

**Status:** ready-for-agent
**Category:** enhancement

**What to build:** Share equality, membership, sorting, and collation rules.

**Blocked by:**
[Record performance baselines](03-record-performance-baselines.md),
[Pin the temporal frame](11-pin-the-temporal-frame.md),
[Introduce the runtime value model](12-introduce-the-runtime-value-model.md)

## Acceptance criteria

- [ ] Property tests and Verus check total order in the pure core. Test mixed
      values and date precision. Check numeric boundaries and civil versus
      instant values.
- [ ] Separate equality, relation truth, grouping equivalence, and total sort.
- [ ] Benchmark sorts. Size decisions belong to 51 and 50, not here.
- [x] A human named ICU root collation with the document-key tie break as the
      reference. It gives correct Unicode order and matches the IWE precedent.
      Report the binary size cost to 50. A size report and a human decision
      can still replace ICU with a simpler comparator.
