# 47: Define the before and after note check

**Status:** ready-for-agent
**Category:** enhancement

**What to build:** Expose a read-only note comparison with a path and content on
each side.

**Blocked by:** [Constrain project paths](08-constrain-project-paths.md),
[Resolve and check schema fields](20-resolve-and-check-schema-fields.md),
[Check advisory body outlines](23-check-advisory-body-outlines.md),
[Admit requests through the workspace host](38-admit-requests-through-the-workspace-host.md)

## Acceptance criteria

- [ ] Test staged and explicit snapshots. Git stays optional. Use the shared
      exit mapping.
- [ ] Do not add merge, promote, write guards, or watermark state.
