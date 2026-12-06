# 41: Set wait budgets and prepare recovery

**Status:** ready-for-human
**Category:** enhancement

**What to build:** Measure admission waits and prepare interrupted restart
comparisons.

**Blocked by:**
[Prepare runtime and proof boundaries](39-prepare-runtime-and-proof-boundaries.md),
[Derive overlay facts without persisting them](40-derive-overlay-facts-without-persisting-them.md)

## Acceptance criteria

- [ ] A human sets both budgets before the vertical slice. Fake-clock tests
      cover the 250 ms cap, expiry, and no reset.
- [x] A human approved the harness profile: 500 ms from request receipt and
      250 ms shared by epoch and pin waits. Compare with the 250/125 ms and
      1000/500 ms profiles. These are test values, not production defaults.
- [ ] Measure useful admissions and wait time on a representative vault in
      release mode before any production budget change.
- [ ] Record restart-recovery results in the harness for both durability modes.
      This is evidence, not the LSP restart acceptance.
- [ ] Do not add replay or claim LSP acceptance. Do not wait for a durability
      default.
