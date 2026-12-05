# 03: Record performance baselines

**Status:** ready-for-agent
**Category:** enhancement

**What to build:** Record Criterion baselines and flamegraphs before hot-path
changes.

**Blocked by:** None

## Acceptance criteria

- [ ] Record commit, fixture, build mode, wall time, and peak memory.
- [ ] Separate cold and warm results. Document commands and benchmark contracts.
- [ ] Cover the named hot paths, including the 50,000-file cold and warm walk.
      State profiler and fixture limits.
