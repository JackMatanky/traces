# 07: Define diagnostics and exits

**Status:** ready-for-agent
**Category:** enhancement

**What to build:** Define stable codes, severity, locations, and host rendering.

**Blocked by:**
[Pin frozen behavior and check the ledger](01-pin-frozen-behavior-and-check-the-ledger.md),
[Guard layer direction and public API](04-guard-layer-direction-and-public-api.md)

## Acceptance criteria

- [ ] Integration checks diagnostic parity across sinks. BDD pins exits 0, 1, 2,
      and 130.
- [ ] Specify code, span, severity, help, notice order, and dedupe. Add a JSON
      golden.
- [ ] Keep payload on stdout and diagnostics on stderr. A broken schema exits 2.
      Presentation stays outside core.
