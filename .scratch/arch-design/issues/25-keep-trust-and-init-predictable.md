# 25: Keep trust and init predictable

**Status:** ready-for-agent
**Category:** enhancement

**What to build:** Pin trust and init transitions, notices, and exits.

**Blocked by:**
[Pin frozen behavior and check the ledger](01-pin-frozen-behavior-and-check-the-ledger.md),
[Define diagnostics and exits](07-define-diagnostics-and-exits.md),
[Constrain project paths](08-constrain-project-paths.md),
[Project config and index policy](24-project-config-and-index-policy.md)

## Acceptance criteria

- [ ] BDD covers stale trust, a nearer config, and no config. E2E checks process
      behavior.
- [ ] Pin legacy config grants and root-only migration. Cover atomic companion
      writes and dangling symlinks. Give `traces tracked` an owner.
- [ ] Keep the approved no-config exit unless new evidence leads to a decision.
