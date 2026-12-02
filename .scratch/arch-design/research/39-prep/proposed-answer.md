# Ticket 39 proposed answer

Ticket:
[How does Traces version and release the codebase?](../../arch-design/issues/39-codebase-versioning-and-release.md)

This file is a proposal. It changes no ticket. Evidence sits in
[the research notes](./notes.md). A working prototype sits beside this file:
`release_check.sh` and `release_check_selftest.sh`. The prototype runs 12
scenarios and passes all of them. It also runs clean on this repository.

## Summary

A release is an annotated Git tag `vMAJOR.MINOR.PATCH`. The version lives in one
place, the manifest of the package that builds the `traces` binary. A `mise`
task, `release:check`, fails when the version is not newer than the newest
release tag. The tool `git-cliff` writes the release notes and suggests the bump
kind. No `build.rs` and no publish tool enter the repository now.

## Design goals check

| Goal | How the design meets it |
| --- | --- |
| Performance | No `build.rs` for a version label, so a commit never forces a full recompile of the crate. The check runs in under a second. |
| User friendly | One task checks and one task tags. Each failure message names the fix. The install line is one copyable command. |
| Flexible | The check finds the package by its binary target, so it works for one crate and for a workspace. |
| Maintainable | One script with a self-test, in the style of `check_spec_change.sh`. No new tool in `mise.lock`. |
| Expandable | The tag pattern and `cliff.toml` leave room for `cargo-dist`, `release-plz`, and crates.io. Each has a revisit trigger. |

## Stress test findings

I tested the first design with a prototype and with the repository facts.

- **S1. `sort -V` mishandles pre-release tags.** It puts `1.0.0-rc.1` after
  `1.0.0`. The check accepts only `vMAJOR.MINOR.PATCH` tags and versions. A
  pre-release version fails with a clear message.
- **S2. A plain string compare is wrong for `0.9.0` and `0.10.0`.** The
  prototype uses `sort -V` and passes this case.
- **S3. A tag on another branch gives a wrong baseline.** The check fails when
  the newest tag is not in the history of `HEAD`. The prototype passes this
  case.
- **S4. A source archive has no history.** A release gate that skips silently
  could pass without a check. The check fails closed with "needs a git
  checkout". This changes my first note, which said the check skips.
- **S5. A shallow clone hides tags.** The check fails and names the fix:
  `git fetch --unshallow --tags`. A CI job would need `fetch-depth: 0`.
- **S6. `cargo metadata --locked` also checks the lock file.** A stale
  `Cargo.lock` fails the release check for free.
- **S7. The check must not read the version with `grep`.** A workspace can use
  `version.workspace = true`. The check reads `cargo metadata` and picks the
  package that owns the `traces` binary target. This works for any layout.
- **S8. A `build.rs` that embeds `git describe` rebuilds the crate on every
  commit.** This costs the whole developer loop for a cosmetic label.
- **S9. `cargo package` fails today.** The manifest names `README.md`, which
  does not exist. The manifest also names a licence with no `LICENSE` file.
- **S10. crates.io is closed.** The name `traces` belongs to another project.
  A registry release needs a rename, which is a larger decision.
- **S12. `git-cliff` fails on this repository with its default config.** It
  reads `merge-safety/*` tags as versions and stops with a semver error. Its
  first release, `0.1.0`, does not match a `v`-prefixed tag pattern. A config
  needs `tag_pattern` and `initial_tag = "v0.1.0"`. With a 30-line config it
  reads all 2,655 non-merge commits in 0.25 s and skips none.
- **S11. The effect of `--locked` on `cargo install --git` is untested.** The
  Cargo docs say it asserts the lock file and also say it does not change
  resolution. Treat it as a guard until a test shows more.

## Tool survey

I checked the crates.io index and the `mise` registry on 2026-12-01. [V]

| Tool | Version, licence | What it does | Verdict |
| --- | --- | --- | --- |
| `git-cliff` | 2.14.2, MIT or Apache-2.0 | Writes grouped notes from commits and computes the next version. | Adopt. Tested here. |
| `cargo-release` | 1.1.7, MIT or Apache-2.0 | Runs locally. Bumps the version, commits, tags, and can push. Dry run by default. | Defer. `release:tag` covers the same steps. |
| `release-plz` | 0.4.3, MIT or Apache-2.0 | Opens release PRs in CI. Uses `git-cliff` and `cargo-semver-checks`. Needs a token. | Defer. Revisit when the crate goes to a registry. |
| `cargo-dist` | 0.34.0, MIT or Apache-2.0 | Builds binaries and installers on a tag. Writes a GitHub workflow. | Defer. Revisit when a user has no Rust toolchain. |
| `cocogitto` | 7.0.0, MIT | Lints commits, bumps, and writes changelogs. | Skip. `hk` lints commits and `git-cliff` covers the rest. |
| `knope` | 0.24.0, MIT | Changeset and commit based releases. | Skip. It adds a second workflow. |
| `cargo-smart-release` | 0.22.0, MIT or Apache-2.0 | Publishes workspace crates with changelogs. | Skip. It targets registry releases. |
| `svu` | in the `mise` registry | Prints the next version from commits. | Skip. `git-cliff --bumped-version` does it. |
| `cargo-semver-checks` | 0.51.0, Apache-2.0 or MIT | Lints library API changes. | Defer. No external crate depends on the library. |

All nine tools sit in the `mise` registry or on crates.io, so each installs
through the existing `mise install --locked` path. A new tool needs an entry
in `mise.toml` and `mise.lock`.

## Decisions for you

- **D1. Install channel.**
  - A (recommended). Install from a Git tag:
    `cargo install --locked --git <repository> --tag vX.Y.Z traces`. No
    rename, and it works today.
  - B. Rename the package and release to crates.io. This opens a semver
    promise to a public registry that has no consumer yet.
- **D3. Release notes tool.**
  - A (recommended). Adopt `git-cliff` with the tested `cliff.toml`. The tag
    message holds grouped notes. `release:check` prints the suggested bump
    kind as advice. No `CHANGELOG.md` file yet.
  - B. Defer the tool. `release:tag` prints a plain `git log` list.
- **D2. Tag convenience.**
  - A (recommended). Add `release:tag` next to `release:check`. It runs the
    check, needs a clean tree, creates the annotated tag with the notes from D3,
    and prints the push command. It never pushes.
  - B. Only `release:check`. You run `git tag` by hand.

## Answers

- **Q1. The boundary.** Pre-release ends at the first release tag. A registry
  release is not the boundary, because crates.io is closed (S10). After the
  first tag, an epoch bump rebuilds every user's store once. The change table
  needs a row that says so. Keep-as-is has no boundary, so tickets 25, 28, 29,
  and 32 depend on an undefined word.
- **Q2. Version source.** One key: `version` under `[package]` of the package
  that builds the `traces` binary. In a workspace, it is
  `workspace.package.version` and the CLI package sets `version.workspace =
  true`. The check reads it through `cargo metadata`, so it needs no path.
  Fix the stale header comment "Workspace manifest" in `Cargo.toml`.
- **Q3. When to bump.** Cut a release only with a bump. Use the `0.x` rule: a
  minor bump when the change table gains a row or the format epoch changes. A
  patch bump otherwise. The check proves "newer", and you judge the kind.
  A config change that rejects a valid old config is breaking, because the
  config denies unknown fields.
- **Q4. The task.** `release:check`. It fails when the version has a pre-release
  or build part. It fails when the version is not newer than the newest release
  tag. It fails on a shallow clone, on a missing `.git`, and when the newest tag
  is not in the history of `HEAD`. It also fails when `Cargo.lock` is stale.
  When `git-cliff` exists, it prints the suggested bump kind. The script lives
  in `.mise/scripts/release_check.sh` with a self-test.
- **Q5. Tag pattern and first release.** The pattern is
  `^v[0-9]+\.[0-9]+\.[0-9]+$`. Tags such as `merge-safety/*` never match. With
  no matching tag, any valid version passes as the first release.
- **Q6. Missing history.** Fail closed (S4, S5). Name the fix in the message.
- **Q7. Format epoch.** The check prints the epoch change since the last tag as
  information. It never fails on it, because a version bump and an epoch bump
  are separate concepts. The print waits until ticket 25's identity file
  exists. A store from an older epoch rebuilds once on upgrade. A patch release
  with no extractor change does not.
- **Q8. Changelog (D3 option A).** Adopt `git-cliff` with `cliff.toml`. It
  skips no commit, because `filter_unconventional = false` sends the rest to
  an "Other" group. The notes go into the tag message. A `CHANGELOG.md` file
  waits for a reader. The suggested bump is advice. The change table stays the
  authority, because a commit type cannot see a frozen item. Revisit
  `release-plz` when the crate goes to a registry.
- **Q9. Developer label.** Keep `CARGO_PKG_VERSION`. Add no `git describe` and
  no `build.rs` for the label (S8). `--version` stays `traces <version>`, so the
  e2e test needs no edit.
- **Q10. Store "written-by" field.** Use the plain `CARGO_PKG_VERSION`. It is a
  label only and no comparison reads it. A commit never changes it, so the
  store does not churn.
- **Q11. Install line.** Add `README.md` with the install line of D1 option A,
  and add a `LICENSE` file that matches the manifest licence. This also fixes
  `cargo package` (S9). For a local build, use `cargo install --locked --path
  .`. In a workspace, the package name in the line is the CLI package.
- **Q12. `cargo-semver-checks`.** Defer. The library surface is Free and no
  crate depends on it. Revisit with the first external dependent.

## Items that the ticket needs

- Task and failure condition: Q4.
- Version file and key: Q2.
- Install line and its file: Q11. The file is `README.md`.
- `--version` output: unchanged (Q9). No test edit.
- Change-table rows: the first release tag ends pre-release (Q1).
- Tag pattern, first-release rule, missing-history rule: Q5 and Q6.
- Source archive rule: fail closed (S4).
- Workspace `Cargo.lock` rule: `cargo metadata --locked` and `cargo install
  --locked` use the lock at the workspace root. A build script finds it by a
  documented relative path.
- Crate-list changes from tickets 30 and 35 change the store fingerprint, not
  the version. They need a change-table row and no bump rule.
- Invariant owner: `release_check.sh`. Version owner: the manifest. Epoch
  owner: ticket 25.

## Handoffs

- Ticket 35: place the version key, the package name in the install line, and
  the `README.md` for a workspace.
- Ticket 36: list this delta in the specification: `mise.toml` (two tasks),
  `.mise/scripts/release_check.sh` and its self-test, `README.md`, `LICENSE`,
  `cliff.toml`, a `git-cliff` entry in `mise.toml` and `mise.lock`, and the
  `Cargo.toml` comment. Its blocker list omits ticket 39.
- Ticket 25: keep the version, the epoch, and the fingerprint separate.

## Implementation gates

Run these before the first release. Do not claim that an unrun gate passes.

- Run `release_check_selftest.sh` in CI. A CI job that runs the check needs
  `fetch-depth: 0`.
- Test `cargo install --locked --git <repository> --tag vX.Y.Z traces` from a
  clean directory and run `traces --version`.
- Run `cargo package --list` and confirm that it exits 0.
- Test the `release:tag` task on a scratch repository.
- Add `git-cliff` to `mise.toml` and `mise.lock`. Run `mise install --locked`.
  The ephemeral test run changed `mise.lock`, so check its diff before commit.
