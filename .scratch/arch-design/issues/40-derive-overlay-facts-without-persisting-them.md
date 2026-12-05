# 40: Derive overlay facts without persisting them

**Status:** ready-for-agent
**Category:** enhancement

**What to build:** Derive overlays from a fake change source. Select the exact
session and version.

**Blocked by:**
[Unify field, link, and task facts](18-unify-field-link-and-task-facts.md),
[Store facets and expose snapshot reads](28-store-facets-and-expose-snapshot-reads.md),
[Admit requests through the workspace host](38-admit-requests-through-the-workspace-host.md),
[Prepare runtime and proof boundaries](39-prepare-runtime-and-proof-boundaries.md)

## Acceptance criteria

- [ ] Deterministic tests cover dirty close, saved close, deletion, reopen
      supersession, and pin pressure.
- [ ] Verify exact-version selection and atomic install. Fallback snapshots get
      distinct generation ids.
- [ ] Enforce the generation cap. Never persist buffers. Defer live delivery and
      protocol maps.
