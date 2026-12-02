# Ticket 37 proposed answer

Keep the schema format. Give schema construction one owner before you change
its data structures. This draft does not change the ticket status.

## Rules to keep

- Ticket 20 gives `ResolvedFields::check` only frontmatter. Keep deterministic
  field order and descriptors with `origin`, `description`, and `parent_order`.
  Return violation codes, not host severity.
- Ticket 20 gives an earlier parent precedence over a later parent. A child
  redefinition wins. Preserve sibling conflict evidence until a child redefines
  the field. Compare unrelated classes without regard to order.
- Keep `global` as a `$ref` pool and the lowest layer for all notes. Do not add
  it to `ClassHierarchy`. Keep class exclusions and disable global `required`.
- Keep strict class-owned `[binding]` with `tags`, `paths`, and `!`. Do not
  inherit bindings. Known explicit classes suppress binding defaults. Unknown
  explicit classes do not. Use one resolver for note and query membership.
- Tickets 23 and 36 keep the effective note accessor separate from the checker.
  Keep runtime `field::FieldValue` separate from schema literals. Do not change
  note parsing, the index, or the index fingerprint.
- Ticket 31 gives the composition root one eager service. Ticket 33 B26 gives
  each admitted request one pinned `SchemaBundle`. Ticket 34 classifies broken
  schema with `schema.broken.*` and CLI exit 2. Ticket 32 owns path authority.

## Proposed decisions

### 1. External select values

Keep inline data, JSON, TOML, and file selectors. Keep entry order and template
`value`, `label`, and `extra`. Give schema construction ownership of path
checks, file reads, and the read cache. Keep the cache local to one build.

Cache decoded rows by the path identity from ticket 32. Do not cache a selected
projection under the file path alone. Two declarations can select different
columns from one file. Share a projection only when its inputs and results
match and a profile shows a cost.

### 2. Field maps

Keep one ordered effective field map per class. Store the winning declaration
and the evidence of sibling conflicts. Use the same resolved data for checks
and templates. Share identical immutable option data. Do not change `origin`,
`parent_order`, or declaration equality when you share data.

### 3. Strict TOML

Read the field header before you check the option keys. Resolve a `$ref` to
its kind first. Reject unknown keys and keys for a different kind. Use typed
option records inside that dispatch where they remove code. Do not use
first-match `untagged` variants to replace the full field grammar.

Check omitted, empty, and invalid options separately. Preserve the current
result for each case unless an earlier ticket changes it. A recovery value
cannot make a candidate valid if ticket 34 classifies its input as broken.

### 4. Field types and errors

Keep the raw declaration and the validated field type separate. Use one kind
tag for dispatch if tests show it preserves both syntax and diagnostics.
Derive the validated tag from the field variant. Do not introduce another type
for the same distinction.

Use one construction diagnostic boundary. Keep file, schema, field, key, and
source data where they apply. Remove error wrappers that add no data or distinct
condition. Do not combine construction faults with note violations.

### 5. Graph and traversal

Keep compressed sparse row (CSR) storage for the first change. CSR stores edge
lists in one vector with an offset for each node. Keep exact cycle membership,
ordered parents, and deterministic hierarchy traversal. Compare dense
adjacency lists in a separate change. Reuse the exact cycle detector.

Compare `Vec<bool>` with `bit-vec` separately from the storage change. Remove
`bit-vec` only if traversal tests and a cost check support the change. Confirm
that no other repository target uses it.

### 6. Constructor and template handle

Use the construction entry point that returns diagnostics. Keep the template
`schema` handle and its entry metadata. Give the engine the service from the
composition root. Do not load schema in the engine.

Keep `SchemaService::new` as a test adapter for now. The `test-utils` API
baseline includes it. Migrate test callers before you request a separate
baseline change. Do not remove it as an incidental cleanup.

### 7. Construction and binding

Give the schema builder ownership of field resolution, provenance, bindings,
and hierarchy. Produce the checker and hierarchy from one candidate. Queries
and templates consume that data. The app checks link targets with the index.
Do not implement a second merge in a consumer.

For path bindings, propose ordered evaluation: the last matching entry wins.
An exclusion without an earlier positive match does not create a binding.
A later positive match can restore a path match. Keep tags and paths as
independent sources of defaults. A path exclusion changes the path match,
not a tag match. Check this rule with the maintainer before implementation.

### 8. Reload

Build a complete candidate before publication. On success, replace the service,
checker, and hierarchy together. A request that already holds a bundle keeps
its generation. The schema builder does not own publication or watchers.

On failure, keep the new diagnostics. Do not admit a new check against the old
bundle as proof that the current schema passes. If the host keeps old data for
browsing, identify it as stale. Serialize builds or reject an older result if
a newer build supersedes it.

## Evidence and design comparison

[V] `src/schema/builder.rs`, `merge` and `inherit_fields`, apply parent order,
exclusions, own fields, and key collision checks. `src/schema/fields.rs`,
`SchemaFieldType::Select`, shares its payload through `Arc`. In
`src/schema/fields/select.rs`, `SchemaSelectField::parse` can copy entries on
reference fallback. A field map copy does not copy all select rows.

[V] `examples/.traces/schemas` has 40 TOML schemas and 31 parent edges. No class
in the example has two parents. The maximum depth is one edge. Five declarations
read four JSON files with 1,787 rows across the four files. Two declarations
read `values/countries.json`. `src/template/engine/schema.rs`,
`select_entry_value`, exposes entry metadata.

[V] `src/schema/fields/builder.rs`, `parse_options`, dispatches after kind
resolution. The local TOML `Deserializer` delegates decoding to Serde.
[Serde's container rules](https://serde.rs/container-attrs.html#deny_unknown_fields)
do not support `flatten` with `deny_unknown_fields`.
[Serde's untagged rules](https://serde.rs/enum-representations.html#untagged)
try the variants in declaration order. These rules do not resolve references.

[V] `src/schema/graph/cycle.rs`, `CycleDetector::find`, finds cycle members
after the topological pass. `record_cyclic_component` sorts members within a
component. It does not sort all components together. The local `petgraph`
0.8.3 `toposort` reports a cycle witness, not every cycle member.

[V] A probe checked all 65,536 directed graphs on four nodes, with self loops.
The topological remainder contained a non-member in 14,618 graphs. The probe
compared the remainder with reachability back to each start node. It measured
membership, not performance. A cycle with an outgoing edge is a counterexample.

[V] `src/schema/service.rs`, `SchemaService::new`, drops construction
diagnostics. `src/template/engine.rs` calls `load_verbose` during engine
construction. `merge_in_topological_order` in `src/schema/builder.rs` records
an error and continues. These are code gaps against tickets 31 and 34, not
conflicts between target decisions.

[V] `src/lib.rs`, `testing`, exports `SchemaService` under `test-utils`.
`tests/baselines/public-api-test-utils.txt` lists `SchemaService::new`.
`src/schema/graph.rs`, `DescendantAccumulator`, uses `bit-vec` to remove
repeated descendants. Ticket 35 leaves this dependency decision to ticket 37.

[V] `DescendantAccumulator` stores a descendant list for each node. A chain
of `n` classes has `n * (n - 1) / 2` descendant pairs. Measure descendant
storage separately from direct edges.

[H] Keep the current internals and add adapters. This option has a small first
diff. It leaves duplicate loads or merges if the adapters reconstruct schema
data. A single builder avoids that cost without changing the public format.
The immediate removal is the engine load path, not the field parsers.

[H] Resolve parent layers on demand instead of storing effective maps. This
removes map copies at construction. Each read then owns precedence, exclusions,
conflict evidence, and ordering unless it uses a shared resolver. A cache can
restore read speed but adds state. Reconsider only if map copies dominate a
representative profile.

[H] Dense adjacency vectors can make graph storage easier to read. They can add
one list allocation per nonempty node and change traversal order. Decide on
storage with complete build measurements and output parity. Do not use the
claimed test-code share or the example depth as a size limit.

## Tests and evidence gaps

- Use a diamond with conflicting parents. Add a child override and exclusion.
  Reverse unrelated note classes. Check that the conflict report stays the same.
  Reverse `extends`. Check that the parent order changes the winner.
  Reject a map layout that loses evidence.
- Check `global` on an unclassed note, a class override, and an exclusion.
  Check that neither class lookup nor `extends` admits `global`.
- Check a bare reference, an override, an empty list, and an invalid list.
  Check a key for the wrong kind. Compare codes and template metadata for
  inline, JSON, and TOML inputs.
- Use two selectors on one file. Check an outside symlink, a missing file, and a
  replacement file. One build must not reuse bytes from an earlier build.
- Check a self-loop, disjoint cycles, a downstream non-member, and a deep chain.
  Compare cycle membership and order before changing graph storage.
- Start a request, fail a reload, then repair the input. Check that the first
  request keeps its generation. Check that a new request cannot pass on stale
  data. Check that repair replaces the complete bundle.

[P] Measure elapsed time and peak memory for an isolated schema build. Use wide,
deep, and select-heavy inputs. Include an invalid build. Record current behavior
before comparing layouts. The example inventory and CLI time do not establish
an isolated cost or a threshold for change.

[P] Ticket 20 keeps `!` in the existing glob dialect. Its research appendix
reports last-match evaluation for IWE, not a `traces` contract. Check the
existing path atom and ticket 29 before you adopt the proposed evaluation rule.
Use positive, negative, positive-after-negative, and tag-plus-exclusion cases.

## Comparison with the current ticket

This answer supplements the ticket. It does not replace the header, blockers,
or research links. The answer proposes an owner and tests for each decision.

The answer does not use line counts to predict savings. The ticket lists a
12k size estimate and asks for a check of the 62 percent test share. Neither
number shows what the proposed changes can remove.

## Review order

1. Review format compatibility, path exclusion semantics, and diagnostic
   recovery. Review these decisions in one round.
2. After those decisions, review parity tests for parser cleanup and option
   sharing. Compare storage only after the isolated build measurement.
3. Review stale browsing separately. Do not change the fail-closed rule.
