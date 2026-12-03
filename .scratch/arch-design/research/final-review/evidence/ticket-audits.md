# Ticket audits

Detail behind `../audit-table.md`. One section for each audit pass.

## Wayfinder final: baseline and ticket 37 disproof (partial)

Status: in progress. Nothing here proposes a map or ticket change.

### Baseline

- `HEAD`: `f2f5c219`. This is a docs-only move of research files. It is one
  commit after the handoff `main` of `61690c2c`. The worktree was clean at
  start.
- Drift since the earlier recheck `207cc3fb`: 289 files changed in
  `src tests docs`. 149 of them are in `src` (+11764/-7358). The largest are
  `src/template/engine/date.rs`, `src/dirtree.rs`, `src/temporal/duration.rs`,
  `src/index/store.rs`, and `src/template/engine/query.rs`. Most of the test
  change is a new BDD suite under `tests/features/`. [V] (git diff --stat)
- Consequence: recheck the `reverification.md` verdicts for the index,
  temporal, template, and query tickets. Do not reuse them. [P]

### Ticket 37 cases: current behavior versus target

Evidence key: [V] checked in source at `f2f5c219`. [H] not fully traced.
[P] target not in code.

| Case | Current code | Target | Status |
| --- | --- | --- | --- |
| Class matching | `SchemaService::matches` (`src/schema/service.rs`) expands each class with `Schema::descendants`. An unknown class matches itself and logs a warning. [V] | Same unreduced set for notes and queries | Parity test missing |
| Path and tag binding rules (last match, inclusion after exclusion, exclusion does not cancel tag) | No glob or tag binding rule exists in `src/schema`. Notes get classes from the configured field only (`index/service.rs` tests, `paths_with_file_class`). [V] | One compiled rule list | Target only. Needs a test plan, not a pass. [P] |
| Admission and publication as one host state | No generation or admission type found in `src` by name search. [V, limited to grep] | One host state, read once | Target only. [P] |
| Template schema handle | Engine tests call `SchemaService::new` in `src/template/engine/schema.rs`. The production load site is not yet traced. [H] | Composition root supplies the service | Unchecked |
| Hierarchy | `topological_order` in `src/schema/graph.rs`. A `BitVec` named `seen` is in `graph.rs`. `descendants()` returns an `IndexSet<SchemaName>` per schema. [V] | Keep CSR and exact cycle membership | Cost split not measured |
| Excluded Global Schema | `adjacency.rs` skips it and ignores edges to it. Tests exist. [V] | Unchanged | Supports target |

### Test plan for target-only cases (not run)

1. Binding: table-driven test over ordered rules `[include A, exclude A,
   include A]`. Add a tag match with a path exclusion, and an unknown explicit
   class. Assert that note and query paths return the same unreduced class set.
2. Admission: deterministic schedule with two reload results, `(old ok, new
   fail)` and `(old fail, new ok)`, delivered in both orders. Assert that the
   newer result wins and a failed reload blocks new checks.
3. Template: fixture with a child select override that differs between two
   generations. Publish at a barrier between two reads in one render. Assert
   that the render keeps generation one in includes, imports, and class
   queries.
4. Hierarchy: self-loop, two separate cycles, and a node outside a cycle that
   extends into it. Assert exact membership, diagnostic order, and parent
   order.
5. Cost: shallow, deep, and dense fixtures. Measure direct-edge bytes and
   descendant-set bytes apart, with two live generations. Use a release build.
   Do not run in parallel. Do not set `RUSTFLAGS`.

### Not done yet

- No probe or benchmark was run.
- CodeGraph failed on one query (SQLite bind error). Navigation used grep and
  `read_symbol`.
- The audit of tickets 01-39, `../research-findings.md`, the specification, and
  the gate tables are not written.

## Audit: tickets 01 to 17

Source: auditor output saved by the subagent run. I did not copy every row. I
checked five cited symbols at `f2f5c219`. All exist:
`DateTimeCoercion::Passthrough`, `fingerprint::drift`, `QuerySet` Arc in
`results.rs`, `read_all_notes`, `run_with_config`.

Unverified rows stay [H] until I check them.

- 01: holds [V]. Drift detection landed. Ticket 25 replaces the ADR-0009 model
  as target.
- 02: holds [V]. Two owned value types still exist. Ticket 18 rejects one enum.
- 12: holds [V]. Ticket 28 keeps overlays out of redb.
- 13: IWE gate is precedent only. Tickets 20, 29, 38 decide differently.
- Other rows: see the saved subagent output. Not checked.

## Audit: index and temporal tickets (24 to 28, 30)

Source: the index auditor, returned inline. Its child run failed on model
verification after it finished. I checked each cited symbol against `HEAD`
`f2f5c219`. Line numbers moved a little. Symbols exist.

### Table

| Ticket | Controlling decision | Evidence at `f2f5c219` | Disposition | Checked |
| --- | --- | --- | --- | --- |
| 24 | One plan, pinned read snapshot, complete cache fallback. [P] | `QueryService::run_from_store` in `src/query/service.rs` builds a partial index from separate reads. `read_batch` in `src/index/store.rs` skips corrupt rows with a warning. `refresh_query` in `src/cli/mod.rs` exists. | Code drift | Symbols [V]. Corrupt-row skip [V]. Mixed-generation race is [H]. Separate reads alone do not prove it. |
| 25 | Check store identity, ctime, and racy content. Keep higher epochs. [P] | `FileDelta::compute` in `src/index/delta.rs` compares metadata. Test `same_size_mtime_restored_edit_reads_the_store_not_a_rebuild` in `tests/e2e/index.rs` documents the restored-mtime blind spot. | Code drift and editorial gap | [V] |
| 26 | Keep the cost screen as history. Adopt no journal from upper bounds. [P] | `IndexStore::configure_cache_txn` sets `Durability::None`. The probe code is under `research/26-prep/`. | Holds | Corrected. `begin_write` does not set durability. `configure_cache_txn` does. |
| 27 | Adopt no journal now. Gate recovery on a real host. [P] | Probe under `research/27-probe/replay/`. | Unrun adoption gate | Probe claims not rechecked. [H] |
| 28 | Pin a derived generation from the validated base and admitted buffers. [P] | `QueryOps::cached_index` in `src/template/engine/query.rs` refreshes per render with no buffer input. | Code drift, editorial gap, unrun gate | Symbol [V]. Missed-event demand path is [H]. |
| 30 | Pin one temporal frame. Keep civil datetimes and five date precisions. [P] | `DatePrecision` in `src/temporal/point.rs` has two levels (`Month`, `Day`). `DateTimeValue::from_local` in `src/temporal/datetime.rs` uses the ambient zone. `FileMeta::derive_day` in `src/file.rs`. `pattern_to_strftime` in `src/temporal/token.rs`. | Code drift, unrun cutover gates | [V] |

### Closed pipe

`List::run` in `src/cli/list.rs` calls `print!`. `exit_code` in `src/main.rs`
does not classify stdout I/O errors. An EPIPE can bypass the typed outcome.
[H] No runtime case was run.

### Limits

No build, test, or benchmark ran. The `.scratch` probes were not rerun.

## Audit: schema, template, and query tickets (18 to 23, 29, 31, 37)

Source: the schema auditor, returned inline. Its child run failed on model
verification after it finished. I rechecked the rows marked "Checked by me"
against `HEAD` `f2f5c219`. Other rows are the auditor's claims. They are not
verified until I check them.

### Ticket 37 disproof cases

| Case | Current code | Target | Disposition | Checked by me |
| --- | --- | --- | --- | --- |
| Admission ordering | `TemplateEngine::new` in `src/template/engine.rs` loads once. It registers one `Arc` for schema and query helpers. `SchemaService::load_verbose` returns a service plus diagnostics. It has no revision. | One admission state. Older result cannot override newer. | Target only. No publisher exists. [P] | Not yet |
| Child select override | `merge` and `inherit_fields` in `src/schema/builder.rs`. `select_entry_value` in `src/template/engine/schema.rs`. Rendering follows the child override by source trace. No note-data checker exists. | Validation and render agree on the entry. | Unrun gate | Not yet |
| One file, two selectors | `SelectValuesFileCache::load` in `src/schema/fields/select.rs` caches decoded rows by resolved path. It caches only on success. Each field applies its own value, label, and order afterward. | Cache rows, not selector results. | Holds by source trace. No test run. | Cache keyed by path and decoded rows: [V] |
| Binding rule order | `RawSchema` in `src/schema/raw.rs` has `deny_unknown_fields` and no binding table. `excludes` drops inherited fields only. | Last matching rule wins. Tag match survives a path exclusion. | Target only. | [V] A `[binding]` table fails today. |
| Unknown explicit class | `SchemaService::matches` keeps an unknown class as an exact match and warns. | A note with only an unknown class still gets defaults. | Target only. | [V] for current query behavior |
| Partial bundle | `SchemaBuilder::build` returns an error on a bad global or a cycle. A non-global merge failure drops that schema and keeps the rest. `TemplateEngine::new` logs recoverable failures. | No partial bundle after a construction failure. | Target conflict with current partial registry. | Not yet |
| Kahn remainder order | `CycleDetector::find` in `src/schema/graph/cycle.rs` documents "declaration order". `record_cyclic_component` sorts each component alone and appends it. | Specify which order to keep. | Editorial gap. | [V] by code trace. Not run. |

Worked example from the auditor: raw-map order `tail, self, a, x, b, y` with
edges `tail to b`, `self to self`, `a and b in a cycle`, `x and y in a cycle`.
The trace yields `a, b, self, x, y`. Declaration order would be
`self, a, x, b, y`. A regression test must settle this. [P]

### Other rows (auditor claims, unverified)

| Ticket | Auditor disposition |
| --- | --- |
| 18 | Runtime still uses `Number(f64)` and owned plus borrowed mirrors. Ticket 18 names two target types (`note::NoteFieldValue` and `field::FieldValue`). Editorial gap. |
| 19 | Eager literal typing, sort-time text sniffing, and local-zone datetime conversion remain. |
| 20 | Advisory checker and bindings are absent. Ticket 20 asks for distinct exit codes. This conflicts with the frozen contract in ticket 16. Ticket 31 flags the same conflict. Target conflict to settle. |
| 21 | Zone helpers are fallible. No request frame pins clock and zone. |
| 22 | Trust typestate exists. Config-derived digests still cross the proposed ownership boundary. |
| 23 | Not summarized in the saved excerpt. |
| 29 | Not summarized in the saved excerpt. |
| 31 | Render, write, and typed cache seams exist. The input carrier, wrapper and error contract, and shared write plan are absent. |

### Limits (schema audit)

No build, test, or benchmark ran. The auditor's output was truncated in the
saved file. Rows 23 and 29 need a new look.

## Audit: topology and contract tickets (01 to 17, 32 to 36, 38, 39)

Source: the topology auditor, returned inline. Its child run failed on model
verification after it finished. I checked each ticket-to-ticket conflict below
against the ticket text at `HEAD` `f2f5c219`. The auditor's per-ticket table for
tickets 01 to 17 and 32 is not verified. This file does not reproduce it.

### Conflicts between tickets (defects under the map rules)

| # | Conflict | Evidence I checked | Severity | Smallest correction |
| --- | --- | --- | --- | --- |
| C1 | Ticket 33 says ticket 35 places `StdoutWriter` in the output module. Ticket 35 puts it in the CLI crate. | Ticket 33 closed-pipe paragraph. Ticket 35, "Moves to the CLI" list and "The EPIPE writer". Both [V]. | Editorial. Small. | Edit ticket 33 to say the CLI crate. |
| C2 | Ticket 34 still names `tests/baselines/pub-tokens.txt`. Ticket 35 deletes that file. | Ticket 34 has one match. Ticket 35 has a "Delete" line for it. Both [V]. | Editorial. Small. | Edit ticket 34 to cite ticket 35's public-surface snapshots. |
| C3 | Ticket 39 scope says no `build.rs` enters the release change. Ticket 35 needs a core `build.rs` to hash locked extractor versions. | Ticket 39 Q9 decision bans `build.rs` for the version label only. Ticket 39 also records the handoff to ticket 35. Ticket 35 needs the script. [V] | Editorial. The auditor overstated it. | Reword ticket 39's scope line to say "no build script for the label". |
| C4 | Ticket 39's tagged gate installs `traces-cli`. The root package is `traces` today. | Ticket 39 install line uses `traces-cli`. `Cargo.toml` names the root package `traces`. [V for both lines]. | Valid after the CLI split. Wrong before it. | State the order in the gate: install name changes with the split. |
| C5 | Ticket 36 cites `.scratch/research/36-prep/`. The files now live under `.scratch/arch-design/research/36-prep/`. | Ticket 36 line 168. The move happened in `f2f5c219`. [V] | Editorial. Small. | Update the path. |
| C6 | Ticket 35 "Order of the work" step 1 moves `cli` out first and calls it mechanical. Ticket 36 points to its research for the dependency sequence. That research puts the split last, after a vertical slice. It also says the split probe widened visibility in 122 files and "does not validate an early split". Notes section 10 lists three crates in L0, which the proposed answer revises. | Ticket 35 "Order of the work". `research/36-prep/proposed-answer.md` "Dependency sequence" step 5. `research/36-prep/notes.md` section 10. All [V]. | Blocker for the layer order in the specification. | Make the proposed-answer order normative. Edit ticket 35 step 1 and notes L0. Reversing evidence: a measured split that needs no visibility widening. |
| C7 | Ticket 35 rule 7 says only `host`, `dialog`, and the `path` I/O types touch the operating system. Ticket 35 also keeps the `redb` adapter in `index`. Ticket 37 keeps external select-file reads in `schema`. | Ticket 35 rule 7 and the module table. [V for the text]. Whether the adapters go through `path` I/O types is not shown. [H] | Editorial gap. | State that rule 7 bans ambient discovery (cwd, env, clock). Name the authorized file adapters. |

### Open handoffs (auditor claims, not verified)

- Ticket 38 leaves outline TOML shape, composition, and schema versioning
  without a resolved owner.
- Ticket 36 does not list the per-owner gate expansion from tickets 33 to 35,
  38, and 39.
- Recovery, real-workspace API, collation-size, and release gates are unrun.

### Limits (topology audit)

No build or test ran. C1 to C7 were checked against ticket and research text
only. They were not checked against a running build.
