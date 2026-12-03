# How does Traces version and release the codebase?

Type: grilling
Status: resolved
Blocked by: 16, 22, 25, 32

## Question

Define how Traces bumps its version and cuts a release.

The project has no release process today. The version is `0.1.0`. The repository
has no release tags.

[Does the landed index freshness model
stand?](./25-index-freshness-and-invalidation.md) does not depend on this
ticket. The store identity uses an epoch and fingerprints, not the binary
version. Notices use the binary version as a label.

Tickets 25, 28, 29 and 32 use the words "pre-release" and "before release".
They treat a wipe or an epoch bump as free until a release. This ticket must
define that boundary.

Answer each numbered question separately. Use
[ticket 36's decision-record rules](./36-reconcile-decisions-and-audit-coverage.md#decision-records-and-evidence-gates).
Keep decision evidence separate from implementation gates.

1. Define when "pre-release" stops.
   Choose the first release tag, the first `cargo publish`, or no boundary.
   The user is the only consumer.
2. Choose where the version lives. `Cargo.toml` is the proposed single source.
   For a workspace, that source is `workspace.package.version`.
3. Define when a version bump is needed.
   Use ticket 16's specification change table, or choose another trigger.
4. Define how a release checks that its version is newer than the last release
   version. Use a `mise` task. Name the task.
   The name `release` is taken (see Facts).
5. Define the release tag pattern and the first-release rule.
   Ignore unrelated tags such as `merge-safety/*`.
6. Define what the check does when tag history is absent or incomplete.
7. Define what the release check says about the format epoch.
   State if the check reports a change since the last release tag.
8. Decide if the project uses `git-cliff` for the changelog.
   The `hk` commit hook enforces Conventional Commits on a local machine.
   CI does not.
9. Decide how a developer build names itself between releases.
   `build.rs` can add `git describe` to `--version` only.
   This changes the exact `--version` output that an e2e test asserts.
10. Decide which string the store `META` field "written-by version" holds.
    Ticket 25 says "the binary version".
    Choose the plain `Cargo.toml` version or the `git describe` string for
    developer builds.
11. Define the install instructions. They must say `cargo install --locked`.
    Choose the channel (`--git`, `--path` or crates.io).
    Name the file that holds the install line, because `README.md` does not
    exist.
12. Decide whether `cargo-semver-checks` serves a real consumer.
    The library surface is Free under ticket 16.
    `check:visibility` detects changes but does not prove semantic
    compatibility.

Three points depend on the open tickets 35 and 33. They are the version source,
the package name in the install line and the place of `build.rs`.
Ticket 35 decides one crate or a workspace. State a layout-independent rule
here, then let ticket 35 supply the package paths.
Alternatively, wait for ticket 35 before choosing those paths.

Facts, all checked on `cf6d79bd` unless marked:

- [V] `Cargo.toml` has `version = "0.1.0"` under `[package]`. It has no
  `[workspace]` table. Its header comment says "Workspace manifest". The comment
  is wrong today.
- [V] `git tag` lists two tags: `merge-safety/cargo-modules-mise-before-merge`
  and `merge-safety/main-before-cargo-modules-mise`. Neither tag marks a
  release.
- [V] The repository has no `CHANGELOG*`, no `build.rs`, no `cliff.toml`, no
  `README.md` and no `LICENSE`. `Cargo.toml` declares `readme = "README.md"` and
  `documentation = "https://docs.rs/traces"`.
- The package check remains incomplete. The declared `README.md` is absent.
- Crates.io name availability remains unchecked. Do not assume that `traces` is
  available.
- [V] `.github/workflows/` holds `bench.yml`, `ci.yml`, `fuzz.yml`,
  `mutation.yml` and `soak.yml`. No workflow reacts to a tag or builds a
  release.
- [V] `mise.toml` already defines the task `release` (alias `r`). It runs `cargo
  build --release`. A new release-check task needs another name.
- [V] `mise.toml` and `mise.lock` do not list `git-cliff`, `cargo-release`,
  `release-plz` or `cargo-semver-checks`. CI installs tools with `mise install
  --locked`. A new tool needs an entry in both files.
- [V] `mise run check:visibility` bans glob re-exports. It diffs `cargo
  public-api` output against `tests/baselines/public-api-default.txt` and
  `tests/baselines/public-api-test-utils.txt`. It diffs the `pub` tokens against
  `tests/baselines/pub-tokens.txt`. It runs in `mise run check`, in the `hk`
  step `visibility` and in the CI job `visibility`.
- [V] `check:visibility` finds a change. It does not tell a breaking change from
  an addition. Ticket 16 says the baselines are "change detectors, not a
  contract". Ticket 35 may replace them.
- [V] The `hk` `commit-msg` step `conventional-commit` runs `hk util
  check-conventional-commit`. The `postinstall` hook in `mise.toml` installs it
  with `hk install --mise`. The hook runs only on a machine that installed it.
  No CI step checks commit messages.
- [V] 46 of 2,620 non-merge commits do not match a Conventional Commits type.
  Many are `Revert` subjects or long prose subjects. A changelog tool must
  handle them.
- [V] `src/cli/mod.rs` sets `#[command(name = "traces", version, ...)]` on
  `Cli`. `traces --version` prints `traces 0.1.0` from `CARGO_PKG_VERSION`.
- [V] `tests/e2e/process_contract.rs` (`exit_code_zero_for_help_and_version`)
  asserts the exact `--version` stdout `traces <CARGO_PKG_VERSION>` and an empty
  stderr. `tests/e2e/help.rs` checks the `-V, --version` option signature.
- [V] `src/` and `benches/` have no other use of `CARGO_PKG_VERSION`.
- [V] `Cargo.lock` is tracked in git. `[profile.release]` sets `opt-level =
  "z"`, `strip = true`, `lto = true`, `panic = "abort"` and `codegen-units = 1`.
- [V] The current store marker is `META_VERSION = b"1"` in `src/index/store.rs`.
  It does not use the binary version. Ticket 25 removes it.
- [H] A `cargo install` without `--locked` ignores the packaged `Cargo.lock` and
  resolves the dependencies again. The planned `build.rs` of ticket 25 may then
  read the resolved lock. `--locked` then controls the tested dependency set. It
  does not decide if the fingerprint is correct. No one tested this.

Alternatives:

- Keep as is. Keep `0.1.0`, add no tag, add no check. Ticket 25 does not need a
  release process.
- Tag only. Bump `Cargo.toml` by hand, tag, and install with `cargo install
  --locked --git <repository>`. Add no release tool.
- Tag plus a `mise` release check. The check compares release versions. Evaluate
  `git-cliff` separately from the version check.
- Full tooling. Use `cargo-release` or `release-plz`, `cargo-semver-checks` and
  a release workflow. The library surface is Free (ticket 16), so this fits a
  sole consumer poorly.
- For the version label, compare three options. Use `CARGO_PKG_VERSION` only.
  Use `build.rs` with `git describe`. Or set a label from an environment
  variable in the `mise` build task, with no `build.rs`.

Include "keep as is" in the comparison for every bullet.

## Inputs from the freshness decision

See [ticket 25's Answer](./25-index-freshness-and-invalidation.md).

- Ticket 25 hands this ticket "the release process" and "the `--locked` install
  rule". The Answer says this ticket no longer gates ticket 25. The maintainer
  asked for this ticket. A reviewer called it dead weight [V: "Audit of all
  tickets"].
- Ticket 25 lists the engine tag, platform family, format epoch and two
  fingerprints. Ticket 32 supersedes the platform-family rule. Keep the
  canonical root and remove the platform family.
- The "written-by version" is the binary version. Notices use it. No identity
  comparison uses it [V].
- The format epoch is an ordered `u32`. Only `mise run index:bless` changes it.
  The task is planned, not in the repository. It rewrites a committed identity
  file and adds 1 to the epoch [V]. A version bump never changes the epoch.
- The change table for ticket 16 says: a store from an older epoch rebuilds once
  on upgrade. A patch release that changes no extractor output does not rebuild
  [V]. The release rule must keep this true.
- "Why the version floor is gone" gives four reasons. The repository has no
  version tags. For `0.x`, the minor version is the breaking one. Developer
  builds and `cargo install --git` never change the version. The crate list in
  the fingerprint covers the gap [V]. This ticket must not bring a version floor
  back.
- The "Known gaps" list says a `cargo install` without `--locked` can resolve
  other crate versions than the packaged `Cargo.lock`. This ticket owns the
  `--locked` rule [V].
- Handoff to ticket 35: `build.rs` reads `Cargo.lock` to hash six crate
  versions. After a workspace split the lock file is at the workspace root. A
  second `build.rs` for `git describe` adds a second build script, or one script
  does both jobs [V].
- The identity file and the `index:bless` task are release-adjacent. Decide if
  the release check also runs the identity test [P].

## Inputs from the freshness research

See [research 25, section H](../research/25-index-freshness-prep.md).

- Rejected: a `build.rs` git hash inside the store identity. A changed hash
  invalidates the store after every commit [V]. This does not reject a developer
  label in `--version`. Measure any build-script recompilation cost separately
  [H].
- Verdict "Major or minor fails for `0.x`, and no release process exists":
  accepted [V]. Two tags exist. Both are `merge-safety/*`.
- Row "Cancel ticket 26. Close ticket 39": a judgment call for the maintainer
  [V]. The ticket stays open on the maintainer's request.

## Inputs from the compatibility envelope

See [ticket 16's Answer](./16-grilling-compatibility-envelope.md).

- The user is the only consumer. There is no published release. No external Rust
  crate depends on the library [V].
- The Rust library surface is Free [V]. A semver promise for the library has no
  consumer. A version bump can only tell the user about the binary.
- Ticket 16 freezes exit codes, the stdout and stderr split, and the named
  payload shapes [V]. It does not name the `--version` string as Frozen. An e2e
  test asserts that string today. Classify a proposed label change before
  changing the test [P]. A test assertion alone does not set its compatibility
  tier.
- The redesign specification has its own "behaviour changes" table. An
  observable change that is absent from it is a regression [V]. This table can
  decide when a bump is needed [P].
- `index.redb` layout and versioning are Free [V].

## Inputs from the config decision

See [ticket 22's Answer](./22-config-ownership-and-lifecycle.md).

- Keep `deny_unknown_fields`. Add no `version` key to the config until the first
  breaking change [V]. This ticket must define "breaking change" for the config
  file, or state that the release rule does not.

## Inputs from the pre-release statements

See [ticket 28](./28-live-buffer-and-persisted-index-consistency.md), [ticket
29](./29-query-core-and-plan.md) and [ticket
32](./32-path-and-capability-model.md).

- Tickets 28 and 29: "The project is pre-release. The `.redb` layout is Free"
  [V].
- Ticket 32: "An epoch bump before release is free". Ticket 32 drops the escape
  for U+FDD0 on this basis [V].
- The first point of the Question settles when these statements stop being true.
  After that point, an epoch bump rebuilds the store for every user.

## Inputs from the crate topology and host decisions

See [the map's user steer on workspace layout](../map.md), [ticket
35](./35-crate-topology-and-public-surface.md) and [ticket
33](./33-workspace-host-and-composition.md). Both tickets are open.

- The steer asks to evaluate a workspace that starts with a separate CLI crate.
  This is a direction to evaluate, not a decision [V].
- [P] In a workspace, select the CLI package for `cargo install --locked`. Use
  `workspace.package.version` as one version-source option. The CLI crate
  supplies `--version`.
- A `build.rs` in the CLI crate recompiles less code on each commit than one in
  a 94k-line crate [H]. No one measured this.
- Ticket 35 may replace the `check:visibility` baselines. Evaluate semver
  tooling against actual consumers, not those baselines.

## Inputs from the specification hand-off

See [ticket 36](./36-reconcile-decisions-and-audit-coverage.md).

- Ticket 36 orders the "Code delta" sections into the refactor sequence. Its
  `Blocked by:` line does not list this ticket [V]. This ticket changes
  `mise.toml`, `Cargo.toml` and maybe `build.rs`. The specification must list
  those changes as a delta, or state that the release process is outside the
  specification.
- Ticket 25 lists "Not in code: the release process and the `--locked` install
  rule (ticket 39)" [V]. The Answer must state which file and which task carry
  them.

## Inputs from the findings ledger and the ADRs

See [the findings ledger](../findings-ledger.md) and `docs/adr/`.

- The ledger holds tactical findings outside the map's destination. A release
  process is a tactical item for the core design. It stays in the map only for
  the points that tickets 25, 28, 29 and 32 use [P].
- `docs/adr/` has ten ADRs and none covers versioning or release [V]. An ADR is
  optional here. AI-written ADRs stay `proposed`.

## What the Answer must name

The Answer must be testable. Name these items:

- The `mise` task and its exact failure condition.
- The file and the key that hold the version.
- The install line, with `--locked`, and the file that holds it.
- The `--version` output, and the edit to `exit_code_zero_for_help_and_version`
  if the output changes.
- The line in the change table for ticket 16, if any.
- The release tag pattern, the first-release rule and the missing-history rule.
- The rule for a source archive without `.git`.
- The rule for a package that reads the workspace `Cargo.lock` after a split.
- The effect of the parsing-crate list changes from tickets 30 and 35.
- The invariant owner, removable code, unresolved items and downstream tickets.

Check the chosen process against a first release, an existing release and an
unrelated safety tag. Exercise equal and lower version numbers.
Keep binary versions, format epochs and store identity as separate concepts.
Do not add a version floor to the store.

Ticket 36 must either include this Answer in the specification hand-off or state
that release tooling stays outside it. Its current blocker list omits ticket 39.
This review records the missing scope decision.
It does not change that list.

## Answer

**Scope:** a release is an annotated Git tag `vMAJOR.MINOR.PATCH`. The version
lives in one manifest key. The task `release:check` fails when that version is
not newer than the newest release tag. The tool `git-cliff` writes the release
notes and suggests the bump kind. No `build.rs` and no publish tool enter the
repository. The user approved option A for the three choices in "Decisions
after the stress test".

**Evidence:** a prototype of the check, `release_check.sh`, passes 12 scenarios
in its self-test. It also runs clean on this repository. A tested `cliff.toml`
reads all 2,655 non-merge commits in 0.25 s and skips none. Both files sit in
`.scratch/arch-design/research/39-prep/`. They are prototypes, not repository code.

### Decisions after the stress test

- Install channel (option A). Install from a Git tag with
  `cargo install --locked --git <repository> --tag vX.Y.Z traces-cli` after the split, or `... traces` before it. The CLI
  package is `traces-cli` after the split and its binary is `traces` (ticket 35).
  Before the split, the root package is `traces`, so the install command applies
  only after the split. The name
  `traces` belongs to another project on crates.io, so a registry release
  would need a rename.
- Tag convenience (option A). Add `release:tag` next to `release:check`. It
  runs the check, needs a clean tree, creates the annotated tag with the notes
  from `git-cliff`, and prints the push command. It never pushes.
- Release notes tool (option A). Adopt `git-cliff` with `cliff.toml`. The tag
  message holds the grouped notes. `release:check` prints the suggested bump
  kind as advice. No `CHANGELOG.md` file yet.

### Question dispositions

| Question | Disposition |
| --- | --- |
| 1. Boundary | Decided. Pre-release ends at the first release tag. A registry release is not the boundary. After the first tag, an epoch bump rebuilds every user's store once, and the change table gets a row that says so. Keep-as-is has no boundary. |
| 2. Version source | Decided. One key: `version` under `[package]` of the package that builds the `traces` binary. In a workspace it is `workspace.package.version`, and the CLI package sets `version.workspace = true`. The check reads it through `cargo metadata`, so it needs no path. Fix the stale "Workspace manifest" comment in `Cargo.toml`. |
| 3. When to bump | Decided. Cut a release only with a bump. Use the `0.x` rule: a minor bump when the change table gains a row or the format epoch changes, and a patch bump otherwise. The check proves "newer". A config change that rejects a valid old config is breaking. |
| 4. Task | Decided. The task is `release:check`. It fails on a version with a pre-release or build part, on a version not newer than the newest release tag, on a shallow clone, on a missing `.git`, on a stale `Cargo.lock`, and when the newest tag is not in the history of `HEAD`. The script lives in `.mise/scripts/release_check.sh` with a self-test. |
| 5. Tag pattern | Decided. The pattern is `^v[0-9]+\.[0-9]+\.[0-9]+$`. Tags such as `merge-safety/*` never match. With no matching tag, any valid version passes as the first release. |
| 6. Missing history | Decided. Fail closed. A source archive fails with "needs a git checkout". A shallow clone fails and names the fix: `git fetch --unshallow --tags`. |
| 7. Format epoch | Decided. The check prints the epoch change since the last tag as information and never fails on it. The print waits for ticket 25's identity file. A version bump and an epoch bump stay separate. |
| 8. Changelog | Decided. Adopt `git-cliff`. Setting `filter_unconventional = false` sends commits that are not Conventional Commits to an "Other" group. The notes go into the tag message. Revisit `release-plz` when the crate goes to a registry. |
| 9. Developer label | Decided. Keep `CARGO_PKG_VERSION`. Add no `git describe` and no `build.rs` for the label, because it would rebuild the crate on every commit. `--version` stays `traces <version>`, so the e2e test needs no edit. |
| 10. Store "written-by" field | Decided. Use the plain `CARGO_PKG_VERSION`. It is a label only. No comparison reads it, and a commit never changes it. |
| 11. Install line | Decided. Add `README.md` with the install line, and add a `LICENSE` file that matches the manifest licence. This also fixes `cargo package`, which fails today. Use `cargo install --locked --path .` before the split and `cargo install --locked --path crates/traces-cli` after it. |
| 12. `cargo-semver-checks` | Decided. Defer. The library surface is Free and no crate depends on it. Revisit with the first external dependent. |

### Tool survey

I checked the crates.io index and the `mise` registry on 2026-12-01.

| Tool | Verdict |
| --- | --- |
| `git-cliff` 2.14.2 | Adopt. Tested here. |
| `cargo-release` 1.1.7 | Defer. `release:tag` covers the same steps. |
| `release-plz` 0.4.3 | Defer until the crate goes to a registry. It needs a CI token. |
| `cargo-dist` 0.34.0 | Defer until a user has no Rust toolchain. |
| `cocogitto`, `knope`, `svu`, `cargo-smart-release` | Skip. They overlap with `hk` and `git-cliff`, or target registry releases. |
| `cargo-semver-checks` 0.51.0 | Defer. No external consumer exists. |

### Items that the ticket needs

- Task and failure condition: question 4.
- Version file and key: question 2.
- Install line and its file: question 11. The file is `README.md`.
- `--version` output: unchanged. No edit to
  `exit_code_zero_for_help_and_version`.
- Change-table row: the first release tag ends pre-release (question 1).
- Tag pattern, first-release rule, and missing-history rule: questions 5 and 6.
- Source archive rule: fail closed.
- Workspace lock rule: `cargo metadata --locked` and `cargo install --locked`
  use the lock at the workspace root. A build script finds it by a documented
  relative path.
- Crate-list changes from tickets 30 and 35 change the store fingerprint, not
  the version. They need a change-table row and no bump rule.
- Invariant owner: `release_check.sh`. Version owner: the manifest. Epoch
  owner: ticket 25. Removable code: none.

### Handoffs

- Ticket 35 places the version key, the package name in the install line, and
  `README.md` for a workspace.
- Ticket 36 lists this delta in the specification: two tasks in `mise.toml`,
  `.mise/scripts/release_check.sh` and its self-test, `cliff.toml`, a
  `git-cliff` entry in `mise.toml` and `mise.lock`, `README.md`, `LICENSE`, and
  the `Cargo.toml` comment. Its `Blocked by:` line omits this ticket.
- Ticket 25 keeps the version, the epoch, and the fingerprint separate.

### Implementation gates

Run these before the first release. Do not claim that an unrun gate passes.

- Run `release_check_selftest.sh` in CI. A CI job that runs the check needs
  `fetch-depth: 0`.
- Test the advertised install line (`traces` before the split, `traces-cli` after it) from a
  clean directory and run `traces --version`. The effect of `--locked` there
  stays untested.
- Run `cargo package --list` (`cargo package -p traces-cli --list` after the split) and confirm that it exits 0.
- Test the `release:tag` task on a scratch repository.
- Add `git-cliff` to `mise.toml` and `mise.lock`, and run
  `mise install --locked`.

## Addendum: final-review amendments

Status: approved by the user. These amendments supersede any conflicting text above. Nothing shipped, so no migration applies.

- **Install lines (C18, C19).** Each tag advertises the install command that
  the tag supports. Before the split, the package is `traces`. After the
  split, use `cargo install --locked --path crates/traces-cli` and
  `cargo package -p traces-cli --list`. The gate tests the advertised line.
- **Bump rule (C21).** A crate-list change follows the normal next-release
  rule. A change-table row means a minor bump. The check enforces order only.
