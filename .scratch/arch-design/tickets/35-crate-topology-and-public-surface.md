# Single crate or workspace, and what is the public surface?

Type: grilling
Status: resolved
Blocked by: 8, 12, 16, 22, 33, 34

## Question

Decide the crate topology and the visibility story. Make one decision for each
bullet below:

- Choose between one crate and a workspace split along the 10-tier DAG.
- For one crate, decide what replaces the `traces::testing` 47-identifier
  backdoor (45 at charting).
- For one crate, decide what replaces the frozen 1,587-line visibility baseline
  (1,528 at charting). `207cc3fb` edited the baselines.
- For the workspace split, decide which seams are crate-worthy. Judge each seam
  by dependency isolation / API stability / second consumer, not by size.
- Decide the re-homing of the root-level modules
  (task/field/tag/file_tracker/dirs/env_vars/delimiter/file_class_expander).
- Decide the handling of the 686 lines of test fixtures in `lib.rs`.
- Decide the bench/integration/e2e access story.
- Decide the module-per-domain layout and the dependency direction rules.
- Decide the dependency set pruning that follows from earlier decisions
  (speedate, winnow, indextree, noyalib roles, syn dev-dep).

Facts: `survey/cross-cutting.md` (edge table, H1/H3/H6),
`survey/root-primitives.md` H3/H4, `mise.toml` check tasks, `tests/baselines/*`.

Alternatives:

- Remain a single crate with `#[doc(hidden)] pub` internals.
- Use a workspace with `traces-test-support`.
- Use two crates (a library crate plus a CLI crate).
- Keep as is.

Measure the actual crate compile-time structure if this measurement decides the
question. Note it as a prerequisite task if so.

Inputs: all prior boundary decisions, `research/08`, compat envelope (public
Rust API frozen or not).

Rule from the compatibility-envelope ruling: the library surface is Free (sole
consumer). The primary visibility rule reduces visibility whenever possible. The
rule also limits `pub` to outward-facing components.

Widening is not banned. Each `pub` item needs an outward-facing justification.
Each crate boundary's surface needs an outward-facing justification. The default
direction is narrowing.

Evaluate every alternative, including the `#[doc(hidden)] pub` backdoor and the
workspace split, against this rule.

User direction (after the compatibility-envelope ruling): evaluate a workspace
layout, **starting with the CLI as a separate crate**. Treat this layout as the
leading option, not as a conclusion. Evaluate it against keep-as-is and against
the 2-3 crate shape in `research/08` (core / test-support / CLI). This layout
adds these decisions:

- Decide what the CLI crate is allowed to depend on. The minimal core API that
  the CLI needs becomes the first deliberate outward-facing `pub` surface under
  the visibility rule.
- Decide whether `tests/e2e` (already binary-only) needs anything beyond the
  split.
- Decide how `traces::testing` benches and integration tests reach internals
  after the CLI is out. Choose a test-support crate or narrow re-exports.
- Decide the order in which later splits follow, after the CLI boundary is
  proven. Open: the order.

The workspace-host ticket blocks the split in practice, because composition
currently lives in the CLI.

## Inputs from the value model decision

See [ticket 18's Answer](./18-value-model.md). `NoteFieldValue` and `Link` are
`pub` today but externally nearly opaque. No default-feature public function
returns a value. `Note::outlinks()` accessors are `pub(crate)`. Decide their
visibility under the reduce-`pub` rule. The root `Link`'s module name is also
chosen here.

## Inputs from the coercion and comparison decision

See [ticket 19's Answer](./19-coercion-and-comparison-policy.md). Decide the
visibility of the new value-semantics module (loose equality, bracketed order,
sort key). Sorting adds a collation dependency (`icu_collator`). Its binary
size and its presence in the tree are unverified. This counts in the
dependency pruning.

## Inputs from the schema typing decision

See [ticket 20's Answer](./20-schema-note-typing-and-validation.md). The runtime
value type must sit below both `schema` and `note`. Schema literals stay
separate. The class hierarchy type needs an owner. The app layer of core holds
use cases composed from domain modules.

A one-implementor trait in a crate-root glue file fails the orphan rule once the
modules are separate crates. Module-to-module wiring is therefore plain data.
The checker, the violation type and field descriptors are outward-facing for lsp
and mcp consumers.

## Inputs from the IWE research

See [research 12](../research/12-iwe-core-and-hosts-architecture.md). IWE is a
five-crate workspace [V]. It contains `liwe` (zero-I/O domain: graph, model,
parsing, operations, query) and `diwe` (engine: filesystem, loader, watcher,
config, search, `find`, `retrieve`). It also contains three hosts (`iwe` CLI,
`iwes` LSP, `iwec` MCP). Each host depends on both libraries.

This is a data point beyond the 2-3 crate shape of research 8. The app layer is
a separate library crate from the domain crate. Whether that split earns its
cost for Traces versus one core crate (as ticket 20 states it) remains open and
untested here. Each crate
bundles its integration tests into one `tests/main.rs` binary to avoid per-test
link cost [V]. Not examined: how strictly `liwe` limits `pub`.

## Inputs from the execution-context decision

See [ticket 21's Answer](./21-ambient-environment-and-execution-context.md).
CLI, LSP and MCP are thin consumers of an app layer inside core. Only adapters
acquire cwd/env, time, local zone and prompt mode. Keep workspace policy/config
generation and operation-scoped temporal frames distinct. Do not add a public
god-context or a process-global registry merely to prepare for multi-root.

Provide narrow, justified outward APIs for config admission, query execution and
fallible results. If enforcing ambient-free core with Clippy, enumerate exact
disallowed paths rather than wildcard method patterns. Inventory-only scans
cannot establish the dependency boundary.

## Inputs from the freshness decision

See [ticket 25's Answer](./25-index-freshness-and-invalidation.md).

- `build.rs` reads `Cargo.lock` to hash the resolved versions of
  `pulldown-cmark`, `logos`, `noyalib`, `jiff`, `speedate` and `postcard`.
  After a workspace split, the lock file is at the workspace root.
  Decide how `build.rs` finds it.
- The `check:boundaries` mise task confines `pulldown-cmark` to
  `src/note/parser.rs` and `src/note/parser/`. It confines `redb` and `postcard`
  to `src/index/`. It is provisional. Replace it with crate boundaries if this
  ticket splits the crates.
- Remove `META_VERSION` and `META_VERSION_KEY` from `src/index/store.rs`.
  The store identity replaces them.

## Inputs from the note document and index read model decisions

See [ticket 23's Answer](./23-note-document-model.md) and
[ticket 24's Answer](./24-index-read-model-and-query-execution.md).

- Decide the visibility of `Link`, `NoteLink`, `NoteDoc`, the status map and the
  buffer parser. Ticket 23 puts `Link` at the crate root as shared vocabulary.
  `NoteLink` stays in `note`.
- Decide where `NoteDoc` lives. Ticket 23 keeps `Note` as the facts type.
- Decide the visibility of the index and the store port. No engine type crosses
  the port.
- Ticket 24 asks for a domain-level store port with an adapter seam.

## Inputs from the live-buffer, query-core and path decisions

See [ticket 28](./28-live-buffer-and-persisted-index-consistency.md),
[ticket 29](./29-query-core-and-plan.md) and
[ticket 32](./32-path-and-capability-model.md).

- Choose the output-module path and the outward-facing row and
  `GroupedQuerySet` interfaces.
- Choose the visibility of `RelativePath`, `ProjectRoot` and
  `derive(base, current_buffers)`. Keep native path validation in `ProjectRoot`.
- Regenerate path-interface baselines. Remove the obsolete `path_codec`
  re-export at implementation cutover.
- Enforce path order through types, not a `Path::cmp` Clippy entry.
- Choose a durable home for overlay, grouping and path benchmarks.
- Name the EPIPE writer contract once with ticket 33.

## Answer

**Scope:** a workspace of three crates in a flat `crates/` directory. They are
`traces-core`, `traces-cli`, and `traces-test-support`. The package `traces-cli`
builds the binary `traces`. The test-support crate is a leaf and imports no
Traces crate. Core hides its internals behind one `internals` feature. The user
approved option A for all five choices in "Decisions after the stress test".

**Evidence:** a prototype split of a copy of the repository compiled the CLI
against core after one mechanical change. A CLI edit rebuilt in 0.7 s in dev
and 31.9 s in release, and the release binary kept its size. Probes covered
feature unification, workspace lints, a test crate that depends on core, and
`cargo install` from a tag. The notes `.scratch/arch-design/research/35-prep/notes.md` and
the proposal `.scratch/arch-design/research/35-prep/proposed-answer.md` hold the 19 stress
test findings, the conventions table, and the measurements. They are research
files, not repository code.

### Decisions after the stress test

- Topology (option A). Three crates: `traces-core`, `traces-cli`, and
  `traces-test-support`. The LSP and MCP crates are named slots. Nobody creates
  them until those consumers start.
- Surface for benches and fuzz targets (option A). One feature `internals` in
  core exposes a hidden module with a listed set of items. A snapshot caps the
  list, and each item names its consumer. It replaces `testing` and `fuzzing`.
- Visibility baselines (option A). Delete `pub-tokens.txt` and the test-utils
  snapshot. Deny `unreachable_pub` in core. Keep one `cargo public-api` snapshot
  for core and one for `internals`.
- Watcher placement (option A). `HostRuntime` lives in core and takes a
  `ChangeSource` port. The `notify` adapter lives in the first long-lived host
  crate. Core has no `runtime` feature. This changes the wording of ticket 33.
- Dependency actions (option A). Apply the dependency table. Keep `speedate`
  until the benchmark of ticket 30. Accept `icu_collator` with a size gate.

### Corrections to resolved text

The question gave 46 names, 1,550 lines, and 662 lines of fixtures. The code
has 47 names, 1,587 lines, and 686 lines. The `check:boundaries` task that
ticket 25 names never existed. Ticket 39 names the package `traces` in its
install line, and the package is now `traces-cli`. Ticket 33 puts `notify`
behind a feature, and it now sits behind a port. Each of these tickets has a
one-line fix.

### Answers to the question

| Bullet | Answer |
| --- | --- |
| Crate or workspace | A workspace of three crates in a flat `crates/` directory (D1). |
| Replace `traces::testing` | Fixture writers move to `traces-test-support`. Internals move to the `internals` feature (D2). |
| Replace the visibility baseline | See D3. The Cargo graph and `unreachable_pub` enforce the rest. |
| Crate-worthy seams | The CLI and the test-support crate pass. See "Seam judgment". |
| Root-level modules | See "Module homes". |
| Fixtures in `lib.rs` | `src/lib.rs` drops to a module list, docs, and a short `pub use` list. File writers leave for test-support. Service helpers move to `src/test_support.rs` under `cfg(test)`. |
| Bench, integration, e2e access | See "Test and bench access". |
| Layout and direction rules | See "Layout" and "Direction rules". |
| Dependency pruning | See "Dependency set". |

### Layout

```text
Cargo.toml                    virtual workspace, one version key
crates/traces-core/           library, build.rs, tests/, benches/
crates/traces-cli/            package traces-cli, binary traces, e2e + BDD tests
crates/traces-test-support/   leaf fixture writers, publish = false
fuzz/                         separate workspace, uses core + internals
```

- **One version key.** `[workspace.package] version` holds the version. Each
  member sets `version.workspace = true`. Ticket 39 needs one key, and this
  keeps it. The script `release_check.sh` reads that key.
- **Shared tables.** `[workspace.dependencies]` pins each external crate once.
  `[workspace.lints]` holds the lint table once. Members set `lints.workspace =
  true`. `[workspace.package]` also sets `publish = false` and `rust-version`.
- **Names.** The CLI package is `traces-cli`, and its `[[bin]]` table sets the
  binary name `traces`. Names for the future crates are `traces-lsp` and
  `traces-mcp`.
- **Docs.** The README and the LICENSE file sit at the repository root. Ticket
  39 needs both.

### Module homes in `traces-core`

| Module | Role | Notes |
| --- | --- | --- |
| `position`, `lexer`, `delimiter`, `hash` | Foundation | Stay as they are. |
| `diag` | Foundation | New. Ticket 34 envelope, `DisplayLabel`, and the name suggester from `strsim`. |
| `link` | Foundation | New. The root `Link` of ticket 23. `NoteLink` stays in `note`. |
| `temporal`, `tag`, `task` | Vocabulary | Stay as they are. |
| `field` | Vocabulary | Holds the runtime `FieldValue` (ticket 18), the relation module of ticket 19, and the YAML helper from `yaml.rs`. |
| `path` | Vocabulary and I/O | Holds `RelativePath`, `ProjectRoot`, the walker from `dirtree`, and the ignore rule from `env_vars`. |
| `note`, `schema`, `query` | Engines | `note` keeps `NoteLink` and `NoteDoc`. |
| `output` | Engine | New. Markdown grid renderer from `query/format.rs`. Core owns it, because the template engine renders query results. |
| `index` | Engine | Keeps the store port and the redb adapter. |
| `template` | Engine | Adapter layer of ticket 31. |
| `config` | Adapter | Holds `file_tracker` as a private child. Holds the path conventions of `dirs`. |
| `host` | Composition | `WorkspaceHost`. `HostRuntime` takes a `ChangeSource` port (D4). |
| `dialog` | Port | The trait and `PresetDialogProvider`. The terminal provider moves to the CLI. |

- **Deleted.** `file_class_expander` goes, as ticket 20 says. `strsim` and
  `yaml` fold into other modules. The `LazyLock` globals in `dirs` and
  `env_vars` go, as ticket 22 says.
- **Moves to the CLI.** The CLI crate gets argument parsing, `TerminalDialog`,
  `StdoutWriter`, the cwd adapter, the environment reader, and `miette`
  rendering. Ticket 33 owns the use cases that leave the CLI.
- **The EPIPE writer.** `StdoutWriter` lives in the CLI crate. The output module
  in core writes to any `io::Write` and returns the I/O error. Ticket 29 and
  ticket 33 asked for one name, and this is it.

### Direction rules

1. Foundation modules import nothing above them.
2. Vocabulary modules can use foundation modules. `field` can use `temporal`
   for shared runtime values.
3. `note` and `schema` stay independent. `query` can use the note and index
   read contracts. Use plain data to pass schema facts to query, as ticket 20
   says.
4. `index` imports `note`, `path`, and vocabulary. It does not import `config`
   or `query`.
5. `template` may import engines. No engine imports `template`.
6. No domain module imports `config`. The `host` module projects `Config` into
   parser input, `IndexPolicy`, and template settings.
7. No module discovers ambient state (clock, environment, cwd). Only the
   `host` and `dialog` modules, the `path` I/O types, and the authorized
   adapters (the redb index file, select-file reads, the template I/O seam and the `config` state-home adapter) touch the operating
   system. The ambient-free lint covers the rest.
8. The CLI imports only the public API of core.
9. `traces-test-support` imports no Traces crate.

Today three real edges break rules 4 and 6. They are `note` to `config`, `index`
to `config`, and `template` to `config`. Ticket 22 removes the first two. The
`host` projection removes the third [P].

### Seam judgment

| Seam | Isolation | Stability | Second consumer | Verdict |
| --- | --- | --- | --- | --- |
| CLI | `clap`, `clap_complete`, `inquire`, `miette` | The host API | LSP and MCP use core without them | Crate now |
| Test support | None | No Traces dependency | Core tests, CLI tests, benches | Crate now |
| Watcher | `notify` | A port in core | LSP and MCP | Port now. Adapter in the host crate. |
| LSP and MCP | `lsp-server` and MCP types | New | Themselves | Create at start |
| Index | `redb`, `postcard` | Port | Tests and benches | Defer |
| Template | `minijinja` | Adapter | MCP create tools, maybe | Defer |
| Temporal | `jiff`, `winnow`, `speedate` | Stable | All engines | Defer |
| Pure and engine halves | None | None | None found | Reject |

Triggers for a deferred split:

- **Index crate.** A second store adapter exists, or the `internals` list
  exceeds its cap.
- **Template crate.** A consumer needs core without `minijinja`.
- **Runtime crate.** Two long-lived hosts need different runtimes.
- **Any crate.** A measured build cost that a split removes.

### Public surface rule

The first public API of core is what the CLI needs. The CLI today imports 34
names through `use crate::`, and 31 are not public at the crate root [V]. The
host API of ticket 33 should replace most of them [P]. Each `pub` item names a
consumer in its doc comment. A test checks that the doc line exists. Ticket 36
lists the item budget after ticket 33 sets the host API.

Visibility of earlier tickets:

- `Link` is public only if the CLI needs it. `NoteLink` and `NoteDoc` stay
  `pub(crate)` until the LSP starts.
- The store port and `WorkspaceIndex` stay `pub(crate)`. No engine type crosses
  the port.
- `RelativePath` and `ProjectRoot` are public. The CLI needs them.
  `derive(base, current_buffers)` stays `pub(crate)` in `host`.
- Output rows and `GroupedQuerySet` are public through `output` and `query` only
  for the CLI use. The row type has an iterator interface.
- The relation module of ticket 19 is `pub(crate)`.

### Test and bench access

- **Unit tests.** They stay in the source files. They use `traces-test-support`
  as a dev-dependency for file writers. A `cfg(test)` module
  `src/test_support.rs` keeps the helpers that need core types.
- **Integration tests.** `tests/integration` moves to
  `crates/traces-core/tests`. It uses `traces-test-support` and the public host
  API. One `tests/main.rs` binary limits link time, as IWE does.
- **E2E and BDD tests.** `tests/e2e`, `tests/features`, and `tests/support` move
  to `crates/traces-cli/tests`. They need the CLI binary.
- **Benches.** Macro benches move to `crates/traces-core/benches`. They use the
  host API. Four micro-benches use `internals`. They are `hash`, `index_codec`,
  `index_inlinks`, and `index_store`.
- **Bench helpers.** The file writers in `benches/common` merge into
  `traces-test-support` as a synthetic vault generator.
- **Fuzz.** `fuzz/` stays a separate workspace. It depends on core with the
  `internals` feature.
- **Overlay, grouping, and path benches.** Ticket 29 asks for a durable home.
  They are macro benches on the host API, plus `internals` hooks if a micro
  bench needs one.
- **Test commands.** Run `cargo test -p traces-cli` for the CLI. A
  `--workspace` run can enable extra features (S12).

### Baseline replacement

- Delete `tests/baselines/pub-tokens.txt` and
  `tests/baselines/public-api-test-utils.txt`.
- Keep one `public-api-core.txt` from `cargo public-api -p traces-core` with
  default features. Add `internals-surface.txt` for the `internals` module.
- Set `unreachable_pub` to deny in core.
- Keep the glob re-export check in `check:visibility`.
- Replace the compile-fail probes in `lib.rs` with a short test. A crate
  boundary makes most of them trivial.
- Add a `check:boundaries` task. It confines `pulldown-cmark` to the note
  parser, and `redb` and `postcard` to `index`. A crate boundary does not
  enforce these inside core.
- Add a `check:features` task. It fails if the CLI enables `internals`.

### Dependency set

| Dependency | Action | Reason |
| --- | --- | --- |
| `clap`, `clap_complete`, `inquire`, `miette` | CLI crate only | Core needs none after ticket 34. [V] |
| `speedate` | Keep until the benchmark of ticket 30 | One call site. It adds 7 unique crates and under 16 KiB. [V] |
| `winnow` | Keep | Ticket 30 decided. Add it to the extractor fingerprint. |
| `indextree` | Keep | Ticket 24 decided. One use, in `index/trie.rs`. |
| `noyalib` | Keep, one owner | Only `field::yaml` calls it. Ticket 18 fixes the roles. |
| `syn` | Keep as a dev-dependency | One scan test remains (ticket 22). |
| `bit-vec` | Keep for now | One use in `schema/graph.rs`. Ticket 37 may remove it. |
| `icu_collator` | Add in core with a size gate | Ticket 19 chose it. The probe shows +1.17 MB. |
| `notify` | Add in the first host crate | Ticket 33 chose it. It adds 53,440 bytes. [V] |
| `lsp-server` | Add in the LSP crate | Ticket 33 chose it. |
| `git-cliff` | Tool only | Ticket 39. |

The `build.rs` of core reads the workspace `Cargo.lock` by walking up from
`CARGO_MANIFEST_DIR`. It fails the build when it finds no lock file. The
ambient-free lint covers `build.rs`, so the file carries one `#[expect]` with a
reason. The extractor fingerprint lists `pulldown-cmark`, `logos`, `noyalib`,
`jiff`, `speedate`, `winnow`, `postcard`, and `icu_normalizer`.
`META_VERSION` and
`META_VERSION_KEY` leave `index/store.rs`, as ticket 25 says. Entries in
`[workspace.dependencies]` keep `default-features = false` where the code needs
it (S15).

### Order of the work

1. Build one vertical slice inside the single package first (ticket 36,
   dependency sequence). Move `cli` out last. The prototype shows the move is
   mechanical. It proves the public API of core.
2. Create `traces-test-support`. Move the tests, benches, and fixtures.
3. Replace the baselines.
4. Create the LSP crate when the LSP starts, then the MCP crate.
5. Apply a deferred split when its trigger fires.

### Handoffs

- Ticket 36: add the ADR for the topology. Add a change-table row for each
  removed `pub` item and each renamed module. Add the mise, hk, CI, and mutation
  changes listed in S19.
- Ticket 37: the schema module keeps the data wiring rule. `bit-vec` stays or
  goes with the class graph.
- Ticket 33: the host API sets the public API budget. The watcher is a port.
  The wording "behind a feature" changes (D4).
- Ticket 25: the `build.rs` walk-up replaces the root-lock question.
- Ticket 39: one `[workspace.package] version` key. The install line names
  `traces-cli`, and the binary stays `traces`. The script `release_check.sh`
  reads the workspace key.

### Implementation gates

Run each gate before cutover. Do not claim that an unrun gate passes.

- Measure the marginal binary size of `icu_collator` inside Traces.
- Run `cargo public-api -p traces-core` and compare it with the budget.
- Confirm that the advertised install line (`cargo install --locked --path crates/traces-cli`) works on the real
  workspace.
- Confirm that the CLI crate does not enable `internals`.
- Measure the CLI import list after ticket 33 lands.
- Update the mise tasks, `hk.pkl`, CI workflows, coverage, mutation, and fuzz
  paths.

## Addendum: final-review amendments

Status: approved by the user. These amendments supersede any conflicting text above. Nothing shipped, so no migration applies.

- **Rule 7.** Named adapters touch the operating system with paths their
  caller gives them. The list is: `host`, `dialog`, the `path` I/O types, the
  redb index adapter, the select-file reader, the template I/O seam and the
  `config` state-home adapter.
- **Hierarchy type (BND-04).** Put a plain `ClassName` and hierarchy type in
  the vocabulary layer. `schema` and `query` both read it. The host builds it.
- **Diagnostic locator (BND-06).** `diag` stores a path locator as an owned
  canonical string. This keeps `diag` in the foundation layer.
- **Heading input (BND-07).** Ticket 38 is advisory. Name the heading DTO home
  when that work starts.
