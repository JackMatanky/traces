# 08: Constrain project paths

**Status:** ready-for-agent
**Category:** enhancement

**What to build:** Define canonical roots, confined paths, and explicit I/O
capabilities.

**Blocked by:**
[Add the Verus verification gate](02-add-the-verus-verification-gate.md),
[Guard layer direction and public API](04-guard-layer-direction-and-public-api.md)

## Acceptance criteria

- [ ] Property tests reject lexical escapes. Integration tests cover existing,
      missing, and unverifiable symlink targets and in-root metadata links.
- [ ] Test the separate raw inspection path.
- [ ] Prove lexical confinement in Verus. Do not claim filesystem race
      protection.
