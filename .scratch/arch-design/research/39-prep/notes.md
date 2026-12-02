# Ticket 39 research: version and release

Source: [ticket 39](../../arch-design/issues/39-codebase-versioning-and-releas
Tickets 16, 22, 25, and 32 constrain compatibility, configuration, and store
identity. Tickets 33 and 35 still control host and package placement.

## Evidence and options

- [V] `Cargo.toml` declares package version `0.1.0`. Local tag history has
  no release tags. The two tags use the `merge-safety/` prefix.
- [V] `mise.toml` uses `release` for a local release-mode build.
  `tests/e2e/process_contract.rs::exit_code_zero_for_help_and_version`
  checks the display against `CARGO_PKG_VERSION`.
- [V] `src/index/store.rs::META_VERSION` holds the cache format marker.
  A release version does not replace that marker.
- [P] Use the first intentional release tag as the boundary. A publish
  boundary couples the policy to crates.io. No boundary leaves the
  pre-release exceptions without an end.
- [P] Compare the manifest version with release tags using SemVer order.
  Reject a shallow checkout instead of assuming a first release.
  Confirm remote tags before a first release from a full checkout.
- [P] Keep the package version in the store notice. An optional developer
  build label belongs in the CLI display, not in store identity.
- [P] Start with a manual release note and locked installation from a tag.
  Adding changelog or compatibility tools now adds maintenance without a
  proven consumer. The registry name `traces` is taken (see below).
- [V] The [crates.io API][registry] returns HTTP 200 for `traces`.
  Version `0.1.0` belongs to `saefstroem/traces`, an unrelated project.
  This project cannot assume that it can publish under that name.
- [V] `cargo package --list --locked --allow-dirty` exits 101. The
  manifest names `README.md`, but that file does not exist.
  This check did not reach a package build or a clean install.
- [P] A locked install from a Git tag does not need a registry name.
  Choose a different package name if the project chooses crates.io.
  Ticket 35 can name the manifest path and package.

[registry]: https://crates.io/api/v1/crates/traces

## Ticket text

Current: "Use a `mise` task. Name the task."
Proposed: keep this question. Consider `release:check` as an answer.
Do not rename the existing local build task.

## Question order

1. What event ends the pre-release exceptions?
2. What changes need a package version bump?
3. What tags count, and how does the check handle incomplete history?
4. What does the check report when the store epoch changes?
5. What version does each of the CLI display and store notice use?
6. What install channel and release note process serve the first consumer?

## Cross-checks against resolved answers

- Ticket 16 freezes exit codes and vault-format parsing. The `index.redb`
  layout is Free. Tickets 28, 29, and 32 all lean on "pre-release" to treat an
  epoch bump as free. Q1 must name the event that ends that lease. [V: ticket
  16 change table]
- `META_VERSION` (`src/index/store.rs:42`, value `"1"`) is the cache
  format marker. It is separate from the binary version and from the format
  epoch. Q10 must not collapse the three. [V]
- `tests/e2e/process_contract.rs::exit_code_zero_for_help_and_version`
  asserts `env!("CARGO_PKG_VERSION")`. Q9 changes that assertion if
  `build.rs` adds a `git describe` suffix. [V]
- `mise.toml` task `release` builds in release mode. Q4 needs a new task
  name. `release:check` is available. [V]
- Drift since `cf6d79bd`: `src/index/store.rs`, `tests/e2e/help.rs`, and
  two more files changed. The cited facts survive on `a2affae3`. [V]

## Coverage of every question

Each entry names the keep-as-is option, a preferred option [P], and the
owner. Primary sources appear in the next section.

- Q1 (ready). Keep-as-is has no end to "pre-release". [P] End it at the first
  release tag. A publish boundary needs a free registry name, and `traces`
  is taken. Owner: this ticket. Tickets 28, 29, and 32 inherit the boundary.
- Q2 (needs ticket 35). `Cargo.toml` holds `version = "0.1.0"`. There is no
  `[workspace]` table, although its header comment says "Workspace
  manifest". [P] Keep one version source in `Cargo.toml`. Ticket 35 names
  the key if it splits the crate.
- Q3 (ready). [P] Bump the version when a row of ticket 16's change table
  changes behavior. Keep-as-is never bumps.
- Q4 and Q5 (ready). The task name `release` exists. [P] Add `release:check`.
  The check compares the manifest version with the newest release tag by
  SemVer precedence. Choose a tag pattern such as `v*`. The tags
  `merge-safety/*` never match.
- Q6 (ready). [P] Fail the check on a shallow checkout. Treat a missing tag
  list in a full checkout as a first release. A source archive has no `.git`,
  so the check skips it.
- Q7 (ready). The format epoch is not the binary version. [P] The check
  prints the epoch change since the last tag as information. It does not fail
  on it.
- Q8 (ready). 48 of 2,652 non-merge commits do not match a Conventional
  Commits type. [P] Defer `git-cliff`. A hand-written release note costs
  less than a tool that must handle those commits.
- Q9 and Q10 (needs ticket 33). [P] Keep `CARGO_PKG_VERSION` for
  `--version` and the store notice. A `git describe` label needs a
  `build.rs` and changes the pinned e2e test.
- Q11 (needs ticket 35). `README.md` and `LICENSE` do not exist. `cargo
  package` fails because `readme = "README.md"` points at a missing file.
  [P] Install from a Git tag. Name the file that holds the install line.
- Q12 (ready). [P] Defer `cargo-semver-checks`. Ticket 16 makes the library
  surface Free. No external crate depends on it.

## Primary sources

- [V] The [SemVer 2.0.0 spec](https://semver.org/spec/v2.0.0.html) says major
  version zero is for initial development and anything may change. It defines
  precedence by major, minor, patch, and pre-release identifiers.
- [V] The [`cargo install` docs][install] say Cargo uses the packaged
  `Cargo.lock` by default when it exists. The docs add that `--locked` does
  not currently change dependency resolution for `cargo install`.
- [V] The [manifest docs][manifest] say the `readme` field names a file in the
  package root. Cargo sends that file to the registry on publish.
- [V] The [`cargo-semver-checks` README][csc] says the tool lints crate API
  changes for semver violations.

[install]: https://doc.rust-lang.org/cargo/commands/cargo-install.html
[manifest]: https://doc.rust-lang.org/cargo/reference/manifest.html
[csc]: https://github.com/obi1kenobi/cargo-semver-checks

## Correction to the ticket facts

The ticket marks one fact as a hypothesis [H]. It says a `cargo install`
without `--locked` ignores the packaged `Cargo.lock`. The `cargo install`
docs contradict this. Cargo uses the packaged lock file by default.

Cargo's own text on `--locked` is mixed. One section says `--locked` asserts
an exact match with the lock file. Another says it does not change resolution
for `cargo install`. The install line keeps `--locked` as a guard. The effect
of the guard needs a test with a real install. [V for the default, H for the
guard]

## Critique of the earlier draft

- The draft proposed "first intentional release tag" as the boundary. Test it
  against ticket 16's change table: every Frozen row stays valid until that
  tag. The Answer must state that a tag is a compatibility promise, not a
  ceremony. [P]
- The draft left the crates.io name unchecked, as the ticket does. The check
  now shows that `traces` is taken. Q11 must name another package name before
  it chooses crates.io as the install channel. [V]
- The draft treated `cargo-semver-checks` as deferrable. Ticket 16 rules the
  library surface at most Migratable with no external consumer today. The tool
  serves no consumer yet. Q12 can answer "not now" with a revisit trigger: the
  first external dependent or the ticket 35 workspace split. [P]

## Tool survey and the git-cliff test

The checks below ran on 2026-12-01 with git-cliff 2.14.2. [V]

- The default config fails here. `merge-safety/*` tags read as versions and the
  run stops with a semver error. `initial_tag` must match `tag_pattern`.
- A 30-line config, `cliff.toml`, reads 2,655 non-merge commits in 0.25 s. It
  skips none and groups 738 under "Other".
- `git cliff --bumped-version` prints `v0.1.0` for the first release.
- The `mise exec` call changed `mise.lock` once. I restored the file.
- `release-plz` can run with `publish = false` and `git_release_enable = false`,
  but it still needs a CI token and a PR flow.
- `cargo-release` is dry-run by default and has `--no-publish` and `--no-push`.
