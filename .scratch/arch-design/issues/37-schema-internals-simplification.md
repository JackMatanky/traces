# What schema internals survive now that schema produces a checker and a class hierarchy?

Type: grilling
Status: resolved
Blocked by: 13, 14, 20, 36

## Question

[Ticket 20](../../arch-design/issues/20-schema-note-typing-and-validation.md)
specifies the schema outputs:

- A pure `ResolvedFields::check` that checks frontmatter in deterministic field
  order.
- A class hierarchy that uses `ClassName` keys.
- Field descriptors with `origin`, `description`, and `parent_order`.
- Violations with codes and no host severity policy.

Keep the strict `[binding]` table with `tags` and `paths`. Keep `!` path
exclusions. Do not inherit bindings. Keep multiple `extends` parents and
preserve their order.

Keep `global` as a `$ref` pool and the lowest-precedence layer for all notes. Do
not make `global` a class. Update the invariant in `src/schema/mod.rs` when the
implementation changes.

[Ticket 23](../../arch-design/issues/23-note-document-model.md) keeps the note's
effective accessor separate from the checker. The accessor gives frontmatter
priority over inline values.
[Ticket 36](../../arch-design/issues/36-reconcile-decisions-and-audit-coverage.md)
keeps the runtime `field::FieldValue` type separate from schema literals. Schema
changes do not change note parsing, the index, or its fingerprint.

## Decisions

1. Decide which external select values the schema must read. Include existing
   template consumers and the path confinement rule from ticket 32. [V]
   `fields/select.rs` has about 2,000 lines. The unit tests start at line 620.
2. Decide whether to keep ordered field maps. [V] Inheritance copies field map
   entries but shares select payloads. Select normalization can copy an entry
   list. Do not assume that lookup sharing removes every copy.
3. Compare the current strict TOML parser with typed deserialization. Keep the
   `deny_unknown_fields` rejection of unknown keys. Compare the behavior for a
   bare `$ref`, local overrides, and keys for a different type.
4. Decide which field type and error distinctions each stage needs. Compare
   `RawSchemaFieldType`, `SchemaFieldTypeTag`, and `SchemaFieldType`. Compare
   the five field error enums with the ticket 34 diagnostic requirements.
5. Compare the compressed sparse row (CSR) graph with a simple adjacency list.
   Compare exact cycle membership, traversal order, and reload cost. Do not use
   one vault as a size limit. Ticket 35 leaves the removal of `bit-vec` to this
   ticket. Ticket 34 supplies the crate topology.
6. Decide whether to keep `SchemaService::new` and the template `Schema` handle.
   [V] The constructor is available outside tests. The template handle uses
   schema data. Keep its observable behavior unless the maintainer approves a
   separate change.
7. Decide where to construct the resolved fields and the `ClassHierarchy`.
   Compare a single owner with adapters for checking, queries, and templates.
8. Decide which host states to expose during reload. Replace the complete
   snapshot. Do not use stale data to report that a broken schema passes a
   check.

## Designs to compare

Compare these designs with the keep-as-is option and what it means for the 12k
lines. Check the 62 percent test-code share before you use it.

- Keep the current algorithms and adapt the outputs to ticket 20.
- Simplify the construction boundary first. Keep each internal representation
  until the replacement meets its contract.
- Compare field data normalization at load time with resolution of ordered
  layers on demand. Compare the cost and the format change separately.
- Collapse the field-type enums when decision 4 shows a duplicate distinction.
- Replace the CSR graph only if the replacement preserves the graph contract and
  earns its cost.

## Inputs

[Research 13](../../arch-design/research/13-iwe-query-schema-and-agent-write-gating.md)
and
[research 14](../../arch-design/research/14-fileclass-model-binding-and-validation.md)
compare IWE and Fileclass. IWE binds by ordered glob patterns. It does not use
inheritance. Fileclass uses a path and name for nested fields. It gives the
global layer the lowest precedence.

These tools show alternatives, not rules for `traces`. For example, Fileclass
treats an empty list as present. Ticket 20 treats it as missing. See
[ticket 15](../../arch-design/issues/15-research-schematter-validator-and-document-schema.md)
for the external validator comparison.

See `survey/schema.md` and `research/20-prep/brief.md` in the architecture
directory. See the scouts `FG-schema-model.md` and
`B-class-expander-critique.md` in `research/20-prep/round3/`. Treat unchecked
scout claims as leads. [S] marks the claims that this ticket did not re-check.

## Answer

This section records the approved design. The implementation handoffs do not
block design closure.
See [the proposal](../../research/37-prep/proposed-answer.md) and
[the stress test](../../research/37-prep/stress-test.md) for the evidence.

1. Keep the schema format. Give schema construction one entry point. Return a
   complete bundle or broken schema diagnostics. Keep construction details
   private. Share resolved field data with the checker and templates.
2. Keep ordered field maps and external select files. Check file paths under
   ticket 32. Cache decoded rows within one build. Do not cache a selector
   result by path alone.
3. Resolve the field kind before checking option keys. Keep strict TOML.
   Do not replace the field grammar with `untagged` variants.
4. Keep raw declarations separate from validated fields. Combine kind tags
   only after tests show equivalent behavior. Retain diagnostic codes and
   source details.
5. Keep CSR and exact cycle membership. Measure descendant storage separately
   from direct edges. Compare per-node vectors, dense closure indices, and
   `bit-vec` removal separately after an isolated build measurement.
6. Keep the template `schema` handle and its entry metadata. The composition
   root supplies the service. Remove schema loading from the engine. Keep
   `SchemaService::new` until a separate `test-utils` API change.
7. Use the last matching path rule. A later inclusion can restore a path
   match. A path exclusion does not cancel a tag match. Use one compiled rule
   list for notes and queries. Test parity on the unreduced class set. The
   maintainer confirmed this rule. See
   [the stress test](../../research/37-prep/stress-test.md) for the
   divergent test cases.
8. Publish diagnostics and the admission decision as one host state. Read it
   once at admission. An older result cannot override a newer result. A failed
   reload blocks new checks. Do not add stale browsing in this change.
9. Keep one schema generation for each render. Templates do not repeat
   inheritance or binding rules. Test a child select override in validation
   and rendering. Test a reload during that render.

### Implementation handoffs

See [the handoff research](../../research/37-prep/handoff-options.md) for the
alternatives and failure tests.

**Template integration.** The host gives the engine the snapshot it selects at
admission. The checker, schema helpers, and class queries use that snapshot.
Helpers do not read the current host state.

Use a child select override with different values and metadata in two
schema generations. Publish the new generation at a synchronization gate
between template reads. Check these results:

- The active render keeps the old metadata in the top template and in its
  includes and imports.
- Class queries in the active render use the old hierarchy.
- The next render uses the new generation.
- For each snapshot, the checker accepts that snapshot's option value and
  rejects the other snapshot's value.

**Storage.** Keep ordered field maps, CSR, and `bit-vec` for the first change.
Measure descendant set construction separately from direct-edge storage.
Measure peak memory with an old snapshot still in use during a reload. If
descendant sets dominate the measured cost, compare compact class indices
with traversal on request. Preserve order, exact cycle membership, and
failed-parent filtering.

Add parity tests before removing the engine load. Measure cost before changing
storage. Run `verify` for implementation changes.
