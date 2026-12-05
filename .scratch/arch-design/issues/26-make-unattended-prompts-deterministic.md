# 26: Make unattended prompts deterministic

**Status:** ready-for-agent
**Category:** enhancement

**What to build:** Expose typed dialog outcomes without ambient prompting in
domain code.

**Blocked by:**
[Pin frozen behavior and check the ledger](01-pin-frozen-behavior-and-check-the-ledger.md),
[Define diagnostics and exits](07-define-diagnostics-and-exits.md),
[Project config and index policy](24-project-config-and-index-policy.md)

## Acceptance criteria

- [ ] BDD covers missing answers, empty input, and output channels. E2E covers
      signals and non-interactive input.
- [ ] Name unattended answer precedence.
- [ ] Template check uses unattended dialogs and reports typed prompt failures.
      The unattended path never starts interactive I/O.
