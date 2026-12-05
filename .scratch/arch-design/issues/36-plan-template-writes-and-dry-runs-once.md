# 36: Plan template writes and dry runs once

**Status:** ready-for-agent
**Category:** enhancement

**What to build:** Plan the final path after collision handling. Reuse it for
preview, check, and write.

**Blocked by:** [Constrain project paths](08-constrain-project-paths.md),
[Resolve and check schema fields](20-resolve-and-check-schema-fields.md),
[Pass typed values to templates](35-pass-typed-values-to-templates.md)

## Acceptance criteria

- [ ] Inject late errors. Verify no partial write and test every file and
      dialog helper in dry-run mode.
- [ ] Pin final-path selection and path binding for preview, dry run, and
      write.
- [ ] BDD covers collisions, prompt diagnostics, and path-dependent validation.
