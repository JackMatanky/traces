# 24: Project config and index policy

**Status:** ready-for-agent
**Category:** enhancement

**What to build:** Make config service the only writer. Project explicit inputs
to each consumer.

**Blocked by:**
[Guard layer direction and public API](04-guard-layer-direction-and-public-api.md),
[Pin the temporal frame](11-pin-the-temporal-frame.md)

## Acceptance criteria

- [ ] Integration checks policy fingerprints and local and global stamps.
- [ ] Own projected settings, the index policy, and the tracking stores.
- [ ] Test trust typestate and local plus global admission. Add compile-fail
      checks for parse without trust.
- [ ] Config changes take effect only after trust and content admission agree.
