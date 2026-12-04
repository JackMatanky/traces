# 27: Fence store identity and freshness

**Status:** ready-for-agent
**Category:** enhancement

**What to build:** Fence writes by base, revision, and policy fingerprint.

**Blocked by:**
[Record performance baselines](03-record-performance-baselines.md),
[Constrain project paths](08-constrain-project-paths.md),
[Exclude the admitted metadata directory](10-exclude-the-admitted-metadata-directory.md),
[Project config and index policy](24-project-config-and-index-policy.md)

## Acceptance criteria

- [ ] Integration covers Unix ctime, restored mtime, and interrupted writes.
      Record the Windows gap.
- [ ] Verify bytes on demand. Keep wall and monotonic clocks distinct.
