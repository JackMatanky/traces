# 12: Introduce the runtime value model

**Status:** ready-for-agent
**Category:** enhancement

**What to build:** Share runtime values across note, query, and template
consumers. Keep schema literals separate.

**Blocked by:**
[Add the Verus verification gate](02-add-the-verus-verification-gate.md),
[Guard layer direction and public API](04-guard-layer-direction-and-public-api.md)

## Acceptance criteria

- [ ] Test null, missing fields, date precision, civil time, and instants.
- [ ] Name every runtime variant. Keep schema literals separate.
- [ ] Pin numeric, link, and nested round-trips without silent coercion.
