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
- [ ] Add and smoke-test a Criterion sort benchmark. Run ICU root collation
      and the simpler candidate on the same release corpus. Include accents,
      case, composed and decomposed text, numeric runs and ties.
- [ ] Use ICU root collation with the document-key tie break as the reference.
      Test sort and CLI output parity separately. Send the results to
      [Compare performance and proof cost](51-compare-performance-and-proof-cost.md).
