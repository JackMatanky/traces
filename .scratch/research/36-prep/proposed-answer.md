# Ticket 36 proposed answer

[Current ticket](../../arch-design/issues/36-reconcile-decisions-and-audit-coverage.md)
| [Evidence and audit ledger](notes.md)

This draft changes no ticket or map entry. Ticket 36 can reconcile the
architecture before ticket 37. Final specification readiness comes after
that ticket and a check of the conclusions that it affects.

## Current text and proposed replacement

| Topic | Current decision | Proposed decision |
| --- | --- | --- |
| Runtime value | Tickets 18 and 35 use different names and homes. | Name the runtime type `field::FieldValue`. Keep schema literals separate. |
| Module direction | Ticket 35 uses rules that exclude some necessary dependencies. | Let `field` use `temporal`. Let `query` use the note and index read contracts. |
| Index policy | Ticket 23 names date keys that later decisions remove. | Keep filename periods out of stored facets and date keys out of `IndexPolicy`. |
| Store identity | Several tickets ask for an epoch bump. | Ticket 25 owns the mechanism. Use one initial epoch at cutover. Use `index:bless` for later stored-format changes. |
| Extractor identity | The lists differ. | Include the extractor dependencies from tickets 25, 30, and 32. Add `winnow` and `icu_normalizer` to the original list. |
| Durability | Ticket 24 selects `Durability::None`. Ticket 27 measures loss after a failed commit. | Keep `None` for the rebuildable cache, without a journal. Specify what a successful cache update does not guarantee. |
| Handoff scope | Ticket 36 does not list tickets 38 and 39 as inputs. | Include the advisory body outline from 38 and the release appendix from 39. |

Ticket 25 replaces the landed fingerprint design with a store identity.
Ticket 22 accounts for the residual digest surface. Preserve the distinction
between the store identity and the configuration inputs that contribute to it.
The specification names ADR-0009 and the stale `Index Fingerprint` glossary
entry. The ADR inventory in the notes distinguishes replacements from updates.

## Answers to the audit questions

1. Use the reconciliation table and the conflict ledger in the notes. Keep
   code drift separate from conflicts between ticket decisions.
2. Give each change row one owner. Keep YAML conversion behind `field::yaml`.
   Keep diagnostic data in core and miette in the CLI. Keep config projection
   in composition. Distinguish ambient process reads from explicit adapter I/O.
3. Leave schema internals to ticket 37. Keep the index conformance suite and the
   internal template layout as implementation work.
4. Use the dependency sequence below. The cycle among six tickets reflects
   shared interface decisions. It does not set a build order.
5. Use the subsystem audit and interaction list in the notes. Check the
   storage, query, template, diagnostic, and host seams across subsystem lines.
6. Redesign temporal, note, schema, index, query, CLI, path and file, and
   tooling. Redraw the edges of primitives, template, config, and dialog.
   Preserve parts that withstand the audit, such as `ByteSpan` and the dialog
   trait.
7. Promote no fog item into the current design. Record explicit non-decisions.
8. Treat this as an architecture audit, not a final readiness verdict. Check
   the schema boundary, class graph, and data structures after ticket 37.
9. Carry both accepted scopes into the handoff. Do not add an edge from 36
   back to 37.

## Dependency sequence

1. Capture baselines. Define the diagnostic, path, link, temporal, and value
   contracts in the existing workspace.
2. Establish note and schema contracts over that vocabulary. Keep the two
   engines independent. Use ticket 37 to settle schema internals.
3. Connect note facets to the index port and identity. Add the query plan and
   row contracts. Connect the template adapters to those contracts.
4. Project config into explicit inputs. Close a vertical slice through
   `WorkspaceHost`, one CLI command, and its diagnostic exit path. Extend the
   slice to the other commands. Keep ambient reads out of domain modules.
5. Split the CLI only after the slice proves the narrow public boundary.
   Extract shared fixtures into the test-support crate. Add release tasks and
   test the tagged install. Leave LSP and MCP delivery to later work.

This sequence does not impose a total import order inside each step. The
specification should name allowed dependencies and test forbidden edges.

## Stress tests and limits

- **Drift.** The requested path filter finds 289 changed files. Targeted commit
  checks found no new ticket conflict. Temporal and template survey statements
  need updates. This check does not establish equivalence for all changed code.
- **Disk full.** In the ticket 27 Linux tmpfs probe, `None` lost 31 of 31
  acknowledged rows. Earlier `Immediate` rows survived the same fault. The
  result does not establish power-loss behavior or recovery on a full disk.
- **Write cost.** The APFS probe found about 3.3 ms extra for an edit commit
  with `Immediate`. Rebuild commit and drop medians do not measure one matched
  lifecycle. Measure the real adapter before treating this cost as a budget.
- **Journal.** Replay saved 8 to 10 percent at 5,000 notes with a warm cache.
  The cold 50,000-note advantage did not reproduce. Keep the journal out unless
  integrated recovery tests show a material gain.
- **Collation.** The throwaway CLI grew from 3,916,288 to 5,089,872 bytes.
  This establishes a size risk, not the final marginal cost. Keep the
  integrated size gate open.
- **Crate boundary.** The earlier CLI split needed visibility changes in 122
  files. It did not prove that a narrow public API works.

## Cache outcomes and acceptance tests

The [Rust precedent review](rust-precedents.md) distinguishes quiet cache repair
from a fresh-source bypass with one stderr notice. A read can succeed if it
produces a complete fresh result. `traces index` fails if it cannot persist.
Keep the wait and retry budgets from ticket 33. Do not add a CLI retry loop.

Compare exact results across the store, fresh parse, and pinned generation.
Check stdout bytes, stderr notices, and exit status separately. Include a
closed pipe with a check violation. Compare both durability modes on the real
adapter through store close. Keep `None` provisional until that check.

Add two cases from the release CLI probe. A directory at the store path must
stay intact. A read should still serve fresh results, but `traces index` must
fail. On Unix, a same-length edit with restored mtime must not return the old
result in the tested fixture. Use ticket 25's freshness rules.

## Link consistency and acceptance tests

In each published generation, inlinks are the reverse of its resolved
outlinks. Resolve links against the note content and effective path set of
that generation. Keep unresolved targets in parsed outlinks, but do not add
reverse edges for them. An unsaved overlay never changes the persisted graph.

Use a full rebuild from the same inputs as the reference. Compare the
incremental graph with that reference after an edit, deletion, rename, or
addition that changes target resolution. Check that a failed refresh does not
publish a mixed generation. Check that an unsaved overlay changes only its
derived graph.

Ticket 24 owns index publication. Keep the fast patch path when the effective
path set stays the same. Re-resolve when it changes, as ticket 28 specifies.
Keep `QueryFieldValueRef` private. Ticket 29 can replace it if the new view
preserves matching and rendering without new allocations on the hot path.

## Five-goal check

- **Performance.** Preserve the cheap cache write. Measure rebuild, commit,
  and drop as one lifecycle. Retain the latency and binary-size gates.
- **Usability.** A cache failure must not appear as lost note data. A command
  must report a recovery failure instead of claiming that the cache is ready.
- **Flexibility.** Keep durability in the store adapter. The host and query
  contracts need no redb durability setting.
- **Maintenance.** Keep one owner for each change row and one store epoch
  mechanism. Do not add journal recovery states without a measured benefit.
- **Expansion.** Let the first long-lived host exercise the change-source
  port. Do not widen core visibility to make a future host compile early.

## LSP and MCP recovery gates

The first working LSP slice needs a restart target. Set this target before
running the recovery test. Interrupt a refresh on a representative large
vault. Compare reopening, rebuilding, and journal replay. Measure time to the
first correct result with `None` and `Immediate`. Add index replay only if it
meets a target that the simpler paths miss.

Keep unsaved buffers out of the persisted index and journal. MCP reads use
the same recovery policy as LSP reads. Do not add a second cache or journal.

Keep multi-note MCP edits, moves, and deletes unavailable until file-operation
recovery passes its tests. Compare a durable operation journal with simpler
options that meet the same recovery contract. Test a crash between steps, a
duplicate request, and an intervening user edit. An index rebuild cannot repair
a partial file operation.

## Non-decisions and readiness

Do not settle query JSON or CSV, new query syntax, MCP transport, extra Windows
policy, or journal cleanup. The MCP write design stays open under the recovery
gate above. Keep prototype results separate from implementation gates. The
notes record the change-row owners, ADR actions, subsystems, and evidence gaps.

Before final handoff, complete ticket 37 and recheck the affected decisions.
Carry a single change ledger into the specification. Name the BDD scenarios
that change. Keep all unrun implementation gates visible.

## Approval

1. Approve `field::FieldValue` and the proposed boundary corrections.
2. Choose the provisional durability contract. A keeps `None` for the
   derived cache. B uses `Immediate` to prefer retention of earlier commits
   after a later write failure. Both defer index replay to the approved LSP
   recovery gate. Neither promises that recovery can write to a full disk.
3. Approve the handoff scope from tickets 38 and 39. This approval does not
   authorize ticket closure or implementation.
