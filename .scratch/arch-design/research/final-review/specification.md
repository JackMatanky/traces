# Final specification (historical)

Superseded by [the current specification](../../spec.md). This file stays as
a record of the review state. The ADR inventory now lives in the current
specification.

Baseline: `HEAD` `f2f5c219`. This file proposes. It changes no ticket, map,
or ADR. Tags: [V] checked, [P] proposal.

## 1. Contract map

| Invariant | Owner | May depend on | Error behavior | Caller duty |
| --- | --- | --- | --- | --- |
| Note facts and parse rules | `note` | settings owned by `note` | Infallible facts plus notices | Pass text and revision |
| Value model | `field` and `note` | none | Type mismatch is data | Compare through relation types |
| Schema graph and bindings | `schema` | foundation and vocabulary only (ticket 35 rule 3) | Typed diagnostics. No partial bundle | Admit one generation per request |
| Index store and freshness | `index` | `note`, `schema` | Repair quietly or bypass with one notice | Hold one snapshot per request |
| Query plan | `query` | `index`, `field` | Plan errors before reads | Pass one temporal frame |
| Templates | `template` | `query`, `schema` | Diagnostics with locations | Render against one generation |
| Workspace host | `WorkspaceHost` | all of the above | Typed errors | Own buffers, watcher, trust |
| Rendering and exit codes | `traces-cli` | host | Maps errors to exit codes | Print only through `StdoutWriter` |

Rule: no layer reads ambient clock, environment, or cwd. Only authorized
adapters touch the OS (the host, dialogs, path I/O, the redb file, select
files). Ticket 35 rule 7 needs this wording (conflict C7).

Compatibility: CLI output, config, schema files, and exit codes 0, 1, 2, 130
stay frozen until a human decides ticket 16 against ticket 20.

## 2. Change ledger

| Change | Tickets | ADR | BDD scenario | Check |
| --- | --- | --- | --- | --- |
| Request frame and pinned generation | 21, 24, 28, 33 | workspace host | stale read after edit | host test |
| Admission of schema generation | 37 | proposed | older success after newer failure | unit |
| Binding rules and unreduced classes | 20, 37 | proposed | later inclusion after exclusion | unit |
| Template generation parity | 31, 37 | proposed | publish during render | test |
| Freshness and racy check | 25 | store identity | restored mtime | e2e |
| Diagnostics as data | 34 | diagnostics | check JSON golden | golden |
| Crate split | 35 | topology | none | boundary check |
| Release and install | 39 | none | install smoke | release gate |

Links go both ways. Slice assignment belongs to `to-spec`. The
numbers 36 and 39 need an added back reference. [P]

## 3. ADR inventory

No ADR is accepted here. New records start as `proposed` and use the project
ADR tool.

| Record | Action | Source tickets |
| --- | --- | --- |
| 0001 Minijinja lazy interactive functions | Update pointer | 21, 31 |
| 0002 Config trust and tracking | Update pointer | 22, 32 |
| 0003 Index-based dialog selection | New ADR (unattended prompts) and pointer | 21, 33 |
| 0004 CLI error presentation | New ADR (diagnostics) and pointer | 34 |
| 0005 redb index and QueryOps | Update pointer | 24, 29 |
| 0006 File class schemas | New ADR (class data, global layer) and pointer | 20 |
| 0007 Field inheritance resolution | Update pointer | 20 |
| 0008 Query source selection | Update pointer | 29 |
| 0009 Index refresh (proposed) | Replace with the store identity ADR | 25, 32 |
| 0010 Filter date literals (proposed) | Supersede in part | 19, 29 |
| New: value model and relations | Draft | 18, 19 |
| New: temporal frame and dialects | Draft | 21, 30 |
| New: path capability | Draft | 32 |
| New: workspace host | Draft | 33 |
| New: crate topology | Draft | 35 |

Ticket 39 needs no ADR. The "Index Fingerprint" glossary entry in
`src/index/GLOSSARY.md` is stale. Glossary edits wait for the cutover.

## 4. Layer order

Follow `research/36-prep/proposed-answer.md` "Dependency sequence". The CLI
split comes last, after one vertical slice. Ticket 35 "Order of the work"
step 1 conflicts and must change (C6). Shared interface design may finish
before the order starts. Implementation order does not follow design order.

## 5. Delta list

| Delta                  | Baseline                                               | Target                             | Fixture                      | Method                       | Pass           |
| ---------------------- | ------------------------------------------------------ | ---------------------------------- | ---------------------------- | ---------------------------- | -------------- |
| Store close time       | not measured                                           | measured                           | one vault, both durabilities | adapter benchmark            | gap: no budget |
| LSP restart            | not measured                                           | set before the first working slice | large vault                  | interrupt refresh            | gap: no target |
| Collation size         | not measured                                           | measured                           | binary with and without ICU  | size diff                    | gap: no limit  |
| Descendant storage     | not measured                                           | direct edges first                 | shallow, deep, dense         | peak memory, two generations | gap: no cutoff |
| Admission wait bound   | none                                                   | named value                        | contended epoch change       | timed test                   | gap: no value  |
| Cold-cache walk        | Rust walk 912 ms cold, 111 to 117 ms warm at 50k files | within staleness bound             | 50k files                    | wall time                    | gap: no limit  |
| Parser exception count | unknown                                                | counted                            | real vault                   | scan                         | gap: no limit  |

Missing values stay gaps. A human or the first measurement sets them.

## 6. Paper test of future change

| Change | Owners touched | Contracts touched | Result |
| --- | --- | --- | --- |
| New consumer (for example a second host) | host, one adapter | admission record, capability set | 2 owners, 2 contracts. Needs no change to `query` or `schema`. |
| New schema field kind | `field`, `schema`, one coercion rule | value model, relation module | 3 owners, 2 contracts. `index` and `query` stay unchanged only if the kind reuses an existing relation. A new sort class would touch the total sort order too. |
| Replace the persistence adapter | `index` | store trait, freshness contract | 1 owner, 2 contracts [H]. The racy rule and the epoch rule must move with the adapter. |

Findings from the test:

- Repeated policy: unknown-class handling sits in `SchemaService::matches`
  and in the planned binding rule. Put it in one place.
- State without an owner: the admission wait bound has no value or owner yet.
  The gate list names it.
- Rejected: a plug-in point for value kinds. No current use.
- Excess allocation: not tested. The descendant-storage gate covers it.

## 7. Appendices

### Appendix A. Ticket 38 body-section outline (advisory, deferred)

- Schemas gain an outline check for body sections. It is advisory and matches
  display names of headings.
- Rules: an occurrence minimum, an optional maximum, an optional order list,
  and optional nesting by depth or parent heading (not both).
- The check parses fresh content. The stored heading facet and the index
  format stay unchanged.
- Matching: trim the name, compare with case sensitivity, skip headings in
  quotes and lists, skip math-only headings, and treat an empty heading as a
  candidate with an empty name.
- Reports: a missing heading or parent reports at the note level. A duplicate,
  a wrong order position or a wrong depth reports at the heading line.
- Order rules cover only the named headings. One order list for each section
  table. Composition across classes stays open.
- A schema without the new rules behaves as before (Migratable).
- Out of scope: section contents, tasks or links, block rules, token budgets.
- Open: the heading DTO home (BND-07), cold and warm timing, and the test
  cases for Setext, empty, math-only, quote and list headings.

### Appendix B. Ticket 39 release handoff

- Pre-release ends at the first release tag. A registry release is not the
  boundary, because the name `traces` belongs to another crates.io project.
- One version key: `version` under `[package]`, or `workspace.package.version`
  after the split. `release:check` reads it.
- Bump rule (0.x): a minor bump when the change table gains a row or the
  format epoch changes, and a patch bump otherwise.
- `release:check` fails on a pre-release or build part, a version not newer
  than the newest `^v[0-9]+\.[0-9]+\.[0-9]+$` tag, a shallow clone, a missing
  `.git` and a stale `Cargo.lock`. It prints the epoch change as information.
- `release:tag` runs the check on a clean tree, creates the annotated tag with
  `git-cliff` notes and prints the push command. It never pushes.
- Install line: `cargo install --locked --git <repository> --tag vX.Y.Z` with
  `traces` before the split and `traces-cli` after it. A local build uses
  `--path .` before the split and `--path crates/traces-cli` after it.
- Add `README.md` and a `LICENSE` file that matches the manifest. The
  `cargo package` command fails today without them.
- Defer `cargo-semver-checks` until the first external dependent.
- Prototypes: `release_check.sh` (12 scenarios) and `cliff.toml` (2,655
  commits in 0.25 s) in `research/39-prep/`. They are not repository code.
- Advisory or deferred: ticket 38, ADR text, change-table rows, glossary.
