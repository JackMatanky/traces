# 20: Resolve and check schema fields

**Status:** ready-for-agent
**Category:** enhancement

**What to build:** Resolve field layers once. Put the global schema at lowest
precedence.

**Blocked by:**
[Build the note document contract](17-build-the-note-document-contract.md),
[Extend schema format and select entries](19-extend-schema-format-and-select-entries.md)

## Acceptance criteria

- [ ] Test unclassed notes, hints, missing values, and global, ancestor, and
      class precedence.
- [ ] Name the outcome when no layer resolves.
- [ ] Field rejects keep the exit-1 mapping. The outline check stays advisory.
      Confirmed: an outline warning alone exits 0. Cover the four severity
      combinations: field reject, outline warn, both, and clean.
      The two severities stay separate.
- [ ] A broken schema gives a stable code. Schema-free queries still run.
