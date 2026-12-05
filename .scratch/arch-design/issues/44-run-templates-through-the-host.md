# 44: Run templates through the host

**Status:** ready-for-agent
**Category:** enhancement

**What to build:** Route preview and write through the checked host operation.

**Blocked by:**
[Test generation parity and measure descendants](37-test-generation-parity-and-measure-descendants.md),
[Run list through the workspace host](42-run-list-through-the-workspace-host.md)

## Acceptance criteria

- [ ] BDD covers render, dry run, and write parity. A failure changes no file.
- [ ] Exercise the checked host operation, not raw render and write.
- [ ] Integration verifies that includes and helpers use the same pin and frame.
      Test trust loss and planned-path behavior.
