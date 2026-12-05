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
- [ ] Record restart-recovery results in the harness for both durability modes.
      This is evidence, not the LSP restart acceptance.
- [ ] Do not add replay or claim LSP acceptance. Do not wait for a durability
      default.
