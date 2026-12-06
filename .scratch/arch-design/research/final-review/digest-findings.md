# Research findings for the contested decisions

Source basis: `docs/digests/` excerpts and the Wayfinder research notes under
`research/`. Each finding names its source and the decision it supports.
Limits appear with each finding. No digest shows a full build of another
project, so each one informs one narrow choice.

## 1. Note check severity and exits

- rumdl feeds config warnings into an explicit exit decision through
  `--deny-config-warnings`, and its check outcome carries severities as data
  (`lsp_rvben-rumdl-src-digest.txt`, `CheckRunOutcome`).
- zk maps LSP severities none, hint, info, warning, and error from config and
  rejects unknown levels (`zk-src-digest.txt`, `lspDiagnosticSeverity`).
- rustc in the same digest family maps `BrokenPipe` to exit 0 and suppresses
  diagnostics (`research/08-errors-topology-precedent.md`).

Decision supported: severity stays data in the core. One exit mapping turns
severity into process results. A warning alone exits 0. A reject-severity
field violation exits 1. The outline stays advisory. This matches the
proposed split in build issues 20 and 45.

Limits: no digest shows a tool with two advisory passes over one note. The
combined envelope is new, so its BDD pins must cover the four combinations.

## 2. Host reads and staleness

- Obsidian Advanced Metadata Cache treats its published API as always current
  and never stale, and uses settled polls to decide that a vault stopped
  growing (`obsidian_mnaoumov-obsidian-advanced-metadata-cache-src-digest.txt`,
  `apiRef`, `SETTLED_POLL_COUNT`).
- rumdl updates only stale files in its workspace index and keeps the result
  in memory (`lsp_rvben-rumdl-src-digest.txt`, incremental update section).

Decision supported: ordinary reads serve the pinned published view without
waiting for proof. This confirms the host split in build issue 39, with
production proof scheduling deferred to the LSP effort.

Limits: those projects have a live host. The cold CLI path here has no
precedent in the digests, so the cold path needs its own tests.

## 3. Admission budgets and backpressure

- The digests show cancellation tokens and queued work with limits
  (`lsp_microsoft-vscode-markdown-languageservice-digest.txt`, limiter queue).
- The design ticket 28 decisions fix 8 running, 64 waiting, one 250 ms
  selection cap, and shared admission waits.

Decision supported: keep the decided caps. Do not tune them from the digests.
Set the two open budget values in build issue 41 before the vertical slice,
as the spec demands.

Limits: no digest measures queue latency for a local notes tool. The budget
values stay human decisions backed by the fake-clock tests.

## 4. Grouping and null order

- Dataview `groupBy` yields `{ key, rows }`, sorts keys, and renders one
  header per group (`obsidian_blacksmithgu-obsidian-dataview-src-digest.txt`,
  `case "group"` in the query engine and the `dv.header` example).
- IWE query research records stable sorts with a document-key tiebreak and
  typed scalar comparison without cross-type coercion
  (`research/13-iwe-query-schema-and-agent-write-gating.md`, collation and
  sorting section).

Decision supported: build issue 32 keeps typed keys, list fanout with
dedupe, null groups first, and stable row order. Build issue 33 renders one
heading per group with escapes.

Limits: Dataview is a live plugin and sorts keys ascending with nulls last in
some views. The spec keeps null first in both directions. The BDD pins
decide this case and no digest overrides it.

## 5. Collation and binary size

- IWE sorts text with ICU collation and breaks ties by document key
  (`research/13-iwe-query-schema-and-agent-write-gating.md`).
- rumdl compares package size across releases before it sets a size budget
  and documents `cargo bloat` for dependency breakdowns
  (`lsp_rvben-rumdl-digest.txt`).

Decision supported: keep ICU collation for sort parity, measure size with the
same fixture across the split, and let the human set the limit. This matches
build issues 51 and 50. Build issue 13 stays measurement-only.

Limits: no digest reports a notes-tool binary budget. The limit remains a
human decision with two measurements.

## Sign-off gaps

- Resolved: the user confirmed the severity rule. A reject-severity field
  violation exits 1. An outline warning alone exits 0. Recorded in the spec,
  design ticket 34, and build issues 20 and 45.
- Blocker: the two admission budget values block the first working slice.
  They need a human decision in issue 41.
- Gate, not a blocker: the collation size limit. Measure first, decide later.
- No digest contradicts the seven applied repairs. The Wayfinder research and
  the digest excerpts agree on severity as data, pinned reads, typed groups,
  and measured size budgets.
