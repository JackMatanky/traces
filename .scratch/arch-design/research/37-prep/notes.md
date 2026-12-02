# Ticket 37 research — schema internals simplification

Status: complete. This note records research for ticket 37. The approved
sections live in the ticket. The questions and open options live in
`proposed-answer.md` and `handoff-options.md`. No further ticket text changes
without maintainer approval.

## Ticket scope in one paragraph

Ticket 37 asks which schema internals still earn their cost. Ticket 20 already
fixes the schema outputs. The candidate changes cover eight areas: external
select values, inheritance field copies, strict TOML parsing, and field type and
error enums. The remaining areas are the CSR inheritance graph, the service
constructor and template handle, construction placement, and snapshot
replacement.

## Evidence with tags

### Current code facts [V]

- `src/schema` has 12,159 lines in total. `fields/select.rs` has 2,035 lines,
  and its unit tests start at line 620 (`#[cfg(test)]` at 619).
- `RawSchema` uses `#[serde(deny_unknown_fields)]` at `src/schema/raw.rs:30`.
  `RawSchemaFieldDef` has a hand-written `Deserialize` at
  `src/schema/raw.rs:101`. `RawSchemaSelectFieldValues` is `#[serde(untagged)]`
  at `src/schema/raw.rs:244`. Untagged selects the first matching variant, so a
  wrong-type value can stay unnoticed at parse time. Tests at `raw.rs:367` keep
  later validation in the builder.
- `RawSchemaFieldType` (`raw.rs:205`), `SchemaFieldType` (`fields.rs:148`), and
  `SchemaFieldTypeTag` (`fields.rs:240`) overlap. `SchemaFieldType` wraps select
  data in an `Arc` (`fields.rs:166`).
- `src/schema/fields/error.rs` has five error enums. These are
  `SchemaFieldBuilderError` (line 36), `SchemaFieldParserError` (81),
  `SchemaSelectFieldValueError` (139), `SchemaSelectFieldEntryError` (174), and
  `SchemaSelectFieldFileError` (213).
- `src/schema/builder.rs:235` `inherit_fields` copies field map entries into an
  ordered map. The copy shares the select payload through the `Arc`. Select
  normalization can copy an entry list (`fields/select.rs:58`).
- The CSR graph is `src/schema/graph.rs:49` `SchemaGraph`, built by
  `graph/builder.rs:84` over `graph/adjacency.rs`. `SchemaGraphBuilder::build`
  returns exact cycle member names in declaration order (`graph/builder.rs:81`).
  [S] `bit-vec` 0.10.1 serves one call site in `schema/graph.rs`. Ticket 35
  defers its removal to this ticket.
- `src/schema/service.rs:62` `SchemaService::new(directory: &Path)` is
  production code with an `expect(dead_code)` allowance. It is not a test-only
  helper. `load_verbose` (service.rs:84) returns construction diagnostics. The
  CLI and the template engine take the verbose path. The template `SchemaOps`
  holds `Arc<SchemaService>` (`template/engine/schema.rs:101`).
- Snapshot behavior: an unreadable or invalid schema file and a cycle are fatal
  today. One schema file failing leaves the rest loadable. A dependent schema
  can continue after the loader logs the failed parent. Ticket 34 changes this
  to fail closed with `schema.broken.*` and exit code 2.

### Size and topology facts [V]

- The example vault `.traces/schemas` has 40 schema files with 31 `extends`
  edges. The maximum depth is 1, and the maximum width is 1.
- A micro-benchmark of chained `BTreeMap` lookups gives single observations of
  0.11 ms at depth 10 with 40 fields. It gives 4.5 ms at depth 50 with 120
  fields and 62.4 ms at depth 200 with 120 fields. This measures a synthetic
  chain, not a real reload. It shows the growth trend only.
- The [S] claim of 62 percent test code holds for `fields/select.rs` (lines
  620..2035, about 70 percent). The ticket's 12k figure has no defensible
  overall denominator. Record it as unverified.

### Library and prior-art facts [V]

- Serde 1.0.229: the docs state that `deny_unknown_fields` is not supported with
  `flatten`, and untagged enums try variants in order. These limits make typed
  deserialization unable to reproduce the current per-type visitor behavior
  without extra wrappers.
- indexmap 2.14.2: `shift_remove` preserves the relative order of the remaining
  entries and costs O(n) average (source `src/map/entry.rs:254`). `swap_remove`
  costs O(1) but does not preserve order. An ordered map that mutates entries
  needs `shift_remove` to keep field order.
- toml 1.1.6: `toml::from_str` deserializes into a type (`src/de/mod.rs:72`).
  petgraph 0.8.3: `algo::toposort` returns `Err(Cycle)` and does not name the
  cycle members. An SCC pass names them.
- graphlib (Python) and JSON Schema 2020-12 both separate cycle rejection from
  resolution. The same split appears in `SchemaGraphBuilder::build`, which
  returns cycle names as an error value.
- Fileclass and IWE comparisons stay in research 13 and 14. IWE has no
  inheritance and binds by ordered globs. Fileclass gives the global layer the
  lowest precedence. These show alternatives, not rules for `traces`.
- The Obsidian vault digests in `docs/digests/` describe other vault tools. None
  of them changes a schema-internals decision here. Evidence gap: no digest
  covers schema reload behavior under fault injection. This does not affect the
  decisions that ticket 20 already fixes.

### Design analysis [P]

- The graph contract is deep. It covers topological order, ordered parent ranks,
  exact cycle membership, and exclusion of `$ref`-only schemas. The example
  vault never exercises depth. A rewrite would need the contract tests to pass
  before any line count matters. Keep the rewrite as a measured option, not a
  default.
- Lazy per-note resolution would remove the ordered merge pass. It adds
  per-lookup depth work on every check. The synthetic numbers show the trend. A
  real measurement needs a reload benchmark. Predicted cost, not observed.
- A construction boundary (one owner that builds resolved fields and
  `ClassHierarchy` once) matches ticket 20's snapshot rule. Adapters for check,
  query, and template stay thin.
- The template's external select files have real consumers
  (`select_entry_value`, `template/engine/schema.rs:275`). Removing them without
  a template decision would break behavior. The confinement rule belongs to
  ticket 32's `ProjectRoot` decision, not to the select parser itself.

## Rules the ticket must keep

- Ordered `extends` with first-listed-wins, exact cycle names, deterministic
  check order — ticket 20.
- Fail-closed `schema.broken.*` behavior — tickets 34 and 20.
- Frontmatter-only check, separate runtime value type — tickets 23 and 36.
- Strict unknown-key rejection where it exists today — current behavior,
  confirmed by tests.
- Path confinement for external files — ticket 32 decision, currently
  `SafeRelativePath` (implementation drift to resolve separately).

## Rules the ticket can change

- Internal representation of the inheritance graph, if the contract tests still
  pass.
- Error enum count and structure, if every ticket 34 diagnostic keeps its data.
- The number and shape of construction steps, if the outputs stay equal.
- `bit-vec` removal, once the last call site goes (ticket 35 defers this here).

## Design comparison

| Aspect | A: keep algorithms, adapt outputs | B: staged simplification | C: lazy or normalized redesign | D: graph rewrite first |
| --- | --- | --- | --- | --- |
| Contract risk | Lowest | Medium, gated by parity checks | Highest (format change) | Highest first |
| Removal value | None now | Gradual | Potentially large | Unclear, contract-heavy |
| Cost evidence | Current | Reload benchmark needed | Reload benchmark and format migration | Contract test suite |

A score pass over the supplied state gave no confident winner (D: 0.33, A: 0.23,
B: 0.23, C: 0.21). This result rejects an automatic rewrite preference. The
grilling decides.

Presented as options for grilling, with the keep-as-is option included. The
maintainer makes the human decision. This note records options and evidence
only.

## Evidence gaps

- No isolated reload benchmark exists for the schema subsystem. The synthetic
  chain numbers cannot settle the CSR-versus-adjacency decision.
- The exact test share of the 12k lines is unverified.
- No fault-injection digest covers reload behavior. Ticket 36's replay and
  restart gates already cover the durability side.
- The Serde comparison rests on documented limits. A spike would confirm the
  wrapper cost, but the documented limits alone decide the strict-syntax
  question.

## Conflicts and drift

- Ticket 20 fixes the class hierarchy as data and the pure check. Current code
  has no checker or bindings yet. This is implementation gap, not a decision
  conflict.
- `SafeRelativePath` in `fields/select.rs:22` conflicts with ticket 32's
  resolution. Ticket 32's rewrite has not landed in `select.rs`. Record as
  drift, not as a ticket 37 target conflict.
- The ticket 20 text for the global layer matches the current invariant in
  `src/schema/mod.rs`. The invariant names a `$ref` pool that is not a class. No
  conflict.
