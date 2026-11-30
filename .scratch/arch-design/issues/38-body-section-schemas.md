# Should schemas also constrain note body sections, and how?

Type: grilling
Status: claimed
Assignee: user
Blocked by: 13, 15, 16, 17, 20, 22, 23, 24, 25, 28

Every blocker is resolved. Open tickets 31, 33, 34, 35 and 37 use the Answer of
this ticket. They do not block it. See "Order against open tickets".

## Question

[The schema typing decision](./20-schema-note-typing-and-validation.md) limits
checks to frontmatter. Decide whether to keep that limit.

The options below record the questions at the start of the review.
See [Approved outline scope](#approved-outline-scope) for the scope decision.

### Scope

1. Choose one scope:
   - Keep frontmatter-only checks. Keep `sections` an unknown-key error. Keep
     the field-key locator. Stop after this decision.
   - Specify interfaces for future body checks. Record the grammar in
     **Not yet specified**. Do not add a check.
   - Specify the interfaces and the grammar. Compare heading rules with rules
     for sections, blocks, and token budgets.

Record agent use as design pressure only. Do not specify agent workflows.

### Interfaces

2. Choose inputs for each check. Compare the stored `headings` facet with facts
   from a fresh parse. Use the same source revision for heading facts, section
   extents, and text slices. Check open buffers without reading the store.
3. Name the fields in the heading input type. Keep the checker pure and
   span-free. Keep `schema` independent of `note`. Leave type placement to
   [Single crate or workspace, and what is the public surface?](./35-crate-topology-and-public-surface.md).
4. Decide which headings count. Cover headings in quotes and lists. Define the
   text that the matcher uses. Check empty headings, math, and headings on more
   than one line. Keep the heading rule for task queries.
5. Define the violation locator and the delta key separately.
   - Give a missing section a locator without a source range. Keep byte ranges
     in `NoteDoc`. Let adapters attach ranges.
   - Check duplicate headings, identical violations, section moves, and changes
     to body text.
   - Check path and class changes. State which schema snapshot each side of
     `check_note(before, after)` uses.
6. Define rule composition across `extends`, multiple classes, `global`, and
   `$ref`. Keep `[binding]` in the schema file. Keep the check independent of
   class order. State the result when two rules apply to the same section.
7. Define when the host runs each check.
   - Cover closed files, open buffers after the debounce interval, and rendered
     output before a write.
   - State whether the post-render skip rule changes. Keep schemas out of
     prompts and template generation.
   - Keep checks advisory for reads and indexing. Keep `didChange` free of write
     gates. Do not add a heading query source.
8. Define stable violation codes and their order. Keep severity in the host.
   Keep schema errors separate from note violations. Keep exit code 2 for schema
   errors.
9. Decide whether the check needs a new stored fact.
   - Compare the cost of reading stored facts with the cost of reading and
     parsing each closed file. Record measurement limits.
   - If you add a stored fact, name the facet and the probe case. Apply the
     format epoch rule.
   - If you keep the stored facts, show that the extractor fingerprint does not
     change. Keep schema files out of the fingerprint.

### Grammar

Use this section only if you select a grammar.

10. Define the strict TOML key and shape. Compare flat rules with nested rules.
    Keep the behavior of schemas without the new key.
11. Compare a heading-only grammar with the full grammar.
    - Define which headings must occur. Define order, depth, patterns, and
      occurrence bounds.
    - Test overlapping patterns and optional rules with the same match. If you
      use a wildcard, define where it is valid.
    - State which rule errors stop schema load.
12. Decide whether to include blocks and token budgets. If you include them,
    name the token counter and the source of block ranges. Keep section extents
    from heading lines and text slices from the source, or name the rules that
    you replace.

### Evidence

Use the evidence sections below. The stored `Heading` has a level, display text,
and start line (`src/note/model.rs`, `src/note/heading.rs`). `Note::tasks`
filters `Note::lists`. The `NoteDoc` prototype scan took 29% of parse time [H].
The research has no measurement from a full builder.

The
[mdschema tutorial schema](https://github.com/jackchuka/mdschema/blob/main/examples/tutorial.mdschema.yml)
shows heading patterns, nested rules, and occurrence counts [V]. This example
does not establish how the matcher handles overlapping rules.

See the [note document model](./23-note-document-model.md) and the
[freshness decision](./25-index-freshness-and-invalidation.md) for the evidence
limits. See the [round 4 report](../research/20-prep/round4/report.md) and the
[agent-tool research](../research/20-prep/round4/F-agent-and-mcp-vault-tools.md)
for the scope of agent use.

### Decision record

Use the
[decision-record rules](./36-reconcile-decisions-and-audit-coverage.md#decision-records-and-evidence-gates).
Keep decision evidence separate from implementation gates. Name the
alternatives, the invariant owner, what you can remove, and what stays open.
Name the affected tickets and the rules that you replace.

## Scope reading

Tag: [P] proposal before scope approval. The approved scope replaces this
recommendation.

The map ends at a redesign specification. It keeps new product features out of
the destination. Agent workflows around the check are also product features
outside the destination. The map records only their pressure on the core.

Body schemas have an architecture part and a product part.

- Architecture: the violation locator, the type that carries headings into the
  check, the composition rule across classes, and the proof that the index stays
  unchanged. Tickets 20, 28, 33, 34 and 35 freeze records that these items
  touch.
- Product: the section grammar, header patterns, occurrence bounds, block
  rules, token budgets and the tokenizer. No resolved ticket commits these
  features.

[P] Recommend option b. Reason: only the seams cost more to change later, and
the grammar is additive in a Migratable format (ticket 16). Option a stays valid
if the owner has no use for body checks.

## Approved outline scope

**Scope:** schemas support an outline check for body sections. The check is
advisory and matches display names of headings. It supports an occurrence
minimum, an optional maximum, an optional order list, and optional nesting
(depth or parent heading). It does not read section contents. Block rules,
token budgets and regex or wildcard heading patterns stay out. Ticket 39 owns
schema format versions.

**Facts and matching:**

- The check parses fresh content. The heading facts and diagnostic locations
  come from the same source revision. The stored heading facet and index format
  stay unchanged. Measure cold vault checks and warm editor checks.
- Match headings outside quotes and lists. The fresh parse supplies the
  container distinction that stored headings lack.
- Trim the display name. Compare names with case sensitivity. Use the fresh
  parse to distinguish a math-only heading from an empty heading. Do not match
  a math-only heading. Treat an empty heading as a candidate with an empty
  name. Cover Setext, empty, math-only, quote, and list headings in the tests.
- A rule names a depth level, or a parent heading name, not both. A parent
  rule binds to the nearest preceding heading with that name. With no such
  heading before it, the check reports a missing parent at the note level.

**Order and composition:**

- An order rule covers only its named headings. The matcher reads them in
  document order and ignores unnamed headings between them. Extra headings
  stay valid unless an order rule names them.
- Each schema section table has at most one order list.
  Rule composition across classes stays open.
- Report a duplicate at the heading line if a heading remains unmatched after
  order matching and the order list names that heading. An occurrence rule
  with no maximum does not report a duplicate on count alone.

**Violations:** a missing heading or missing parent reports at the note level,
without a source range. A duplicate, a wrong order position and a wrong depth
report at the heading line. Checks stay advisory. A schema without the new
rules behaves as before (Migratable, ticket 16). Out of scope: checks on
section contents, tasks or links, block rules, token budgets, and a body delta
key for the write gate.

## Inputs from the schema typing decision

See [ticket 20's Answer](./20-schema-note-typing-and-validation.md). Ticket 20
hands "body-section schemas (required headings, order, depth, later blocks and
token budgets)" to this ticket. It keeps the violation locator open to more than
a frontmatter key.

- The check is advisory. It never gates reads or indexing. Each host sets policy
  over stable violation codes.
- `ResolvedFields::check(&FieldMap) -> Vec<Violation>` is pure and span-free. It
  returns violations in deterministic field order. It has no severity.
- A violation carries a layer (`class` or `global`), an `origin` and a `hint`.
- Schemas never enter the index or its fingerprint.
- The effective field accessor (ticket 23) does not feed the check. The check
  stays frontmatter-only.
- `check_note(before, after)` takes a path and content on each side. It already
  carries the whole body. Body checks need no new content transport. Their input
  type, locator and violation key remain open.
- The delta rule blocks only violations that an edit introduces. The delta key
  is `(field, code, hash(value))`, not a list position. A body violation needs a
  key of the same kind.
- `traces check` uses separate exit codes for a broken schema and for note
  violations.
- The template check runs between `render()` and `write()`. It parses the
  rendered frontmatter, resolves the class and runs the same check. It skips the
  check if the render has no frontmatter or class.
- Class binding by `[binding]` (`tags`, `paths`) is strict and not inherited.
  The `global` layer is the lowest-precedence layer for every note.
- The MCP write tools must cover every edit operation, including the body. If
  they do not, the host must deny native writes. This is design pressure only.
- Round 4 ([report](../research/20-prep/round4/report.md), section 4) says: "If
  body schemas ever arrive, `Violation.field` needs a locator that is not only a
  frontmatter key."
- Round 4 reports body checks in IWE and mdschema. Round 4 tags the mdschema
  claim [S]. The example in **Evidence** confirms the documented features [V].

## Inputs from the compatibility envelope

See [ticket 16's Answer](./16-grilling-compatibility-envelope.md).

- The `config.toml` and schema TOML formats are Migratable. A new schema key is
  a change-table row, not a regression.
- A schema without the new key must behave as before. Prove that property for
  each selected extension.
- Diagnostic codes are Migratable. Record the selected body-check capability and
  its observable changes in the specification change table.
- The schema TOML format uses `#[serde(deny_unknown_fields)]`
  (`src/schema/raw.rs`) [V]. A binary without the key rejects a file that has
  it. The user is the only consumer, so no external reader exists.

## Inputs from the forward-consumer decision

See [ticket 17's
Answer](./17-grilling-forward-consumers-and-design-pressure.md).

- The LSP is the next committed consumer. Support editor features that need
  source positions, including diagnostics. Body diagnostics fall in this class.
- MCP is likely, not committed. Do not build MCP seams for the body check
  speculatively.
- General note write-back is not a requirement. A body schema must not need it.
- The map keeps agent workflows outside the destination (see "Not yet specified"
  in the map). Items such as "required sections in agent-written notes" are
  design pressure only. The target `check_note` contract carries the body.
  It does not apply the outline check to the write gate.

## Inputs from the config ownership decision

See [ticket 22's Answer](./22-config-ownership-and-lifecycle.md), "Handoffs".
Ticket 22 hands this ticket one item.

- The schema files own class `[binding]` (ticket 20). Ticket 22 adds no config
  key for it. `FieldName` stays a leaf.
- [P] Put body rules in schema files, not `config.toml`. Ticket 22 does not
  decide a body grammar. A heading matcher must not reuse `FieldName`.
- `IndexPolicy` does not change. The index reads no schema (ticket 20).

## Inputs from the note document and index read model decisions

See [ticket 23's Answer](./23-note-document-model.md) and [ticket 24's
Answer](./24-index-read-model-and-query-execution.md).

State these as facts, not as open questions.

- `Note` stays the one persisted facts type. It has no byte span. It keeps
  headings (level, text, start line), list items, links, tags and fields.
- `Note` stores no paragraph, code block or table. Ticket 23 decided this for
  this ticket.
- `NoteDoc` is a flat set of ranges plus a line index. The index never stores
  it. It holds heading ranges and section extents, code ranges, item spans,
  callouts, footnotes and frontmatter key spans. It holds no paragraph or table
  range.
- Ticket 23 says: "Ticket 38 reads section extents from the heading lines. It
  reads text slices from the source." The code delta row says: "Compute section
  extents from heading lines for token budgets and body checks."
- `NoteDoc` builds from bytes in hand (`NoteDoc::scan`, `parse_with_doc`). A
  check over many closed files must read each file.
- The schema check is span-free. `NoteDoc` owns every range. Adapters attach
  spans.
- A stored position never drives an edit.
- The store keeps 11 facets, including `headings`. Facets are independent. A
  query loads only the facets that it needs.
- The parser has no heading slug. A slug derives from heading text when needed.
  Duplicates get `-1`, `-2`.
- A change of the stored `Note` changes the extractor fingerprint or bumps the
  format epoch (ticket 25).

Facts from the code that ticket 23 does not mention:

- `collect_headings` in `src/note/parser.rs` keeps headings inside block quotes
  and list items. The parser test
  `collects_headings_inside_blockquotes_and_list_items_without_losing_metadata`
  pins this [V].
- Ticket 23 and ticket 24 say that a heading inside a quote or a list does not
  count (for the heading above a task). The stored `Heading` has no field that
  tells the two cases apart [V].
- The stored heading text holds only text and code events. Math is dropped. A
  heading that holds only math has the text `""`. An empty heading stays stored
  [V: `src/note/parser.rs`].

## Inputs from the freshness decision

See [ticket 25's Answer](./25-index-freshness-and-invalidation.md).

- The extractor fingerprint hashes the encoded bytes of one probe record for
  each facet, built from an embedded corpus. Any new stored heading field
  changes the fingerprint.
- A test fails until a person runs `mise run index:bless`. That task adds one to
  the format epoch. A lower epoch rebuilds the store. A higher epoch is a read
  miss with one notice.
- Schema files stay outside the store identity. A schema change does not rebuild
  the store.
- A heading-only check that reads the stored `headings` facet adds no fact. It
  needs no epoch bump.

## Inputs from the live-buffer decision

See [ticket 28's Answer](./28-live-buffer-and-persisted-index-consistency.md),
"Group 8".

- `check_note(before, after)` runs on the debounced parse output of the buffer.
  It never runs on each keystroke.
- The host maps violations to protocol diagnostics. Core has no protocol type.
- Diagnostics are feedback only. `didChange` cannot deny an edit.
- An open buffer yields a `Note` and a `NoteDoc` from `parse_with_doc`. A body
  check on a buffer needs no persisted data.
- Ticket 28 does not name body checks. The debounce number belongs to ticket 33.

## Inputs from the query core decision

See [ticket 29's Answer](./29-query-core-and-plan.md).

- The query core has no heading predicate or heading source. Do not add a
  heading source for body schemas.
- A report such as "notes that lack a required section" is a check result, not a
  query.
- Ticket 29 is not a blocker.

## Inputs from the open tickets

These tickets are open. Each consumes the Answer of this ticket.

- [Ticket 31, template boundary](./31-template-engine-boundary.md): ticket 31
  decides the wiring of the post-render check. A body check in that use case
  needs the input and locator decisions above. ADR-0006 keeps the schema as a
  source of values, not of prompts. Ticket 20 rejects schema-driven prompts and
  static template analysis. Do not infer a schema-to-skeleton feature from those
  capabilities.
- [Ticket 33, workspace host](./33-workspace-host-and-composition.md): the host
  keeps a compact heading range index. It keeps a document only for an open
  buffer. The change-set check (`check_note` over a change set with a base)
  takes content, so the body is already in it.
- [Ticket 34, diagnostics](./34-error-and-diagnostic-architecture.md): ticket 34
  owns the envelope, severities and the registry. It has no body or locator
  input today. Its code families are `schema.global.*` and the class codes.
- [Ticket 35, crate topology](./35-crate-topology-and-public-surface.md): ticket
  35 places the heading input type that decision 3 names.
- [Ticket 37, schema internals](./37-schema-internals-simplification.md): ticket
  37 decides imperative option parsing against serde, the error enums and the
  class hierarchy. A new `sections` key changes all three. Ticket 37 does not
  list this ticket.

Order against open tickets: resolve this ticket before ticket 34, or let ticket
34 absorb the locator decision. Ticket 34 is not blocked by this ticket today.

## Inputs from the IWE research

See [research 13](../research/13-iwe-query-schema-and-agent-write-gating.md)
(sections 1.3 to 1.4). The `crates/iwe/docs/schema.md` file is stale. Round 4
read it. See the ticket 20 comment of 2026-10-21. Use `docs/document-schema.md`
in IWE and `liwe/src/schema/document.rs`.

IWE validates body schemas through an ordered, greedy, non-backtracking walk
over sections. Per-entry constraints include `const`, `enum`, `pattern`, length
and `maxTokens`. Occurrence bounds include `minContains` and `maxContains`
across the node. The walk supports `additionalSections` and terminal-only
wildcards (a non-terminal wildcard is a schema error, exit 2) [V:
`docs/document-schema.md`]. Two entries with the same match identity are a
load-time schema error [V].

Violations locate by header breadcrumb. Token budgets count with `tiktoken_rs`
`o200k_base` (`crates/diwe/src/tokens.rs`) [V]. This is a model-specific
tokenizer and dependency. Research 13 calls the bias unneeded [H]. IWE has no
inheritance. Schemas bind by path glob, so body rules never compose across a
class hierarchy. Traces must decide how body rules compose. IWE composes
overlapping schemas order-free, like `allOf`. IWE has no delta rule. An existing
violation blocks every edit [V].

Ticket 15 found that the external crate is a poor fit. It has a second dialect,
a recursive tree and no spans. The matcher semantics are reusable as a design
over the flat heading slice (about 150 to 250 lines) [H]. No dependency decision
is left for this ticket. `regex` is already a dependency (`Cargo.toml`) [V]. A
header pattern needs no new crate.

Ticket 15 says a native matcher "reports the heading line directly". That holds
only for a heading that exists. A missing required heading has no line.

## Inputs from the Fileclass research

See [research 14](../research/14-fileclass-model-binding-and-validation.md).

- Fileclass has no body validation. It validates frontmatter only. It writes
  through `processFrontMatter`.
- research 14 says Fileclass has no live-buffer synchronization and no body
  validation. It gives no precedent for tickets 28 and 38. research 14 prints
  28 as `Ticket 27`.
- Research 14 says "Traces requires body section schemas (ticket 38) for
  structured notes" [H]. This is a hypothesis, not evidence. Decision 1 stays
  open.

## Inputs from the agent-tool research

See `research/20-prep/round4/F-agent-and-mcp-vault-tools.md` (section 2.3).

- The Obsidian Local REST API patches one heading, block or frontmatter field.
  Whole-file writes by agents caused data loss there [V].
- This supports section-level patch tools in a future MCP host. It is product
  surface outside the destination. It adds no requirement to this ticket.

## Checks before resolution

- Keep the existing frontmatter-only contract unless the user accepts an
  extension. Do not adopt the seams-only proposal through this review.
- Record each earlier rule that the selected extension changes. Give ticket 36
  the exact supersession list.
- Name the remaining body-check decisions. Do not call an unfinished grammar
  ready for implementation.
- Give tickets 31 and 33 the check input and scheduling requirements. Do not
  wait for a numeric debounce interval to define a logical locator.
- Give ticket 34 the locator and body-code requirements before it fixes the
  diagnostic envelope. Give tickets 35 and 37 the type and schema changes.
- Keep a missing-section locator valid without inventing a source range. Let an
  adapter choose a file-level or nearby source location.
- Check repeated heading text, duplicate sections, nested headings and headings
  inside quotes or list items. Keep deterministic violation order.
- Keep body delta keys out of the outline check.
  The frontmatter delta rule stays in force.
- Check class inheritance, several classes and the `global` layer without
  silently applying field precedence to section order.
- State whether the extension changes ticket 20's post-render skip rule for
  missing frontmatter or classes. That rule currently remains in force.
- Keep byte spans in `NoteDoc`. Keep stored facts and the schema checker
  span-free.
- Prove an unchanged extractor fingerprint if the extension adds no stored fact.
  Otherwise name the epoch change and corpus case.

Tickets 34 and 37 do not list this ticket as a blocker. Their owners must
consume its Answer before fixing affected contracts, or record the exclusion.
