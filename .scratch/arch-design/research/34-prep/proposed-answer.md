# Ticket 34 proposed answer

Ticket:
[Who owns diagnostics, and what do library errors carry?](../../arch-design/issues/34-error-and-diagnostic-architecture.md)

This file is a proposal. It changes no ticket. A number marked [P] is a design
default with a reason and a gate. A fact marked [V] comes from the code or a
resolved ticket.

## Summary

Libraries own the meaning of a diagnostic. Hosts own its presentation. One
presentation-free `Diagnostic` envelope holds the code, severity, message, help,
locators, and related items.

Each library error enum implements one trait, `Diagnose`, beside its
definition. The CLI, the LSP, and MCP each render the same envelope. Typed
failures travel as `Err`. Notices travel through a `NoticeSink`. Both use the
same envelope.

## Design goals check

| Goal | How the design meets it |
| --- | --- |
| Performance | The success path costs nothing. Codes live in a `const` table. Hot paths count and emit one notice at the end, not one for each row. |
| User friendly | Every user-correctable failure has one stable code, one help text, and a precise span. Terminals never print raw control or bidi characters. `traces explain` can come later with no redesign. |
| Flexible | Hosts map each code to ignore, warn, or reject. The registry holds the defaults. |
| Maintainable | The code match (about 42 arms) and the help match (about 13 arms) leave `src/cli/error.rs`. Each error type carries its own code. A registry test catches drift. |
| Expandable | The envelope serializes to JSON. It maps to LSP and MCP with no new error layer. A stable key supports a future baseline store. |

## Stress test findings

- **S1. Exit code 2 already means "usage error".** Tests pin that every clap
  rule exits 2. Tickets 33 and 38 say ticket 20 chose exit 2 for a broken
  schema. Ticket 20 did not. It asks only for a separate code and hands the
  number to this ticket [V]. My ticket 33 text repeats the wrong attribution.
- **S2. `QueryError` already derives `miette::Diagnostic`.** ADR-0004 says
  miette stays out of libraries. The code breaks that rule today.
- **S3. A miette-based envelope would tie the LSP and MCP to a terminal
  library.** The envelope needs its own plain data type.
- **S4. Per-row notices would allocate on a hot path.** A filter that excludes
  10,000 rows must emit one counted notice.
- **S5. Lazy results memoize failures.** Ticket 21 needs every terminal to see
  the same error. The envelope and the error must clone cheaply through `Arc`.
- **S6. A label can inject terminal controls.** A note name can hold escape
  sequences or bidi override characters. Printing it raw lets a note rewrite the
  terminal output.
- **S7. A code registry drifts without a test.** About 35 dotted codes exist,
  and `CliError::code` has about 42 arms. No test links a code to its help text.
- **S8. The `private_interfaces` suppressions share one root cause.** Four
  sites hide `pub(crate)` error types inside `pub` variants. The wrapper type
  `CliError` creates the problem.
- **S9. Ticket 33 promises a JSON report for violations.** No envelope exists
  to serialize. This answer defines it.
- **S10. Notice order must be stable.** A set of notices needs a fixed order so
  that tests and users see the same stderr.

## Decisions for you

- **D1. Exit-code meaning.**
  - A (recommended). Keep the frozen set 0, 1, 2, and 130. Exit 1 means a
    failure or a note violation. Exit 2 means an invalid invocation or invalid
    configuration, which covers a usage error and a broken schema. A diagnostic
    code and the JSON report tell the cases apart. A broken schema never reads
    as "notes are fine".
  - B. Add a new code for a broken schema. This lifts a Frozen item.
- **D2. ADR-0004.**
  - A (recommended). A new ADR supersedes the part of ADR-0004 that says the CLI
    alone owns codes and help. Libraries own that data in a presentation-free
    envelope. The CLI still owns miette, stderr text, and process exit. ADR-0004
    keeps Command Outcome and User Abort.
  - B. Keep ADR-0004 and derive `miette::Diagnostic` on every library error.
  - C. Keep the status quo.
- **D3. Code style.**
  - A (recommended). Dotted codes owned by the subsystem, such as
    `schema.global.missing_required` and `index.cache_unusable`. Ticket 16
    makes codes Migratable, so the change table records the rename and the e2e
    asserts change with it.
  - B. Keep `traces::cli::...` codes.
- **D4. JSON output.**
  - A (recommended). Add `--format json` to `traces check` only. It prints the
    envelope list. The query `--format` flag stays outside, as ticket 29 says.
  - B. No JSON output. Hosts read the envelope in process only.

## The envelope

```text
Diagnostic
  code      registry code, such as schema.class.type_mismatch
  severity  error, warning, or notice (default from the registry)
  message   text built from typed arguments
  help      registry text, or a per-instance hint such as a field description
  locators  zero or more: Span(DiagnosticSpan), Field{key path},
            Path{relative path}, Heading{name, level}
  related   nested diagnostics, such as a query clause and its atom spans
  cause     optional typed source chain, never printed by libraries
  key       stable hash of code and locator, for deduplication and baselines
```

A `DiagnosticSpan` holds a source identity, a `ByteSpan` from `src/position.rs`,
and an optional `DisplayLabel`. The `position` module has no dependency on
diagnostics. The envelope has no `miette`, no `lsp_types`, and no terminal
dependency. It derives `Clone`, `Send`, and `Sync`. A `serde` feature adds JSON.

## Answers

- **Q1. Who owns diagnostics.** Libraries own the data. The CLI keeps
  `miette`, stderr layout, and the exit mapping. The 779 non-test lines of
  `src/cli/error.rs` shrink to CLI-only failures such as an unreadable current
  directory and a cancelled prompt. Keep-as-is fails because the LSP and MCP
  would each need their own 4-level mapping.
- **Q2. Error enums.** Keep typed enums for recovery decisions. Allow one public
  error enum for each module facade. Make helper errors private and chain them
  with `#[source]`. Merge a single-variant or never-matched enum into its
  parent. The 39 public enums in 18 modules then shrink. The `pub-tokens`
  baseline catches a new public error type. Gate: audit which variants any
  caller matches.
- **Q3. `private_interfaces`.** Remove all four suppressions. The wrapper
  `CliError` goes away. An error type that appears in an outward result becomes
  `pub`. Ticket 35 sets the visibility. Gate: the lint stays `deny` with no
  `expect`.
- **Q4. Schema diagnostics.**
  - Ticket 20's span-free `Violation` maps to the envelope with a `Field`
    locator, a layer (`class` or `global`), an origin, and a hint from the
    field description.
  - The code families are `schema.class.*` and `schema.global.*`. Global
    violations rank below class violations by default.
  - A broken schema is a separate family, `schema.broken.*`. It is not a
    violation. It fails closed with exit 2.
  - Type problems default to `warning`, as ticket 19 says. A host policy maps a
    code to ignore, warn, or reject. `traces check` exits 1 when any code maps
    to reject.
  - The adapters attach source ranges, as ticket 38 sets for body checks.
- **Q5. Template span loss.** A callback wraps its typed error as the source of
  the minijinja error (ticket 31). The render adapter reads `range()` and
  `template_source()` and builds a `Span` locator for the template. The typed
  cause adds `related` items: the query clause identity and the atom spans. The
  classifier keeps walking the source chain. The error sink from ticket 31
  carries swallowed failures to the end of the render.
- **Q6. Presentation approach.** Use the trait `Diagnose`, which returns an
  envelope. Reject per-subsystem presentation modules, because they repeat the
  mapping in each host. Reject miette on library types, because it ties hosts to
  a terminal library (S3). Under D2 option A, ADR-0004 stays right that miette
  stays out of libraries. Its error was to leave codes and help with the CLI.

## Input items

- **I1. The three advisory notices of ticket 19.** Bracket-mismatch exclusion
  count, the invalid quoted date literal, and the parse-time `NaN` to `Null`
  change. Each is a notice with a registry code. Stdout and exit codes stay
  unchanged. The exclusion count is one notice for each atom, not one for each
  row, and it stays exact for that atom's input (S4).
- **I2. Typed failures of ticket 21.** Each of these gets its own code and
  fails the command with no partial output: missing temporal context, failed
  lazy materialization, a presentation failure, and an unanswered unattended
  prompt. A nonmatching row and a nullable timestamp are not failures. A
  memoized failure clones through `Arc` and appears at every terminal (S5).
- **I3. Index notices.** A higher epoch gives one `index.epoch_newer` notice
  and exit 0. A rebuild heal is quiet. Its cause shows only in the refresh
  report. An older binary that replaces a newer store gives one notice first.
  Cause texts: "the engine changed", "the project root changed", "the format
  epoch changed", "the extractor changed", and "the store identity was damaged".
- **I4. Parser notices.** `parse_markdown` returns notices beside `Note`.
  The index stores them in the `notices` facet. The bulk-index path prints
  each distinct notice once per run, sorted by code and locator (S10).
- **I5. Cache failure on read.** One `index.cache_unusable` notice, then a
  fresh parse and exit 0.
- **I6. One notice mechanism.** A `NoticeSink` takes envelopes. The CLI sink
  prints to stderr after the payload. The LSP sink publishes diagnostics. The
  MCP sink adds a `notices` list to the result. Notices and typed failures stay
  separate channels. The sink deduplicates overlay notices by
  `(document or path, kind)` until the state changes or the buffer closes. It
  covers divergence, ghost rows, and rename duplicates. A comparison-key lookup
  that returns several candidates gives no notice.
- **I7. Labels.** One `DisplayLabel` type escapes control characters and bidi
  override characters, such as U+202A to U+202E and U+2066 to U+2069. It keeps
  ordinary right-to-left letters. It prints a non-UTF-8 name as quoted octal
  escapes and a Windows lone surrogate as `\uXXXX`. A label is display text, not
  a typed serialization (S6).
- **I8. Windows device names.** The lint code is `path.reserved_name`. It
  defaults to `warning`. The message names the reserved word.
- **I9. Host outcomes from ticket 33.** The envelope carries `host.stale`,
  `host.busy`, `host.not_admitted`, `host.persist_deferred`, and
  `host.heal_repeated`. The LSP adapter maps `host.stale` to `ContentModified`.
- **I10. Baseline store.** A stored baseline of violation keys is a read-model
  concern, not a diagnostic. The envelope `key` makes it possible later.
- **I11. Code style and registry.** Codes are dotted and owned by the
  subsystem (D3). A `const` table holds code, default severity, and help. An
  exhaustive `match` in each `Diagnose` impl, with no wildcard arm, forces a new
  variant to pick a code. A test checks uniqueness, the naming pattern, and that
  every user-correctable code has help.
- **I12. Exit codes (D1 option A).** Exit 0 for success and for a cancelled
  Escape. Exit 1 for a failure or a note violation at reject severity. Exit 2
  for an invalid invocation, an invalid configuration, or a broken schema. Exit
  130 for Ctrl-C. A closed pipe never changes the outcome code (ticket 33).

## Corrections to resolved text

- Ticket 33 says ticket 20 chose exit 2 for schema errors. Ticket 20 left the
  number to this ticket. This answer chooses 2. The text of ticket 33 and the
  row 8 of ticket 38 need a one-line attribution fix.

## Handoffs

- Ticket 35: place the `diag` module and the registry. Apply the visibility
  rule from Q2 and Q3.
- Ticket 36: write the ADR that supersedes the CLI-owns-codes part of ADR-0004.
  Add change-table rows for renamed codes, exit-code meaning, and the new
  notices. Fix the attribution in tickets 33 and 38.
- Ticket 37: the schema builder emits `schema.broken.*` codes.
- Ticket 33: the host sinks and the outcome codes of I9.

## Implementation gates

Run these before cutover. Do not claim that an unrun gate passes.

- Registry test: unique codes, naming pattern, help for user-correctable codes.
- Render parity: the CLI renders a `QueryError` syntax span with the same
  output as today.
- Terminal safety: controls, bidi overrides, non-UTF-8 names, and lone
  surrogates.
- Dedupe and order: overlay notices once, and a fixed order for a notice set.
- JSON: a golden file for `traces check --format json`.
- Update the e2e asserts for renamed codes with the change table.
- Audit the 39 error enums for callers that match their variants.
