# 38: Admit requests through the workspace host

**Status:** ready-for-agent
**Category:** enhancement

**What to build:** Build a synchronous host with one config, base, schema, and
temporal admission record.

**Blocked by:**

- [Add the Verus verification gate](02-add-the-verus-verification-gate.md)
- [Define diagnostics and exits](07-define-diagnostics-and-exits.md)
- [Validate hierarchy and publish generations](22-validate-hierarchy-and-publish-generations.md)
- [Project config and index policy](24-project-config-and-index-policy.md)
- [Repair or bypass a damaged cache](29-repair-or-bypass-a-damaged-cache.md)

## Acceptance criteria

- [ ] Integration covers atomic admission records, trust loss before persist, a
      nearer config without silent re-root, queue caps, distinct Busy causes,
      and materialized results.
- [ ] Use one monotonic deadline. Prove applicable queue invariants. Never repin
      or return a lazy set.
