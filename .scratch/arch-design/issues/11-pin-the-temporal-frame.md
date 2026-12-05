# 11: Pin the temporal frame

**Status:** ready-for-agent
**Category:** enhancement

**What to build:** Give each request one clock sample, week rule, and lazy zone.

**Blocked by:**
[Add the Verus verification gate](02-add-the-verus-verification-gate.md),
[Guard layer direction and public API](04-guard-layer-direction-and-public-api.md)

## Acceptance criteria

- [ ] Integration checks nested frame reuse and pinned zone failures.
- [ ] Test week defaults and valid custom week rules.
- [ ] Keep the machine zone out of persistence. Domain code reads no ambient
      clock or zone.
