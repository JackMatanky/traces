# 10: Exclude the admitted metadata directory

**Status:** ready-for-agent
**Category:** enhancement

**What to build:** Exclude the admitted metadata directory by identity before
descent.

**Blocked by:** [Constrain project paths](08-constrain-project-paths.md),
[Resolve exact and folded names](09-resolve-exact-and-folded-names.md)

## Acceptance criteria

- [ ] Test the case-only rename. Other ignored names keep exact case.
- [ ] Slash-separated UTF-8 paths round-trip. Use one format epoch bump.
