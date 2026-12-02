# Ticket 35 research notes

Ticket: [Single crate or workspace, and what is the public
surface?](../../arch-design/issues/35-crate-topology-and-public-surface.md)

Tags: [V] verified by measurement, code, or primary source. [H] hypothesis.
[P] proposal. The file `proposed-answer.md` holds the proposed ticket text.

## 1. Code check

Each row compares a ticket claim with the code at `main`. Code drift alone is
not a decision conflict.

| Claim in the ticket or map | Code today | Verdict |
| --- | --- | --- |
| `traces::testing` has 46 names (45 at charting) | `src/lib.rs` re-exports 47 names. Its doc comment also says 47. | Drift |
| The visibility baseline has 1,550 lines (1,528 at charting) | `tests/baselines/pub-tokens.txt` has 1,587 lines. `public-api-default.txt` has 2,560. `public-api-test-utils.txt` has 4,455. Total 8,602. | Drift |
| `lib.rs` holds 662 lines of fixtures | `lib.rs` has 961 lines. The `test_support` module spans lines 276 to 961, which is 686 lines. The fixtures alone span 276 to 813, which is 538 lines. | Drift |
| Ticket 25 names a provisional `check:boundaries` task | The task is absent from `mise.toml` and from its Git history. Only ticket text names it. | Drift |
| The module graph has no production cycle | A scan of `crate::` paths found four apparent cycles. All four are doc comments. | Holds |
| `config` imports `cli`, `schema` imports `template` | Both hits are doc links, not code. | Holds |
| `note` and `index` import `config` | `note/parser/input.rs`, `index/service.rs`, and `index/fingerprint.rs` import `config`. | Drift. Ticket 22 removes the edges. |
| `miette` lives only in the CLI | `query/error.rs` also derives `miette::Diagnostic`. | Drift. Ticket 34 removes it. |
| The default public API is small | The default snapshot holds 2,560 lines. `cli` holds 273 of them. Value types such as `ListText`, `DurationValue`, and `TaskPriority` hold most of the rest. | Fact |
| The `test-utils` feature is a narrow backdoor | It has 65 `cfg` sites in 31 source files. | Fact |

Other code facts:

- `src/` holds 99,011 lines of Rust in 25 modules. `template` has 13,749,
  `schema` 12,159, `temporal` 11,967, `query` 11,542, `index` 10,644, `note`
  10,558, `cli` 8,348, and `config` 6,544.
- Only `cli` is a `pub mod`. Eight `pub use` lines and the `testing` and
  `fuzzing` modules form the rest of the surface.
- The CLI imports 34 names through `use crate::`. Only `DialogError`,
  `DialogProvider`, and `PresetDialogProvider` are public at the crate root.
- External targets reference 31 of the 47 `testing` names by word. Sixteen have
  no reference: `TrustRequest`, `DriftCause`, `IndexSetting`, `QueryResult`,
  `Schema`, `SchemaFieldDef`, `SchemaService`, `SchemaServiceError`,
  `RenderFailureKind`, three `DEFAULT_*_DIR` constants,
  `create_trusted_project`, `fixture_service`, `parse_note_str`, and
  `parse_tag`. A word search can miss an alias.
- Of 12 benches, four need internals: `hash`, `index_codec`, `index_inlinks`,
  and `index_store`. The other eight use services that tickets 24, 29, 31, and
  33 turn into host operations.
- The four integration files hold 1,840 lines. They use `TestProject`,
  `write_note`, `write_template`, and `write_schema`.
- Three fixture writers exist: `ConfigFixture` (289 lines in
  `tests/support/fixtures.rs`), `TestProject` in `src/lib.rs`, and
  `benches/common/project.rs` (248 lines).
- `tests/support/mod.rs` reads `env!("CARGO_BIN_EXE_traces")`. The variable
  name follows the binary name, so it stays valid when the package is
  `traces-cli`.
- The CLI has no trait impl on a core type. Its only impls are on its own
  types.
- `std::fs` calls: about 54 in production code. `std::env` calls: 3. Clock
  calls: 11. Terminal checks: 3. They sit in few modules.

## 2. Earlier decisions that bind this ticket

Rules the ticket must keep:

- Ticket 16: the library surface is Free. Reduce visibility. Limit `pub` to
  outward-facing items. Exit codes, stdout shapes, and the trust gate stay
  Frozen.
- Ticket 18: the runtime value is `field::FieldValue`. Only a root `Link` is
  shared. The schema keeps its own literal type.
- Ticket 20: modules wire through plain data. `FileClassExpander` and its
  crate-root file go away. The runtime value sits below `schema` and `note`.
- Ticket 22: `file_tracker` becomes private to `config`. The `LazyLock` globals
  in `dirs` and `env_vars` go. `note` no longer imports `config`.
- Ticket 23: `Link` lives at the crate root. `NoteLink` stays in `note`.
- Ticket 24: the index owns an engine-neutral port. No engine type crosses it.
- Ticket 25: the extractor fingerprint reads `Cargo.lock` in `build.rs`.
  `META_VERSION` leaves `index/store.rs`.
- Ticket 29: rendering moves to an output module. The renderer streams groups.
- Ticket 30: keep `winnow`. Keep `speedate` until a benchmark.
- Ticket 31: wrappers and `RenderInputs` form an adapter layer.
- Ticket 33: the host has two layers. The host layer sits behind a feature. The
  CLI owns the closed-pipe writer.
- Ticket 34: libraries own diagnostics. Remove the four `private_interfaces`
  suppressions. One public error enum for each module facade.
- Ticket 39: one manifest key holds the version. The install line names a
  package. The repository needs a README and a LICENSE file.

Rules the ticket may change: module homes, crate names, the baseline files, and
the `testing` and `fuzzing` modules. The user set the CLI package name to
`traces-cli`. Ticket 39 names `traces` in its install line, so it needs a
one-word change.

## 3. Measurements

All runs used macOS on 12 cores, `nightly-2026-10-01`, and a separate target
directory. Nothing ran in parallel. No `RUSTFLAGS` were set.

| Measurement | Result |
| --- | --- |
| Clean dev build, whole package | 24.0 s wall. The library takes 7.2 s. The binary takes 0.7 s. Dependencies use 167.5 s of CPU across 221 units. |
| Dev rebuild after one edit | 2.9 s for a CLI file. 2.0 s for `path.rs`. 2.0 s for a template file. |
| `cargo test --no-run --features test-utils` after one edit | 4.8 to 5.3 s for the three edits. |
| Clean release build | 56.4 s. |
| Release rebuild after one edit | 41.6 s for a CLI file. 41.0 s for `path.rs`. |
| Release binary today | 3,916,240 bytes. |
| `unreachable_pub` count, default features | 114 items. `index` 30, `query` 21, `config` 21, `template` 15, `schema` 13, `note` 4, `path` 3, `hash` 3, `temporal` 2, `position` 1, `file` 1. |
| `icu_collator` 2.4.0 probe, release profile of Traces | 302,592 to 1,476,272 bytes. That is +1,173,680 bytes. It adds about 13 crates. |
| `speedate` 0.18.0 probe | The binary size does not change at 16 KiB page granularity. It adds 7 unique crates: `arrayvec`, three `lexical-*`, `strum`, `strum_macros`, and `heck`. |
| Install probe, two-crate workspace | `cargo install --locked --git file://... --tag v0.1.0 traces` works. |
| Install probe with a second binary package | The call without a package name fails with "multiple packages with binaries found". With a name it works. |
| Install probe with package `traces-cli` and `[[bin]] name = "traces"` | `cargo install --locked --git file://... --tag v0.3.1 traces-cli` installs the binary `traces`. |
| `build.rs` walk-up probe | A walk up from `CARGO_MANIFEST_DIR` found the checkout `Cargo.lock` during `cargo install --git`. |
| Clippy config probe | A member `clippy.toml` replaces the root file. It does not merge. A `build.rs` falls under the config of its package. |

Reading of the numbers:

- Dependencies dominate a clean build. The workspace code is about 6 percent of
  it. A split cannot change that [V].
- A release build re-optimizes the whole program after any edit. The split
  cannot shorten it while `lto = true` [V].
- The collator probe is a standalone upper bound. `miette` already pulls
  `textwrap`, `icu_segmenter`, `icu_locale_core`, `icu_provider`, and
  `icu_collections` into the tree [V]. The marginal cost inside Traces is
  unmeasured [H].

## 4. Sources

- Research 08. A 2-3 crate split is supported. jj has 7 crates and
  `lib/testutils`. Cargo has a root crate plus leaf crates and
  `cargo-test-support`. Ruff has `ruff_benchmark` and integration-test crates.
  uv has `uv-test` and `uv-bench`. Rumdl runs 341k lines in one crate with no
  backdoor baseline. A 10-tier split has no support.
- Research 12. IWE is a five-crate workspace: `liwe`, `diwe`, `iwe`, `iwes`, and
  `iwec`. Each crate bundles its integration tests into one `tests/main.rs`.
- The IWE `liwe/src/lib.rs` declares 14 modules and all of them are `pub mod`.
  IWE does not limit `pub` the way Traces does [V]. This closes the gap that
  research 12 left open.
- The IWE root `Cargo.toml` has five members, one `[workspace.package]
  version`, and `[workspace.dependencies]`. It has no test-support member [V].
- matklad, "Large Rust Workspaces": a flat `crates/*` layout, a name prefix for
  each crate, and `version = "0.0.0"` for internal crates [V].
- Cargo environment-variable reference: it lists `CARGO_MANIFEST_DIR` and no
  workspace directory variable [V].
- Clippy configuration reference: it searches `CLIPPY_CONF_DIR`, then
  `CARGO_MANIFEST_DIR` [V].
- The rust-docs index and tools were not available in this session. The crate
  checks used `cargo tree`, the local registry sources, and probes.

## 5. Designs compared

| Design | Invariant owner | Contract change | Cost | Removable code |
| --- | --- | --- | --- | --- |
| A. Keep as is | Baselines and `testing` | None | 8,602 baseline lines. 65 `cfg` sites. | None |
| B. One crate, narrowed | Lints and snapshots | `testing` shrinks. `pub(crate)` for 114 items. | LSP and MCP binaries link `clap`. Feature matrix grows. | 16 unused names. Two baselines. |
| C. Core and CLI | Cargo graph | CLI is a consumer. Fixtures need a feature. | Fixtures still leak through a feature. | `cli` pub module. Baselines. |
| D. Core, CLI, test-support | Cargo graph and testkit | Fixtures use public API only. | One more member. A `cfg(test)` helper for unit tests. | `testing`. Most `test-utils` sites. Three fixture writers merge. |
| E. IWE shape, five crates | Crate graph | Pure and engine crates split. | Wiring across crates. Widening of index and note internals. | Nothing extra. |
| F. 10-tier split | Crate graph | Every tier public | Ten manifests. Unsupported by precedent. | Nothing extra |

Lessons:

- Design B keeps one binary tree, so a future LSP binary would link CLI
  dependencies unless features gate them. Features unify in a workspace build,
  so a gate is weaker than a crate boundary [H].
- Design C leaves fixtures behind a feature. It gets the CLI boundary but keeps
  the leak.
- Design D gets the CLI boundary and removes the leak. Its cost is one manifest
  and a helper module. The test-support crate must be a leaf (section 9).
- Design E needs a consumer that uses the pure half alone. None exists. Both the
  LSP and MCP need the index and the config.
- Design F has no precedent and no consumer.

## 6. Tests to disprove design D

- **Compile time.** The split gives no gain (S1). The case rests on other
  grounds. A claim of faster builds would fail.
- **E2E tests.** They need the CLI package. They move there (S2). This costs
  nothing but a move.
- **Install.** The install line works (S3).
- **Fixtures.** A test-support crate that depends on core breaks unit tests of
  core (S8). A leaf crate with no Traces dependency has no such problem.
- **Micro-benches.** Four benches need internals. They have no public path.
  The `internals` feature is the weak point of the design. It follows the
  ticket option "narrow re-exports". It fails the default rule that `pub` needs
  an outward-facing reason, unless each item names a consumer. Decision D2 hands
  this to you.
- **Lint scope.** One root `clippy.toml` applies to every member. A member file
  replaces it. The ambient-free lint can sit in the root file. The CLI then
  needs its own file or a crate-level `#[expect]`. The lint covers `build.rs`.
- **Feature unification.** `cargo build --workspace` enables a core feature that
  an LSP crate asks for. The CLI binary then has it [V]. The proposal avoids the
  feature with a `ChangeSource` port (D4).
- **Orphan rule.** The CLI has no impls on core types (S5). The risk is low.
- **Public API size.** The CLI needs 34 imported names. Most come from services
  that ticket 33 replaces with host operations. The real count is unknown until
  ticket 33 lands [H].

## 7. Evidence gaps

- The marginal size of `icu_collator` inside Traces. Gate: build the real
  sort with the collator and compare release sizes.
- The size of the public API of core after ticket 33. Gate: run
  `cargo public-api` after the CLI moves.
- The effect of a workspace on `cargo llvm-cov`, `cargo mutants`, and `cargo
  modules`. The tasks use `--lib` and `--workspace`. Gate: update and run them.
- The effect of the split on the fuzz crate. It depends on `traces` by path
  today.
- Whether `speedate` removal changes behavior. Ticket 30 owns it.

## 8. Conflicts and proposed changes to other text

- The ticket says 46 names, 1,550 lines, and 662 lines. The code says 47, 1,587,
  and 686. Correct the figures in the ticket.
- Ticket 25 names a `check:boundaries` task. The task does not exist. This
  proposal adds it.
- Ticket 29 says the EPIPE writer shares a location with the output module. This
  proposal splits them: the writer in the CLI and the renderer in core.
- Ticket 39 names package `traces` in its install line. The CLI package is now
  `traces-cli`. Ticket 39 needs a one-word change.
- Ticket 36 lists its blockers without ticket 39. It needs the release delta.
- The map note on ticket 35 says "start by separating the CLI". This proposal
  follows that steer and adds the testkit.

## 9. Prototype split and probes

A prototype ran in a copy of the repository under `/tmp`. The repository
itself holds no change. The copy had a virtual workspace, a `traces-core`
crate, and a `traces-cli` crate.

| Step | Result |
| --- | --- |
| Move `src/cli` and `main.rs` to the CLI crate. Make every module `pub mod`. | Core compiles alone. Only `clap_complete` shows as unused in core. |
| First CLI compile against core | 50 privacy errors for about 35 items: 18 structs, 11 enums, 9 methods, 3 constants, 2 associated functions, 2 fields, 1 type alias, and 1 function. The CLI also needs `minijinja` and `toml`. |
| Change every `pub(crate)` in core to `pub` (122 files) | The CLI compiles with no other change. The binary runs. |
| Dev rebuild after an edit | CLI file 0.7 s. Core `path.rs` 2.3 s. Core template file 2.2 s. |
| Release build, clean | 58.0 s. Binary 3,916,288 bytes. |
| Release rebuild after an edit | CLI file 31.9 s. Core `path.rs` 43.4 s. |

Other probes:

- **Test-support crate.** A unit test in core that used a crate which depends
  on core failed with E0308. An integration test with the same crate passed.
- **Feature unification.** With an LSP crate that asks core for a feature,
  `cargo build --workspace` turned the feature on in the CLI binary.
  `cargo build -p traces-cli` and `cargo install --path` did not.
- **Workspace lints.** A member with `[lints] workspace = true` and an extra
  lint key fails to load. Cargo says it cannot override `workspace.lints`.
- **Watcher size.** `notify` 8.2.0 raised a probe binary from 286,048 to 339,488
  bytes. The tree adds `bitflags`, `fsevent-sys`, `libc`, `log`, `notify-types`,
  `same-file`, and `walkdir`.
- **Fixture use.** 36 source files use the `test_support` module. Use counts:
  - `write_note` 95
  - `write_schema` 55
  - `TestProject` 43
  - `parse_note` 21
  - `fixture_service` 14
  - `write_template` 6
  - `parse_tag` 5
  - `build_test_index` 4
  - `parse_note_str` 3
  - `create_trusted_project` 1

  `resolve_safe_path` and the three `DEFAULT_*_DIR` constants have no use in
  `src/`.
- **Migration surface.** `mise.toml` has 19 `src/`, 18 `tests/`, 1 `benches/`
  reference and 9 `--lib` flags. `hk.pkl` has 3 path references. `mutarust.yml`
  has 4. Five workflows sit in `.github/workflows`. About ten scripts name
  paths. `CARGO_MANIFEST_DIR` appears in the `syn` scan test, the golden test,
  and the BDD gate.

## 10. Conventions and precedent

| Source | Finding |
| --- | --- |
| Cargo reference, features | Features should be additive. A feature should not disable functionality. Workspace builds unify features. |
| Cargo reference, workspaces | A virtual manifest has no package. It must set `resolver`. `[workspace.package]`, `[workspace.dependencies]`, and `[workspace.lints]` give inheritance. `default-members` picks packages for a bare command. |
| Cargo reference, workspace dependencies | Before Rust 1.99, a member `default-features = false` can be ignored or rejected when the workspace entry enables defaults. |
| Rust API Guidelines | C-FEATURE: feature names have no placeholder words. C-STABLE: public dependencies of a stable crate are stable. |
| matklad, large workspaces | Flat `crates/*`, a name prefix, internal crates at `0.0.0`, and a separate folder for published libraries. |
| helix | A virtual workspace with `default-members = ["helix-term"]`. Package `helix-term` builds the binary `hx`. One `[workspace.package]` version. |
| ripgrep | Root package `ripgrep` builds the binary `rg`. Libraries sit in `crates/`. |
| nushell | Root package `nu`. Libraries and `nu-test-support` plus `nu-test-support-macros` sit in `crates/`. |
| rust-analyzer | `members = ["xtask/", "lib/*", "crates/*"]`. It has `test-utils` and `test-fixture` crates and `[workspace.lints]`. |
| IWE | Five members. One `[workspace.package]` version. No test-support member. |

Reading of the table:

- A package name that differs from the binary name is common (helix, ripgrep).
  The choice `traces-cli` for the package and `traces` for the binary follows
  it.
- The names `cargo-test-support` and `nu-test-support` set the convention
  `<project>-test-support`. The ticket text already uses that name.
- Nushell and ripgrep keep the CLI as the root package. Helix and
  rust-analyzer use a virtual manifest. Both layouts are common. The user chose
  the name `traces-cli`, which fits the virtual layout.
- `default-members` can limit a bare `cargo build` to the CLI. It would also
  skip core tests in a bare `cargo test`, so the proposal does not use it.
