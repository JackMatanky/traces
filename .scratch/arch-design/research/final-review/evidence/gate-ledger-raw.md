# Code Context — implementation-gate audit at `f2f5c219`

## Files Retrieved

Ticket numbers refer to files under `.scratch/arch-design/issues/`. The main
gate sections are:

- `25-index-freshness-and-invalidation.md` (lines 230–457, 488–579),
  `26-measure-index-recovery-journal.md` (16–84, 102–507),
  `27-index-replay-prototype-and-fault-tests.md` (7–197, 215–641),
  `28-live-buffer-and-persisted-index-consistency.md` (298–382, 473–779,
  1004–1081, 1190–1364).
- `33-workspace-host-and-composition.md` (141–293, 771–834),
  `34-error-and-diagnostic-architecture.md` (138–273),
  `35-crate-topology-and-public-surface.md` (173–442),
  `36-reconcile-decisions-and-audit-coverage.md` (96–258),
  `37-schema-internals-simplification.md` (33–73, 94–160),
  `38-body-section-schemas.md` (12–72, 97–162, 199–214),
  `39-codebase-versioning-and-release.md` (261–386).
- Under `.scratch/arch-design/research/36-prep/`: `proposed-answer.md` (53–169),
  `notes.md` (77–100, 212–333), `rust-precedents.md` (39–98).

## Key Code — gate ledger

**P** = `36-prep/proposed-answer.md`, **N** = `36-prep/notes.md`, **R** =
`36-prep/rust-precedents.md`. **MISSING** means the text supplies no condition
or action. A quoted instruction to measure is not a numerical pass threshold.
Owners are target modules or crates.

### Index, recovery, host and CLI

| Gate | Source / section | Owner | Prerequisite | Fixture | Pass condition | Failure action |
|---|---|---|---|---|---|---|
| Adapter benchmark through store close | 36 Implementation gates; P Cache/Five-goal check; R Reconciliation; 26 Cost gate | `index` redb adapter | Real adapter and decided facets | Same dataset/filesystem; `None` and `Immediate`; warm read, one edit, forced reopen, rebuild, final close | “Report median and p95 wall time, peak memory, and whether the result matches a fresh parse.” Numerical budget **MISSING** | “Revisit the default if `Immediate` avoids a costly rebuild within the accepted latency budget.” Keep `None` provisional. |
| Adapter fault parity | R Reconciliation; 36 Cache outcomes | `index` adapter | Real adapter | Failed commit, reopen, required-facet loss | “Use one read snapshot for identity and facets”; result matches fresh parse | “Do not merge from the uncertain store”; do not publish a partial result. |
| Define LSP restart target | 36 LSP and MCP; P same | `traces-lsp` / `host` | Before first working slice | **MISSING** | “Set an LSP restart target before the first working slice.” Value **MISSING** | **MISSING** |
| LSP restart recovery | 36 LSP and MCP / Implementation gates; P same | `traces-lsp`, `host`, `index` | Defined restart target | Interrupt refresh on “a representative large vault”; reopen, rebuild, replay; both durability modes | “Measure time to the first correct result with `None` and `Immediate`.” Target **MISSING** until set | “Add index replay only if it meets a target that the simpler paths miss.” |
| Interrupted-write host bound proposal | 27 Second-session anchor / D; 28 Staleness-bound semantics; 33 Evidence | `host::HostRuntime` | Real host | 5k/50k VM anchors, repeat on real hosts | “the next command must produce a queryable store within one completed publish cycle of the same host.” | **MISSING** |
| MCP file-operation recovery | 36 LSP and MCP / Implementation gates; P same | MCP file-operation layer; concrete module **MISSING** | Before multi-note writes | Crash between steps, duplicate request, intervening user edit; operation journal versus simpler options | **MISSING** beyond “meet the same recovery contract” | “Keep multi-note MCP edits, moves, and deletes unavailable until file-operation recovery passes its tests.” |
| Shared read recovery / disk-only persistence | 36/P LSP and MCP; 26/27 Amendments; 28 Group 9 | `host` and `index` write boundary | LSP read recovery policy | Unsaved and closed pending-proof overlays | “MCP reads use the same recovery policy as LSP reads”; “Keep unsaved buffers out of the persisted index and journal.” | “Do not add a second cache or journal.” |
| Link consistency | 36 Link consistency; P same; 28 Group 2 / Final review | `index` publication, `host::derive` | Validated base and effective resolver | Resolution-changing edit/delete/rename/add; failed refresh; unsaved overlay | “Inlinks reverse the resolved outlinks of the same generation”; incremental and derived graphs equal full build. “Check that a failed refresh does not publish a mixed generation.” | “Re-resolve when [the path set] changes”; “An unsaved overlay never changes the persisted graph.” |
| Overlay lifecycle and fences | 28 S1–S9 / Final review; 33 Implementation gates | `host` overlay owner | Resolver context, session and version fences | Persistent overlay paths, save-edit-close, no-save close, failed scan, ghost recreation, two dependent edits, close/reopen with restarted version | “Compare every derived graph with a full build.” S1–S9 also specify divergence, ghost/rename, fixed pins, replay revision and independent processes. | “Failed scans release nothing”; “Never repin during execution or silently use another version”; “Wait within host policy or return `Stale`.” |
| Closed-entry scan certificate | 25 Amendments; 28 Group 4 / S2 / handoffs; 33 B17 | `index` scan / `host` install | Ordered save receipt and scan identity | No-change scan, racy rows, failed publication, later terminal edit | “`scan_start >= proof_time + 2 s`”; “Release the snapshot in that same owner transition”; “A no-change scan needs no new persisted revision.” | “Failed, incomplete or discarded scans prove nothing.” |
| Real-host disk staleness | 33 B8 / Implementation gates; 28 Group 7 | `host::HostRuntime` | Path-scoped revalidation | Real host, `opt-level = "z"`; watcher/demand, overflow or unknown change | “B is 2 s”; “A full walk runs only on overflow, watcher failure, or an unknown change, at most once for each B.” | “A failed watcher falls back to polling on demand.” |
| Overlay performance / context lifecycle | 28 Group 2 / Evidence limits / Final review; 33 gates; 36 Inputs; N §3 | `host::derive`, `index` entries | Owned resolver, shared `Note`/inlinks, exact-base contexts | Shipped `z`; heavy-note clone, `Arc<Note>`, single-thread rebuild, deletion/ghost; ties, 63→64 and dense-link gaps | “Measure the amended context's memory and shipped-profile latency before adoption.” Threshold **MISSING** | **MISSING** |
| Drift-heal latency | 25 F / Known gaps; 33 gates/Evidence; R Second pass | `index::service` | Real cache-repair path | Real vault, cold query; parse-only bypass separately | **MISSING** | “Per-axis repair waits for a measured rebuild cost.” |
| Held-generation memory | 33 B13 / gates / Evidence | `host` | Actual pin/retention implementation | Real vault, 5k/50k; retention separate from build peak | “Hold at most three generations and at most two old pins.” Memory budget **MISSING** | “A third pin returns `Busy`.” |
| Cold-path costs | 33 Answer Cold-path rules / gates | `host`, `index`, `query` | Headless CLI | No-change refresh, large-vault exit, selected rows | “load the generation lazily”; “Skip the store commit when the refresh finds no change”; “Skip the drop of the in-memory index at exit”; “Build entries only for the selected rows.” Timing threshold **MISSING** | **MISSING** |
| Headless CLI composition | 33 Checks before resolution | `host::WorkspaceHost`, `traces-cli` | Host façade | Cold CLI | “Prove that the cold CLI can use the app layer without constructing a daemon.” | **MISSING** |
| Config, trust and schema during a request | 33 B2/B26 / gates / Checks; 37 Answer 8 | `host`, `config`, `schema` | Admission snapshots and bundle | Active request during config change, trust revocation, or schema reload | “Keep the admitted request's inputs coherent”; “An older result cannot override a newer result.” | On admission error, “refuse new requests with `NotAdmitted` and the action `run traces trust`, and stop persists”; “A failed reload blocks new checks.” |
| Two policies / writer admission | 25 D / Stress test; 33 B6 / gates / Checks; 36 Inputs; N §§3,9 | `index`, `host` | Canonical root and writer base checks | Two policies at same root, second process holds store, Linux/Windows | “the last writer rebuilds”; “Never retag rows from another policy”; “redb admits one writer across processes.” | Host retries “after 50, 100, and 200 ms,” then “persist deferred”; CLI “retries twice within 100 ms, then parses fresh with one notice.” |
| Uncertain commit | 25 Code delta; 33 B9 / gates / Checks; R Reconciliation | `index`, `host` | Validated base and reopen | Failed/uncertain commit | No unvalidated publication. “The next persist reopens, validates the store against sources and base, then replays or rebuilds.” | “Drop the handle and the plan. Keep serving the in-memory generation.” |
| Higher epoch / identity repair | 25 Store identity / Amendments; 33 B10 / gates; 34 Input items; R Reconciliation | `index::store`, `index::service`, host/CLI sink | Epoch, root and facet validation | Older/newer epoch, damaged META/rows, changed root/policy/extractor | Higher epoch: “It does not write and does not wipe”; fresh read gives one stderr notice. Older/incompatible eligible cache heals quietly. | “Serve from memory, or parse fresh if it has none.” Explicit `traces index` can replace a newer store with notice (25). |
| Cache repair and bypass parity | 36 Cache outcomes / gates; P Cache; R Reconciliation / Second pass; 25 F; 34 Input items | `index::service`, `query`, CLI/host | Complete fresh parse and retry budgets | Same fixture across cold store, fresh parse and pinned generation; valid/missing/held/corrupt/unwritable/newer cache | “A quiet cache repair stays silent”; bypass “prints one stderr notice and returns only a complete fresh result”; compare “stdout bytes, stderr notices, and exit status.” | “`traces index` fails when it cannot persist”; “Return the typed failure. Do not publish a partial result.” |
| Directory at store path | 36 Cache; P Cache; R Second pass | `index::service`, CLI | Cache fallback and strict index write | Directory at cache path; historical APFS probe used 5k small notes | “A directory at the store path stays intact. A read can still serve fresh results, but `traces index` must fail.” | “Do not remove the directory. Keep `index` strict.” |
| Restored mtime / explicit verify | 25 Stress test / Audit / Code delta / Amendments; 36/P Cache; R Second pass | `index::delta`, CLI verify | Unix `ctime`, racy bit; verify path | Unix same-length `#alpha` → `#bravo`, restored mtime | “must not return the old result”; “`traces index --verify` hashes every file.” Windows ordinary-refresh parity **MISSING** | “Record the Windows gap in the change table.” |
| Source read race | 25 Stress test / Code delta; 27 B | `index::service` | Stable source validation | Changes during read; transient `NotFound` | “Read each changed file from one open handle. Stat the handle before and after the read.” | “After `NotFound` during a refresh, rescan once. A second failure is a classified error.” |
| Metadata source-scan exclusion | 25 Stress test / Code delta / Amendments; 26 Check every result; 27 C | `index` scan, `path` | Canonical admission predicate | `.traces/`, `.Traces`, APFS `.traceſ`, admitted in-root metadata alias | “nothing under `.traces/` enters the scan”; “Exclude its filesystem identity and subtree, not only its text spelling.” | **MISSING** |
| Extractor identity conformance | 25 Store identity / Code delta; 35 Dependency set; 36 Decisions | `index` probe builder, core `build.rs` | Facets, workspace lockfile and epoch | Maximal/minimal ASCII-path note, each non-META facet, each scalar range key; Windows CI | “A test fails if a facet table … other than `META` has no probe record”; “A test fails when the computed fingerprint differs from the file.” | “The message names `mise run index:bless`”; task increments epoch. Build fails for missing required crate. |
| Extractor enum coverage | 25 Known gaps | `index` probe builder | Corpus | Tagged serde variants | **MISSING** (“Spike `serde-reflection`”) | **MISSING** |
| Assembled query and scanner cost gaps | 25 E / Known gaps; 26 Handoffs; 33 Evidence | `index`, `query` | Real facet store | Assembled rows/memory after add/delete/rename, corpus pass, future mtime, valid read-only open and full query | **MISSING** | “Do not add a host note cache before assembled-query and memory measurements”; “Measure it before you add a clamp” for future mtime. |
| Closed pipes | 33 C1–C3 / gates / Checks; 36/P Cache; R Reconciliation; 35 Module homes | `traces-cli::StdoutWriter` | Shared stdout and exit path | Every printing command; `traces check` with violations; stderr write failure and other I/O errors | “A closed stdout stops output. The command finishes its side effects. The exit code is the command outcome”; violation 1, success 0/no message | Map `BrokenPipe` to closed and drop later writes. Ignore stderr write failure without panic. “Keep unrelated I/O errors visible.” |

### Diagnostics, topology, schema and release

| Gate | Source / section | Owner | Prerequisite | Fixture | Pass condition | Failure action |
|---|---|---|---|---|---|---|
| Diagnostic registry | 34 Input items / Implementation gates | `diag` | Code registry | Codes and `Diagnose` impls | “unique codes, naming pattern, help for user-correctable codes.” | **MISSING** |
| Diagnostic render parity | 34 Implementation gates | CLI miette renderer | Envelope | `QueryError` syntax span | “the CLI shows a `QueryError` syntax span as it does today.” | **MISSING** |
| Terminal label safety | 34 Input items / Implementation gates | `diag::DisplayLabel` | Envelope | Controls, bidi overrides, non-UTF-8, lone surrogates | “escapes control characters and bidi override characters”; “keeps ordinary right-to-left letters”; quoted octal and `\uXXXX` | **MISSING** |
| Notice dedupe and order | 34 Input items / Implementation gates; 28 Groups 5–6 | `diag` and host sinks | Envelope | Overlay divergence, ghost/rename, parser notices | “overlay notices once, and a fixed order for a notice set”; bulk notices “sorted by code and locator”; dedupe until state changes/close | **MISSING** |
| Check JSON golden | 34 Implementation gates | `traces-cli` | Check output mapping | `traces check --format json` | **MISSING** (“a golden file”) | **MISSING** |
| Renamed-code e2e | 34 Implementation gates | `traces-cli` | Change table | Renamed diagnostic codes | “Update the e2e asserts for renamed codes with the change table.” | **MISSING** |
| Public error-enum audit | 34 Answers / Implementation gates | Core module façades | Typed errors | Callers matching variants | Audit criterion **MISSING**. Boundary: “Allow one public error enum for each module facade.” | “Merge a single-variant or never-matched enum into its parent.” |
| Integrated collation size | 35 Dependency set / gates; 36 gates; N §11; P Stress tests | `traces-core` comparison / `traces-cli` binary | Integrated sort | Traces binary with and without `icu_collator` | **MISSING** (“Measure the marginal binary size of `icu_collator` inside Traces.”) | **MISSING** |
| CLI split boundary / API budget | 35 Public surface / Baseline replacement / gates; 36 gates; P sequence | `host`, `traces-core`, `traces-cli` | Narrow vertical slice and 33 host façade | Default core public API and CLI imports after 33 | “The first public API of core is what the CLI needs”; “compare it with the budget.” Numerical budget **MISSING** | “Split the CLI only after the slice proves the narrow public boundary.” |
| Public consumers and API snapshots | 35 Public surface / Baseline replacement | `traces-core` | CLI boundary | `pub` docs; default and `internals` snapshots | “Each `pub` item names a consumer in its doc comment. A test checks that the doc line exists”; deny `unreachable_pub`; keep glob re-export check | **MISSING** |
| CLI feature isolation | 35 Baseline replacement / gates | `traces-cli`, workspace tooling | Workspace split | CLI-only feature tree | “Confirm that the CLI crate does not enable `internals`.” | `check:features` “fails if the CLI enables `internals`.” |
| Dependency confinement | 25 Store identity / Code delta; 35 Direction rules / Baseline replacement; P sequence | `note`, `index`, boundary tooling | Owner modules in place | Real core import graph | “confines `pulldown-cmark` to the note parser, and `redb` and `postcard` to `index`”; “test forbidden edges.” | **MISSING** |
| Workspace tooling migration | 35 Implementation gates | Workspace tooling | Split and shared fixtures | mise tasks, `hk.pkl`, CI, coverage, mutation, fuzz | **MISSING** (update required) | **MISSING** |
| Field kind/tag equivalence | 37 Answer 3–4 / Decisions 3–4 | `schema` | Raw/validated boundary | Strict TOML, bare `$ref`, local overrides, foreign-type option keys | “Combine kind tags only after tests show equivalent behavior. Retain diagnostic codes and source details.” | Keep raw and validated separate; do not switch to `untagged` grammar. |
| Binding parity | 37 Answer 7 | `schema`, `query` | One compiled rule list | Unreduced class set, later inclusion, tag plus path exclusion | “Use the last matching path rule”; “A later inclusion can restore a path match. A path exclusion does not cancel a tag match”; “Test parity on the unreduced class set.” | **MISSING** |
| Template generation parity | 37 Answer 6,9 / Implementation handoffs; 33 B22/B26 | `host`, `schema`, `template` | One admitted bundle; before removing engine load | Child select override, two values/metadata sets, reload between reads, includes/imports and class query | “The active render keeps the old metadata”; “Class queries in the active render use the old hierarchy”; “The next render uses the new generation”; checker “accepts that snapshot's option value and rejects the other snapshot's value.” | “Add parity tests before removing the engine load.” |
| Isolated descendant-storage measurement | 37 Answer 5 / Handoffs Storage | `schema::graph` | Initially retain ordered maps, CSR and `bit-vec` | Descendant construction versus direct edges; reload with old snapshot held | “Measure descendant set construction separately from direct-edge storage”; measure peak memory; “Preserve order, exact cycle membership, and failed-parent filtering.” Cutoff **MISSING** | “If descendant sets dominate the measured cost, compare compact class indices with traversal on request”; “Measure cost before changing storage.” |
| Schema implementation verification | 37 Implementation handoffs | `schema`, workspace tooling | Implementation change | Changed implementation | **MISSING** (names `verify`) | **MISSING** |
| Body outline parser selection | 38 Question 3–5 / Facts and matching | `note` | Fresh source revision | Setext, empty, math-only, multiline, quote, list | “Match headings outside quotes and lists”; “Trim the display name. Compare names with case sensitivity”; math-only excluded, empty name is a candidate | **MISSING** |
| Body rules, locators and diagnostic order | 38 Question 4–5 / Answer Violations | `schema`, `diag` adapters | Fresh heading input | Limits, repeats, order, nesting, missing parent | Ignore unnamed headings in order matching. Parent is “the nearest preceding heading with that name.” Missing heading/parent has no range; duplicate/wrong order/wrong depth reports “at the heading line.” Exact diagnostic order **MISSING** | “Checks stay advisory”; “The write gate keeps its frontmatter delta key.” |
| Body compatibility / fingerprint | 38 Answer Q9 / Compatibility; 37 Question | `schema`, `index` | Outline checker | Old schema without key; stored heading facet and fingerprint before/after | “A schema without the new rules behaves as before”; “The stored heading facet and index format stay unchanged”; “Check the unchanged fingerprint.” | **MISSING** |
| Body-check performance | 38 Answer Facts / Q9 | `schema`, `host` | Fresh closed-note/open-buffer parse | Cold vault and warm editor checks | **MISSING** | **MISSING** |
| Release-check CI self-test | 39 What the Answer must name / Q4–7 / gates | `.mise/scripts/release_check.sh` | Single version, locked metadata, full history (`fetch-depth: 0`) | First release, existing/safety tag, equal/lower version, prerelease/build suffix, shallow/archive/stale lock/tag not in HEAD history | “With no matching tag, any valid version passes as the first release”; otherwise “newer than the newest release tag”; epoch change informational | “Fail closed”; archive “needs a git checkout”; shallow “`git fetch --unshallow --tags`”; other invalid cases fail. |
| Locked tagged install and version | 35 gates; 39 Decisions/Q9/Q11/gates; P sequence | `traces-cli`, release tooling | Workspace and Git tag | Clean directory, real tagged `--locked` install | “works on the real workspace”; `--version` “stays `traces <version>`.” Package spelling differs below. | **MISSING** |
| Package list | 39 Q11 / gates | Release packaging | README and LICENSE | `cargo package --list` | “confirm that it exits 0.” | **MISSING** |
| Release tag task | 39 Decisions / gates | Release tooling | Passing check, clean tree, `git-cliff` | Scratch repository | “creates the annotated tag with the notes from `git-cliff`, and prints the push command. It never pushes.” | “needs a clean tree”; further action **MISSING** |
| Locked tool installation | 39 Implementation gates | Release tooling | `git-cliff` in mise manifest and lock | `mise install --locked` | **MISSING** | **MISSING** |
| Final specification recheck | 36 Q8 / Handoffs; P Readiness; N §7 | Specification handoff | Ticket 37 and affected-decision recheck | Schema boundary, class graph, data structures and BDD changes | “recheck the schema boundary, class graph, and data structures”; “one change ledger with BDD scenario names, the ADR set, the layer order, and the delta list.” | Final sign-off follows recheck. Do not claim unrun gates pass. |
| Task-row group equivalence | 36 Inputs; N §3 | `query` | Actual grouped-row implementation | Task-row groups | “Task-row group equivalence.” More specific oracle **MISSING** | **MISSING** |
| Windows path order | 36 Inputs; N §3 | `path` | Actual path type | Windows property test | “Run the Windows path-order property test against the real path type.” More specific oracle **MISSING** | **MISSING** |
| Shipped-profile sort/group recheck | 36 Inputs; N §3 | `query`, field comparison | Final sort/group paths | Shipped `opt-level = "z"` | **MISSING** | **MISSING** |
| Temporal/template test follow-through | N §§4,9 | `temporal`, `template` | `TemporalFrame` and period contract | Period versus point at boundary; `template_render.rs` | “half-open `CalendarPeriod`”; “The frame replaces the guard in the test.” | **MISSING** |

### Historical and conditional journal gates

Ticket 26 closes the screen, ticket 27 closes the investigation, and ticket 36
leaves replay out. Some probe cases ran. These are the gate requirements, not a
claim that all cases are unrun or that the final adapter passed.

| Gate | Source / section | Owner | Prerequisite | Fixture | Pass condition | Failure action |
|---|---|---|---|---|---|---|
| Journal cost screen | 26 Gate verdicts / Cost gate / Steps 2–3 / Break-even | `index` adapter; maintainer adoption | Complete source checks and separate redo/`Immediate` controls | 50/5k/50k anchors; no change, edits, path changes, policy rebuild; rich/task-heavy/hub; cold CLI/simulated host | “Reject a case only when the measured saved-work upper bound does not exceed the measured added-cost lower bound.” Compute conditional `O/B` per positive phase. | “Keep the candidate open for complete replay measurement if the bounds overlap.” Survivors go to 27. In-store table dropped and no-change rejected. |
| Publication, removal and repeatability | 26 Step 2 / Check every result; 27 A/B/E / Required proof | redb adapter | Eligible case, writer/base/source checks | Partial write, sync, rename, commit, unlink; stop around barrier/replay/rebuild; returned journal image | “Remove the journal only after an error-reporting `Immediate` commit returns `Ok`.” Verified-target checkpoint qualifies. “Check that replay is safe to repeat.” | “Do not use `Database::drop` as the barrier.” Keep until qualifying barrier. |
| System-crash ordering | 27 B / Requirements evidence does not close | redb adapter | Block-level injector | Lose last `None` commit; directory entry without data; lose/keep commit with journal; journal retained after durable commit | “Compare every recovered query against a trusted fresh parse.” Torn-write ordering proof unrun. | “Do not claim that simulation equals power loss.” |
| Replay source, base and identity | 27 B / Required proof / Amendments; 25 Store identity | redb adapter and source validation | Full snapshot and in-transaction base check | Listed/unlisted edit, same size/mtime in racy window, path change, policy/identity changes, divergent same-revision fork, relocation | “Discard the whole journal when a source, policy, writer-base or compatible-identity check fails”; “Do not replay a journal with a higher epoch.” | Keep higher epoch untouched; reparse mismatches and rebuild on root relocation. “Report a failed identity proof as a protocol failure.” |
| Replay full-result conformance | 26 Check every result; 27 C/D / Required proof | `index`, `query` | Full eleven facets and notices | Rich/hub, 50/5k/50k, no change/edits/path and policy changes, Linux and release profile | “Compare every recovered query against a trusted fresh parse”; all facets/range keys; “the next refresh has an empty delta”; no-replay control fails, replay advances revision | “Reject partial or mixed-policy data.” |
| Replay hostile input / bounded read | 27 B / Required proof | redb adapter | Release-profile child, checked header | Unwritable dir repeatedly; read-only vault; corruption/truncation, missing store, symlink, FIFO, oversized/false length | “Do not follow a symlink. Do not block. Do not allocate without a bound”; “A damaged journal must not abort a release-profile child.” | “Ignore the journal facts if an optional journal write, sync or decode fails. Redo from source files.” |
| Replay ENOSPC | 27 B / Required proof / Storage observation | redb adapter | Matched no-journal write | Disk fills during journal write or after publication/ before commit | “Compare this failure with a write that has no journal.” Rollback guarantee **MISSING** | “Report any new store write error as an adoption blocker.” |
| Concurrent replay and uncertain commit | 27 B Concurrent writers / Uncertain commit | redb adapter | Writer lock and rechecked base | Live/dead writer journal; another writer after failed commit | “Never let two processes replay one journal”; “A matching target revision alone does not identify the writer.” | “Drop the handle. Reopen the store. Read its incarnation and revision”; “Return the existing write error. Do not retry in the same command.” |
| Matched recovery timing, layout and encoding | 26 Cost gate / Step 3; 27 A/D / Provisional protocol / Evidence limits | redb adapter / `index` | Full eleven facets, notices and native durability | 50/5k/50k, task-heavy, hub, both source-check placements, cold/warm, read-only no-change and handover/repair | “Compare full recovered queries at matched stop points, not raw-row reads”; count persist, derive, decode, repair, barrier, cleanup, hold time and RSS; “Compare a whole postcard blob with streaming framed facts.” The 85%/2× layout claims are unproved, not thresholds. | “Report no proved ranking if cost and benefit ranges overlap.” |

## Architecture — sequence, slices and differences

**Dependency sequence in `proposed-answer.md` (53–66):**

1. Capture baselines. Define diagnostic, path, link, temporal and value
   contracts in the existing workspace.
2. Establish independent note and schema contracts. Ticket 37 settles schema
   internals.
3. Connect note facets to the index port and identity. Add query plan and row
   contracts. Connect template adapters.
4. Project config into explicit inputs. Close a slice through `WorkspaceHost`,
   **one CLI command**, and **its diagnostic exit path**. Extend to other
   commands. Keep ambient reads out of domain modules.
5. Split the CLI only after that slice proves the narrow public boundary.
   Extract shared fixtures, add release tasks, and test tagged installation. LSP
   and MCP delivery come later.

The proposal does not select the CLI command. Ticket 33 defines the headless
`WorkspaceHost` and the long-lived `HostRuntime`, which adds the owner,
parse/persist workers and watcher. Ticket 36 defines the first working LSP slice
only far enough to require a restart target and an interrupted refresh on a
representative large vault. It does not give a target or select a query. The
23/24/25/28/29/32 cycle describes shared interfaces, not build order.

**Gates defined differently or at different scope:**

- **CLI split.** Ticket 35 starts by moving the CLI out and treats the
  mechanical split as proof. P instead requires boundary proof before moving it.
  N §10 gives an older workspace-first sequence and points to P for the
  revision. The earlier split widened visibility in 122 files.
- **Tagged install.** Ticket 39’s gate still says package `traces`. Its approved
  option and ticket 35 say package `traces-cli`, binary `traces`. Ticket 35 asks
  for a real workspace install. Ticket 39 also asks for a clean-directory tagged
  install and version smoke test.
- **Three different clocks.** Ticket 27/28’s recovery proposal is one completed
  host publish cycle. Ticket 33 B8 is a **2 s disk revalidation bound**. Ticket
  28’s **+2 s scan-certificate margin** is a different condition again. None
  supplies the LSP restart target in 36/P. Ticket 36 says to set that target
  before the working slice, while P says before testing recovery.
- **Durability evidence.** The 26 cost screen and 27 fault prototype do not
  satisfy 36/R’s real-adapter matched lifecycle. Close is part of timing, not an
  error-reporting durability barrier. R names a latency-budget decision without
  supplying the budget.
- **Restored mtime.** Ticket 25’s early comments call for content comparisons
  and checking before each host query. Its stress-test amendment adopts Unix
  `ctime` and racy checks, bounded host validation, explicit `--verify`, and a
  Windows gap. Ticket 36 calls for a Unix fixture, not universal
  ordinary-refresh equivalence.
- **Cache identity/relocation.** Older 25/26/27 text includes platform family
  and allows some moved-root replay. Their amendments replace that with
  canonical-root identity and rebuild on relocation. Ticket 35/36 also extend
  25’s original dependency list with `winnow` and `icu_normalizer`.
- **Closed pipes.** Ticket 33 tests every printing command. Ticket 36 highlights
  the check-violation case. Ticket 33’s placement wording refers to `output`,
  while 35 puts EPIPE handling in `traces-cli` and leaves generic writing in
  core `output`.
- **Cache notices.** A successful repair is quiet under 25/33/36. A read bypass
  gets one stderr notice under 34/36. These are different outcomes, not
  competing notice counts. Ticket 33 also distinguishes repeated heals and
  session-level notices.
- **Link suite.** Ticket 36 checks persisted incremental/full parity. P
  expressly adds failed publication and overlay isolation. Ticket 28 adds
  derived-graph regressions and supersedes its earlier patch-on-path-change
  text: patch only when paths stay unchanged, otherwise re-resolve.
- **Journal fixture/method.** Ticket 26’s screen used `opt-level=3` and reported
  about one task per note. Ticket 27 calls for shipped `z` and about 0.75 tasks
  per note with the actual count recorded. Its corrected Linux evidence
  supersedes the initial macOS comparison as primary evidence for the corrected
  protocol.
- **Outline tests.** Ticket 38 Question 5 names multiline headings and its
  Answer’s explicit test list omits them without ruling them out. Ticket 38
  hands exact TOML shape, rule composition and load errors to 37, but 37’s
  Answer does not resolve them.

## Start Here

Open ticket 36’s Answer (lines 191–258), then P’s sequence and recovery
sections. They separate approved cutover gates from historical evidence.

**Limits:** No builds, tests, or benchmarks ran. The 27 probe used eight
production tables, modeled identity, no parser notices, and no block-level
torn-write proof. Its warm 50k replay improvement did not reproduce colder.
Linux VM/tmpfs evidence does not establish power-loss or real-host latency. The
APFS CLI cache probe had five warm samples and did not compare durability. The
throwaway collation delta is not a pass threshold. The release prototype is not
workspace CI. N’s broader 129-item count is outside this audit’s requested file
set.
