# 17: Build the note document contract

**Status:** ready-for-agent
**Category:** enhancement

**What to build:** Produce one note document with explicit inputs and no config
dependency.

**Blocked by:**
[Guard layer direction and public API](04-guard-layer-direction-and-public-api.md),
[Introduce the runtime value model](12-introduce-the-runtime-value-model.md),
[Unify date format parsing](14-unify-date-format-parsing.md)

## Acceptance criteria

- [ ] Integration checks frontmatter precedence and matching facts across
      consumers.
- [ ] Pin source spans, note-only facts, slugs, notices, and the gated math
      pass. Name the task payload size and allocation experiment.
- [ ] Keep frozen lexer behavior except for named, measured exceptions.
