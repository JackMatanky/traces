# 10: Exclude the admitted metadata directory

**Status:** ready-for-agent
**Category:** enhancement

**What to build:** Exclude the admitted metadata directory by identity before
descent.

**Blocked by:** [Constrain project paths](08-constrain-project-paths.md),
[Resolve exact and folded names](09-resolve-exact-and-folded-names.md)

## Acceptance criteria

- [ ] Test the case-only rename, the physical metadata alias, and the in-root
      directory link. Other ignored names keep exact case.
- [ ] Assign non-UTF-8 notices and NUL-form keys to the path codec checks.
- [ ] Slash-separated UTF-8 paths round-trip. The epoch mechanism belongs to
      issue 27 and its one cutover epoch.
