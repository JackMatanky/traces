# Build ticket review

**Status: repairs applied.** The seven blockers and the per-issue repairs below
are now in the issue text. The queue is ready for human review of the wording
in blocker 3, and for the decision crosswalk. Do not start implementation.

The table reviews all 52 issues in the [build index](build-index.md) against
the [design spec](spec.md) and the
[Wayfinder map](map.md).
Build numbers refer to the build index. Design numbers refer to the map.
An extraction match is not evidence that a behavior has an owner and a test.

## Approval blockers

1. **Durability can hold up the first CLI slice.** Build 41 depends on 30 and
   blocks 42. Build 30 combines the benchmark with the final default choice.
   The spec's Index and freshness section defers that choice to LSP recovery.
   Let the benchmark finish on its own. Keep the default provisional.
2. **Generation parity can pass without a parity test.** Build 37 describes
   publication during render, but its checkboxes only measure storage. Design
   37 needs an old render to retain its metadata and hierarchy across publish.
   Check both snapshots and the next render on a deterministic schedule. Keep
   that exit check separate from optional storage changes.
3. **Note checks disagree on severity.** Design 34 maps reject field violations
   to exit 1 but its flag addendum calls both passes advisory. Build 20 tests
   rejects, and 45 does not pin a combined outcome. Keep the field exit mapping
   and make only the outline advisory. Get approval for that correction.
4. **The ICU size gate lacks a decision owner and an order.** Build 13 assumes a
   limit, 51 can report a missing limit, and 50 checks size after the move.
   Measure both binaries before cutover and name who sets the limit. Check the
   chosen limit again after the split. Do not hold pure relation work for it.
5. **The ledger gate can pass on an incomplete ledger.** Build 01 checks rows
   that exist. It cannot detect a missing behavior row. Give each behavior
   owner a pin or migration check and check links in both directions. Separate
   current behavior pins from tests for named repairs.
6. **Proof scope is inconsistent.** The spec defers production proof scheduling
   to LSP but its freshness section still assigns it to admission. That section
   also prohibits success on an unproven snapshot. Ordinary reads must succeed
   from their valid pin without waiting for proof. Keep the pure predicate and
   fake schedule in this build. Limit proof success to callers that ask for it.
7. **The store can rebuild more than once at cutover.** Build 10 calls for an
   epoch bump before note and index facet work. Design 36 calls for one initial
   epoch at cutover. Give build 27 the epoch mechanism and migration check.

## Issue-by-issue findings

Each row names the main change to the issue or its exit checks. The table does
not approve changes to the design decisions.

| Build | Design | Finding and proposed repair |
| --- | --- | --- |
| 01 | 16, 36 | Pin frozen stdout, stderr and exits per command. Fail on missing rows and stale scenario links. Separate current pins from target exceptions. |
| 02 | Testing section | Pin the matched Verus toolchain in Mise and CI. Audit each trusted boundary. A failed proof or an empty proof selection must fail the check. |
| 03 | 26, 36 | Record reusable benchmarks and flamegraphs for named hot paths. Include the 50,000-file cold and warm walk. State profiler and fixture limits. |
| 04 | 35 | Separate the current visibility baseline from the split rules. Add a negative fixture for imports and check `unreachable_pub`. |
| 05 | 36 | Separate agent drafting from human acceptance. Name the records and supersession links. Do not block code on ADR acceptance by implication. |
| 06 | 34, 36 | Pin exact exits for normal output and a check violation on a closed pipe. Test other output errors and retain stderr diagnostics. |
| 07 | 34 | Specify code, span, severity, help, notice order and dedupe. Add a JSON golden and keep presentation outside core. |
| 08 | 32 | Test existing, missing and unverifiable targets. Include the separate raw inspection path. Lexical proof does not cover the filesystem. |
| 09 | 25, 32 | Test distinct collision outcomes for query literals and links. Check that `--from` uses the fold map and link ambiguity stays data. |
| 10 | 32, 36 | Test the physical metadata alias and the in-root directory link. Assign non-UTF-8 notices and NUL-form keys to the path codec. Leave the epoch to 27. |
| 11 | 21, 30 | Pin one clock sample and lazy zone result across nested callers. Test custom week rules and check for ambient reads. |
| 12 | 18, 19 | Name all runtime variants and distinguish schema literals from values. Pin round-trips for nested values, link kinds and temporal precision. |
| 13 | 19, 29, 30 | Separate equality, relation truth, grouping equivalence and total sort. Check numeric boundaries and civil versus instant values. Move the integrated size decision to 51 and 50. |
| 14 | 23, 30 | Name the date dialect rule and its rejection cases. Record the maintainer-vault exception count and who classifies a difference. |
| 15 | 30 | Name the accepted grammar and invalid phrases. Check query and template parity for composed calls and both period edges. |
| 16 | 21, 24, 30 | Test prefix boundaries and opt-in bare years. Check removal of `file.day`, no stored date facet and no creation-time fallback. |
| 17 | 23 | Pin source spans, note-only facts, slugs, notices and the gated math pass. Name the task payload size and allocation experiment. |
| 18 | 18, 23, 29 | Separate ordered list facts from the task projection. Test field precedence, source occurrences, link kinds and unknown status through both read paths. |
| 19 | 20, 37 | Assert code and location, selector reuse and no partial bundle. Check the ambiguity flag and extra metadata on duplicate entries. |
| 20 | 20, 37 | Cover global, ancestor and class precedence and unclassed notes. Name the no-layer outcome. Separate field reject severity from the outline. |
| 21 | 20, 37 | Test that a path exclusion does not cancel a tag match. Compare unreduced forward and reverse sets before reducing conflicts. |
| 22 | 37 | Test both success and failure completion orders and admission during publication. Check exact cycle witnesses and diagnostic order. |
| 23 | 38 | Test minimum, maximum, order and nesting. Name who settles TOML and composition. Check that no outline means no scan with an in-process test. |
| 24 | 21, 22, 25 | Own projected settings, policy and tracking stores. Test trust typestate and local plus global admission. Add compile-fail checks for parse without trust. |
| 25 | 16, 22 | Pin legacy config grants and root-only migration. Cover atomic companion writes and dangling symlinks. Give `traces tracked` an owner. |
| 26 | 21, 31 | Name unattended answer precedence. Test missing answers and empty input. Check that the unattended path does not start interactive I/O. |
| 27 | 25, 28, 32, 36 | Pin the identity tuple, one cutover epoch and extractor corpus. Test older and newer formats separately. Cover the racy bit and uncertain commit. |
| 28 | 24, 25, 29 | Name the store port, facets and transaction lifetime. Reject incomplete snapshots. Tie range keys to candidate parity with a reference query. |
| 29 | 25, 34, 36 | Assert complete fresh output, one notice on bypass, silent healing and repeat dedupe. Reopen after uncertain commit. Preserve newer stores and directories. |
| 30 | 26, 27, 36 | Separate store-close evidence from the later default choice. Compare both modes on the same workload. Do not invent a budget. |
| 31 | 24, 29, 30 | Name source-less and negated scan behavior. Specify legal pushdown and typed comparison. Test candidate parity and distinct fallback IDs. |
| 32 | 29 | State that grouping follows filter, sort and limit. Test typed keys, deduped list fanout, null first and stable row order. Move CLI output tests to 33 and 43. |
| 33 | 29, 34 | Pin one key term, direction, empty results, count precedence and per-group widths. Distinguish heading normalization from count escaping. Test literal `(none)` and null. |
| 34 | 16, 29 | Use nested tasks with present, filtered-out and absent parents. Pin both output depths without changing sort, status or summaries. |
| 35 | 28, 29, 31, 37 | Name typed operators, YAML forms and group attributes. Check wrapper mismatch and hidden errors at terminals and truth tests. Own the once-only generation input. |
| 36 | 20, 31, 32 | Pin final-path selection and path binding for preview, dry run and write. Check each file and dialog helper for no dry-run changes. |
| 37 | 37 | Give parity its own exit check. Measure direct edges and descendants separately on three shapes with old pins live. Do not mandate a storage change. |
| 38 | 22, 28, 33 | Test atomic admission, trust loss before persist and a nearer config without silent re-root. Pin queue limits, distinct causes and lazy-set containment. |
| 39 | 28, 33, 36 | Name the no-op port and shell. Check typed proof outcomes against byte and clock predicates. Keep restart acceptance and production scheduling with LSP. |
| 40 | 28, 33 | Test dirty close, saved close, delete and reopen. Verify exact-version selection and atomic install. Cover fallback IDs and pin pressure. |
| 41 | 28, 33, 36 | Separate budget choice from restart evidence. Check one receipt deadline, the shared admission budget and exact version timeout. Do not wait for a final durability choice. |
| 42 | 33–36 | Name the smallest `list` path and its error exit. The dependency on 33 pulls grouped formatting into the slice. Move it to 43 unless the slice uses it. |
| 43 | 16, 29, 34 | Compare `table` and `task` on fresh and pinned facts. Keep machine output frozen or name an exception. Include grouped and ungrouped results. |
| 44 | 20, 31, 33 | Exercise the checked host operation, not raw render and write. Test trust loss, path planning and pinned includes across publication. |
| 45 | 20, 34, 38 | Pin bare paths, no flags, mixed flags and invalid combinations. Check JSON order and exits. Separate field rejects from outline warnings. |
| 46 | 22, 25, 34 | Route trust and init through composition without asking for trusted admission first. Test no-config trust, discovery failure and explicit replacement outcomes. |
| 47 | 20, 38 | State how paths and contents bind before and after. Cover add, delete, rename and the change-set base. Define conflicts with staged mode and kind flags. |
| 48 | 36 | List each gate fixture and expected result. Include link addition, closed pipe with a violation, held writer, restored mtime and repeated recovery. |
| 49 | 39 | Name version rejections and the first-tag exception. Test annotated notes, clean locked install and no push. Take the epoch label from 27 and keep it informational. |
| 50 | 35, 36, 39 | Name all three crates, test-support and `internals` consumers. Check install, version, size and CLI-only dependencies. Update tasks and CI. |
| 51 | 26, 30, 35–37 | Compare identical fixtures and settings. Give each limit a decision owner and failure action. A missing limit cannot count as success. |
| 52 | 16, 35, 36, 39 | Draft docs before the split. Publish split-era install and glossary text at cutover. Check every migration against the ledger. |

## Checks and remaining scope

- The dependency graph sorts all 52 issues and has 148 explicit edges.
- A link check found 337 local targets on disk. It did not check fragments.
  The extraction ledger is not tracked. Remove the link or replace it with a
  tracked review aid before handoff.
- `rumdl` found no issues in the initial 53 build files. It warned about the
  MD040 configuration. This does not resolve editor warnings outside that scope.
- Coverage is not established. After repairs, map each in-scope decision to an
  owner and exit check. Record research-only, advisory, superseded and deferred
  decisions separately. Do not turn those classifications into build scope.
- No implementation, source tests, benchmarks or proofs ran. No ADR changed.
