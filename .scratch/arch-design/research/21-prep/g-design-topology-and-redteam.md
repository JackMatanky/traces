# Topology and red-team menu for the execution-input decision

[V] Evidence notation: `[V]` means the cited current source, question, or
research excerpt establishes the claim; `[H]` is an inference to test; `[P]` is
a design option, not a decision. Code sketches are
*proposed changed interfaces*, not a claim that they compile against today's
tree. This file answers only the cross-cutting half of
[What is the explicit execution context, and what ambient state is eliminated?](../../tickets/21-ambient-environment-and-execution-context.md);
it does not choose directory precedence, zone default, or date grammar. The four
companion evidence files are [code](a-code-inventory.md),
[prior decisions](b-prior-decisions.md), [digest lessons](c-digest-lessons.md),
and [external precedent](d-external-precedent.md); see also
[execution-context precedent](../04-execution-context-precedent.md).

## Summary and independent decisions

- [P] **Leading topology D:** host may aggregate what it needs, but core app use
  cases are functions accepting only their actual inputs; pass a small immutable
  `(instant, resolved zone)` value through evaluation, and constructor-bind
  repeated filesystem policy at its *real* owner where that reduces forwarding.
  This is a shape, not approval of names, a crate split, or default-zone policy.
  [V] It is compatible with the explicit-input rule in
  [schema note typing and validation](../../tickets/20-schema-note-typing-and-validation.md)
  layering paragraph; [H] the difficulty is preserving one snapshot through lazy
  `QuerySet` and Minijinja callback registration, not constructing the two
  values.
- [P] **Strong dissent:** split immutable host/workspace/evaluation inputs (C),
  or constructor-inject into existing services (E), without exporting a
  cross-cutting aggregate. [H] D can become hundreds of low-value forwarding
  edits; C/E may better exploit existing ownership. Keep guarded cwd and
  terminal I/O even in D: they are not automatically errors.
- [V] `cli::run` currently creates `TerminalDialogProvider` and
  `ConfigService::new`; `Commands::run` passes a dialog handle to ten variants
  but only Init and Template use it (`src/cli/mod.rs:181-227`). [V]
  `ConfigService::load` constructs a `ConfigLocator::from_env` per load, while
  store roots are selected in `ConfigService::new`; `trust_subjects` constructs
  its own locator (`src/config/service.rs:43-65,97-100,194-199`). [H] The entry
  point is not a single all-purpose constructor today.
- [V] The zone is read by query AST and template date leaves; query-builder
  transformations execute eagerly in `QueryService::run`/`run_from_store`
  (`src/query/service.rs:101-113,129-169`), but *later* `QuerySet`
  transformations execute once, lazily, on first read
  (`src/query/results.rs:456-490,536-540`). [P] Whichever topology is picked
  must keep its evaluation inputs with *both* execution paths; a borrowed
  `&Snapshot` only during `QueryService::run` cannot bind the deferred path.
- [P] Separate decisions: **T1** who is allowed to acquire OS inputs; **T2**
  whether those inputs cross core as one object, lifetime-split values, or
  smallest views; **T3** whether repeated consumers own policy at construction;
  **T4** where a single evaluation snapshot lives through lazy
  results/callbacks; **T5** how scope refreshes for long-lived hosts; **T6**
  which test and lint guardrails enforce T1; **T7** names and outward
  visibility. None entails a `Clock` trait, MCP session manager, `cap-std`, or a
  new public CLI flag.

## C1. Seven fully specified topologies

[V] Current branching costs used below: `Cli::run` → command → `run_with_config`
→ `ConfigService::load` → `ConfigLocator::from_env` is about seven/eight frames,
but locator/store construction admits two seams; CLI query → refresh → store
service → plan → filter/AST → temporal leaves is roughly 9–11 frames; template
query takes an additional Minijinja callback path
([inventory](a-code-inventory.md) §4; `src/cli/mod.rs:335-365,470-488`;
`src/query/plan.rs:37-57,238-248`;
`src/query/grammar/filter.rs:130-149,213-225,272-297`). [V]
`IndexerService::scan(root)` filters with a global ignore predicate, and the
trust subtree walker separately uses that predicate
(`src/index/service.rs:422-440`; `src/config/discovery.rs:153-175`). Cost
estimates are signatures/seams, not invented precise LOC or timing measurements.

| Option / construction, consumer and real cost | Ticket-20 functions / CLI-core surface | CLI, LSP, MCP and test behavior | Strongest case; disproof attempt |
| --- | --- | --- | --- |
| **A. Keep ambient, tighten guards.** `ConfigService::new()` and `load(&Path)` stay; `IndexerService::from(&Config).scan(root)` and filter AST keep their ambient suppliers. Keep `Cwd` and TLS `ZoneGuard`; add one pinned clock for date helpers without replacing zone/env, if temporal consistency is required. Zero to a handful of signature changes; ~24 direct production zone reads and three template clock reads remain ([inventory](a-code-inventory.md) §2). | [H] Minimal outward `pub`; functions still take explicit business inputs but hide process inputs. Does **not** fully realize ticket 19's no-comparison-zone-read requirement. | [V] CLI process-per-test e2e already isolates child env/cwd (`tests/e2e/support.rs:228-300,352-402`). [H] An LSP could agree on one process-wide zone/env and serialize tests, but cannot independently inject different zones on two Rayon workers; request time is still missing. | [H] Steelman: smallest compatible change for a short-lived, one-user CLI; Jiff caches system lookup, so no proven syscall bottleneck ([precedent](../04-execution-context-precedent.md) §1). Falsifier: simultaneous workspaces with different homes/policies or reproducible cross-midnight query requires inputs that guards cannot represent. |
| **B. One universal `ExecutionContext` per host/request.** Host builds `{config_home, state_home, ceilings, ignored, root, config, now, zone, dialog?, …}`; every use case, service constructor, filter/sort/renderer accepts `&ctx` or owns `Arc<ctx>` for deferred work. Blind implementation touches 20+ signatures across paths; construction per request either reloads stores or mixes old and new values ([inventory](a-code-inventory.md) §4). | [H] A held omnibus app object violates [20](../../tickets/20-schema-note-typing-and-validation.md) layering paragraph; `fn check_note(ctx: &ExecutionContext, …)` is syntactically explicit but semantically a service locator. CLI crate must depend on a `pub` core context including unrelated fields if CLI constructs it. | [H] Test takes a complete fixture; 10 commands carry UI and zone regardless of use. Long-lived immutable process context freezes `today`; mutable fields risk cross-request contamination. | [H] Steelman: one constructor and one reference make deep 9–11-frame plumbing tractable, one snapshot is self-consistent. Falsifier: config/store and evaluation time have different lifetimes, so snapshotting one thing cannot satisfy both without versioned mutable internals. |
| **C. Three immutable lifetimes without omnibus object.** Host inputs (resolved homes, ceilings, ignore policy), workspace inputs (selected root, trusted loaded config and stores), evaluation inputs (resolved zone, sampled instant) are separately built; operation borrows only tiers needed, with owned evaluation data where deferral requires it. Two constructor seams plus evaluation plumbing through query/sort/template. | [H] Allowed *if* app use cases take individual tiers as explicit arguments, not `self.context`; only types actually passed to another crate become `pub`. Does not force three new public structs; each tier may be existing concrete types. | [H] CLI can capture host once per invocation; LSP replace workspace snapshot after config event and sample per request; MCP request selects explicit workspace. Tests construct relevant tier only. | [H] Steelman: lifetimes explain ownership (jj/uv precedent, [research 04](../04-execution-context-precedent.md) §1). Falsifier: `WorkspaceInputs` holding Config, IndexStore, root, trust and schema can itself become a god object and decide [workspace host](../../tickets/33-workspace-host-and-composition.md) prematurely. |
| **D. Smallest-view arguments, aggregation confined to host.** Each core use-case function takes concrete `&Config`, `&Path`, `&IgnorePolicy`, `&EvaluationInputs` only if consumed. Host may own an internal struct for convenience; existing `ConfigService`/`IndexerService` may hold stable repeated policy but *app use cases* do not hold it. Two configuration constructor seams, two walkers, query and template callbacks still need migration. | [V] Direct fit with [20](../../tickets/20-schema-note-typing-and-validation.md) layering paragraph. [P] After CLI split, publish only outward-facing use-case inputs/results; keep host aggregate private to CLI/LSP, domain helpers `pub(crate)` within core. | [H] Low fixture burden and no core-facing dialog parameter for queries; request-snapshot construction is host-specific. Deep forwarding still exists where a leaf actually consumes zone; closures/state or a per-evaluation plan field can limit it. | [H] Steelman: CSDI avoids Cargo-style catch-all ([external precedent](d-external-precedent.md) §5). Falsifier: if every leaf needs the same 5+ values, "smallest" views are duplicated signatures and reconstruction; measure first. |
| **E. Constructor injection.** `ConfigService::new(paths, locator, ignore)`; `IndexerService::new(config, ignore)`; `QueryService::new(class_field, …)` owns stable config/hierarchy; each `run(index,builder,eval)` takes fresh time. Engine registers captured evaluation values in date filters. | [H] Compatible with [20](../../tickets/20-schema-note-typing-and-validation.md) layering paragraph only when services remain domain modules for stable dependencies and app use cases remain functions; a universal `AppService::new(all)` is B renamed. Public constructors can expose broad fields if CLI must call them. | [H] Low forwarding for scan and trust; easy isolated constructors. Hazard: cached `QueryService` may freeze evaluation time or config revision, and Minijinja zero-capture callbacks do not see service fields automatically (`src/template/engine/date.rs:75-109`). | [H] Steelman: today service types already own config-derived fields (`src/index/service.rs:39-59`, `src/query/service.rs:56-76`); reuse ownership. Falsifier: changes at workspace/revision boundary require rebuilding every service; hidden stale state is harder to audit than function args. |
| **F. Ambient scoped override.** `with_context(&ctx, \|run\|()` stores a thread-local or task-local pointer/owned `Arc`; old `FilterExpr::is_matching(row)` and date functions look up current value. Must scope and restore on panic, separately propagate to Rayon tasks and spawned async tasks, and retain scope until deferred `QuerySet` materialization. | [H] No immediate public signature growth but violates meaningful explicit-input principle. Core use cases' behavior changes based on an invisible host frame. | [V] `IndexerService::parse_notes` is `par_iter` (`src/index/service.rs:329-356`); `QuerySet::rows()` may run later (`src/query/results.rs:479-490`). [H] TLS will not follow Rayon workers or task migration; Tokio task-locals require scoped future access, not transfer into arbitrary blocking workers ([external precedent](d-external-precedent.md) §5 item 6). | [H] Steelman: cheap staged retrofit with existing `ZoneGuard` idiom and unchanged callers. Falsifier: context absent/replaced at lazy materialization produces wrong zone or panic; manually wrapping every spawned task negates its low-plumbing claim. |
| **G. Capability-argument closure.** Host runs `evaluate(index, builder, source_sampler)` or supplies `&dyn InputProvider`/`fn() -> Zoned` so leaves request inputs on demand; directory resolution similarly takes an env lookup callback. | [H] Function injection keeps core abstract and could preserve source API, but one-implementor `InputProvider` conflicts with [20](../../tickets/20-schema-note-typing-and-validation.md) layering paragraph; provider method calls at each leaf reintroduce ambient time. | [H] Useful only where repeated, deliberately live sampling is product behavior. A callback cannot retroactively bind source-relative operands or deferred sets, and generic/dyn plumbing expands public surface. | [H] Steelman: tests supply fake suppliers and hosts can reload without reconstructing services. Falsifier: requirement is *one value per evaluation*, not streaming a supplier; replace callback with sampled value at entry and delete machinery. |

[P] B/F/G are deliberate counterfactuals, not recommendations. [V] There are
only three direct runtime project-owned `std::env::var*` expressions
(`src/dirs.rs:193`, `src/env_vars.rs:9,29`), although `dirs` resolves several
named keys through its helper ([inventory](a-code-inventory.md) §1). Moving them
at a narrow acquisition seam is not a justification for passing all of them
through filter arithmetic.

### Representative sketches (signatures checked against current code, not compiled)

[V] Today: `ConfigService::load(&self, cwd: &Path)`, static
`ConfigService::trust_subjects(path,scope)`,
`IndexerService::scan(root: &Path)`,
`QueryService::run(&self,&Arc<WorkspaceIndex>,QueryBuilder) -> QuerySet`,
`run_from_store(&self,&IndexStore,QueryBuilder) -> IndexResult<QuerySet>`;
`ValueExpr::evaluate(&self,&QueryRow) -> Option<NoteFieldValue>`
(`src/config/service.rs:97-99,194-199`; `src/index/service.rs:422-440`;
`src/query/service.rs:104-113,129-169`; `src/query/grammar/filter.rs:272-297`).
[P] The snippets below show changes, not completed Rust implementations:
internal error mapping, sort binding and template query callback propagation are
specified in the accompanying prose. `EvaluationInputs` is a placeholder name,
not an approved type.

```rust
// [P] D: core-facing concrete inputs; CLI host-only aggregate is private.
struct CliAssembly {
    config_service: ConfigService,
    host_policy: IgnorePolicy,
    dialog: Arc<dyn DialogProvider>,
}
struct EvaluationInputs { now: jiff::Timestamp, zone: jiff::tz::TimeZone }
fn run_pages(
    config: &Config,
    store: &IndexStore,
    builder: QueryBuilder,
    inputs: &EvaluationInputs,
) -> IndexResult<QuerySet> {
    let service = QueryService::new(config.schemas().class_field_name());
    // proposed extra argument on the existing run_from_store seam
    service.run_from_store(store, builder, inputs)
}
// Before: ValueExpr::evaluate(&self, row: &QueryRow) -> Option<NoteFieldValue>.
// `inputs` flows to the Call arm only; Field/Literal/Binary arms keep today's
// behaviour except that Binary forwards `inputs` into evaluate_date's zone.
fn evaluate(
    &self,
    row: &QueryRow,
    inputs: &EvaluationInputs,
) -> Option<NoteFieldValue> {
    match self {
        Self::Call { function, args } => {
            let values = args
                .iter()
                .map(|arg| arg.evaluate(row, inputs))
                .collect::<Option<Vec<_>>>()?;
            function.evaluate(&values, &inputs.zone)
        }
        // Field, Literal, and Binary arms: unchanged shape; Binary forwards
        // `inputs` where it already resolved `local_zone()` per evaluation.
    }
}
```

[P] In a real D implementation, the `evaluate` match covers the current four
`ValueExpr` variants (`Field`, `Literal`, `Call`, `Binary`) with no new per-row
allocation for input forwarding; `ArithOp::evaluate_date` receives the same zone
it currently reads from `local_zone()`, and date-dependent operands plus sort
keys are precomputed once when
[query core and plan](../../tickets/29-query-core-and-plan.md) does binding. [V]
`QuerySet::filter` appends a pending transform and `rows()` materializes it on
first read (`src/query/results.rs:536-540,479-490`). [P] A deferred set
therefore owns/clones *only the small resolved evaluation input* alongside its
plan, or obtains an explicit input at materialization; do not bind to an ambient
`with_context` that may have ended. [P]
`DateNamespace::register(self,&mut Environment<'static>)` currently registers
free `date_format`, `is_past`, `is_future` functions
(`src/template/engine/date.rs:75-109`): change registration to per-render
closures or Minijinja render-state attachment, all reading the
*same owned snapshot* also passed to `QueryOps::run`, not separate
callback-local `Timestamp::now()` calls. Which carrier Minijinja favors is
[template engine boundary](../../tickets/31-template-engine-boundary.md)'s
choice.

```rust
// [P] C: distinct construction lifetimes; use-case call still explicit.
struct HostPaths { config_dir: PathBuf, state_dir: PathBuf }
struct WorkspaceSelection { root: PathBuf, ignore: IgnorePolicy }
struct EvaluationInputs { now: jiff::Timestamp, zone: jiff::tz::TimeZone }

/// CLI-only composition: one place reads the process, everything below is
/// explicit values. Body is a sketch of construction order, not a compiled
/// implementation; real dispatch follows today's `Cli::run`/`Commands::run`.
fn cli_entry() -> Result<CommandOutcome, CliError> {
    let paths = resolve_host_paths_from_process(); // the ONLY env-reading site
    let service = ConfigService::with_paths(paths); // replaces new()/at() split
    let root = Cwd::new().map_err(|source| CliError::CurrentDirectory { source })?;
    let config = service
        .load(root.as_ref())
        .map_err(|source| CliError::ConfigLoad {
            cwd: root.as_ref().to_path_buf(),
            source,
        })?;
    // Samples `now` once; a zone resolution failure is an error, not UTC.
    let inputs = evaluation_inputs_for(&config)?;
    let workspace = WorkspaceSelection {
        root: root.as_ref().to_path_buf(),
        ignore: paths.ignore_policy(),
    };
    let _ = (workspace, config, inputs); // handed to the chosen command's use case
    todo!("illustration of construction order; dispatch unchanged")
}

/// Scan gains an immutable policy argument; traversal, error propagation and
/// the project-local `INDEX_FILE` exclusion are today's `scan` unchanged.
fn scan(root: &Path, ignored: &IgnorePolicy) -> IndexResult<Vec<FileMeta>> {
    let index_db = root.join(INDEX_FILE);
    let entries = DirTree::descendants(root)
        .filter(|node| ignored.contains(node.file_name()))
        .walk();
    // ...then today's fallible collection, parallel metadata pass, and sort.
    let _ = (index_db, entries);
    unimplemented!("body identical to IndexerService::scan except policy source")
}
```

[P] The C sketch above shows construction order; its `todo!`/`unimplemented!`
markers are illustrations, never an implementation. In the actual change,
`ConfigService` and `ConfigLocator` must both see the same captured discovery
snapshot; otherwise static `trust_subjects` and the second ignored-directory
walker still escape the boundary (`src/config/service.rs:194-199`;
`src/config/discovery.rs:153-175`). [V] Scan retains Rayon metadata extraction
and sorted output (`src/index/service.rs:422-440`).

```rust
// [P] E: stable policy constructor-injected; transient inputs passed per call.
struct IndexerService {
    root: PathBuf,
    ignored: Arc<IgnorePolicy>,
    // existing tasks, frontmatter, dimensions, fingerprint unchanged
}
impl IndexerService {
    /// Scan keeps today's traversal/error/sort behaviour; the ignore predicate
    /// comes from the service instead of the frozen `IGNORED_DIRS` global.
    fn scan(&self) -> IndexResult<Vec<FileMeta>> {
        let root = &self.root;
        let entries = DirTree::descendants(root)
            .filter(|node| self.ignored.contains(node.file_name()))
            .walk();
        // ...then today's fallible collection, parallel metadata pass, sort.
        let _ = entries;
        unimplemented!("body identical to current scan; policy source changed")
    }
}
// Query stays time-free in the constructor; the snapshot is a call argument so
// a retained service can never freeze `today`.
fn run(
    &self,
    index: &Arc<WorkspaceIndex>,
    builder: QueryBuilder,
    inputs: &EvaluationInputs,
) -> QuerySet {
    // Runs the eager plan with `inputs` and retains a clone of the small
    // snapshot with the QuerySet for deferred transforms (see D sketch).
    unimplemented!("delegates to today's plan.run once inputs are attached")
}
```

[P] The E sketch's `unimplemented!` markers likewise mark seams, not shipped
code. [H] Because this file is research, short illustrative placeholders show
the specific seam without claiming compilability; in the migration, replace
placeholders with existing error paths, never a no-op fallback. [V] The current
`IndexerService::from(&Config)` already owns root, tasks, frontmatter,
dimensions and fingerprint (`src/index/service.rs:39-59`), so adding stable
ignore policy there is a focused change; changing only `scan` misses
`RefreshPlan::collect(&root,&fingerprint)` (`src/index/service.rs:209-230`),
which calls the scanner indirectly. [P] Conversely, put neither `now` nor dialog
on `IndexerService`.

## C2. God-object test with measurable tripwires

[P] Review *every aggregate actually passed into core*, not a private host
struct merely used to build narrow calls. A god object is an interface failure,
not simply a high field count. Tripwires: **(1)** >5 independently owned input
domains/fields or fields from >=2 lifetimes in one *core-facing* object;
**(2)** >=25% of its consumers read <=25% of fields; **(3)** mutation/reload of
one field changes another consumer's observed snapshot in flight; **(4)** a test
of filter arithmetic must mock trust store or dialog, or a trust test must fake
time; **(5)** the object becomes public solely because a thin CLI needs a
constructor, exposing unrelated internal fields; **(6)** one constructor's
change forces >=3 otherwise unrelated subsystems' fixtures to change. [P]
Trigger at any two tripwires, or immediately on mutable cross-request authority
(#3). Thresholds are review heuristics, not Clippy settings; measure consumers
and fixtures after the first migration slice.

| Option | Likely #1 lifetimes/fields | Likely #2/#4 unrelated consumer/test | #3 mutable authority | #5/#6 API churn | Score (0–4 high is bad); how to falsify |
| --- | --- | --- | --- | --- | --- |
| A | 0: no object | 0: hidden ambient, not a god *object* | 1: process state persists silently | 0 | **1**, but hidden supplier risk unscored; prove multi-workspace behavior separately. |
| B | 1 | 1 | 1 if mutable, 0 immutable | 1 | **3–4**; measure whether all use cases truly consume most fields before blessing B. |
| C | 0–1 per tier | 0–1 if workspace bundle grows | 0 if immutable | 0–1 | **0–2**; `WorkspaceInputs` must not absorb host I/O and temporal input. |
| D | 0 (private host aggregate exempt) | 0 | 0 | 0 | **0** on object risk; extra forwarding cost is a different metric. |
| E | 0–1 per service | 0–1 | 1 if config/time retained across reload | 0–1 | **0–3** depending on service breadth/rebuild; inspect fields after implementation. |
| F | 0 nominal, hidden ambient slot | 0 nominal | 1 (scope and worker inheritance) | 0 | **1** on object risk, severe implicit-authority risk. |
| G | 1 if provider has many getters | 1 | 1 on live supplier | 1 | **1–4**; test if provider is a disguised universal context. |

[V] Failure precedent is Cargo's `GlobalContext` (~2,700 lines,
shell/env/home/cwd/caches/time together) and uv-preview's `OnceLock`/test mutex
rather than "all structs are evil"
([precedent](../04-execution-context-precedent.md) §1/§3). [V] Traces's likely
gravity: CLI currently forwards provider through eight arms that ignore it;
`ConfigService::new` and `at` set stores independently of
`ConfigLocator::from_env`; `TemplateEngine::new` composes schema/index/query/UI
and free date callbacks (`src/cli/mod.rs:181-208`;
`src/config/service.rs:43-65,97-99`; `src/template/engine.rs:109-165`). [H] A
context that also swallows `DialogProvider`, query results, trust authority or
filesystem capability would meet tripwires even if named `Workspace`.

## C3. Neighbour interaction and handoff contract

[V] Questions have been read, not answered here. Titles below link directly to
their owners. [P] Codes in the second table: **R** leaves the decision to owner
via explicit value; **P** prematurely fixes it; **H** hides the decision in
ambient state. Option labels A–G match the comparison above. These are
dependency *implications*, not claims the ticket has decided them.

| Neighbour and actual question | Minimal contract from 21; boundary deliberately left open |
| --- | --- |
| [Who owns config-derived types, trust/tracking state, and the config lifecycle?](../../tickets/22-config-ownership-and-lifecycle.md) | [V] It owns loader/trust ordering, fingerprints and state lifecycle (question body). [P] 21 identifies explicit homes, ceilings and ignore policy as captured host inputs and their discovery transaction; 22 chooses loader interfaces, reload/trust revalidation and whether/where zone preference belongs in config. |
| [What belongs inside temporal, and where do format dialects and calendar helpers live?](../../tickets/30-temporal-boundary-and-dialects.md) | [V] It owns `DateConfig`, grammar, format dialect and civil shape (question body, ticket-19 inputs). [P] 21 decides sampling unit, resolved-zone/default/error rule and ownership of `now` input; 27 chooses parsing, DST boundary operations and format location. |
| [What is the query core: grammar, IR/plan, rows, output formatting?](../../tickets/29-query-core-and-plan.md) | [V] It owns plan and lazy result design, and ticket 19 requires explicit sort context (question body). [P] 21 guarantees one evaluation value reaches both eager builder plan and deferred `QuerySet` transforms; 26 chooses binding/rebind/invalidation, IR and sort implementation. |
| [What is the template engine boundary with query, schema, temporal, and the host?](../../tickets/31-template-engine-boundary.md) | [V] Query and date helpers must share now/today (ticket-19 input). [P] 21 requires one value per render including nested query; 28 chooses Minijinja extension vs captured closure and schema-loading/render policies. |
| [What owns root confinement and path identity?](../../tickets/32-path-and-capability-model.md) | [V] It owns root-confined path and TOCTOU choice (question body). [P] 21 passes selected root explicitly, not as authority; 29 chooses whether to validate path, own a Dir capability, or retain boundary-only checks. |
| [What is the workspace host, and what is the CLI allowed to own?](../../tickets/33-workspace-host-and-composition.md) | [V] It owns composition and service lifetime, CLI-first split pressure and protocol hosts (question body and schema-typing inputs). [P] 21 pins *input acquisition/lifetime*, not `WorkspaceHost` type or command dispatch; 30 builds the actual host. |
| [Who owns diagnostics, and what do library errors carry?](../../tickets/34-error-and-diagnostic-architecture.md) | [V] It owns error envelope, severity and CLI rendering (question body). [P] 21 says whether unavailable/configured zone and home discovery fail or default; 31 defines typed errors/codes/presentation, without hiding the cause as UTC. |
| [Single crate or workspace, and what is the public surface?](../../tickets/35-crate-topology-and-public-surface.md) | [V] CLI-first split is a candidate and `pub` is justified only outward-facing (steer, visibility rule). [P] 21 identifies concrete data crossing host→core; 32 owns crate placement, baseline change and outward re-exports. |
| [How should open editor buffers relate to the persisted index?](../../tickets/28-live-buffer-and-persisted-index-consistency.md) | [V] It owns buffer/persisted-index source selection (question body). [P] 21 defines a request-time evaluation input distinct from persistent index identity; 34 picks overlay and refresh triggers, including whether a date-dependent diagnostic re-runs after midnight. |

| Option | What it pre-decides for neighbours; how to leave each free |
| --- | --- |
| A | **22/30 H:** config dirs frozen at first access; **27/26/28 H:** current zone picked inside leaves; **29 H:** cwd tacitly selects root. **31 H:** zone failure emerges at leaf. **32 R:** no new public types; **34 H:** request may see process-start config and stale bound relative dates. [P] Keep A only with an explicit exceptions contract for host scope, evaluation snapshot and host root; those exceptions turn it into a hybrid, not truly unchanged A. |
| B | **22 P:** fields pin config/store representation; **27 P:** zone and default tend to become fields; **26/28 P:** plan/render signatures tied to universal type; **29 P:** `root` risks becoming authority; **30 P:** host composition chosen here; **31 P:** global constructor errors entangled; **32 P:** oversized public surface; **34 P:** lifetime of one object governs buffers. [P] To leave owners free expose narrow projections; this effectively becomes C/D. |
| C | **22 R:** host discovery and workspace refresh distinct; **27 R:** only resolved eval input contracted; **26/28 R:** own carrier/binding; **29 R:** root is passive; **30 R:** choose host assembly; **31 R:** own diagnostics; **32 R:** publish only crossing tier values; **34 R:** new eval per request independent of index. [H] Unless workspace tier embeds loaded schema, stores and commands, it does not pre-decide 22/30. |
| D | **22 R:** locator/ignore data supplied, loader free; **27 R:** narrow temporal input; **26/28 R:** own propagation/binding; **29 R:** path argument not capability; **30 R:** private assembly not prescribed; **31 R:** errors returned, owner chooses envelope; **32 R:** smallest exported input types; **34 R:** explicit buffer and evaluation request args. [H] If host-only assembly starts providing `&dyn Everything` into core, D collapses into B/G. |
| E | **22 P/R:** constructor may freeze config for service lifetime (leave reload by replacing service); **27 R:** per-call eval input; **26/28 P/R:** services/callbacks own some policy, but IR/render carrier still owner; **29 R:** root only path; **30 P:** service lifetimes constrained by construction; **31 R:** errors remain typed; **32 P:** outward constructors may expose internals; **34 R/P:** buffer args free, but stale retained service possible. [P] Keep constructors small and recreate on workspace revision. |
| F | **22/27/26/28 H:** whichever scoped state happens to be active governs outcomes; **29 H:** ambient current root masquerades as authority; **30 P:** scope placement in host; **31 H:** missing scope errors leak deep; **32 R:** small surface but invisible dependencies; **34 H:** deferred work after scope loses request identity. [P] Leave neighbours free only by eliminating scoped lookup from core, becoming C/D. |
| G | **22 P/R:** env provider may set reload semantics; **27/26/28 P:** callback timing sets time semantics; **29 P/R:** provider `root()` can become authority; **30 P:** provider owner/lifetime; **31 R:** errors through provider; **32 P:** public trait breadth; **34 H:** live callbacks are not cache invalidation. [P] Restrict supplier to a host acquisition seam; pass sampled values into core, becoming D. |

[P] **Minimum 21 contract to unlock 22/27/30:** (1) identify the finite
project-owned OS acquisition sites and bind config/state roots, ceilings and
ignored names as an atomic *host discovery snapshot* with documented refresh
boundary, preserving trust-before-parse; (2) identify an explicit selected
project root distinct from cwd, without implying security capability; (3) one
resolved zone and sampled instant per query/render evaluation, including lazy
continuation and nested queries, derive `today` from the same pair, sample
afresh on subsequent operations; (4) state whether local-zone failure is
returned rather than silently using Jiff `unknown`; (5) `core` app use cases
remain functions with explicit inputs, public only if actually host-facing; (6)
define ambient exception list (CLI argv, terminal I/O, CLI Cwd acquisition,
metadata timestamps as *data*, immutable tables). [P] Defer policy of
configuration reload to 22, host storage/assembly to 30, zone grammar to 27 and
refresh scheduling to 34.

[P] **Grill 21 as its own question tree, but review its host-discovery and
config-reload boundary together with 22/30 before locking the final spec.** [V]
22 is blocked by 21 and 30 by both
(`../../tickets/22-config-ownership-and-lifecycle.md`,
`../../tickets/33-workspace-host-and-composition.md` headers). [H] A single
bundled 21+22 grilling would ask the user to approve type ownership, trust
pipeline, config fingerprints and host lifecycle together, violating
independent-decision discipline; an isolated 21 that silently assumes
process-start snapshot would fail the triangle. Ask 21 only for who captures,
when values change, and who receives them; immediately hand those to 22/30 for
interface review.

## C4. Sequencing, reversibility and guardrails

[V] **Do not overpromise on the current tree:** naive YAML datetime
classification still resolves local time into an instant during indexing
(`src/note/metadata.rs:56-72`; `src/field.rs:769-782,811-817`;
`src/temporal/datetime.rs:559-570`; `src/index/service.rs:329-356`), and
`FileMeta::derive_day` stores a local-zone-derived day (`src/file.rs:66-98`).
[V]
[Coercion and comparison policy](../../tickets/19-coercion-and-comparison-policy.md)
decides civil naive values and zone only at evaluation *after cutover*, not an
implemented property. [P] 21 can now decide acquisition topology,
fresh-per-evaluation time, bounded ambient exception list, default-zone/error
semantics, test injection and host/CLI ownership. It **cannot** assert that all
index data is zone-independent until ticket 19's persisted paths are migrated or
explicitly retained under a documented zone-aware cache identity. [H] Zone-index
fingerprinting now would encode an obsolete model and force reindex upon zone
changes contrary to ticket 19.

| Reversibility | Example / migration consequence |
| --- | --- |
| [P] Cheap | Private host aggregate and provisional input names; move constructor from CLI to host in 30; preserve existing `Cwd` boundary, narrower `ConfigLocator` constructor; alter `pub(crate)` as needed before a CLI split. |
| [P] Moderate | Thread evaluation value through eager+lazy query and Minijinja callback graph (~9–11-frame path); change constructors for both walkers; replace 98 guard-method uses in 87 tests only as each affected slice lands ([inventory](a-code-inventory.md) §5). Existing zone tests can use direct pinned values rather than a global lock. |
| [P] Expensive/one-way user behavior | Change config/state directory precedence or trust verification order; interpret unknown-zone as UTC instead of an error; make previously zone-shifted cached naive values civil without fresh-index equivalence; publish a giant cross-crate context then make every host rely on it. [V] Compatibility freezes trust-before-parse and fresh-index result equivalence, while index layout and Rust surface are free ([compatibility envelope](../../tickets/16-grilling-compatibility-envelope.md) tiers table). |

[P] Proposed staged migration **after grilling**, not implementation
instructions already approved:

1. [P] Record existing path/env precedence and e2e behavior-change table; retain
   `src/dirs.rs` algorithm (including Mac `~/Library/Application Support` and
   `TRACES_STATE_DIR` override) and trust-before-parse. [V] Replacing resolver
   with `dirs::state_dir` silently loses Mac/Windows state path
   ([external precedent](d-external-precedent.md) §2).
2. [P] Add an explicit resolver from supplied values; host invokes it once per
   chosen acquisition boundary. Supply both `ConfigLocator` discovery and
   tracker/trust stores from that snapshot, including `trust_subjects`;
   eliminate `#[cfg(test)] HOME` substitution only when direct tests can inject
   equivalent paths. Migrate both trust-subtree and index ignore walkers, not
   just one. Keep `Cwd` and terminal probes at CLI adapter initially.
3. [P] Introduce evaluation pair at core-facing call and propagate through eager
   plan, deferred QuerySet, sort-key materialization, template date callbacks
   and nested query rendering; sample instant once, resolve zone once. For the
   *pre-19* index, do not advertise evaluation-only purity; either sequence this
   stage after 19 or explicitly pass zone through index parse/`FileMeta`
   temporarily and remove when civil cache lands.
4. [P] Move CLI-owned query/config/schema composition to core app functions per
   20/30, then split CLI crate only if 32 approves. Preserve output/exit and
   trust order; review every newly `pub` type under the visibility rule, update
   exactly affected `tests/baselines/public-api-default.txt`,
   `public-api-test-utils.txt`, `pub-tokens.txt`, not blindly freeze old
   surface.
5. [P] Replace direct production ambient leaves with one or more guarded
   acquisition seams and tests: two evaluations crossing midnight against the
   same parsed relative expression, two zones in concurrent workspaces, a
   deferred `QuerySet` materialized after host call, one template using
   `date.now` plus nested query, two trust/config homes, and CLI subprocess path
   precedence. Avoid mutating parent env in Rust 2024 tests
   ([external precedent](d-external-precedent.md) §2.7-2.9).
6. [V] `mise run verify` runs `fmt` then `check`, `lint --no-fix`, and `test`;
   `check` runs `check:visibility`/`check:layers` and public-API/token diff
   checks (`mise.toml` check/verify tasks). [P] Run it once after all
   implementation slices land, not during this research or in parallel with
   partial edits. Keep current test-unit, integration and binary e2e layer
   discipline (`mise.toml` `check:layers`).

[P] **Checkable meaning of “eliminated”:** no owned production `std::env::var*`,
`std::env::current_dir`, `TimeZone::try_system`/`system`, `Timestamp::now`
inside core config/index/query/note/temporal/template leaf code. Audited
host/CLI acquisition may call each on documented scope; no `ZoneGuard` required
by production behavior; query comparison and cache construction do not sample
clock/zone; separate concrete tests show two evaluations can differ and one
evaluation cannot. [V] `clippy.toml` *currently* disallows
`std::env::current_dir` and `set_current_dir` (plus unrelated methods), **not**
`Timestamp::now`, `TimeZone::try_system`, or `std::env::var*`;
`src/cli/cwd.rs:27-31,78-82,117-121` explicitly exempts the audited cwd wrapper.
[P] Add exact disallowed-method entries only after leaves are migrated, with
narrowly annotated host acquisition exceptions; add aliases or a small source
check for forms Clippy cannot recognize (import aliases, `Zoned::now`,
`std::env::vars_os`, transitive dependency behavior). [H] Clippy plus a bounded
exceptions audit is harness-independent *at source level*, but cannot prove
temporal snapshot lifetime, third-party system reads, or reload correctness. Its
enforcement depends on the lint being enabled in `mise run lint`/CI, not on this
TOML existing alone. Do not ban test fixture clocks (`src/file.rs:104-135`) by
accident.

## C5. Red-team experiments and dissent

[V] Experiments here are read-only source inspection, CodeGraph exploration and
targeted literal searches;
**no build, tests, lint, formatter, or benchmark was run**. CodeGraph MCP
initially pointed at a different unindexed project even with `projectPath`;
`codegraph status` in this worktree reported 229 files / 7,994 nodes,
`codegraph sync` refreshed 42 changed files, then its CLI
`explore -p /Users/jack/Documents/41_personal/traces` returned current source
for `ConfigService::new`, `ConfigLocator::from_env`, `IndexerService::scan`,
`QueryService::run_from_store`, `ExecutionPlan::apply`, `ValueExpr::evaluate`,
`TemplateEngine::new` and later filter/query callbacks. [V] Exact cited lines
below were independently read where needed. [H] No performance claim follows
from source-call counts.

| Attack on leading D | Cheapest discriminating experiment; read-only result | Remaining uncertainty / flip |
| --- | --- | --- |
| [H] **"Smallest views" are just parameter soup through eleven frames, increasing maintenance vs one reference.** | [V] Source call-path inspection: query wrapper `run_from_store` calls `plan.run(rows)` (`src/query/service.rs:129-169`); `ExecutionPlan::apply` iterates transforms (`src/query/plan.rs:39-57`); filter `is_matching` → `ValueExpr::evaluate` → `QueryFunction::evaluate` (`src/query/grammar/filter.rs:130-149,213-225,272-297,621-652`). But config roots have two constructor seams and ignored names exactly two walking sites (`src/config/service.rs:43-99,194-199`; `src/config/discovery.rs:153-175`; `src/index/service.rs:422-440`). [H] A full codemod delta/compile-time measurement remains unrun. | [P] Spike one query filter plus sort using `&EvaluationInputs`, count changed signatures and allocations. Flip to C or E if narrow inputs repeatedly become 5+ args in many domain leaves. |
| [H] **Snapshot evaporates after app function returns: lazy transformations evaluate under stale/wrong context.** | [V] Contrary to an all-eager assumption, `QueryService::run` immediately runs the builder plan, but `QuerySet::filter` appends a transform; `QuerySet::rows` evaluates `self.plan.clone().run(...)` only when first read (`src/query/service.rs:104-113`; `src/query/results.rs:456-490,536-540`). [V] Template query callback returns a `Value::from_object(self.service.run(...))`, potentially allowing later terminal filters (`src/template/engine/query.rs:195-203`). | [P] Spike two materializations of cloned sets after call return with different snapshots, including nested template query. Flip to C's owned evaluation tier (or explicit `QuerySet::materialize(inputs)`) if D cannot carry owned snapshot without broad interface churn. |
| [H] **"Host only aggregates" cannot be upheld after CLI split: core composition needs one public facade and D leaves duplicated host wiring.** | [V] Current CLI itself does schema conditional load and config/index/query composition (`src/cli/mod.rs:335-365,470-488`), while ticket 20 explicitly puts these use cases in core (`../../tickets/20-schema-note-typing-and-validation.md:66-72`; `../../tickets/33-workspace-host-and-composition.md:45-56`). [V] `check:visibility` compares two public API snapshots and pub tokens (`mise.toml:123-145`), but compatibility says this surface may change with justification (`../../tickets/16-grilling-compatibility-envelope.md:40-47`). | [P] Prototype one CLI command moved to a core function over narrow inputs; measure public signatures and host duplication for LSP. Flip to E/C if two real hosts implement identical multi-step config/schema/index orchestration; do not pre-empt 30 with an omnipotent facade. |

| Attack on keep-as-is A | Cheapest discriminating experiment; read-only result | Remaining uncertainty / flip |
| --- | --- | --- |
| [H] **Frozen config/env cannot vary per workspace in a long-lived host.** | [V] `CONFIG_HOME`, tracked/trusted roots, ceilings and ignored names use `LazyLock` (`src/dirs.rs:85-190`; `src/env_vars.rs:6-45`); `ConfigService::at` overrides stores but `load` still uses `ConfigLocator::from_env` (`src/config/service.rs:54-65,97-100`). [V] Both trust-subtree and index use global ignore predicate (`src/config/discovery.rs:153-175`; `src/index/service.rs:422-440`). | [P] In-process two-root/ceiling fixture without env mutation. A survives if committed LSP explicitly shares one immutable process policy and a separate explicit per-workspace root + temporal pair suffices; otherwise eliminate these globals. |
| [H] **TLS ZoneGuard and leaf now cannot promise a whole evaluation.** | [V] `TimeZone::try_system` is reached via `local_zone()` (`src/temporal/zone.rs:7-20`); targeted search confirms nine direct query filter zone calls, eleven template date zone calls and three template production `Timestamp::now` calls (`src/query/grammar/filter.rs:386-761`; `src/template/engine/date.rs:121-1026`). [V] Rayon note parsing (`src/index/service.rs:329-356`) does not inherit thread-local overrides. [H] These are source counts, not OS syscall counts: Jiff caches system zone ([precedent](../04-execution-context-precedent.md) §1). | [P] Test concurrent zones, `now` vs `today` across midnight and Rayon parse. A survives only if 19 removes indexing-zone dependence, the host promises one process zone, and all date-consuming paths accept a shared pinned eval value; then A is a partial hybrid. |
| [H] **Existing test guards are a cost, but removing them is also a large test migration.** | [V] Inventory counted 98 direct `ZoneGuard` method sites across 87 functions and 29 `CwdGuard::enter`/`same_dir` sites across 29 tests ([inventory](a-code-inventory.md) §5); targeted search found most cwd sites in CLI tests, a single `same_dir` in `src/index/entry.rs:360-361`. [V] CLI unit-cwd guard has explicit Clippy exceptions (`src/cli/cwd.rs:27-31,78-82,117-121`); e2e sandboxes children instead (`tests/e2e/support.rs:228-300`). | [P] Keep `CwdGuard` if it remains only CLI/test plumbing; measure actual collisions before deletion. A wins for CLI alone if the LSP can take explicit root and eval pair while retaining process-global *host* config policy. Do not claim all guards require serial zone tests: current ZoneGuard is TLS, not a process-wide mutex. |

[H] **Thin evidence:** no startup/lookup benchmark shows that explicit zone
saves material CPU; no compiled signature-delta spike for D/C/E; future LSP
root/reload/MCP transport choices remain open; dependency-owned ambient reads
are unmeasured; no actual two-zone parallel host yet; Jiff tzdb reload timing
and unavailability require explicit product choices
([external precedent](d-external-precedent.md) §1/§4). [P] The one assumption
that most flips D is that a real LSP host must retain multiple independently
configured workspaces *and* needs to reuse the same core use cases without
duplicating orchestration. If that proves false and CLI remains effectively
single-root, A plus explicit evaluation time/root could be the cheapest sound
answer. If D's public signature spike fails, C/E is better, not automatically B.

## C6. Names are provisional, not approvals

| Candidate term | Existing claim / safer provisional label |
| --- | --- |
| `Environment` | [V] Template Variable belongs to the render environment (`src/template/GLOSSARY.md:34-38`) and Minijinja uses `Environment` in `src/template/engine.rs:109-165`. [P] Say "host-discovered inputs" or `HostInputs` in discussion; not a generic `Environment` trait. |
| `Context` / `ExecutionContext` | [V] Query owns an *Execution Plan* (`src/query/GLOSSARY.md:30-48`), ticket 20 forbids held app context (`../../tickets/20-schema-note-typing-and-validation.md:66-72`); Cargo `GlobalContext` is precedent, not Traces naming. [P] `EvaluationInputs` for time/zone, never a universal context. |
| `Host` | [V] `WorkspaceHost` is the open subject of [workspace host and composition](../../tickets/33-workspace-host-and-composition.md). [P] Use "host acquisition" for CLI/LSP/MCP role; do not claim a `Host` type yet. |
| `Workspace` | [V] `WorkspaceIndex` already means an immutable indexed data snapshot (`src/index/GLOSSARY.md:10-20`); project root is a different object. [P] `WorkspaceSelection` or `SelectedProject` only as discussion labels, not an index alias. |
| `Root` | [V] *Project Root* is the vault boundary and explicitly not working directory (`src/GLOSSARY.md:8-20`); *Root-Confined Path* is a path guarantee. [P] `selected_project_root: &Path` until ticket 30 decides capability/newtype, never `cwd` renamed. |
| `ConfigLocator`, `DialogProvider`, `Zone` | [V] Already claimed for config discovery (`src/config/GLOSSARY.md:65-72`), interactive seam (`src/dialog/GLOSSARY.md:10-14`), and local-zone semantics (`src/temporal/GLOSSARY.md:44-48`). [P] Revisit stale "process-local" wording after ticket 19/21, but keep these distinct. |

## Open questions requiring a user choice, not more code search

1. [P] Does one server process need simultaneously independent
   *host directory/ignore policies* for different workspaces, or only
   independently selected roots/config and evaluation zones? This changes
   A-vs-D/C and env snapshot scope; LSP is committed but multi-root policy is
   not itself decided
   ([forward consumers](../../tickets/17-grilling-forward-consumers-and-design-pressure.md);
   [prior decisions](b-prior-decisions.md) §3 item 27).
2. [P] If system zone cannot be discovered, should date-bearing operation error
   rather than choose UTC/unknown, and at which host boundary is that reported?
   [V] `TimeZone::system()`'s unknown zero-offset is not explicit UTC
   ([external precedent](d-external-precedent.md) §1.4); current glossary says
   lookup errors propagate (`src/temporal/GLOSSARY.md:44-48`).
3. [P] Should a deliberate host-configuration change be visible to the *next*
   operation automatically, only on workspace reopen/reload, or only on process
   restart? Distinguish OS env, config file, editor setting, system zone/tzdb,
   and clock; they need not share one trigger.
4. [P] Is date-dependent editor output expected to refresh at midnight without
   an edit, or is the next explicit analysis request sufficient? Capturing fresh
   time cannot itself schedule a request ([digest lessons](c-digest-lessons.md)
   §2;
   [live buffer consistency](../../tickets/28-live-buffer-and-persisted-index-consistency.md)).

## Proposed grilling script (frontiers, not one bundled approval)

[P] Follow [grilling](../../../../.agents/skills/grilling/SKILL.md)'s
dependent-frontier rule: ask the whole first independent frontier, wait, then
expose questions contingent on it. The defaults below are leanings with their
best flip facts; the user's choices, not this menu, settle them.

1. **Frontier 1 / acquisition:** Should owned OS env reads be limited to an
   audited host acquisition seam while keeping CLI's `Cwd` and concrete dialog
   adapter? Options A unchanged; B universal constructor; C/D/E boundary
   snapshot; F scoped override; G supplier callback. **Default:** yes,
   D-compatible bounded acquisition. **Flip:** if host policy is deliberately
   process-global for every committed consumer, A with explicit temporal
   exception is cheaper. [V] Present direct reads are only `src/dirs.rs:193` and
   `src/env_vars.rs:9,29`; cwd wrapper is already audited
   (`src/cli/cwd.rs:27-31`).
2. **Frontier 1 / compatibility of scopes:** Should a selected project root be
   an explicit operation input, distinct from cwd and without claiming a
   filesystem capability? Options ambient cwd; explicit `&Path`; root newtype;
   Dir capability (29). **Default:** explicit selected path, defer authority
   model to 29. **Flip:** proof that all consumers only ever use CLI cwd or that
   security demands a Dir handle immediately. [V] The glossary already
   distinguishes project root and working directory (`src/GLOSSARY.md:8-20`).
3. **Frontier 1 / value carrier:** Should core use cases take smallest concrete
   views (D), split lifetime tier objects (C), constructor-owned services with
   transient evaluation args (E), universal B, or retained A? **Default:** D as
   app interface with E for already-existing focused domain-service policy; no
   single held app context. **Flip:** one measured vertical slice requires
   widespread repeated 5+-input forwarding or duplicate host orchestration,
   favor C/E; binding [20](../../tickets/20-schema-note-typing-and-validation.md)
   layering paragraph rules out B as app policy unless consciously revisited.
4. **After acquisition choice / config lifetime:** Should captured homes,
   ceilings and ignore policy be pinned per invocation/workspace opening,
   reloaded per config revision, or rediscovered each operation? **Default:**
   atomic snapshot at host/workspace opening; 22 owns explicit
   replacement/revalidation on change, 30 owns storage. **Flip:** requirement to
   honor an env change without reopening workspace. Trust and tracker homes must
   not change mid-operation ([prior decisions](b-prior-decisions.md) §3 item
   26).
5. **After time/source choice / evaluation ownership:** Should one
   `(instant, resolved zone)` be sampled at query/render entry and retained by
   every deferred result, or per row/callback, or per host lifetime?
   **Default:** one per evaluation, fresh next evaluation, derive `today` from
   that pair. **Flip:** product requirement that one render deliberately shows
   *live ticking* time; then define separate explicit live operation, not
   accidental callback reads. [V] `QuerySet` defers transforms
   (`src/query/results.rs:456-490`).
6. **After zone owner chosen / detection failure:** Choose local zone with
   propagated lookup failure, UTC by default, explicit configured-only, or local
   with explicit fallback and diagnostic. **Default:** local + propagated error
   pending compatibility review; never equate Jiff unknown with UTC. **Flip:**
   specified headless/container behavior must succeed without zoneinfo. Decision
   supplies 27/31 with semantics, not their error enum
   ([external precedent](d-external-precedent.md) §1).
7. **After topology and lifetime / test enforcement:** Should
   `clippy::disallowed_methods` block owned ambient calls outside narrowly
   exempted acquisition modules and a small behavior test suite cover two zones,
   midnight and lazy continuation? Options lint+tests; grep-only; review-only;
   keep guard-only. **Default:** lint+tests; keep audited `CwdGuard` until
   evidence supports removal. **Flip:** a concrete import/alias escape makes
   Clippy unreliable; supplement with simple source check, do not pretend lint
   proves all behaviors. [V] Today's lint blocks cwd but not env/time
   (`clippy.toml` disallowed-methods list).
8. **After 21 contract / handoff:** Review 21's captured-input and refresh
   contracts *against* 22's config loader and 30's host composition before any
   public type or crate split is frozen. Options standalone 21, one bundled
   21+22+30 approval, or 21 independent with joint interface review.
   **Default:** independent 21 plus joint review. **Flip:** 22 reveals a
   trust/config transaction that cannot be expressed with 21's snapshot
   boundary, then reopen that subdecision rather than forcing an omnibus
   context.

[P] Skipped: time/directory internals, build/tests, a compiled migration spike
and any edits outside this research file. [H] Main risk: topology costs are
source-grounded but not yet measured as compilable diffs; pre-19 persisted date
coercion makes an evaluation-only implementation incorrect until cutover.
