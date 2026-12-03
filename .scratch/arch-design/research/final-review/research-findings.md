# Research findings

Baseline: `HEAD` `f2f5c219`. Tags: [V] checked, [H] inference, [P] proposal.
Each finding names its source, its limits, and the decision it affects.
Blocker means the specification cannot be signed off until a human decides.
Gate means implementation must run a check first.

## F1. The cycle list is not in global declaration order

- Source: probe test, `schema::graph::cycle::tests` (temporary, removed). Run
  with `mise run test probe_combined_cycle_order`. Result:
  `["a","b","self","x","y"]`.
- Fixture: raw order `tail, self, a, x, b, y`. Edges: `tail` to `b`, `self` to
  `self`, `a` and `b` in one cycle, `x` and `y` in one cycle. [V]
- Code: `record_cyclic_component` in `src/schema/graph/cycle.rs` sorts each
  component alone and appends it. The `find` doc comment says "declaration
  order". The comment overstates the behavior.
- Limit: one fixture. The probe did not test parent order or field exclusion.
- Changes: ticket 37 item 5 ("preserve order, exact cycle membership").
- Disposition: editorial gap, not a blocker. Decide which order to keep and add
  a regression test. Keeping per-component order is the smallest correction.
  Reversal evidence: a diagnostic consumer that needs global order.

## F2. Binding rule and admission state do not exist in code

- Source: `RawSchema` in `src/schema/raw.rs` has `deny_unknown_fields` and no
  binding table. A name search in `src` finds no generation or admission type.
- Limit: name search can miss a type with another name. The index auditor and
  I found none. [V, limited]
- Changes: ticket 37 items 7, 8, 9.
- Disposition: target only. The test plan in `evidence/ticket-audits.md` is
  the gate. Implementation gate, not a blocker.

## F3. Select-file cache matches the design

- Source: `SelectValuesFileCache::load` in `src/schema/fields/select.rs`. The
  cache key is the resolved path. It stores decoded rows. It caches success
  only.
- Limit: no run with two selectors on one file. [V by reading]
- Supports: ticket 37 item 2.

## F4. `Durability::None` semantics

- Source: `redb` 4.6.0, `src/transactions.rs`, `enum Durability`. A commit
  with `None` is not persisted unless a later `Immediate` commit follows.
  The enum is `non_exhaustive`. [V, primary source, installed crate]
- Code: `IndexStore::configure_cache_txn` in `src/index/store.rs` sets `None`.
- Limit: this proves the guarantee, not the cost. Cost needs the adapter
  benchmark gate.
- Supports: tickets 26 and 36 (keep `None` provisional).

## F5. Restored mtime still gives stale output

- Source: `same_size_mtime_restored_edit_reads_the_store_not_a_rebuild` in
  `tests/e2e/index.rs` documents the blind spot. `FileDelta::compute` in
  `src/index/delta.rs` compares metadata. [V by reading, test not run]
- Changes: ticket 25 (ctime and racy-content check). Code drift.

## F6. Closed pipe probe

- Fixture: 3001-note vault in `/tmp/tvault`, trusted with `traces trust`.
- Binary: `cargo build --release` at `HEAD` `f2f5c219` (docs-only worktree
  changes). Command: `traces table --column file.path --column file.name
  --column file.folder --column title | head -c 1`. Output is 156312 bytes.
- Result: 3 of 3 runs exit 134 with `failed printing to stdout: Broken pipe`
  from `std::io::stdio`. [V] The earlier debug probe printed under 64 KiB.
  The output fit the pipe buffer, so it proved nothing. `list` and `task`
  print 31949 and 0 bytes here, so they cannot show it.
- Meaning: the ticket 01 claim holds for `table`. Ticket 34 and ticket 33
  target (`StdoutWriter`, exit 0 on EPIPE) stay needed. No `StdoutWriter`
  exists in `src`.
- Disposition: the probe gate is closed as a baseline. The pass condition
  (no panic, no stderr text, exit by rule) stays an implementation gate.

## F7. Subagent model check gives false failures

- Source: all six scout runs ended `model_verification_failed` after finishing.
  I added `modelResponseAliases` for `router/auto`. The second wave still
  failed. The alias did not apply, or the key is wrong.
- Impact: tooling only. I read every output from the saved artifacts.

## F8. Ticket-to-ticket conflicts

See `evidence/ticket-audits.md`, C1 to C7. C6 (CLI split order) is the one
sign-off blocker. The others are editorial.

## F9. Subagent claim audit

- Scout 1 (tickets 01-17): I checked all 34 cited file and line ranges. All
  match source at `HEAD`. [V]
- Scout 2 (tickets 23, 29, 32, 38): I checked all 20 cited ranges. All match.
  No `NoteDoc` and no `StdoutWriter` exists in `src`. [V]
- Scout 3 (gates): 140 of 144 quoted passages appear verbatim in the tickets or
  36-prep notes. Four are paraphrases or elisions. [V]
- Citation-quality remarks in scout 1 (for example that ticket 09's race claim
  is broader than its sources) are inferences. I did not recheck upstream
  sources. [H]
- Limit: line matches show that a symbol exists. They do not prove a scout's
  conclusion. I rechecked the conclusions on exit codes, restored mtime, trust
  exit, and StdoutWriter placement against ticket text. Two scout findings
  were new: C8 and C9. One of my own findings was wrong: the ticket 16 versus
  20 blocker.
- Not rechecked: first-wave audits of tickets 18-22, 24-28, 30-31 and 33-37
  rest on scout text. I confirmed their key symbols by search only.

## Not researched

- External precedent for IWE and Rust projects was not redone. I relied on the
  existing digests and tickets 12 to 15. No new contrary evidence was sought
  there. This is a limit.
- No cost fixture or benchmark ran. All cost items are implementation gates.

## F10 Template helpers under dry run (A4 gate probe)

Commit f2f5c219 plus uncommitted ticket edits. Method: awk scan of non-test
code in `src/template/engine/*.rs` and `engine.rs` for write, create, remove,
rename, copy, `OpenOptions`, `create_new` and process spawn. Result [V]: no
match. Tests were excluded by stopping at the first `#[cfg(test)]`.

- `file.write_to` only stores the declared path in render state
  (`engine/file.rs`). The `TemplateService` writes after render.
- Read-only filesystem helpers: `file.include` (`read_to_string`) and the path
  tests (`metadata`).
- Prompt helpers: only the `ui.*` functions call the `DialogProvider`
  (`engine/ui.rs`). `WriteMode::DryRun` does not stop them
  (`src/template/service.rs:30-36`).
- The `query` helper reads the workspace index. A cold read can repair the
  derived cache store. That write touches no user file.

Limits: a source scan, not a run. It does not cover dynamic dispatch through a
future helper. No helper ran under `DryRun` with the unattended dialog. The
runtime test stays an implementation gate.

Disposition: supports A4. `check --template` with `DryRun` plus the unattended
dialog is sound. State that the cache repair is allowed and that a helper added
later needs a no-write test.
