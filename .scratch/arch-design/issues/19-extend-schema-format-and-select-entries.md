# 19: Extend schema format and select entries

**Status:** ready-for-agent
**Category:** enhancement

**What to build:** Load schema fields, hints, and select entries as one bundle.

**Blocked by:**
[Define diagnostics and exits](07-define-diagnostics-and-exits.md),
[Constrain project paths](08-constrain-project-paths.md),
[Introduce the runtime value model](12-introduce-the-runtime-value-model.md)

## Acceptance criteria

- [ ] Test one select file with two selectors. Check wrong reference kinds and
      diagnostic locations.
- [ ] A failure publishes nothing. Duplicate links keep the first entry, warn,
      set the ambiguity flag, and retain labels and extra metadata.
