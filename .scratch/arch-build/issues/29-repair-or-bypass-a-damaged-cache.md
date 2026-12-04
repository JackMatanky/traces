# 29: Repair or bypass a damaged cache

**Status:** ready-for-agent
**Category:** enhancement

**What to build:** Repair silently when possible. On read bypass, serve fresh
results and print one notice.

**Blocked by:**
[Define diagnostics and exits](07-define-diagnostics-and-exits.md),
[Fence store identity and freshness](27-fence-store-identity-and-freshness.md),
[Store facets and expose snapshot reads](28-store-facets-and-expose-snapshot-reads.md)

## Acceptance criteria

- [ ] Inject corrupt rows, a held writer, and a directory at the store path.
- [ ] Protect user files. Failed explicit replacement prints the notice then the
      error and exits 1.
