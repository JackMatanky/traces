# Set LSP restart targets

Type: decision
Blocked by: 10, 12, 13, 33
Status: ready-for-agent
Assigned: agent

## Question

What targets must an interrupted refresh meet before the LSP server is
acceptable on a representative vault?

## Context

The core build owns a restart harness
([arch-design issue 53](../../arch-design/issues/53-prepare-restart-recovery-evidence.md)).
That harness produces evidence for validated reopen and rebuild in both
durability modes. The LSP effort owns the targets and the acceptance decision.

## Decision shape

- Set two targets: first correct editor response, and full index recovery.
- Measure on a representative vault with the shared harness.
- Compare validated reopen against rebuild in `Durability::None` and
  `Durability::Immediate`.
- Check parity with a fresh parse, and confirm that unsaved buffers never
  enter the store.
- Keep replay deferred unless both simpler paths miss a target and replay
  meets it.

## Answer

(to record)
