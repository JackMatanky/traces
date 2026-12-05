# 18: Unify field, link, and task facts

**Status:** ready-for-agent
**Category:** enhancement

**What to build:** Expose typed fields, link kinds, and task facts from the same
note.

**Blocked by:**
[Resolve exact and folded names](09-resolve-exact-and-folded-names.md),
[Extract periodic filenames and expose file.date](16-extract-periodic-filenames-and-expose-file-date.md),
[Build the note document contract](17-build-the-note-document-contract.md)

## Acceptance criteria

- [ ] BDD pins unknown task status as Todo and keeps its symbol.
- [ ] Separate ordered list facts from the task projection.
- [ ] Compare list, field, precedence, occurrence, and link-kind facts across
      fresh and indexed reads.
