# Who owns diagnostics, and what do library errors carry?

Type: grilling
Status: resolved
Blocked by: 8, 12, 13, 20, 28, 29, 31, 32

## Question

Decide the error architecture:

- Decide whether libraries own structured diagnostics (code, spans, help), or
  the CLI flattens them. The CLI file is `src/cli/error.rs`, 1.8k LoC, and
  matches 4 levels into 7 subsystems. Only `QueryError` preserves spans.
- Decide between per-module error enums (28 in 14 modules) and fewer
  cross-cutting types.
- Decide on the `private_interfaces` suppression.
- Decide where schema validation diagnostics (if any) land.
- Decide on minijinja error-span loss.
- Choose the presentation approach: per-subsystem presentation modules, a
  `ToDiagnostic` trait, or miette on library types. ADR-0004 explicitly keeps
  miette out of libraries. Challenge ADR-0004 on that point.

Facts: `survey/cli.md` H3/H7, `survey/cross-cutting.md` §3 (error table),
ADR-0004, `src/query/error.rs`, `src/cli/error.rs`.

Inputs: `research/08`, schema validation decision, workspace host decision.

## Inputs from the coercion and comparison decision

See [ticket 19's Answer](./19-coercion-and-comparison-policy.md). Three
advisory stderr notices need a mechanism while stdout and exit codes stay
unchanged. The first is a count of rows excluded by a bracket mismatch. The
second is a build-time notice for a date-shaped but invalid quoted literal. A
parse-time `NaN`-to-`Null` notice is the third.

Ordinary type mismatches in filters do not error at evaluation. A bare invalid
date literal stays a syntax error. Ticket 21 requires typed
environmental/materialization errors instead of blanket no-error semantics.

## Inputs from the schema typing decision

See [ticket 20's Answer](./20-schema-note-typing-and-validation.md). 20 pins
span-free, severity-free `Violation` records with stable codes and a bounded
`expected`. This ticket owns the diagnostic envelope, severities, per-code
overrides and the registry (md-pkm-lsp 25 is a fallible input). Type problems
are never `Error` by default (ticket 19). Gating is a host policy over codes.

Violations carry a layer (`class` or `global`) and an `origin`. The adapter
derives a distinct code family `schema.global.*`. This ticket ranks that family
below class violations by default. A violation also carries a `hint` from the
field's `description`. Report a broken schema separately from note violations.

Guardrail channels (20, agent guardrail) reuse one violation envelope across the
lint exit code, the MCP `isError` result, the LSP and the notice on read. An
open item asks whether a stored baseline of violation keys is a diagnostic or
read-model concern. Another open item decides gate behavior when the schema is
broken (fail closed, distinct code).

## Inputs from the IWE and Fileclass research

See [research 12](../research/12-iwe-core-and-hosts-architecture.md),
[13](../research/13-iwe-query-schema-and-agent-write-gating.md) and
[14](../research/14-fileclass-model-binding-and-validation.md). IWE has no
central error type. It uses narrow enums in `liwe` (`OperationError`) and plain
`Result<T, String>` in `diwe`. Hosts adapt them to LSP `ResponseError` or CLI
strings [V]. String results lose structure, so IWE provides no model for
library errors.

Its violation record is richer: header breadcrumb, message, `hint` from the
nearest `description`, JSON-Pointer `schemaPath` and failing keyword [V]. Exit
codes are 0, 1 and 2 for clean, violations and a broken schema. An unreachable
schema entry is a load-time exit 2 [V]. IWE has no severities and no code
registry.

Fileclass violations are `{ ok, message }` only, shown as a coloured indicator
(`src/fields/validate.ts`) [V]. Ticket 20's coded violations and this ticket's
registry go beyond both models.

## Inputs from the execution-context decision

See [ticket 21's Answer](./21-ambient-environment-and-execution-context.md).
Distinguish a nonmatching row or nullable creation timestamp from missing
required temporal context, failed lazy result materialization, presentation
failure, and an unanswered unattended prompt. These failures cross
query/template boundaries as typed errors. Each host translates them without
dropping rows or emitting partial success. Keep the frozen CLI exit
codes and successful stdout payloads; update the redesign change table and
asserted diagnostics for new failure paths. A memoized failure on a lazy result
must remain observable on every terminal accessor.

## Inputs from the freshness decision

See [ticket 25's Answer](./25-index-freshness-and-invalidation.md).

- A read that meets a store with a higher format epoch parses fresh, gives one
  stderr notice, and exits 0. Make the notice travel as a notice, not an error.
- A rebuild heal gives no notice. Report its cause in the refresh report only.
- Ticket 25 renames `RefreshReport::ConfigDrift` and `DriftCause`. Identity
  causes include engine, canonical root, epoch, extractor and damaged `META`.
  Ticket 32 removes the platform family. This ticket gives the cause texts.
- `traces index` from an older binary replaces a newer store. It gives one
  stderr notice first.

## Inputs from the note document and index read model decisions

See [ticket 23's Answer](./23-note-document-model.md) and [ticket 24's
Answer](./24-index-read-model-and-query-execution.md).

- `parse_markdown` returns notices beside `Note`. A parse-time `NaN` becomes
  `Null` with a notice.
- This ticket owns how parser notices show. It also owns the bulk-index notice
  path.
- Ticket 24 stores parser notices in the `notices` facet.
- A cache failure on a read is one stderr notice and exit 0. See ticket 24 and
  the freshness inputs above.

## Inputs from the live-buffer, query-core and path decisions

See [ticket 28](./28-live-buffer-and-persisted-index-consistency.md), [ticket
29](./29-query-core-and-plan.md) and [ticket
32](./32-path-and-capability-model.md).

- Use one notice mechanism for query evaluation, overlay divergence and skipped
  paths. Keep notices separate from typed failures.
- Print skipped non-UTF-8 names with quoted octal escapes. Print Windows lone
  surrogates as `\uXXXX`.
- Retain clause identities and atom spans for query notices.
- Deduplicate overlay notices by `(document or path, kind)` until the state
  changes or the buffer closes. Cover divergence, ghost rows and rename
  duplicates.
- Give no notice for a comparison-key lookup that returns several candidates.
- Choose the Windows device-name lint code and the diagnostic envelope and text.
- Keep mismatch notices exact for each atom's logical filter-stage input. Global
  totals are a shortcut only when they prove that scoped result.
- Keep labels safe for terminals without removing ordinary RTL letters. Visible
  escapes for controls do not make display labels typed serialization.

## Answer

**Scope:** libraries own the meaning of a diagnostic. Hosts own how it looks.
One presentation-free `Diagnostic` envelope holds the code, severity, message,
help, locators, related items, and a stable key. Each library error enum
implements one trait, `Diagnose`, beside its definition. The CLI, the LSP, and
MCP render the same envelope. The user approved option A for all four choices
in "Decisions after the stress test".

**Evidence:** the code and resolved tickets support each point. `QueryError`
already derives `miette::Diagnostic`, so the ADR-0004 rule has a live exception.
Tests pin exit 2 for every clap rule. `CliError::code` has about 42 arms and the
help match has about 13. `src/position.rs` already owns `ByteSpan`, `BytePos`,
`SourceLine`, and `LineIndex`. A research proposal with the full stress test
sits in `.scratch/arch-design/research/34-prep/proposed-answer.md`.

### Decisions after the stress test

- Exit codes (option A). Keep 0, 1, 2, and 130. Exit 1 means a failure or a
  note violation at reject severity. Exit 2 means an invalid invocation, an
  invalid configuration, or a broken schema. A diagnostic code and the JSON
  report tell the cases apart. Existing commands keep exit 1 for every config
  and trust failure. The new `check` paths use exit 2 for invalid config or a
  broken schema. The exit table must list each command and its status. Ticket
  16 names the two approved exceptions.
- ADR-0004 (option A). A new ADR supersedes the part that gives codes and help
  to the CLI. The CLI keeps `miette`, stderr layout, and process exit. ADR-0004
  keeps Command Outcome and User Abort.
- Code style (option A). Codes are dotted and owned by the subsystem, such as
  `schema.global.missing_required`. Ticket 16 makes codes Migratable, so the
  change table records each rename.
- JSON output (option A). `traces check --format json` prints the envelope
  list. The query `--format` flag stays outside this decision.

### The envelope

```text
Diagnostic
  code      registry code
  severity  error, warning, or notice (default from the registry)
  message   text built from typed arguments
  help      registry text, or a per-instance hint
  locators  Span(DiagnosticSpan), Field{key path}, Path{relative path},
            Heading{name, level}
  related   nested diagnostics, such as a query clause and its atom spans
  cause     optional typed source chain, never printed by libraries
  key       stable hash of code and locator
```

A `DiagnosticSpan` holds a source identity, a `ByteSpan`, and an optional
`DisplayLabel`. `src/position.rs` keeps `ByteSpan` and has no dependency on
diagnostics. The envelope has no `miette`, no `lsp_types`, and no terminal
dependency. It is `Clone`, `Send`, and `Sync`. A `serde` feature adds JSON.
The CLI adapter converts a `DiagnosticSpan` to a miette span. The LSP adapter
uses `LineIndex` to build a line and column range.

### Answers to the question

| Question | Answer |
| --- | --- |
| Who owns diagnostics | Libraries own the data. The CLI keeps `miette`, stderr layout, and the exit mapping. The 779 non-test lines of `src/cli/error.rs` shrink to CLI-only failures. |
| Error enums | Keep typed enums for recovery decisions. Allow one public error enum for each module facade. Make helper errors private and chain them with `#[source]`. Merge a single-variant or never-matched enum into its parent. Ticket 35 deletes the `pub-tokens` baseline. A review check catches a new public error type. |
| `private_interfaces` | Remove all four suppressions. The wrapper `CliError` goes away. An error type in an outward result becomes `pub`. Ticket 35 sets the visibility. |
| Schema diagnostics | Ticket 20's `Violation` maps to the envelope with a `Field` locator, a layer, an origin, and a field hint. Families are `schema.class.*` and `schema.global.*`. A broken schema is `schema.broken.*`, fails closed, and exits 2. A host policy maps each code to ignore, warn, or reject. |
| minijinja span loss | A callback wraps its typed error as the source of the minijinja error. The render adapter reads `range()` and `template_source()` and builds a `DiagnosticSpan`. The typed cause adds related clause and atom spans. The error sink of ticket 31 carries swallowed failures to the end. |
| Presentation approach | Use the `Diagnose` trait. Reject per-subsystem presentation modules, because each host repeats the mapping. Reject `miette` on library types, because it ties hosts to a terminal library. |

### Input items

- **Ticket 19 notices.** The bracket-mismatch exclusion count, the invalid
  quoted date literal, and the parse-time `NaN` to `Null` change are notices
  with registry codes. Stdout and exit codes stay unchanged. The exclusion count
  is one notice for each atom, not one for each row.
- **Ticket 21 failures.** Missing temporal context, failed lazy
  materialization, a presentation failure, and an unanswered unattended prompt
  each have a code and fail the command with no partial output. A memoized
  failure clones through `Arc` and shows at every terminal.
- **Index notices.** A higher epoch gives one `index.epoch_newer` notice and
  exit 0. A rebuild heal is quiet, and its cause shows only in the refresh
  report. An older binary that replaces a newer store gives one notice first.
  Cause texts are "the engine changed", "the project root changed", "the format
  epoch changed", "the extractor changed", and "the store identity was damaged".
- **Parser notices.** `parse_markdown` returns notices beside `Note`. The index
  stores them in the `notices` facet. The bulk-index path prints each distinct
  notice once, sorted by code and locator.
- **Cache failure on read.** One `index.cache_unusable` notice, then a fresh
  parse and exit 0.
- **One notice mechanism.** A `NoticeSink` takes envelopes. The CLI sink prints
  to stderr after the payload. The LSP sink publishes diagnostics. The MCP sink
  adds a `notices` list. Notices and typed failures stay separate. The sink
  deduplicates overlay notices by `(document or path, kind)` until the state
  changes or the buffer closes. A comparison-key lookup with several candidates
  gives no notice.
- **Labels.** One `DisplayLabel` type escapes control characters and bidi
  override characters (U+202A to U+202E and U+2066 to U+2069). It keeps ordinary
  right-to-left letters. It prints a non-UTF-8 name as quoted octal escapes and
  a Windows lone surrogate as `\uXXXX`. A label is display text, not typed
  serialization.
- **Windows device names.** The lint code is `path.reserved_name`. It defaults
  to `warning`.
- **Host outcomes.** The envelope carries `host.stale`, `host.busy`,
  `host.not_admitted`, `host.persist_deferred`, and `host.heal_repeated`. The
  LSP adapter maps `host.stale` to `ContentModified`.
- **Baseline store.** A stored baseline of violation keys is a read-model
  concern. The envelope `key` makes it possible later.
- **Registry.** A `const` table holds code, default severity, and help. Each
  `Diagnose` impl uses an exhaustive `match` with no wildcard arm. A test checks
  uniqueness, the naming pattern, and help for every user-correctable code.

### Corrections to resolved text

Ticket 33 and ticket 38 say that ticket 20 chose exit 2 for schema errors.
Ticket 20 asks only for a separate code and hands the number to this ticket.
This answer chooses 2. Both tickets have a one-line fix.

### Handoffs

- Ticket 33: the host sinks and the outcome codes.
- Ticket 35: place the `diag` module and the registry. Apply the visibility
  rule.
- Ticket 36: write the ADR that supersedes the CLI-owns-codes part of ADR-0004.
  Add change-table rows for renamed codes, exit-code meaning, and the new
  notices.
- Ticket 37: the schema builder emits `schema.broken.*` codes.

### Implementation gates

Run each gate before cutover. An unrun gate is not a pass.

- Registry test: unique codes, naming pattern, help for user-correctable codes.
- Render parity: the CLI shows a `QueryError` syntax span as it does today.
- Terminal safety: controls, bidi overrides, non-UTF-8 names, and lone
  surrogates.
- Dedupe and order: overlay notices once, and a fixed order for a notice set.
- JSON: a golden file for `traces check --format json`.
- Update the e2e asserts for renamed codes with the change table.
- Audit the public error enums for callers that match their variants.

## Addendum: schema and template checks (final review)

Status: approved by the user. Nothing shipped, so no migration applies.

- `traces check` gains three flags: `--note`, `--schema` and `--template`. Each
  takes zero or more paths. With no path, the flag covers all notes, all
  schemas or all templates in the workspace. A path limits the check to that
  file.
- Bare paths without a flag keep today's meaning. They check notes only.
  Existing scripts do not change.
- `--note` checks each note in two passes over one schema resolution. The first
  pass checks frontmatter against the resolved fields (ticket 20). The second
  pass checks the body outline (ticket 38). It runs only when the resolved
  schema defines outline entries. The caller feeds fresh heading facts to the
  checker. Both passes are advisory in the schema. They share the envelope,
  codes and exit
  rules. Confirmed severity rule: a reject-severity field violation maps to
  exit 1. An outline warning alone keeps exit 0.
- `--schema` loads each schema file and reports its diagnostics. A broken
  schema exits 2. A warning alone exits 0.
- `--template` runs a static check and then a dry run. The static check is
  template compile (syntax) only. The dry run uses `WriteMode::DryRun` with the
  unattended `DialogProvider` from ticket 33 A11. Dry run alone still runs
  `ui.*` prompts. An unanswered prompt gives the diagnostic
  `template.check.prompt_unanswered` and marks later content "not checked".
  "Static" means template compile (syntax) only. Ticket 20's rejection of
  frontmatter analysis stands.
- Both flags use the same envelope, JSON report, host policy and exit codes as
  note checks.
- The LSP publishes the same diagnostics for schema and template files on
  save, so the command and the editor agree.
- Register the code `schema.select.duplicate`. Its default severity is warn.
  A host policy can raise it to reject.

### Surfacing rules for warnings

- The CLI sink prints one stderr line for each distinct warning, once per run.
- The LSP publishes the diagnostic on the schema file at the span of the second
  entry. A related location points to the first entry.
- The MCP sink adds the notice to the tool result.
- The locator names the schema file and the entry, not the notes that use it.
- A warning repeats only after a schema reload changes it. It stays active
  while it is true.
- The message names the entry that wins and the label that stays hidden.

## Addendum: final-review amendments

Status: approved by the user. These amendments supersede any conflicting text
above. Nothing shipped, so no migration applies.

- `traces index` prints its replacement notice before it replaces a store. If
  replacement fails, it then prints the failure, prints no success line and
  exits 1.
- A stale position query maps to LSP `ContentModified`. Do not use
  `ServerCancelled` for requests that do not opt in.
