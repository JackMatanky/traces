# 28: Store facets and expose snapshot reads

**Status:** ready-for-agent
**Category:** enhancement

**What to build:** Replace all facets in one transaction. Give each installed
snapshot a distinct identity.

**Blocked by:**
[Unify field, link, and task facts](18-unify-field-link-and-task-facts.md),
[Validate hierarchy and publish generations](22-validate-hierarchy-and-publish-generations.md),
[Fence store identity and freshness](27-fence-store-identity-and-freshness.md)

## Acceptance criteria

- [ ] Name the store port, required facets, and transaction lifetime.
- [ ] Reject incomplete snapshots. Tie range keys to candidate parity against a
      reference query.
- [ ] Compare incremental links and fields with a rebuild after edits, deletion,
      and rename.
- [ ] Benchmark reads and refresh. Never persist unsaved buffers.
