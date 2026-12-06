# 50: Split the CLI crate last

**Status:** ready-for-agent
**Category:** enhancement

**What to build:** Move CLI and test support to their final crates after the
vertical slice and gates.

**Blocked by:**

- [Guard layer direction and public API](04-guard-layer-direction-and-public-api.md)
- [Run release-build compatibility gates](48-run-release-build-compatibility-gates.md)
- [Add release checks and tag tasks](49-add-release-checks-and-tag-tasks.md)
- [Compare performance and proof cost](51-compare-performance-and-proof-cost.md)
- [Align help migration docs and vocabulary](52-align-help-migration-docs-and-vocabulary.md)

## Acceptance criteria

- [ ] Check public imports, test modes, locked install, and tagged package
      contents.
- [ ] Name all three crates, test-support, and the `internals` consumers.
- [ ] Review the pre-split sort benchmark, size comparison and output tests
      from the performance gate before any change to collation. Keep the
      reference if the report does not justify a change.
- [ ] Run the size comparison again after the split. Check the split boundary,
      update tasks and CI, and keep the previous layout as the rollback point.
