# Ticket 35 proposed answer

Ticket: [Single crate or workspace, and what is the public
surface?](../../arch-design/issues/35-crate-topology-and-public-surface.md)

This file is a proposal. It changes no ticket. A fact marked [V] comes from a
measurement, the code, a prototype, or a primary source. A fact marked [H] is a
hypothesis. A fact marked [P] is a design proposal. The notes in `notes.md` hold
the evidence.

## Summary

Split the project into three workspace crates. The crate `traces-core` holds the
domain, the index, the template engine, and the headless host. The crate
`traces-cli` is the CLI. The crate `traces-test-support` is a leaf. It writes
fixture files and depends on no other Traces crate.

The CLI package is `traces-cli`, and its binary stays `traces`. The install line
of ticket 39 changes to name `traces-cli`. Core hides every internal item. A
small `internals` feature gives benches and fuzz targets a short, listed
surface. The LSP and MCP crates are named slots. Nobody creates them until
those consumers start.

## Design goals check

| Goal | How the design meets it |
| --- | --- |
| Performance | A prototype split gave a release binary of the same size. A CLI edit rebuilds faster. Benches reach the hot paths through the host API and one short `internals` list. |
| User friendly | The CLI binary links only CLI dependencies. `cargo install` from a tag still installs the binary `traces`. |
| Flexible | The LSP and MCP crates add on top of core with no change to the CLI. |
| Maintainable | The Cargo graph enforces direction. The 8,602 baseline lines shrink to two short snapshots. One lint finds unneeded `pub`. Three fixture writers merge into one. |
| Expandable | Each later split has a named trigger. Each new `pub` item names its consumer. |

## Stress test findings

- **S1. The split gives a small build gain.** A prototype split ran in a copy of
  the repository [V]. A CLI-only edit rebuilds in 0.7 s in dev, against 2.9 s
  in one crate [V]. In release it takes 31.9 s, against 41.6 s [V]. An edit in
  core takes the same time as before: 2.2 s in dev and 43.4 s in release [V].
  The release binary has the same size: 3,916,288 bytes against 3,916,240 [V].
  The case for the split rests on isolation, second consumers, and enforcement.
- **S2. The e2e tests need the CLI package.** `tests/support/mod.rs` reads
  `env!("CARGO_BIN_EXE_traces")`. Cargo sets that variable only for tests and
  benches of the package that defines the binary [V]. The e2e and BDD tests
  must move into the CLI crate.
- **S3. Git-tag install works with a workspace.** A probe workspace installed
  with `cargo install --locked --git <repo> --tag v0.3.1 traces-cli` [V]. The
  package `traces-cli` with `[[bin]] name = "traces"` installed the binary
  `traces` [V]. A second package with a binary makes the package name necessary
  [V]. Ticket 39 names `traces`, so it needs a one-word change.
- **S4. `build.rs` can find the lock file.** Cargo documents no workspace
  directory variable [V]. A walk up from `CARGO_MANIFEST_DIR` found the
  checkout `Cargo.lock` during `cargo install --git` [V]. Fail the build when no
  lock file exists.
- **S5. The orphan rule shapes the wiring.** Ticket 20 reproduced E0117 for a
  one-implementor trait across crates. The CLI has no trait impl on a core type
  except impls on its own types [V]. Wire modules with plain data.
- **S6. The `test-utils` feature leaks into the domain.** It has 65 `cfg` sites
  in 31 source files [V]. The `testing` module has 47 names, not 46. Sixteen of
  them have no reference in any external test, bench, or fuzz target [V].
- **S7. Three fixture writers exist.** They are `ConfigFixture` in
  `tests/support/fixtures.rs`, `TestProject` in `src/lib.rs`, and
  `benches/common/project.rs` [V]. Each writes a project on disk.
- **S8. A test crate that depends on core breaks the unit tests of core.** A
  probe unit test in core that called such a crate failed with E0308, because
  two copies of core link in [V]. An integration test passed [V]. The
  test-support crate must not depend on core.
- **S9. Unit tests use the fixtures heavily.** 36 source files use
  `test_support`. `write_note` has 95 uses and `TestProject` has 43 [V]. A leaf
  crate serves them with no cycle.
- **S10. Clippy reads one `clippy.toml` file.** A member file replaces the root
  file. It does not merge with it [V]. A per-package file scopes the
  ambient-free path list, and it must repeat the shared keys.
- **S11. A member cannot override workspace lints.** Cargo rejects `[lints]
  workspace = true` with extra lint keys [V]. The CLI relaxes an ambient rule
  with `#[expect]` at the adapter site, or with its own `clippy.toml`.
- **S12. Features unify across a workspace build.** In a probe, `cargo build
  --workspace` turned on a core feature that only an LSP crate asked for. The
  CLI binary then had the feature [V]. `cargo build -p traces-cli` and `cargo
  install` did not [V]. A `--workspace` test run would test another CLI than the
  released one.
- **S13. The watcher is small.** `notify` 8.2.0 adds 53,440 bytes, which is 1.4
  percent of the binary [V]. Size is a weak reason for a feature gate.
- **S14. The split is mechanically feasible.** In the prototype, `cli` moved to
  its own crate and every `pub(crate)` became `pub`. The CLI then compiled with
  no other change to core [V]. Before the widening, the first pass reported 50
  privacy errors for about 35 items [V]. The CLI also needed `minijinja` and
  `toml`. Tickets 22, 31, and 34 remove both needs.
- **S15. Workspace dependencies change one `default-features` rule.** Before
  Rust 1.99, a member cannot turn off default features that the workspace entry
  enables [V]. The project MSRV is 1.96. Entries with `default-features = false`
  stay in the workspace table.
- **S16. The collator costs more than ticket 19 knew.** A standalone probe with
  `icu_collator` 2.4.0 grew from 302,592 to 1,476,272 bytes in the release
  profile [V]. The Traces tree already holds some ICU crates through `miette`,
  so the marginal cost is lower and unmeasured [H].
- **S17. The `check:boundaries` task does not exist.** Only ticket text names
  it. `mise.toml` has `check:visibility` and `check:layers` [V].
- **S18. Narrowing is already possible.** The lint `unreachable_pub` reports
  114 items in the default build [V]. They can become `pub(crate)` with no
  change to the API.
- **S19. The move touches many files.** `mise.toml` has 19 `src/` and 18
  `tests/` references and 9 `--lib` flags. `hk.pkl`, `mutarust.yml`, five CI
  workflows, and about ten scripts also name paths [V].

## Conventions check

| Practice | Source | Proposal |
| --- | --- | --- |
| Flat `crates/*` directory with a name prefix on each crate | matklad, rust-analyzer, nushell, and ripgrep | Follows it. |
| Package name differs from the binary name | helix (`helix-term` to `hx`) and ripgrep (`ripgrep` to `rg`) | `traces-cli` to `traces`. |
| `<project>-test-support` for the fixture crate | cargo and nushell. rust-analyzer uses `test-utils`. | `traces-test-support`. |
| One `[workspace.package]` version, `[workspace.dependencies]`, and `[workspace.lints]` | Cargo reference, IWE, nushell, and rust-analyzer | Follows it. |
| A virtual manifest sets `resolver` itself | Cargo reference | `resolver = "3"`. |
| Features are additive | Cargo reference | `internals` only adds items. No default feature. |
| Feature names have no placeholder words | API Guidelines C-FEATURE | `internals`. |
| Internal crates do not publish | Cargo reference | `publish = false` in `[workspace.package]`. |
| A library with open modules is common | IWE `liwe` has 14 `pub mod` | Traces differs on purpose. Ticket 16 reduces `pub`. |
| The fixture crate does not depend on the crate under test | Probe S8 | Leaf crate. |

## Decisions for you

- **D1. Topology.**
  - A (recommended). Three crates: `traces-core`, `traces-cli`,
    `traces-test-support`. The test-support crate is a leaf. The LSP and MCP
    crates are named slots.
  - B. Keep one crate. Narrow `testing` and replace the baselines in place.
  - C. Two crates: core and CLI. Fixtures stay in core behind a feature.
  - D. Five crates, as IWE does. The domain crate has no I/O.
- **D2. Surface for benches and fuzz targets.**
  - A (recommended). One feature `internals` in core. It exposes a hidden
    `internals` module with a listed set of items. A snapshot caps the list.
    Each item names its consumer. This replaces `testing` and `fuzzing`.
  - B. No internals surface. Delete the four micro-benches that need it.
  - C. Extract an index crate whose `pub` items are real API.
- **D3. Visibility baselines.**
  - A (recommended). Delete `pub-tokens.txt` and the test-utils snapshot. Make
    `unreachable_pub` a deny lint in core. Keep one `cargo public-api` snapshot
    for core and one snapshot for `internals`.
  - B. Keep all three baselines and regenerate them.
- **D4. Watcher placement.** This changes the wording of ticket 33, which put
  `notify` behind a feature.
  - A (recommended). `HostRuntime` lives in core and takes a `ChangeSource`
    port. The `notify` adapter lives in the first long-lived host crate. Core
    has no `runtime` feature.
  - B. Feature `runtime` in core with `notify` behind it. Finding S12 applies.
  - C. A `traces-runtime` crate now. It needs more `pub` items from core.
- **D5. Dependency actions.**
  - A (recommended). Apply the table in "Dependency set". Keep `speedate` until
    the benchmark of ticket 30. Accept `icu_collator` and add a size gate.
  - B. Reopen the collator choice of ticket 19 now.

## Answers to the question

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

## Layout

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

## Module homes in `traces-core`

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

## Direction rules

1. Foundation modules import nothing above them.
2. Vocabulary modules import only foundation modules.
3. The engines `note`, `schema`, and `query` do not import each other. Plain
   data passes between them, as ticket 20 says.
4. `index` imports `note`, `path`, and vocabulary. It does not import `config`
   or `query`.
5. `template` may import engines. No engine imports `template`.
6. No domain module imports `config`. The `host` module projects `Config` into
   parser input, `IndexPolicy`, and template settings.
7. Only the `host` and `dialog` modules and the `path` I/O types touch the
   operating system. The ambient-free lint covers the rest.
8. The CLI imports only the public API of core.
9. `traces-test-support` imports no Traces crate.

Today three real edges break rules 4 and 6. They are `note` to `config`, `index`
to `config`, and `template` to `config`. Ticket 22 removes the first two. The
`host` projection removes the third [P].

## Seam judgment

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

## Public surface rule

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

## Test and bench access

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

## Baseline replacement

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

## Dependency set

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
`jiff`, `speedate`, `winnow`, and `postcard`. `META_VERSION` and
`META_VERSION_KEY` leave `index/store.rs`, as ticket 25 says. Entries in
`[workspace.dependencies]` keep `default-features = false` where the code needs
it (S15).

## Order of the work

1. Move `cli` out. The prototype shows this is mechanical. It proves the public
   API of core.
2. Create `traces-test-support`. Move the tests, benches, and fixtures.
3. Replace the baselines.
4. Create the LSP crate when the LSP starts, then the MCP crate.
5. Apply a deferred split when its trigger fires.

## Handoffs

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

## Implementation gates

Run each gate before cutover. Do not claim that an unrun gate passes.

- Measure the marginal binary size of `icu_collator` inside Traces.
- Run `cargo public-api -p traces-core` and compare it with the budget.
- Confirm that `cargo install --locked --git ... traces-cli` works on the real
  workspace.
- Confirm that the CLI crate does not enable `internals`.
- Measure the CLI import list after ticket 33 lands.
- Update the mise tasks, `hk.pkl`, CI workflows, coverage, mutation, and fuzz
  paths.
