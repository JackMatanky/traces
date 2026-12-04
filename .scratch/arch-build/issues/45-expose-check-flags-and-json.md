# 45: Expose check flags and JSON

**Status:** ready-for-agent
**Category:** enhancement

**What to build:** Add note, schema, and template flags. With no paths, check
all files of that kind.

**Blocked by:**

- [Define diagnostics and exits](07-define-diagnostics-and-exits.md)
- [Check advisory body outlines](23-check-advisory-body-outlines.md)
- [Plan template writes and dry runs once](36-plan-template-writes-and-dry-runs-once.md)
- [Run list through the workspace host](42-run-list-through-the-workspace-host.md)
- [Define the before and after note check](47-define-the-before-and-after-note-check.md)

## Acceptance criteria

- [ ] BDD covers bare note paths, mixed flags, outlines, template dry runs, and
      JSON exits.
- [ ] No outline means no heading scan. A broken schema exits 2.
