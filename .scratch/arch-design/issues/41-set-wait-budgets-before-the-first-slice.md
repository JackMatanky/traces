# 41: Set wait budgets before the first slice

**Status:** ready-for-agent
**Category:** enhancement

**What to build:** Measure admission waits and set both production budgets.

**Blocked by:**
[Prepare runtime and proof boundaries](39-prepare-runtime-and-proof-boundaries.md),
[Derive overlay facts without persisting them](40-derive-overlay-facts-without-persisting-them.md)

## Acceptance criteria

- [x] A human approved the initial harness values: 500 ms from request receipt
      and 250 ms shared by epoch and pin waits. These are not production
      defaults.
- [ ] Use fake-clock tests for the 250 ms selection cap, expiry, and no reset.
      Add and smoke-test a release benchmark for admission under contention.
      Run it on a representative vault with the 250/125, 500/250 and
      1000/500 ms profiles.
- [ ] Record the commit, fixture, command and results. Report wait percentiles
      by phase and count useful admissions, `Busy` and `Stale`. Report
      execution time separately. The human sets both budgets after this run
      and before the first working slice.
- [ ] Do not add replay or claim LSP acceptance. Do not wait for a durability
      default.
