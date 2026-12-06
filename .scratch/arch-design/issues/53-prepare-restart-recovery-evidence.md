# 53: Prepare restart recovery evidence

**Status:** ready-for-human
**Category:** enhancement

**What to build:** Time interrupted restart for both durability modes and
prepare the LSP restart evidence.

**Blocked by:**
[Prepare runtime and proof boundaries](39-prepare-runtime-and-proof-boundaries.md),
[Derive overlay facts without persisting them](40-derive-overlay-facts-without-persisting-them.md)

## Acceptance criteria

- [ ] Add and run a timed restart harness for both durability modes. Compare
      validated reopen and rebuild after interruption. Time the first correct
      response and full index recovery separately. Check fresh-parse parity.
      The LSP effort sets both targets from editor needs on a representative
      vault. Harness results alone do not pass the LSP restart gate.
- [ ] Do not add replay or claim LSP acceptance. Do not wait for a durability
      default.
