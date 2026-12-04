# 21: Resolve class bindings

**Status:** ready-for-agent
**Category:** enhancement

**What to build:** Apply the last matching path rule without canceling tag
matches.

**Blocked by:**
[Add the Verus verification gate](02-add-the-verus-verification-gate.md),
[Resolve exact and folded names](09-resolve-exact-and-folded-names.md),
[Resolve and check schema fields](20-resolve-and-check-schema-fields.md)

## Acceptance criteria

- [ ] BDD covers later inclusion and unknown classes. Compare unreduced forward
      and reverse sets.
- [ ] Prove last-match-wins in Verus. Reduce ancestors only for conflict checks.
