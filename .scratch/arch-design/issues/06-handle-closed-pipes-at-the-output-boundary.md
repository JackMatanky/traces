# 06: Handle closed pipes at the output boundary

**Status:** ready-for-agent
**Category:** enhancement

**What to build:** Route CLI stdout through one writer.

**Blocked by:**
[Pin frozen behavior and check the ledger](01-pin-frozen-behavior-and-check-the-ledger.md)

## Acceptance criteria

- [ ] E2E closes a pipe on released-size output. No panic or pipe diagnostic
      occurs.
- [ ] A check violation keeps its exit. Other write errors still surface and
      keep their stderr diagnostics.
