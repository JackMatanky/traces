# Ticket 36 research notes

Ticket:
[Do the resolved decisions cohere, and has every subsystem been scrutinised?](../../arch-design/issues/36-reconcile-decisions-and-audit-coverage.md)

Tags: [V] verified by measurement, code, a prototype, or a primary source. [H]
hypothesis. [P] proposal. The file `proposed-answer.md` holds the proposed
ticket text.

## 1. Scope and method

The ticket has nine questions. It asks for a consistency pass over 22 resolved
tickets (16 to 35, 38, and 39) and an audit of 12 subsystems.

Method:

- Run the drift check that the ticket names.
- List every item that another ticket hands to ticket 36 (74 paragraphs).
- Compare shared names, lists, and rules across tickets by search.
- Read the "Code delta" sections and the "Depends on" columns.
- Test the survey "withstands" claims against the resolved decisions.
- Measure the two items that can change a decision: durability and the
  collator.

Not done: a line-by-line read of all 22 tickets. About 13,000 lines exist in
tickets 18 to 39. A conflict that no search term reaches can remain [H].

## 2. Drift check

The command `git diff 207cc3fb..main -- src tests docs` reports 289 files, with
42,046 added and 11,964 removed lines [V]. `reverification.md` recorded the
base. The branch has 443 commits since then, across all paths [V].

| Path | Files | Added | Removed |
| --- | --- | --- | --- |
| `src` | 149 | 11,764 | 7,358 |
| `tests` | 60 | 4,719 | 812 |
| `docs` | 80 | 25,563 | 3,794 |

Reading of the numbers:

- 34 of the `src` commits are documentation edits. Most `src` changes are
  comment rewrites.
- Only 6,390 changed `src` lines are not comments. They sit in 82 files. Unit
  tests live in the same files, so test code inflates this count.
- The `src` commits by type: docs 34, refactor 20, fix 17, test 14, chore 13,
  feat 3, perf 1, style 1, revert 1 [V].
- The largest code changes are `template/engine/date.rs` (848 lines),
  `dirtree.rs` (584), `temporal/duration.rs` (422), and `file_tracker.rs` (213).

Claims in `reverification.md` that no longer hold [V]:

- It says `src/temporal` and `src/template` were untouched. Both changed after
  2026-10-27. The commits include the move of the moment translator to
  `temporal::token`, `format_in`, the `now()` and `today()` offload, and
  `DateOps`. Ticket 30 (2026-11-18) and ticket 31 (2026-12-01) resolved after
  these commits. Tickets 18 to 25 resolved before most of them.
- It says the `traces::testing` surface has 46 names and the baseline has 1,550
  lines. The code has 47 names and 1,587 lines. Ticket 35 corrected this.

Changes since 207cc3fb that touch a resolved decision [V]:

| Commit | Change | Touches | Effect |
| --- | --- | --- | --- |
| `221564cb` | minijinja 2.24 to 3.0.1 | 31 | None. Ticket 31 uses 3.0.1. |
| `32b84132` | pulldown-cmark 0.13.6 | 25 | The extractor fingerprint reads the new resolved version. |
| `2a96e8b8` | Atomic template writes through a temp file, `rename`, and `hard_link` | 31, 32 | Ticket 31 names it. `create-new` semantics stay through `hard_link`. |
| `4617edd3` | Native separator for the folder key prefix | 32 | Code gap. Ticket 32 sets `/` text and NUL keys. |
| `a419e64b` | Linear descendant linking in note lists | 23 | None found. The flat list facet stays. |
| `ba168be5` | Reject an array where a config section expects a table | 22 | None found. |
| `62992451` | Fuzz targets and round-trip proptests | 35 | Ticket 35 keeps the `fuzz/` crate and the `internals` entry points. |
| BDD commits | `tests/features` has 22 feature files and 149 scenarios. A commit hook needs a `spec change:` line when a feature file changes. | 16, 35 | See section 7. |

This review found no contradiction in the commits above. It did not check
every changed line.

## 3. Items that other tickets hand to ticket 36

The 74 paragraphs group into these items:

| Item | Source tickets | Disposition in the proposal |
| --- | --- | --- |
| Journal adoption and the `None` versus `Immediate` choice | 24, 26, 27, 28, 33 | Decision D2. Evidence in section 5. |
| Owner of retired-engine file cleanup | 25, 27 | Deferred. No retired engine exists before the first tag. |
| ADR supersession, ADR-0009, ADR-0003, and the "Index Fingerprint" entry | 21, 25, 29, 30, 33, 34 | Section 6. |
| Change-table rows and duplicate owners | 21, 22, 23, 25, 28, 30, 31, 32, 34, 35 | Section 7. |
| The `file.day` to `file.date` migration | 21, 30, 31 | Owner table in section 7. |
| Naive datetime civil change and the epoch bump | 30 | Epoch rule C5. |
| Task-row group equivalence | 29 | Implementation gate. |
| Windows and Linux file locking | 24, 29 | Implementation gate. |
| Windows path-order property test | 32 | Implementation gate. |
| The `opt-level = "z"` recheck of sort, group, and overlay costs | 28, 29, 32 | Implementation gate. |
| Heavy-note clone, `Arc<Note>`, and single-thread rebuild gaps | 28, 29 | Implementation gate. |
| Fallible lazy-result API across template callbacks | 29, 31 | Audit item in section 9. |
| Exclusive period boundary and period-versus-point membership | 21 | Audit item in section 9. |
| Index coherence under two policies for one root | 21 | Audit item in section 9. |
| Held-config trust at each request admission | 21, 33 | Audit item in section 9. |
| `IndexPolicy` boundary and the shared ignore value | 22 | Conflict C4 and direction rules. |
| Stale survey claims (`survey/template.md` H3, temporal survey) | 30, 31 | Section 8. |
| Template-visible change rows | 31 | Section 7. |
| Ticket 38 supersession list and ticket 39 delta | 38, 39 | Question 9. |
| `Blocked by:` line of ticket 36 omits 38 and 39 | 38, 39 | Proposed edit E5. |

## 4. Conflict ledger

Each row names two texts that disagree, or one text that disagrees with the
module graph. A gap between a ticket and the code is not a conflict.

| ID | Conflict | Evidence | Proposed resolution |
| --- | --- | --- | --- |
| C1 | The runtime value has two names and two homes. | The Answer of ticket 18 says `note::NoteFieldValue`. Its round-one text says `field::FieldValue`. Tickets 19, 20, 23, 24, 29, and 30 use `NoteFieldValue`. Ticket 20 puts the type below `note` and `schema`. Ticket 35 chose the home `field` and the name `FieldValue`. | Decision D1. |
| C2 | The extractor crate list differs in four texts. | Ticket 25 lists six crates. Ticket 30 adds `winnow`. Ticket 32 says the fingerprint lists the NFC dependency `icu_normalizer`. Ticket 35 lists seven crates and omits `icu_normalizer`. | The list has eight crates: `pulldown-cmark`, `logos`, `noyalib`, `jiff`, `speedate`, `winnow`, `postcard`, and `icu_normalizer`. Edit E1. |
| C3 | Direction rules 2 and 3 of ticket 35 contradict its own module homes. | Rule 2 says vocabulary imports only foundation, but `field` imports `temporal` and `link`. Rule 3 says `note`, `schema`, and `query` do not import each other, but `query` imports `index` and `note` today [V], and ticket 24 keeps that edge. | Replace rules 2 and 3 with the tier list in the proposal. Edit E1. |
| C4 | Ticket 23 adds date keys to `IndexPolicy`. | Tickets 24, 25, and 30 say the store persists no filename period. `FileMeta.day` leaves the store. | `IndexPolicy` holds no date keys. Ticket 23 is superseded on this point. Inherited. |
| C5 | Six tickets each ask for a format epoch bump. | Tickets 19, 22, 23, 29, 30, and 32 each change stored data. Ticket 25 defines the epoch. Ticket 39 says the first tag ends pre-release. | One initial epoch value at cutover. After the first tag, each stored-format change goes through `index:bless`. Decided. |
| C6 | The durability choice is open between four tickets. | Ticket 24 chose `None` without a total open, commit, and drop comparison. Ticket 27 found `None` rows lost after `ENOSPC`. | Decision D2. |
| C7 | Ticket 35 says "Only `field::yaml` calls `noyalib`". | `noyalib` appears today in `yaml.rs`, `field.rs`, `note/metadata.rs`, and the template engine. Ticket 31 calls `noyalib::to_string`. | Say "one owner API in `field::yaml`. Other modules call it." Edit E1. |
| C8 | Ticket 35 leaves five requests from earlier tickets unanswered. | (a) The fault-injection seams of ticket 27. (b) The scope of the ambient-free lint, which ticket 33 asked for. It sits in the research file only. (c) The public `render` and `write` that ticket 31 asked for. (d) A dependency row for `strict-path`, which ticket 32 keeps. (e) `icu_normalizer`. | Edit E1 adds one line for each. |
| C9 | Ticket 28 says `parse_with_doc` is public. Ticket 35 keeps `NoteDoc` `pub(crate)` until the LSP starts. | Both texts are in the repository. | Ticket 35 narrows ticket 28. The host in core calls `parse_with_doc`. Inherited. |
| C10 | Rows of the change table share owners. | Section 7. | A canonical owner for each row. |
| C11 | Survey "withstands" claims that later tickets overturned. | Section 8. | A supersession list in the spec. |
| C12 | The `ZoneGuard` test helper has two fates. | Ticket 30 replaces `ZoneGuard` with `TemporalFrame`. The integration test `template_render.rs` uses `ZoneGuard` today. | The frame replaces the guard in the test. Implementation gate. |
| C13 | Ticket 36 lists blockers 18 to 35 and omits 38 and 39. | Tickets 38 and 39 say so. | Edit E5. |

Conflicts that I checked and found settled:

- Exit code 2 for a broken schema. Ticket 34 allocates it. The text of tickets
  33 and 38 is fixed.
- The workspace object. Ticket 22 defers it to ticket 33. Ticket 33 answers it
  with `WorkspaceHost`.
- `platform family` in the store identity. Ticket 32 supersedes ticket 25.
- The quoted and unquoted divergence of ADR-0010. Ticket 19 fixes it. Ticket 28
  adds no second rule.
- The mixed temporal sort key. Ticket 30, question 22, decides it. Ticket 29
  left it open.
- The `eom` keyword. Ticket 30 chooses `eom(today())` over a bare keyword.

## 5. Decision evidence for the durability choice

Ticket 24 chose `Durability::None`. Ticket 27 found that acknowledged `None`
rows vanish after `ENOSPC` and `Immediate` rows survive [V, tmpfs, redb 4.3.0].
Ticket 27 also says no journal policy beats the no-journal `Immediate` path on
Linux.

The APFS probe used redb 4.3.0, one table, and 600-byte rows [V]. Each timing
is a median from nine sequential runs per arm. Drop follows 50 edits.

| Rows | Durability | Rebuild commit | Drop | One edit commit |
| --- | --- | --- | --- | --- |
| 5,000 | `None` | 12.3 ms | 20.2 ms | 0.01 ms |
| 5,000 | `Immediate` | 24.1 ms | 12.1 ms | 3.42 ms |
| 50,000 | `None` | 76.6 ms | 48.3 ms | 0.02 ms |
| 50,000 | `Immediate` | 122.2 ms | 10.6 ms | 3.29 ms |

Reading of the table:

- The `None` drop is not free. It flushes at close and costs 20 to 48 ms.
- Do not add these medians to estimate a rebuild lifecycle. The drop timing
  includes the effects of the intervening edits.
- One edit commit costs 3.3 ms more. The cold CLI refresh takes 28 ms for one
  edit at 5,000 notes [V, `reverification.md`]. The LSP persist worker debounces
  its commits.
- The probe has one table. The real store has up to eleven facets in one
  transaction. The cost can rise with the table count [H].
- The probe ran on APFS. The ticket 27 loss result ran on Linux tmpfs. A
  power-loss test does not exist [V].

Evidence for the journal [V from tickets 26 and 27]:

- The write surcharge sits inside the noise band (about 2 percent).
- Replay saves 8 to 10 percent at 5,000 notes with a warm cache. The saving at
  50,000 notes did not reproduce in the second session.
- The journal adds states: a stale journal, an orphan journal, a higher-epoch
  journal, and retired-engine files.
- A rebuild after a stop costs about 5.7 s at 50,000 notes with or without the
  journal.
- The index is a derived cache. A lost cache costs one rebuild.

The real adapter cost remains unknown. A rebuild needs space and source files.
The maintainer owns the durability choice. The journal adds recovery states
without a repeatable cold-cache gain at 50,000 notes.

## 6. ADR and glossary supersession

| ADR | Status | Resolved decision that changes it | Action |
| --- | --- | --- | --- |
| 0001 Minijinja lazy interactive functions | accepted | 21, 31: unattended prompts fail without an authored default. | `Update:` pointer |
| 0002 Config trust and tracking | accepted | 22: root-only grants and `MissingBaseline` leave. 32: a `.traces` link inside the root stays. | `Update:` pointer |
| 0003 Index-based dialog selection | accepted | 21, 33: the non-TTY first or empty fallback is superseded. The selection contract stays. | New ADR and `Update:` pointer |
| 0004 CLI error presentation | accepted | 34: libraries own codes and help. The CLI keeps `miette`, stderr, and exit. | New ADR and `Update:` pointer |
| 0005 redb index and QueryOps | accepted | 24, 29: the eight tables and the `group_by` chain wording. | `Update:` pointer |
| 0006 File class schemas | accepted | 20: the class hierarchy is data. The global schema is a lowest-precedence layer. | `Update:` pointer and a new ADR |
| 0007 Field inheritance resolution | accepted | 20: first-listed wins no longer decides class conflicts. | `Update:` pointer |
| 0008 Query source selection | accepted | 29: `SourceAtom::Path(GlobPattern)` and the introspection rule change. | `Update:` pointer |
| 0009 Index refresh | proposed | 25: the store identity replaces the fingerprint. 32: root relocation rebuilds. | Replace |
| 0010 Filter date literals | proposed | 19, 29: "quoted and unquoted mean the same" is false. | Supersede in part |

The decisions need new ADRs. All start as `proposed`:

- Store identity and freshness (25).
- Value model and relations (18, 19).
- Temporal frame and dialects (30).
- Path capability (32).
- Workspace host (33).
- Diagnostics (34).
- Crate topology (35).
- Unattended prompts (21).

Ticket 39 needs no ADR. The glossary entry "Index Fingerprint" in
`src/index/GLOSSARY.md` is stale. Glossary edits wait for the cutover, as
tickets 19, 20, and 21 say.

## 7. Change-table rows and owners

The change rows sit in ten tickets. They use three numbering schemes. Ticket 32
numbers rows 1 to 22. Ticket 28 numbers rows 15 to 17. Tickets 22, 23, and 31
use bullets.

Duplicate descriptions of one behavior:

| Behavior | Described in | Canonical owner |
| --- | --- | --- |
| New stored-format epoch | 22, 23, 25, 29, 30, 32 | 25 (the mechanism). The spec lists each contributor. |
| `file.day` to `file.date`, filename-only | 21, 24, 29, 30, 31 | 21 (the rule). 30 owns the parser. |
| Bracket-mismatch advisory notice | 19, 28 (row 15), 29, 34 | 19 (the rule). 34 owns the code and text. |
| Multi-valued inline fields become lists | 16, 23, 29, 31 | 23 (the change). 29 owns the membership operation. |
| Non-UTF-8 names skipped with a notice | 32 (row 3), 34 | 32 (the rule). 34 owns the text. |
| ADR-0010 quoted and unquoted divergence | 19, 28 (row 17), 29 | 19 |
| Non-TTY and `--no-input` behavior | 21, 31, 33 | 21 |
| Exit-code meaning and diagnostic renames | 33, 34, 38 | 34 |

The BDD change guard: `.mise/scripts/check_spec_change.sh` needs a
`spec change:` commit line when a file under `tests/features/` changes [V]. The
invariance map `.scratch/bdd-strategy/research/10-invariance-map.md` uses the
tiers of ticket 16 [V]. Each row of the spec change table should name the
scenario that changes [P].

## 8. Subsystem audit

Line counts come from `src/` today. The verdict applies to the target.

| Subsystem | Lines | Verdict | Evidence |
| --- | --- | --- | --- |
| Root primitives | about 8,000 | Redrawn at the edges | `FieldValue` and `Link` change (18, 23). `task` payload shrinks (23). `dirs`, `env_vars`, and `file_tracker` move (22). `position`, `lexer`, `delimiter`, `hash`, and `tag` withstand. |
| Temporal | 11,967 | Redesigned | Civil and instant datetimes, five precisions, and `TemporalFrame` (30, 21). |
| Note | 10,558 | Redesigned | `NoteDoc`, facets, notices, items, and links (23). |
| Schema | 12,159 | Redesigned | Class hierarchy as data, a checker, a global layer, and body outlines (20, 38). Ticket 37 owns the internals. |
| Index | 10,644 | Redesigned | Facet store, port, identity, and freshness (24, 25). Overlay (28). |
| Query | 11,542 | Redesigned | One IR and plan, grouping, rows, and an output module (29). |
| Template | 13,749 | Redrawn at the edges | The adapter layer, `RenderInputs`, and typed wrappers (31). The renderer core and the minijinja use withstand. |
| Config | 6,544 | Redrawn at the edges | Ownership moves. `ConfigDigests` goes. `HostInputs` is new (22). The typestate and the two trust stores withstand. |
| Dialog | 1,159 | Redrawn at the edges | The trait stays. The terminal provider moves to the CLI. The non-TTY rule changes (21, 33, 35). |
| CLI | 8,348 | Redesigned | The CLI becomes a thin crate (33, 35). Diagnostics move to core (34). |
| Path and file | 1,455 | Redesigned | `ProjectRoot`, `RelativePath`, and `FileMeta.day` removal (32, 24). |
| Tests, benches, and tooling | about 6,600 test lines | Redesigned | A test-support crate, `internals`, new baselines (35), the BDD suite, and release tasks (39). |

Survey claims that the resolved tickets overturn or amend [V]:

| Survey claim | Result |
| --- | --- |
| The `FileClassExpander` seam is a model deep interface (`cross-cutting`, `schema`). | Overturned by ticket 20. |
| Keep domain modules free of `miette` (`cli`). | Amended by ticket 34. `QueryError` already derives `Diagnostic`. |
| `global` is a flat pool that is never applied to a note (`schema`). | Overturned by ticket 20. |
| `DateValue` and `DateTimeValue` are transparent `Copy` newtypes (`temporal`). | Overturned by ticket 30. `DateTimeValue` becomes `Civil` or `Instant`. |
| Render-scoped cache in `minijinja::State` temp storage (`template`). | Replaced by `RenderInputs` and a per-render `Environment` (31). |
| `redb` with `Durability::None` is fast and robust (`index`). | Amended. Section 5 shows a small gap and the `ENOSPC` loss. |
| Deterministic UTC storage for all instants (`cross-cutting`). | Amended. Civil datetimes carry no zone (30). |
| Strict acyclic module DAG (`cross-cutting`). | Holds in production. The tier rules need the fix in C3. |
| `MarkerAccumulator`, single-pass tokenization, the infallible parser, the flat list (`note`). | Withstand. Ticket 23 keeps them. |
| `FieldKey`, `FolderRef`, `LineIndex`, `Blake3Hasher`, `DirTree` errors, `Tag` (`root-primitives`). | Withstand. |
| Kahn linearization and the bounded `$ref` rule (`schema`). | Not re-tested. Ticket 37 owns them. |
| Parallel table writes in one transaction (`index`). | Not re-tested. The facet layout of ticket 24 replaces the tables. |

## 9. Fog and audit items

Fog items on the map:

| Fog item | State |
| --- | --- |
| Schema internals | Graduated to ticket 37. |
| Note parser internals | Graduated and decided in ticket 23. |
| Index internals | Graduated and decided in ticket 24. |
| Template internals | Decided in ticket 31: no AST cache, a 64-entry regex cache, eager schema load. |
| Output formats | `check --format json` is decided (34). Query formats stay out of scope. |
| Async dialog bridging | Decided in ticket 33 (B4): the core stays synchronous. |
| Persistence portability | Graduated to ticket 32. |
| Agent workflows | Out of scope. Core keeps the pressure points. |

Audit items from tickets 21, 29, and 31, and their state:

- The exclusive period boundary and period-versus-point membership: decided in
  tickets 21 and 30 (half-open `CalendarPeriod`). Implementation gate for tests.
- Period identity and mixed-type sort: ticket 30, question 22.
- The fallible lazy-result API: ticket 31 adds an error sink. Ticket 29 asks for
  a fallible terminal channel. They match.
- Index coherence under two policies for one root: ticket 33 keeps repeated
  rebuilds and records the cost. Ticket 21 promises no concurrent writers.
- Held-config trust at admission: ticket 22 rechecks at each admission. Ticket
  33 leaves the commit-time check open. This stays an open host policy question.

## 10. Dependency order

The "Depends on" columns of tickets 23, 24, 25, 28, 29, and 32 form one cycle
among six tickets [V]. The columns record agreement on interfaces, not build
order. A build order needs layers by code area.

Proposed layers [P]:

1. L0 workspace and tooling: the three crates, the baselines, the release tasks.
2. L1 foundation: `diag`, `link`, `position`, `path`, and the new epoch.
3. L2 vocabulary: `temporal`, `field`, `task`, `tag`, and `file`.
4. L3 engines: `note` and `schema`.
5. L4 index: the store port, facets, identity, and fingerprint.
6. L5 query: the IR, plan, grouping, rows, and `output`.
7. L6 template: the adapter layer.
8. L7 host: `WorkspaceHost`, projections, the overlay, and the `ChangeSource`
   port.
9. L8 CLI: the thin CLI, exit codes, and notices.
10. L9 hosts: the LSP and MCP crates.

See the proposed answer for the revised sequence. The CLI split probe widened
visibility in 122 files. It does not validate an early split or a narrow API.

## 11. Evidence gaps

- The 129 gate and evidence items in the tickets are not each re-classified.
  The proposal classifies the groups.
- Tickets 18, 19, and 20 have no "Code delta" section. Tickets 27, 34, 35, 38,
  and 39 have none in table form. The proposal lists the areas.
- The durability probe has one table and one machine.
- The collator probe added 1,173,584 bytes to a throwaway CLI build. The
  integrated sort and its size gate remain open.
