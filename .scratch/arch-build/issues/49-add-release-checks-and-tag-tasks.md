# 49: Add release checks and tag tasks

**Status:** ready-for-agent
**Category:** enhancement

**What to build:** Check versions, clean history, locked metadata, and package
contents. Create annotated tags without pushing.

**Blocked by:**
[Guard layer direction and public API](04-guard-layer-direction-and-public-api.md),
[Run release-build compatibility gates](48-run-release-build-compatibility-gates.md)

## Acceptance criteria

- [ ] Test invalid tags, shallow history, package contents, and locked install
      before the split.
- [ ] Keep registry release out of scope. Update the install gate when the crate
      moves.
