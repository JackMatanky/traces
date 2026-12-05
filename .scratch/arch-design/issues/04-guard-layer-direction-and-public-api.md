# 04: Guard layer direction and public API

**Status:** ready-for-agent
**Category:** enhancement

**What to build:** Check import direction and public surface before moving
modules.

**Blocked by:** None

## Acceptance criteria

- [ ] Reject domain imports of config and CLI imports of core internals.
- [ ] Pin the public surface and check named I/O adapters.
- [ ] Separate the current visibility baseline from the split rules. Add a
      negative fixture for forbidden imports and check `unreachable_pub`.
