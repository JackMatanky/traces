# Spec review

Subject: `.scratch/arch-design/spec.md` at `HEAD` `d593d3f0`.

Method: four reviewers compared the spec with tickets 16 to 39, the map and the mission. I checked the quotes in the rows marked Verified against the ticket text. Reviewer raw outputs are in the subagent artifact store. Rows marked Reported are not yet checked by me.

Verdict: do not split the spec into build tickets yet. Fix the blockers first.

## Blockers

| ID | Spec | Ticket | Status |
| --- | --- | --- | --- |
| B1 | Line 256: a mixed pair of kinds is false for `==`, `<` and `in`. | Ticket 19 lines 89 to 94: the rule applies across brackets. `Int` and `Float` share a bracket. `Date` and civil `DateTime` share a bracket and compare at civil midnight. | Verified |
| B2 | Line 215: a cold `WorkspaceHost` owns the owner thread. Line 231 gives it a message loop and two workers. | Ticket 33 lines 143 to 148: `WorkspaceHost` starts no thread. A `HostRuntime` owns the threads and the watcher. | Verified |
| B3 | Line 317: the adapter benchmark decides the durability default. | Ticket 27 line 77 calls the `None` row loss on `ENOSPC` an adoption blocker. Ticket 36 weighs it. A latency result cannot settle it. | Verified |
| B4 | Line 247: the document model stores slugs and footnotes. It says no `NoteDoc` type exists yet. | Ticket 23 lines 363 to 365: store no slug, and `NoteDoc` holds footnotes and callouts. The spec mixes baseline and target. | Verified |
| B5 | Line 181: output shapes for `task` are frozen. No exception names the depth fix. | Ticket 29 lines 372 to 380: the depth fix changes flat task output and needs a change-table row. | Verified |
| B6 | Line 253: one owned value model. | Ticket 18 line 458: two owned value types. A schema-local literal type serves schema options and values files. | Verified |
| B7 | Line 192: no migration rows apply. | Ticket 16 line 71: a change absent from the change table is a regression. Ticket 39 and ticket 35 add rows for removed `pub` items. | Reported |
| B8 | Line 420: body-section outline is advisory and deferred. | Ticket 38 line 97 supports the check as advisory. The map handoff includes ticket 38. Deferral needs your approval. | Verified |
| B9 | Gates at lines 411 and 438 to 458. | Ticket 36 lines 223 to 242 and the handoff add barriers before the first slice and before the CLI split. They also add the link-consistency oracle and the `LSP` restart branch. The spec drops them. | Reported |
| B10 | Lines 301 to 303: the racy rule uses a window around the scan start. | Ticket 25 line 239: set the bit when `mtime >= scan_start - 2 s`. The rule is one-sided. Future-dated files stay racy. | Verified |

## Major findings

| ID | Finding | Status |
| --- | --- | --- |
| M1 | Ticket 34 line 313: if replacement fails, `traces index` prints the failure instead of the notice. Spec line 350 drops that branch. | Verified |
| M2 | Ticket 22 lines 205 to 216: `init` trusts the workspace only under two conditions. Spec line 242 says it prints a hint and exits 0. | Verified |
| M3 | Spec lines 225 to 228 say a lazy set holds its generation. Ticket 21 line 321 says no lazy set leaves a request. | Verified |
| M4 | Ticket 30 line 905: `==` checks exact date and precision. Only `in`, `not in` and `member_of` test membership. Spec line 260 says a coarse literal means membership. | Reported |
| M5 | Ticket 28 line 910: the staleness bound applies only to paths without a buffer. Spec line 304 states it without scope. | Reported |
| M6 | Ticket 20 lines 107 to 115 reduce classes before conflict checks. Spec line 285 says unreduced in both directions. | Reported |
| M7 | Ticket 31 lines 129 to 135: settings stay outside `RenderInputs`. The dialog provider sits inside. Spec line 331 differs. | Reported |
| M8 | Ticket 35 rules for flat layout, `internals` snapshots, `unreachable_pub`, `ChangeSource` and tooling migration are absent. | Reported |
| M9 | Ticket 39 preconditions are absent. They cover a clean tree, tag selection, ancestry, locked metadata and a clean-directory install test. | Reported |
| M10 | Ticket 24 write-transaction fence and atomic facet replacement are absent. | Reported |
| M11 | Ticket 31 fail-closed lazy-error rule is absent. | Reported |
| M12 | Ticket 32 physical metadata identity and ban on deleting user files are absent. | Reported |
| M13 | The testing seam says no second seam. Ticket 35 keeps unit tests in source files and integration tests on the host API. | Reported |
| M14 | Wait rules have no precedence: epoch `Busy`, publish cap, 2 second `Stale` and 250 ms position `Stale`. | Reported |

## Untestable wording

- `Busy` has no bound. The spec names a gate but sets no pass condition.
- "Three measurement gates" at line 453 does not match the seven empty cells in the table.
- "All or nothing" and "the checked operation" have no commit point or rollback rule.
- "Footprint ticket 23 sets" names no metric.
- "The host must support them" for LSP and MCP has no readiness check.
- "Last tag" must mean the newest matching release tag.

## Recommended corrections

1. Correct B1 to B6 and B10 in the spec. Each correction restores a ticket decision. None changes a decision.
2. Add a compatibility ledger section. It lists each observable change, its owner, its scenario and its ticket. Cover B5, B7 and M1.
3. Restore the gate barriers from B9 and the failure actions from the handoff.
4. Ask you to decide B3 and B8. Evidence cannot settle them.
5. Re-run the review on the corrected spec before `to-tickets`.

## Second pass

You decided to keep the body outline and to leave the durability choice to ticket 36. I corrected `spec.md` and reran two reviewers.

Reported rows after the rerun:

- Refuted: B7 (the spec keeps the change-table rule), B9 as a blanket omission, M5.
- Confirmed and fixed: M4, M6, M7, M8, M9, M10, M11, M12, M13.
- Not fixed: M14. The spec still gives no precedence among the epoch `Busy` bound, the publish cap, the 2 second `Stale` bound and the 250 ms position bound.

Other fixes: `HostRuntime` owns the root registry, `Int`, `Float` and `Object` appear in the value list, null rules, the `Stale` triggers, ledger tiers, release preconditions, the LSP gate comparisons and the build order.

Open after the second pass:

- Ticket 25 line 590 says a replacement failure prints "as well". Ticket 34 says "instead". The spec follows ticket 34. Ticket 25 needs an edit.
- The ledger omits many smaller observable changes that the reviewer listed (for example `date(link)`, `file.day` retirement, non-UTF-8 skips). The ledger states that a ticket adding a change must add its row.
- Task status kind and the unknown-symbol fallback to `Todo` (ticket 23 lines 352 to 355) are not in the spec.
- Wait precedence (M14) has no decision in any ticket.
