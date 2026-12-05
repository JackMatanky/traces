# 35: Pass typed values to templates

**Status:** ready-for-agent
**Category:** enhancement

**What to build:** Pass frame, dialog, and entropy explicitly. Retain typed
select entries and groups.

**Blocked by:**

- [Introduce the runtime value model](12-introduce-the-runtime-value-model.md)
- [Parse natural-language dates and periods](15-parse-natural-language-dates-and-periods.md)
- [Extend schema format and select entries](19-extend-schema-format-and-select-entries.md)
- [Make unattended prompts deterministic](26-make-unattended-prompts-deterministic.md)
- [Group query rows and count results](32-group-query-rows-and-count-results.md)

## Acceptance criteria

- [ ] Test includes, query helpers, group attributes, and YAML dates.
- [ ] Name typed operators and wrapper mismatch behavior. Check hidden errors
      at terminals and truth tests.
- [ ] Own the once-only generation input for a cold render.
- [ ] A hidden lazy error fails the render with the first typed cause. Seed
      entropy in tests.
