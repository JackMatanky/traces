# 41: Set wait budgets and prepare recovery

**Status:** ready-for-human
**Category:** enhancement

**What to build:** Measure admission waits and prepare interrupted restart
comparisons.

**Blocked by:**
[Measure durability through store close](30-measure-durability-through-store-close.md),
[Prepare runtime and proof boundaries](39-prepare-runtime-and-proof-boundaries.md),
[Derive overlay facts without persisting them](40-derive-overlay-facts-without-persisting-them.md)

## Acceptance criteria

- [ ] A human sets both budgets before the vertical slice. Fake-clock tests
      cover the 250 ms cap, expiry, and no reset.
- [ ] Record results for both durability modes. Do not add replay or claim LSP
      acceptance.
