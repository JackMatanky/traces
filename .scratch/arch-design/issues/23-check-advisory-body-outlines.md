# 23: Check advisory body outlines

**Status:** ready-for-agent
**Category:** enhancement

**What to build:** Check heading occurrence, order, and nesting without reading
section contents.

**Blocked by:**
[Build the note document contract](17-build-the-note-document-contract.md),
[Resolve and check schema fields](20-resolve-and-check-schema-fields.md),
[Validate hierarchy and publish generations](22-validate-hierarchy-and-publish-generations.md)

## Acceptance criteria

- [ ] BDD covers valid fields with a missing heading. No outline means no
      heading scan.
- [ ] Test minimum, maximum, order, and nesting. Test nearest named parents.
      Ignore headings in quotes and lists.
- [ ] Do not gate writes. Name who settles TOML shape and composition in a
      later decision. Keep the no-outline no-scan check in process.
