# 14: Unify date format parsing

**Status:** ready-for-agent
**Category:** enhancement

**What to build:** Choose strftime or Moment syntax by the format rule.

**Blocked by:** [Pin the temporal frame](11-pin-the-temporal-frame.md),
[Introduce the runtime value model](12-introduce-the-runtime-value-model.md)

## Acceptance criteria

- [ ] Tests cover both families, invalid input, and civil and offset datetimes.
- [ ] Count parser exceptions on the maintainer vault before migration.
