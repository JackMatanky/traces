# 09: Resolve exact and folded names

**Status:** ready-for-agent
**Category:** enhancement

**What to build:** Share the NFC and lowercase comparison key for paths,
queries, and links.

**Blocked by:** [Constrain project paths](08-constrain-project-paths.md)

## Acceptance criteria

- [ ] BDD covers exact hits, unique folded hits, and collisions. Property tests
      check fold laws.
- [ ] Test distinct collision outcomes for query literals and links. `--from`
      uses the fold map. Link ambiguity stays data.
- [ ] Record the fold dependency in extractor identity.
