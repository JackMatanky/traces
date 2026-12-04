# Map: Traces strategic architectural redesign

Label: `wayfinder:map`.
Tracker: local markdown (`docs/agents/issue-tracker.md`).
Tickets: `issues/NN-<slug>.md`.
Mission brief: [mission.md](./mission.md).

## Destination

This map delivers architectural decisions for Traces. The decisions are coherent
and backed by evidence. They are sufficient to write a comprehensive redesign
specification. The decisions cover boundaries, component responsibilities, and
invariant ownership. They cover domain models, interfaces, algorithms, and
data-structure changes. They identify transferable comparative lessons,
foundational investments, and dependency constraints. Preserve externally
observable capabilities and correctness. This map does not implement the
redesign. It ends at hand-off to specification.

## Notes

- Domain: Rust 2024 CLI, ~94k LoC single crate, template-driven PKM over
  markdown vaults. Read `GLOSSARY-MAP.md` and the per-module `GLOSSARY.md` for
  vocabulary. Existing ADRs are in `docs/adr/` and are fallible context
  (ADR-0009 appears twice).
- Code and tickets disagree by design. The tickets describe the target. The code
  is not yet refactored. Each resolved ticket ends with a "Code delta" section
  that lists the change. Ticket 36 orders those deltas. Tickets cite files and
  symbols, not line numbers, because line numbers drift. Ticket-to-ticket
  conflicts are defects. Ticket-to-code gaps are not.
- Ticket renumbering (2026-10-30): the journal measurement and the live-buffer
  ticket moved next to the index tickets. The `research/*-prep/` files and git
  history use the old numbers. The old-to-new map follows.
  - 37 to 26, 34 to 27, 26 to 28, 27 to 29.
  - 28 to 30, 29 to 31, 30 to 32, 31 to 33.
  - 32 to 34, 33 to 35, 35 to 36, 36 to 37.
  - Tickets 1 to 25 and 38 did not move.
- Ticket renumbering (2026-11-09): the replay prototype ticket moved next to the
  index tickets, so the index family reads 24 to 29. Only git history uses the
  old numbers. The old-to-new map follows.
  - 29 to 30, 30 to 31, 31 to 32, 32 to 33.
  - 33 to 34, 34 to 35, 35 to 36, 36 to 37.
  - 37 to 38, 38 to 39, 39 to 29.
  - Tickets 1 to 28 did not move.
- Ticket renumbering (2026-11-09, second pass): the replay prototype moved next
  to the index tickets. The replay prototype is 27, the live-buffer ticket is
  28, and query core is 29. Only git history uses the old numbers. The
  old-to-new map follows.
  - 27 to 28, 28 to 29, 29 to 27.
  - Tickets outside 27 to 29 did not move.
- Consult these skills each session: `rust-design`, `domain-modeling`,
  `grilling` (HITL tickets), `research` (research tickets), and
  `codebase-design`. Use the project mise tasks (`mise run verify|test|bench`)
  for evidence. Use codegraph for navigation.
  - Use release builds for benchmarks.
  - Never run benchmarks in parallel.
  - Do not set RUSTFLAGS.
- Use adversarial and independent analysis.
  - Evaluate "keep as is" for every candidate.
  - Try to disprove the preferred option.
  - Distinguish [V] verified, [H] hypothesis, and [P] proposal.
  - Do not equate quality with fewer lines or more types.
  - Resolve one ticket per session, except research tickets.
- User steer (2026-10-18, after the compatibility-envelope ruling): during this
  wayfinder, consider evolving the codebase toward a workspace layout,
  **starting by separating the CLI** into its own crate. This is a direction to
  evaluate, not a decision. Compare it with keep-as-is in the crate-topology and
  workspace-host tickets.

  Separating the CLI makes it an outward-facing consumer of the core. The CLI
  boundary then justifies the core crate `pub` surface. This obeys the
  visibility rule in the compatibility-envelope answer. Sequencing: the CLI
  split depends on first deciding what the CLI owns today but should not own.
  Examples include composition, scaffolding, query-source normalisation, and
  task-filter synthesis. See the workspace-host ticket.
- Every decision ticket's resolution names: alternatives considered (incl.
  retain), invariant owner, what becomes removable, what remains unresolved, and
  affected downstream tickets.
- Ticket prose (2026-10-25): the `Question` sections of open tickets obey
  ASD-STE100 Simplified Technical English. They use verb-first instructions,
  vertical decision lists, and sentences of 20 words or fewer. The `Inputs from
  …` sections, `Facts:` evidence, and research files stay outside STE.
  Definitions of key terms:
  - `check`: inspect current code now.
  - `verify` or `re-verify`: adversarial claim testing.
  - `validate`: schema validation.
  - `audit`: ticket 36's coverage sweep.
  - `reconcile`: ticket 36's consistency pass.
  - `ratify`: accept the landed design unchanged. Never swap `index`, `store`
    (redb), or `cache`.
- Breadth-first survey (per-subsystem, code-verified by scouts; claims NOT yet
  adversarially verified, see [Which scout claims survive adversarial
  verification?](./tickets/01-research-verify-load-bearing-claims.md)):
  [root-primitives](./survey/root-primitives.md),
  [temporal](./survey/temporal.md), [note](./survey/note.md),
  [schema](./survey/schema.md), [index](./survey/index.md),
  [query](./survey/query.md), [template](./survey/template.md),
  [config-dialog](./survey/config-dialog.md), [cli](./survey/cli.md),
  [cross-cutting](./survey/cross-cutting.md).
- Baseline: charted at `2dc3250d`; re-verified against main @ `207cc3fb`
  (config-drift detection merged in between). See
  [reverification.md](./reverification.md) for the per-ticket verdict and the
  claims superseded. Before working a ticket, check `git diff 207cc3fb..main --
  src tests docs` for further drift.
- Prior art: an earlier `arch-redesign` wayfinder effort lived in git history
  (`git show 3d934849^:.scratch/arch-redesign/map.md`). It was deleted at
  `3d934849`. Treated as fallible input only. This map was charted independently
  from code.
- Research deviation: this tracker is local markdown. Research findings land in
  `research/NN-*.md` on the working tree and are linked from the ticket. No
  `research/<name>` git branches are pushed.
- Late precedent research (2026-10-21): IWE and Fileclass were first read from
  source after ticket 20 resolved ([core and
  hosts](./tickets/12-research-iwe-core-and-hosts-architecture.md), [query,
  schema and
  gating](./tickets/13-research-iwe-query-schema-and-agent-write-gating.md),
  [Fileclass](./tickets/14-research-fileclass-model-binding-and-validation.md)).
  Open tickets carry an "Inputs from the IWE (and Fileclass) research" section;
  ticket 20 and 19 carry a dated comment. Digests live in `docs/digests/`.
- Renumbering (2026-10-21): the four IWE/Fileclass research tickets moved to 12
  to 15, after the other research tickets. Earlier tickets 12 to 32 became 16 to
  36 (add 4). The prep folders were renamed to `research/19-prep/` and
  `research/20-prep/` (formerly `15-prep`, `16-prep`). Their ticket references
  were updated by hand. Only git history uses the old numbering.
- Provisionally withstand scrutiny (scouts, unverified; ticket 20 overturned the
  `FileClassExpander` seam):
  - `DatePoint`/`DifferenceEngine` and `DurationValue` nominal identity.
  - Schema Kahn linearisation + ancestor-bounded `$ref` + whole-directory
    reload.
  - Redb derived-cache design (`Durability::None`, auto-recreate, fail-open).
  - Infallible note parser, `MarkerAccumulator`, single-pass Logos item lexing,
    flat list hierarchy.
  - ADR-0004 CLI error isolation, `CommandOutcome`/`UserAbort`, `CwdGuard`,
    stdout/stderr split.
  - Acyclic 10-tier module DAG; layered test isolation.
  - `LineIndex`/`FieldKey`/`Blake3Hasher` framing. The reconciliation ticket
    (ticket 36) re-tests these items.

## Decisions so far

<!-- one line per closed ticket: [title](link): gist -->

- [Which scout claims survive adversarial
  verification?](./tickets/01-research-verify-load-bearing-claims.md): of 14
  claim groups, 12 are confirmed. 1 group is partially confirmed with a
  correction. ISO-string coercion runs only through `From<noyalib::Value>` or
  explicit `Classify`, not default deserialize. 1 group is partly refuted.
  Template `QuerySet` chaining does NOT clone rows; it clones an `Arc` and plan.
  The unconfined-path and DryRun parts of that claim hold. New facts:
  `Config::hash` and `ConfigDigests` were unused in production at charting.
  `ConfigDigests` now feeds the index fingerprint; `Config::hash` stays dead.
  Multi-valued inline fields are write-only. Every output command panics on
  EPIPE. `i64` is lost to `f64` at the note boundary. ADR-0009 (index refresh)
  landed at `207cc3fb`. All other ADRs hold.
- [How do mature engines model dynamic values, and what do they pay for
  it?](./tickets/02-research-value-model-precedent.md): no comparable keeps an
  owned and `Ref` enum mirror (Polars `AnyValue<'a>` plus `into_static`).
  Ordering belongs in an external comparator (SQLite `sqlite3MemCompare`,
  DuckDB), not the enum `Ord`. `i64/f64` compare losslessly. Direct
  serde-visitor deserialization removes the 3-stage chain. Boxing `Link` shrinks
  the enum from 64 B to 32 B.
- [Where do mature systems put type coercion and validation, and how do they
  report violations?](./tickets/03-research-coercion-validation-precedent.md):
  coercion belongs to query binding and explicit casts (DuckDB `CAST` versus
  `TRY_CAST`, Polars `strict`), not parsing. On-demand advisory note validation
  never gates indexing. Ticket 20 later chooses span-free violations. Ticket 19
  keeps a fixed cross-kind lattice for sorting, while cross-bracket relational
  filters do not match.
- [How do mature CLIs make ambient environment (clock, zone, dirs, env)
  explicit?](./tickets/04-research-execution-context-precedent.md): jj and uv
  split context into host environment, workspace, and temporal parts. Do not use
  one large context structure. Sample `now` once and acquire the zone only if
  needed (ticket 21 refinement). Snapshot cwd for workspace discovery. The
  research proposed interactive-only prompts. Ticket 21 permits authored
  unattended defaults but rejects invented answers.
- [How do incremental systems fingerprint inputs and decide
  staleness?](./tickets/05-research-freshness-fingerprint-precedent.md): input
  completeness is best owned by the type system (Ruff `CacheKey` derive) over
  hand-listed digests. An index-owned fingerprint over consumed config in redb
  `meta` table suffices. Commit `207cc3fb` built this fingerprint, so this is
  confirmed. Inverted unresolved-stem maps (Obsidian advanced-metadata-cache,
  rumdl) disprove the full-vault rescan on path changes. Git racy-timestamp
  guard was missing from the Traces delta (still missing at `207cc3fb`).
- [How do query engines structure predicate languages, plans, and
  pushdown?](./tickets/06-research-query-plan-precedent.md): source selection is
  an indexable subset of predicates, not a separate language (SQLite,
  DataFusion). Pushdown is a 3-state capability on the storage side
  (`TableSource::supports_filters_pushdown`). Dataview prunes through in-memory
  inverted sets. Heavy relational IRs do not fit 1k-20k vaults. `GroupBy` must
  nest or be removed. (One finding on `QuerySet` cloning is superseded; see
  ticket correction.)
- [How do embedded-template hosts bridge domain values and keep date formatting
  coherent?](./tickets/07-research-template-bridge-precedent.md): minijinja
  `Object` can carry typed values. It stamps template spans on host errors
  automatically. Bound handles (Typst `Engine`, Rhai context) beat
  `State::set_temp`. Moment tokens are a Templater-compat concern, not a core
  temporal concept (Jiff/chrono use strftime). Moving Moment tokens into
  `temporal` is unjustified.
- [How do mature Rust workspaces structure errors, diagnostics, crate
  boundaries, and test
  seams?](./tickets/08-research-errors-topology-precedent.md): a struct error
  facade with hints (jj `CommandError`, uv) removes `private_interfaces`
  suppression. Operational errors stay simple while diagnostics keep spans to
  emission. Rumdl runs 341k LoC in one crate with open modules. No comparable
  has a `testing` backdoor with frozen visibility baselines. Ruff and jj
  downcast `BrokenPipe` to exit 0. A 2-3 crate split (core, test-support, cli)
  is supported. A 10-tier split is not.
- [How do mature tools enforce root confinement and portable path
  identity?](./tickets/09-research-capability-path-precedent.md): `cap-std`
  handles give kernel TOCTOU immunity at high cost, disproportionate for a
  single-user CLI. Traces `SafeRelativePath` throws away checked `StrictPath`
  and returns a plain join. Carry a portable UTF-8 `/` relative path in
  persistent structs and confine at the I/O boundary. The template
  path-inspection and DryRun leaks are real.
- [How do markdown/document tools model positions, metadata caches, and
  heading/link
  structure?](./tickets/10-research-document-model-spans-precedent.md): spans are
  already free (`into_offset_iter` is used). An 8-byte `ByteSpan` (= ruff
  `TextRange`) with on-demand `LineIndex` is compact. Rumdl proves one pass
  yields slugs. Dataview never rolls task fields into page metadata and squashes
  single occurrences to scalars. Obsidian/Tasks intern status by symbol. List
  items belong as children of the note.
- [What do the existing benchmarks and targeted new measurements say about the
  consequential performance
  claims?](./tickets/11-research-performance-evidence.md): on Apple M4 Pro, a
  cold 20k-note query is <75 ms either way. Redb secondary tables halve peak RSS
  (17 vs 39 MB). On path-set change, 97% of cost is deserializing notes (18.5 ms
  @5k) and only 2.7% is link re-resolution (0.5 ms). The inverted-stem index is
  unjustified; the primary lever is note caching/laziness. Flat
  nearest-candidate scan beats `CandidateTrie` below ~5 same-stem lookups (trie
  and `indextree` are removable). The second pulldown-cmark pass takes 20-38% of
  parse time. Status interning cuts 10k `String` allocs and shrinks `ListItem`
  from 160 to ~128 B. A unified value enum measures 80 B (no growth). `QuerySet`
  chaining is free (already lazy). The ~25 ms redb commit floor stems from
  `Database::create` and drop lifecycle, not durability. Re-measured at
  `207cc3fb` with an A-B-A control: the merged drift check adds no detectable
  cost (median +0.7% vs 1.7% noise).
- [How does IWE structure one core shared by a CLI, an LSP, an MCP server and a
  daemon?](./tickets/12-research-iwe-core-and-hosts-architecture.md): confirms
  ticket 20 layering. Pure operations return a plain `Changes` set. Hosts apply
  it, with no one-implementor traits. The app layer lives in its own crate
  (`diwe`, for ticket 35). The LSP writes open buffers into the one in-memory
  graph. It drops watcher events for open keys. This works only because IWE has
  no persisted index. No persistent cache: 20k notes cold in 705 ms (M3 Pro,
  synthetic). This provides a cost model for tickets 24 and 25, not a verdict.
  Its lossy tree writer regressed repeatedly. Writers must splice spans and
  never rewrite unchanged bytes (tickets 23, 25).
- [What do IWE's query language, document schema, search and MCP write path
  teach
  Traces?](./tickets/13-research-iwe-query-schema-and-agent-write-gating.md): IWE
  query value semantics converge with ticket 19. Its query is a serialisable
  document (question for ticket 29). Schema binds by host-config globs, with no
  inheritance. The MCP gate is always on and all-or-nothing. It validates whole
  pending documents with no delta rule (supports ticket 20 delta rule). It
  requires `expect` count guards on query mutations. Body schemas use an ordered
  greedy section matcher through an external crate (ticket 15). Corrects earlier
  claims: no frontmatter `type` binding, no strict mode switch, and
  reserved-prefix fields are validated.
- [What does Fileclass's source teach about class resolution, typed fields and
  validation?](./tickets/14-research-fileclass-model-binding-and-validation.md):
  confirms `global` as the lowest-precedence layer for every note and per-class
  origin. Its code lets a lower-ranked binding override a frontmatter class
  (docs state the opposite). This supports ticket 20 suppression and conflict
  reporting. Its validation is weaker than ticket 20 (`step` is UI-only, `[]`
  satisfies `required`, custom date formats unchecked). 28 field types, about
  ten distinct (ticket 37). No body or buffer model.
- [What are `schematter-validator` and the document-schema
  spec?](./tickets/15-research-schematter-validator-and-document-schema.md): IWE
  validator crate (about 1,200 lines, `jsonschema` dependency, one
  implementation, draft spec) is a poor fit. It brings a second schema dialect,
  a recursive section tree, and no spans. Its matcher semantics are reusable as
  a design over Traces flat headings (ticket 38). No dependency decision
  remains.
- [What counts as the externally observable surface the redesign must
  preserve?](./tickets/16-grilling-compatibility-envelope.md): sole consumer, so
  almost everything is Migratable through the specification change table (no
  standing register). Frozen: vault-format parsing, index result equivalence
  with a fresh parse, exit codes, and stdout/stderr split. Also frozen: stdout
  payload shapes, trust-gate behaviour, and template/query capabilities. Free:
  dialect parity with Dataview/Templater, `index.redb` layout and refresh
  strategy, trust symlink layout, unasserted wording, and the Rust library
  surface. Known defects (closed-pipe panic, `i64` to `f64`, `.first()`-only
  multi-values) are not preserved. Visibility rule: reduce visibility wherever
  possible. Limit `pub` to outward-facing components (widening requires an
  outward-facing justification).
- [Which forward-looking consumers and scales must the architecture be shaped
  for?](./tickets/17-grilling-forward-consumers-and-design-pressure.md): LSP is
  the next committed consumer; MCP is likely. Support source-aware editor
  features. Keep the core synchronous by default. Assess operation-specific
  performance across the seven target vault sizes. Reopen the note-model choice
  in ticket 23. Resolve open-buffer/index consistency in ticket 28.
- [What is the single dynamic value model, and who owns
  it?](./tickets/18-value-model.md): two owned types and no borrowed mirror enum.
  The runtime `NoteFieldValue` (`Int(i64)`/`Float(f64)`, `Link`, derived tagged
  serde, 80 B kept) serves notes, queries, and templates. Ticket 20 later
  requires its owner to sit below both note and schema (ticket 35 chooses its
  exact placement). A schema-local literal type (strings stay strings) replaces
  the schema `FieldValue`. Only a root `Link` (`target`, normalized `display`,
  `embedded`) is shared. `NoteLink` (syntax kind, span) is the editor-side type
  for [the note document model](./tickets/23-note-document-model.md). Frontmatter
  keeps the Noyalib compat parser and converts its AST directly. Huge integers
  become `Float` instead of dropping the block. Classification is
  quote-insensitive in frontmatter and shares one parser set with inline fields.
  `FieldValueRef`, `DateTimeCoercion`, and double conversion are removable.
  Ticket 19 later makes naive datetimes civil, so zone input affects evaluation,
  not the persisted note value. Handoffs: [coercion
  policy](./tickets/19-coercion-and-comparison-policy.md), [execution
  context](./tickets/21-ambient-environment-and-execution-context.md), temporal
  cache encoding ([index read
  model](./tickets/24-index-read-model-and-query-execution.md), [index
  freshness](./tickets/25-index-freshness-and-invalidation.md)), view enum
  benchmark ([query core](./tickets/29-query-core-and-plan.md)).
- [Where do coercion and cross-type comparison live, and what is the
  policy?](./tickets/19-coercion-and-comparison-policy.md): `PartialEq` stays
  structural. One value-semantics module owns filter equality and bracketed
  order separately from a total sort order. Across brackets, `==` evaluates to
  false, and relational operators produce no match. Numeric values compare
  exactly. Temporal point or period filter membership is not sort equality. Sort
  sniffing is deleted. Unicode collation (`icu_collator` root, numeric) is
  sort-only; `NaN` becomes `Null`. Naive datetimes become civil and the cache
  holds no zone. Classification stays quote-insensitive. Quoted query literals
  adapt per row using pre-parsed candidates, including `CalendarPeriod` for
  date-shaped comparison. Period literals match whole spans with an exclusive
  upper bound. Two periods match only by normalized identity. Typed temporal and
  environmental failures are distinct from nonmatching data. Link equality uses
  the folded target, while `date(link)` reads the target. Two advisory stderr
  notices are retained. Handoffs: [query
  core](./tickets/29-query-core-and-plan.md), [temporal
  boundary](./tickets/30-temporal-boundary-and-dialects.md) (natural language
  grammar, `DateConfig`), [execution
  context](./tickets/21-ambient-environment-and-execution-context.md), [schema
  typing](./tickets/20-schema-note-typing-and-validation.md), [index
  model](./tickets/24-index-read-model-and-query-execution.md).
- [Does the schema subsystem validate and type note data, and where does that
  capability live?](./tickets/20-schema-note-typing-and-validation.md): advisory,
  on-demand check. No parse-time typing, no read-path gating, and schema never
  enters the index or fingerprint. `schema` owns the pure, span-free rule over
  resolved effective fields. The runtime value type sits below `schema` and
  `note` (placement to 35). Gating is a host policy over stable violation codes
  carrying a layer (`class` or `global`). Layering principle: cli, lsp, and mcp
  are thin hosts of core. Core app layer composes domain modules with plain data
  and no one-implementor traits. `FileClassExpander` and its crate-root impl are
  deleted for a plain class hierarchy. Multiple classes resolve
  order-independently. Differing declarations are reported once and left
  unchecked; ancestors are reduced away. Multiple `extends` parents are kept.
  `global` becomes the lowest-precedence layer for every note. Class binding by
  tag and path (class-owned `[binding]`) supplies classes to notes without an
  explicit class. This expands at query time so the index stays schema-free.
  `required` is kept. `step` is checked. `date.format` is a hint until 30.
  `origin`, `description`, and `parent_order` are added. Template check is a
  post-render advisory use case. No design depends on harness hooks. The
  portable guarantee is detection and feedback through tiered channels (lint
  command, git, read notice, LSP). Prevention operates only by placement
  (isolated copy or inbox, outside destination). Prevention also applies where
  MCP tools own every write, with host-run guards over the stateless 2026-07-28
  protocol. `traces check` takes paths and splits schema errors from violations.
  Delta rule applies. A class-set change prompts the user. Date-shaped text: no
  override, no quote convention. Body-section schemas form a separate ticket.
  Handoffs: [query core](./tickets/29-query-core-and-plan.md), [note document
  model](./tickets/23-note-document-model.md), [temporal
  boundary](./tickets/30-temporal-boundary-and-dialects.md), [template
  boundary](./tickets/31-template-engine-boundary.md),
  [diagnostics](./tickets/34-error-and-diagnostic-architecture.md), [crate
  topology](./tickets/35-crate-topology-and-public-surface.md), [schema
  internals](./tickets/37-schema-internals-simplification.md), [body
  sections](./tickets/38-body-section-schemas.md).
- [What is the explicit execution context, and what ambient state is
  eliminated?](./tickets/21-ambient-environment-and-execution-context.md):
  adapters snapshot OS inputs at workspace opening. Core workspaces own
  independent policy/config generations, rechecking local trust at each request
  admission. One frame per query/render/request pins clock, week rule, and lazy
  zone resolution. Lazy results memoize errors. A civil `CalendarPeriod` (start
  and `CalendarUnit`) supplies filename-only `file.date`, which never falls back
  to `file.cdate`. Creation fields never fall back to mtime. Whole-period
  comparisons use the instant's local civil date. Period identity and sorting
  remain distinct. Authored defaults work unattended; missing answers fail.
  Multi-root construction is supported without a registry. Same-root index
  writer coordination stays with tickets 24/25/32/33. Handoffs:
  [config](./tickets/22-config-ownership-and-lifecycle.md), [read
  model](./tickets/24-index-read-model-and-query-execution.md),
  [freshness](./tickets/25-index-freshness-and-invalidation.md),
  [query](./tickets/29-query-core-and-plan.md),
  [temporal](./tickets/30-temporal-boundary-and-dialects.md),
  [templates](./tickets/31-template-engine-boundary.md),
  [paths](./tickets/32-path-and-capability-model.md),
  [host](./tickets/33-workspace-host-and-composition.md),
  [errors](./tickets/34-error-and-diagnostic-architecture.md),
  [topology](./tickets/35-crate-topology-and-public-surface.md),
  [reconciliation](./tickets/36-reconcile-decisions-and-audit-coverage.md).
- [Who owns config-derived types, trust/tracking state, and the config
  lifecycle?](./tickets/22-config-ownership-and-lifecycle.md): the root types
  `task`, `tag`, and `field` stay as shared vocabulary. `note` owns its parser
  input, so `note` no longer imports `config`. `ConfigDigests` is deleted.
  `index` owns `IndexPolicy` as the only source of the fingerprint. One
  exhaustive projection builds it from `Config`. Ticket 25 keeps content and
  granularity. Two trust and tracker stores remain. `ConfigService` is the only
  writer. Root-only grants and `MissingBaseline` are removed. The `ConfigFile`
  typestate retains a store-level trust check. Adapters build `HostInputs`.
  `ConfigService` owns its locator. A relative path variable is an error. `init`
  is a core use case, trusting only a workspace that it created. `Config`
  carries a stamp. `ConfigService::admit` is the admission primitive. Core holds
  no workspace object (ticket 33).
- [What is the note document model: spans, facts, items, multi-value
  metadata?](./tickets/23-note-document-model.md): Persist one facts type,
  `Note`, with no byte span, footnote or callout. `Note` is an assembled view of
  independent facets: meta, headings, links and items. Add `NoteDoc`: a flat set
  of ranges plus a line index, built by a separate scan from bytes in hand and
  never persisted. Both builders call one rules module. The host owns the text
  and the version. A stored position never drives an edit. A task is a kind of
  list item. It stores the status symbol and kind, not the name. Keep the stored
  note-level tags and inline fields. Two maps and one note-owned effective
  accessor. Several values form a list. Ticket 29 reserves a membership IR name;
  ticket 30 chooses its frontend. External URLs leave the stored links. The math
  pass runs only for a heading with `$`. Notices return beside the `Note`.
  Handoffs: [read model](./tickets/24-index-read-model-and-query-execution.md),
  [freshness](./tickets/25-index-freshness-and-invalidation.md),
  [query](./tickets/29-query-core-and-plan.md),
  [template](./tickets/31-template-engine-boundary.md),
  [host](./tickets/33-workspace-host-and-composition.md),
  [errors](./tickets/34-error-and-diagnostic-architecture.md),
  [topology](./tickets/35-crate-topology-and-public-surface.md), [live
  buffer](./tickets/28-live-buffer-and-persisted-index-consistency.md),
  [schema](./tickets/37-schema-internals-simplification.md), [body
  sections](./tickets/38-body-section-schemas.md).
- [What is the index read model, and is there one query execution path or
  two?](./tickets/24-index-read-model-and-query-execution.md): one query plan
  over a facet store and immutable host generations. Cold queries load only
  selected entries. `WorkspaceIndex` stays total. The index owns an
  engine-neutral port, with redb as the first Rust-native adapter. Store
  snapshots and writer-transaction base checks prevent mixed generations.
  `lists` keeps tasks; `tasks` duplicates them in one atomic write. Note-level
  scalar range keys and task date/status keys need semantic proof and end-to-end
  measurement. Sorts stay in the query plan. An unusable derived cache falls
  back to a trusted fresh parse for read queries, while `traces index` fails
  closed. Ticket 25 owns freshness and crash recovery. Tickets 29, 32, 33, and
  34 own rows, paths, writer admission, and notices.
- [Does the landed index freshness model
  stand?](./tickets/25-index-freshness-and-invalidation.md): config drift
  detection triggers a full rebuild. Store identity uses an engine tag, format
  epoch, canonical root, extractor fingerprint and policy fingerprint
  (`IndexPolicy::fingerprint()`). Ticket 32 removes the platform family. A
  higher epoch triggers a read fallback to fresh parsing. Crash recovery is a
  no-op refresh of uncommitted files. Ticket 26 (journal measurement) is
  decoupled. Content comparison detects edits when size and mtime match; a file
  row stores a racy bit. ADR-0009 text and the glossary fingerprint definition
  are fallible and partly stale. Handoffs: [live
  buffer](./tickets/28-live-buffer-and-persisted-index-consistency.md), [query
  core](./tickets/29-query-core-and-plan.md),
  [host](./tickets/33-workspace-host-and-composition.md),
  [diagnostics](./tickets/34-error-and-diagnostic-architecture.md). Ticket 32
  removes the platform family from the store identity.
- [What does a durable index repair journal cost and
  save?](./tickets/26-measure-index-recovery-journal.md): cost screen measured,
  no journal chosen. Against the loose saved-work upper bound no candidate
  rejects. At 50,000 notes the external facts journal costs 76 ms per command
  against a 1,332.9 ms bound for rebuilds. The bound counts the persist that a
  replay still pays, so this is not proof that a journal saves. The in-store
  journal table costs more than the external file at every measured size (477 ms
  added per rebuild). Break-even rates for edits are provisional in this screen.
  Ticket 27 later measures them for the prototype journal. No-change commands
  never pass. A kill before the last rebuild sync leaves an empty store in the
  sample of 9 of 15 stop points. The next open costs 17 to 37 ms. The claims of
  85 percent more write time and 2 times size for a facet layout stay untested.
  The screen split rows round-robin, not the decided layout. The `None` versus
  `Immediate` choice stays with ticket 36. Handoff: [replay
  prototype](./tickets/27-index-replay-prototype-and-fault-tests.md).
- [Does the index replay prototype survive fault tests, and what does recovery
  cost?](./tickets/27-index-replay-prototype-and-fault-tests.md): the real-layout
  probe passes 63 of 63 macOS release-profile cases. The Linux container run
  passes 62 of 63 cases (one ignored by design) against `.traces/index.redb`.
  The same-incarnation, same-revision fork exposes a missing content check. A
  digest rejects that fork in the probe; ticket 25 has not adopted that
  safeguard. The probe also covers its modeled identity mutations, signal stops,
  and hostile-body rejection.

  The measurements do not establish a winning production policy. The corrected
  Linux protocol uses native redb durability, 20 runs per case and an A-B-A
  order. It puts the journal surcharge inside the noise band at 5k and 50k
  notes. Replay saves about 20 percent against parse fallback at 5k. A colder
  second session does not reproduce the reported 50k saving. The faster
  50,000-note case labeled read-only actually runs writable recovery. The
  reported 60-times comparison uses the historical 53.3 ms row-copy bound, not a
  recovery-latency budget.

  The dedicated `ENOSPC` probe reports a catchable `StorageFull` error at the
  failing commit. Acknowledged `Durability::None` rows vanish on reopen at that
  failure boundary. `Immediate` rows survive, and an orderly close loses
  nothing. This result stays an adoption blocker for ticket 36; it does not
  establish a general redb failure rule.

  Ticket 27 records a completed investigation, not complete adoption proof.
  [Ticket 36](./tickets/36-reconcile-decisions-and-audit-coverage.md) owns
  adoption; ticket 33 owns the host freshness decision. The probe source is in
  `.scratch/arch-design/research/27-probe/replay/`. The production `test-utils`
  seams lived only on the removed scratch branch, so a future run needs them
  again; ticket 35 decides their durable version. The linked ticket and research
  asset distinguish the tested behavior from the remaining gates.
- [How should open editor buffers relate to the persisted
  index?](./tickets/28-live-buffer-and-persisted-index-consistency.md): every
  host query sees open-buffer content. The CLI sees the saved store only. This
  divergence is a new documented surface. An open buffer feeds a derived
  in-memory generation that is never persisted. Each derivation reapplies all
  current buffers to the validated base, never to a previous derived snapshot. A
  private immutable resolution context uses the exact base snapshot and the
  effective path set as its key. That set includes admitted overlay paths and
  ghosts. The context holds the effective resolver and base-note edges under it.
  A base publish, replay or effective path-set change invalidates the context.
  Closing a base path removes its replacement without a full re-resolve. The
  original prototype measured 0.148 ms for a content patch and 113.8 ms for a
  full re-resolve at 50,000 notes. These timings do not prove the amended
  lifecycle. Ordered LSP events update text before bounded snapshot parse work.
  Keep one running job and one latest pending snapshot, with session/version
  checks. Select a position generation before pinning it; otherwise return
  `Stale`. A derived generation adds a process-local monotonic `derived_id` to
  the base pair. A retained closed snapshot has a proof time. An eligible scan
  validates and installs the base atomically with its removal. Failed scans
  release nothing. Ticket 33 wires these rules and chooses the numeric staleness
  bound.
- [What is the query core: grammar, IR/plan, rows, output
  formatting?](./tickets/29-query-core-and-plan.md): both grammars lower to one
  predicate IR with spans and a typed builder. Pushdown results are Exact,
  Inexact or Unsupported, and the residual filter always runs. The first
  implementation ships range keys for unquoted numeric, temporal and bool
  literals with And only. Measured whole-process saving is 9 ms at 5,000 notes
  and 65 ms at 50,000 notes. `group_by` becomes a grouped result with one key,
  one hash-group path and outer-list fan-out. Canonical recursive keys cover
  existing value kinds, including period identity, nested lists and objects.
  Scoped mismatch notices remain exact regardless of physical optimization.
  Ticket 29 reserves membership semantics; ticket 30 chooses its frontend.
  Rendering uses per-group widths. Ticket 35 chooses the output-module path.
  Task display depth uses active preceding ancestors without changing explicit
  sort order. This is an acknowledged frozen-stdout defect repair. Printed group
  labels escape terminal controls but are not typed serialization. Tickets 30,
  31, 33, 34 and 35 take the handoffs.
- [What owns root confinement and path
  identity?](./tickets/32-path-and-capability-model.md): `ProjectRoot` owns
  confinement I/O. `RelativePath` is a pure UTF-8 string with `/` separators.
  `ProjectRoot` owns native conversion and component validation, with typed
  errors for native-unrepresentable names. No public zero-cost path view
  remains. Canonical path values and journal facts use UTF-8 `/` text. The store
  adapter owns NUL-encoded database lookup keys. A new format epoch retains the
  canonical root and removes the platform family. The sort key replaces `/` with
  byte 0x00, so output order stays unchanged. A path value keeps the spelling
  that the file system lists. A lazy fold map answers queries in another
  spelling. The scan skips non-UTF-8 names with a notice. Metadata exclusion
  uses filesystem identity and subtree pruning, not the query Comparison Key.
  Other ignored names keep exact case. A strictly in-root `.traces` directory
  link remains permitted. External or unverifiable targets fail. Ticket 33 wires
  finding F11. Root relocation rebuilds recognized derived state without
  deleting user files. The old `mv` replay result remains prototype evidence,
  not the production rule. The accepted TOCTOU window includes final-component
  note reads. Inspection has a confined default and a separately named raw-path
  test. `Config::output_dir` keeps its named output exception. Local trust and
  global config obey ticket 22. `DryRun` uses the writer rule with that
  exception.

- [Should schemas also constrain note body sections, and how?](./tickets/38-body-section-schemas.md#answer):
  Schemas check heading counts, order, and nesting. The check uses facts from
  a fresh parse of the source revision. It is advisory and changes neither the
  index format nor the frontmatter write gate. Ticket 37 takes rule composition
  and the TOML shape. Ticket 34 takes diagnostic codes and the envelope.

- [Temporal boundary and dialects](./tickets/30-temporal-boundary-and-dialects.md#answer):
  The `temporal` module owns temporal types, calendar arithmetic, week rules,
  zone resolution, and date parsing. The `config` module parses `[date]` and
  supplies a validated `TemporalPolicy`. Each query, render, or request uses
  one `TemporalFrame` with a clock sample and a zone cell. Moment compatibility
  stays in the template adapter.

- [What is the template engine boundary with query, schema, temporal, and the host?](./tickets/31-template-engine-boundary.md#answer):
  The engine is an adapter layer. Typed wrappers carry dates, durations, and
  links. One `RenderInputs` record and one `Environment` for each render carry
  every dependency. A wrapper that cannot return an error records it in an
  error sink, so the render fails closed. A comparison of a wrapper with a
  string is false, and a change-table row states the rule. The render, plan,
  check, write sequence uses one resolved path. Tickets 33, 34, 35, 36, and 37
  take the handoffs. Typed methods give a fail-closed spelling for a string
  literal.

  The composition root loads schemas eagerly once per service. A render never
  loads schemas. Do not add a compiled-template cache. Keep a regex cache of
  64 entries per render. Use the pattern and flags as the key. Limit the size
  of each pattern.

- [What is the workspace host, and what is the CLI allowed to own?](./tickets/33-workspace-host-and-composition.md#answer):
  A headless `WorkspaceHost` composes the services, and the cold CLI builds one
  per process. A `HostRuntime` adds the overlay, one owner thread, workers, and
  the watcher for the LSP. The host opens the store for each persist and
  revalidates only changed paths. A closed stdout never changes the exit code
  of the command outcome. Violations keep exit code 1. Tickets 34, 35, 36, and
  39 take the handoffs.

- [How does Traces version and release the codebase?](./tickets/39-codebase-versioning-and-release.md#answer):
  A release is an annotated tag `vMAJOR.MINOR.PATCH`, and the first one ends
  pre-release. One manifest key holds the version. The task `release:check`
  fails when the version is not newer than the newest tag, and it fails closed
  without history. `git-cliff` writes the release notes. The install line uses
  a Git tag with `--locked`. Tickets 25, 35, and 36 take the handoffs.

- [Who owns diagnostics, and what do library errors carry?](./tickets/34-error-and-diagnostic-architecture.md#answer):
  Libraries own diagnostics in one presentation-free envelope. A `Diagnose`
  trait on each error enum returns it. `DiagnosticSpan` embeds `ByteSpan` from
  `position`. The CLI keeps `miette`, stderr layout, and exit. Exit 2 covers a
  usage error and a broken schema. Codes are dotted, and `traces check` gains
  `--format json`. Tickets 33, 35, 36, and 37 take the handoffs.

- [Single crate or workspace, and what is the public surface?](./tickets/35-crate-topology-and-public-surface.md#answer):
  A workspace of three crates: `traces-core`, `traces-cli`, and
  `traces-test-support`. The CLI package builds the binary `traces`. The
  test-support crate is a leaf. One `internals` feature gives benches and fuzz
  targets a capped surface. `unreachable_pub` and two small snapshots replace
  the 8,602 baseline lines. A `ChangeSource` port keeps the watcher out of core.
  Tickets 25, 33, 36, 37, and 39 take the handoffs.

- [Do the resolved decisions cohere, and has every subsystem been scrutinised?](./tickets/36-reconcile-decisions-and-audit-coverage.md#answer):
  The audit fixes the value and module boundaries and orders the refactor.
  `Durability::None` stays provisional. The LSP restart test gates index replay.
  File-operation recovery gates multi-note MCP writes. The handoff includes
  tickets 38 and 39. Final specification sign-off follows ticket 37.

- [Schema internals](./tickets/37-schema-internals-simplification.md#answer):
  One construction entry point returns a complete schema bundle or broken
  schema diagnostics. Each request uses the snapshot that the host selects at
  admission. Note checks and class queries use the same binding rules. The
  last matching path rule wins. Keep the schema format and storage layout for
  the first change.

  A failed reload blocks new checks. An older result cannot override a newer
  result. Measure descendant storage separately from direct edges before
  changing the layout.

- [Final review](./research/final-review/README.md): the human signed off on
  the ticket edits and the gate list. The map is ready for `to-spec`. The
  review resolved the 60 audited blockers and the conflicts A1 to A9. It lists
  12 implementation gates in `handoff.md`. Wait bound, LSP restart target and
  collation limit stay empty until a first measurement.

## Not yet specified

- **Note parser internals**: graduated. [Ticket
  23](./tickets/23-note-document-model.md) decides status interning, the second
  pass, the footprint, and footnote, callout and slug modelling. Only the
  measurements it lists remain.
- **Index internals**: graduated to [the index read model
  decision](./tickets/24-index-read-model-and-query-execution.md). Exact key
  encoding, task-heavy and real-vault measurements, and cross-platform locking
  remain evidence gates.
- **Output formats** (`--format json|csv`) remain open. Ticket 29 moves
  rendering to an output module; ticket 35 chooses its path.
- **Async dialog bridging** for a long-lived host remains open. The
  forward-consumer and workspace-host decisions constrain it.
- **Persistence portability** (cache across OSes): graduated to [the path model
  decision](./tickets/32-path-and-capability-model.md). The store form is
  portable. The canonical root, not the platform family, scopes a store.
- **Agent workflows around the check** (validated CLI write commands, isolated
  session or inbox with a gated merge, per-folder instruction snippets): product
  features outside the destination. Only their pressure on core (a change-set
  check with a base and destination path) is recorded in [ticket
  20](./tickets/20-schema-note-typing-and-validation.md) and [ticket
  33](./tickets/33-workspace-host-and-composition.md).

## Out of scope

- Tactical defects and mechanical cleanups surfaced by the survey
  (`cmp_document_order` tie-break, EPIPE panic, dependency pruning, glossary
  drift, ADR renumbering, config default asymmetry, etc.): recorded in
  [findings-ledger.md](./findings-ledger.md) for ordinary issues. They do not
  need an architectural decision. Anything that proves to depend on a map
  decision is promoted back into its ticket.
- Implementing the redesign, migrating code, or writing the specification itself
  (the specification is the hand-off from this map).
- New product features (LSP server, MCP server, note write-back, output formats)
  as deliverables. They enter the map only as design-pressure scenarios.
