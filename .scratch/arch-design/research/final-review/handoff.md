# Handoff and sign-off request

Baseline: `HEAD` `f2f5c219`. No implementation started. All ticket edits are
uncommitted.

## Recommendation: ready for your sign-off, with named gates

The coherence audit found 91 conflicts between tickets. You decided the
blockers. I applied the fixes as in-place edits and as an addendum in 13
tickets. Two scout re-audits of those edits found 32 more conflicts. I edited
all of them in place. A final scout pass found 6 editorial leftovers, now
edited.

I did not run a scout pass on the last 6 edits. Each edit matched exact old
text, so the old text existed. A reader should still skim tickets 21, 26, 27,
28 and 33 once.

## Decisions you made

E1 `trust` without config exits 1. E2 a held-cache read exits 0 after a
complete fresh parse. E3 existing commands keep exit 1, and exit 2 serves
invalid invocation and the new `check` paths. E4 three parser exceptions
(inline datetime, NaN, civil naive datetime). W01 two-tier freshness. Then
eager schema loading, admission wait then `Busy`, wall-clock racy rule, total
sort order, duplicate select warning, coarse membership, install lines per
tag, week-start rule and `filename_date` default `prefix`. A1 to A9 approved
as recommended. See the [current spec](../../spec.md) for the `traces check`
flags.

## Implementation gates

| Gate | Owner | Prerequisite | Fixture | Pass | Failure action |
| --- | --- | --- | --- | --- | --- |
| Adapter benchmark through store close | `index` | real adapter | one vault, `None` and `Immediate` | median, p95, memory, parity. Budget missing | revisit default |
| LSP restart targets and recovery | LSP effort | targets for first correct response and full index recovery | representative vault, interrupted refresh | compare validated reopen and rebuild in both durability modes | consider replay only if both paths miss a target and replay meets it |
| MCP file-operation recovery | host | recovery policy | multi-note write | recovers | keep writes off |
| Link consistency, closed pipe, cache repair, restored mtime | `traces-cli`, `index` | release build | 3001-note vault, 156 KB output. Baseline: `table` piped to `head -c 1` exits 134 | exit by rule, no panic text, one notice | fix before the CLI split |
| Collation size and CLI split boundary | CLI | release builds before and after the split | ICU and simpler comparator | compare release size, sort time and exact output | keep ICU unless the simpler option saves enough and preserves output or the maintainer approves an exception |
| Template parity and descendant storage | `template`, `schema` | generation-parity work | shallow, deep, dense | parity, memory. Cutoff missing | keep CSR and `bit-vec` unless the measurements and parity tests support a change |
| Request wait budgets | host | admission record and monotonic clock | representative vault and fake-clock contention schedule | set both budgets. Check queue, epoch, pin and position outcomes without a reset | adjust the wait policy before the first working slice |
| Cold-cache walk cost | `index` | racy rule | 50k files | wall time reported. Rust walk baseline 912 ms cold, 111 to 117 ms warm | revisit two-tier freshness |
| Parser exception count (E4) | `note` | real vault | your vault | count of affected values reported | reclassify the exception |
| Helper dry-run test | `template` | `check --template` | each file and dialog helper | no file write in `DryRun` | fix the helper |
| Lazy set escape | host | host API | each host operation | no operation returns a lazy set | change the API |
| Generation id parity | `index`, `query` | `generation_id` | two fallback snapshots | distinct ids | add a base-install counter |

## Probe result (A4)

A source scan of `src/template/engine` found no helper that writes a file or
starts a process. `file.write_to` only records a path. Only `ui.*` helpers
prompt. See finding F10 in `research-findings.md`. No helper ran under
`DryRun`, so the runtime test stays a gate.

## Scope

This review covers the Wayfinder tickets only. Implementation slices, exit
checks and rollback points belong to `to-spec` and `to-tickets`. Thresholds
stay open until a first measurement exists. F1 (cycle order comment and
test) edits source, so it stays a finding for `to-tickets`.

## Checks

`mise check` passed on f2f5c219 plus these edits (compile, `hk` hooks,
visibility and layer checks). It changed `mise.lock`, and I reverted that.
STE lint passed on prose I wrote with the `say` tool. Python edits to ticket
files bypass that lint. Markdown style warnings remain (line length, table
pipes). I ran no link check after the last edits. No external review ran. No
benchmark ran. IWE precedent was not redone. Rows marked A in the audit table
are unverified.

## Final handoff

The maintainer approved the wait policy and the last decision corrections.
[The specification](../../spec.md) records the current contract and gates.
The build ticket split carries the ledger check and the task-status BDD
scenario. The harness wait profile is 500/250 ms. The durability default
stays open until the store-close benchmark and restart recovery produce
evidence and you decide. Keep replay out unless simpler recovery misses the
target. The CLI split stays last.

Independent review of the first draft found six gaps. All are resolved in
text. The proof-scan gate still needs its measurement: request latency,
proof lag and peak memory on slow and failed scans and a close-reopen
under pin pressure. That gate runs before the LSP target is set.

Decision approval does not close the Wayfinder. Human sign-off is a
separate step.

## Remaining decisions

The maintainer named robust options for the open calls. Evidence still
decides the defaults.

- Admission budgets: the harness profile is 500 ms from request receipt
  and 250 ms shared by epoch and pin waits, recorded in issue 41. The
  production values wait for the release-mode measurement and a decision.
- Collation: ICU root collation with the document-key tie break is the
  reference in issue 13. Issue 51 compares release size, sort time and exact
  output on the same target. Issue 50 checks size again after the split. Keep
  ICU unless the simpler option saves enough and preserves frozen output or the
  maintainer approves an exception.
- Durability: `Immediate` is the robustness candidate, recorded in issue
  30 and the spec. The benchmark and restart comparison produce the
  evidence. A human decision sets the default.
- LSP restart targets: the LSP effort sets separate targets for the first
  correct response and full index recovery. Base both on editor needs on a
  representative vault. Compare validated reopen and rebuild with evidence from
  issue 53. Consider replay only if both paths miss a target and replay meets
  it. This replaces the single restart target before the first working slice
  in [the coverage decision][coverage].
- Severity rule: resolved earlier. A reject-severity field violation exits
  1. An outline warning alone exits 0.
- Wayfinder sign-off: still open and reserved for the maintainer.

The earlier wait and proof research notes are folded into the issues and
the spec. They no longer exist as separate files. The old review draft
[specification](specification.md) is a historical record. [The current
specification](../../spec.md) is the only current contract.

[coverage]: ../../tickets/36-reconcile-decisions-and-audit-coverage.md#lsp-and-mcp-recovery-gates
