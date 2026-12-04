# 22: Validate hierarchy and publish generations

**Status:** ready-for-agent
**Category:** enhancement

**What to build:** Validate the hierarchy and publish complete bundles in
admission order.

**Blocked by:**
[Add the Verus verification gate](02-add-the-verus-verification-gate.md),
[Extend schema format and select entries](19-extend-schema-format-and-select-entries.md),
[Resolve class bindings](21-resolve-class-bindings.md)

## Acceptance criteria

- [ ] Test self-loops, disjoint cycles, nonmembers, declaration order, parents,
      and field exclusions.
- [ ] Test older success, newer failure, and corrected recovery. Prove graph
      laws where feasible.
