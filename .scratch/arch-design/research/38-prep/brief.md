# Ticket 38 research brief — Body-section schemas

Ticket:
[Should schemas also constrain note body sections, and how?](../../arch-design/issues/38-body-section-schemas.md).
Type: grilling. Status: claimed. This brief records the options before scope
approval. The ticket records the approved outline scope.

## 1. Code check (worktree `30b82aa4`)

Start from the map baseline drift rule. Compare with `main`, then check each
claim.

- `Heading` in `src/note/heading.rs:10` holds `level: u8`, `text: String`,
  `line: SourceLine` (1-indexed, `src/position.rs:269`). It has no container
  flag, no end line and no slug. This confirms the ticket facts [V].
- `collect_headings` (`src/note/parser.rs:120`) keeps headings found in block
  quotes and list items. The pinned test named in the ticket still exists [V].
- `Note` (`src/note/model.rs:24`) stores `frontmatter`, `lists`, `headings`,
  `outlinks`, `inline_fields` and `tags`. It stores no paragraphs, code blocks
  or tables [V].
- `LineIndex` has crate-wide visibility through `pub(crate)`
  (`src/position.rs:33`). The target checker uses no source ranges.
- Target design, not code drift: `NoteDoc`, `Violation`, `ResolvedFields`,
  `check_note` and a `traces check` command do not exist in `src/` today. These
  are ticket 20 and ticket 23 target designs, not code drift. The map rule
  already covers this: the tickets describe the target.

## 2. Earlier decisions — rules to keep and rules open to change

Keep. The blocker answers freeze these rules:

- Checks stay advisory. Hosts set policy over stable codes (ticket 20).
- `schema` never imports `note`. The checker is pure and span-free. Adapters
  attach ranges (tickets 20 and 23).
- Schemas stay outside the index and the extractor fingerprint. A new stored
  heading field changes the fingerprint (ticket 25).
- `Note` stays the one persisted facts type. Section extents come from heading
  lines. Text slices come from the source (ticket 23).
- `check_note(before, after)` is the write gate shape. The debounce number
  belongs to ticket 33. `didChange` never denies an edit (tickets 20 and 28).
- Body rules live in schema files, not `config.toml`. `[binding]` stays
  class-owned (ticket 22).
- No heading query source. A "notes that lack X section" report is a check
  result, not a query (ticket 29).
- Schema TOML formats are Migratable. A schema without a new key must behave as
  before (ticket 16).

Open to change. This ticket owns these points:

- the frontmatter-only limit itself
- the violation locator beyond a field key
- the delta key for body violations
- whether a stored fact is added, with an epoch bump under ticket 25

## 3. Evidence per decision

### Scope (decision 1)

- IWE validates body structure with an ordered, greedy, non-backtracking
  matcher, a wildcard-last rule and token budgets [V: research 13,
  `document-schema.md:197,230`]. mdschema does the same class of check [V].
- The mdschema claim upgrades from [S] to [V]. Source: `jackchuka/mdschema`.
  It checks sections through heading `pattern`, `required_text`, `code_blocks`
  and list constraints. A `count` feature covers repeated sections. See the
  README, `examples/tutorial.mdschema.yml` and PR 36.
- No earlier decision commits body checks as product surface. Research 14 treats
  the need for body section schemas as a hypothesis [H].
- Lesson: precedent exists. But every precedent pairs the grammar with its own
  document model. A grammar without the interface decisions repeats the
  `FileClassExpander` mistake that ticket 20 overturned.

### Interfaces (decisions 2 to 9)

- Facts available per source revision: the stored `headings` facet (level,
  text, start line) or a fresh parse. The `NoteDoc` target design owns ranges
  (ticket 23).
- Cost evidence: the `NoteDoc` prototype scan took 29% of parse time [H,
  ticket 23]. No measurement exists for a full builder over a real vault. This
  is the main evidence gap for decision 9 (stored fact vs re-parse).
- A missing-section violation has no line [V: ticket 15 analysis]. Locators
  must separate identity from attachment. Adapters choose the reported range.
- The matcher-text question is real. The stored heading text keeps text and
  code events, drops math, and a math-only heading stores `""` [V:
  `src/note/parser.rs`]. Setext headings need parser test coverage [V: ticket
  23 stress list].
- Delta key: ticket 20 uses `(field, code, hash(value))`. A body key of the
  same kind is open. Both sides of `check_note` need one schema snapshot rule.
  Ticket 28 fixes generations but names no body-check snapshot.

### Grammar (decisions 10 to 12)

- IWE: ordered greedy match, `minContains`/`maxContains` over the whole node,
  `additionalSections`, terminal wildcard only [V: research 13].
- mdschema: regex heading patterns, nested children, `count` min and max for
  repeated sections, `allow_additional` [V: repo README and examples].
- `schematter-validator` is rejected as a dependency. A native flat-slice
  matcher is about 150 to 250 lines [H: research 15]. `regex` is already a
  dependency [V: `Cargo.toml`].
- Overlap semantics are the hard part. Two patterns that match the same heading
  change violation output (greedy first-match vs ordered assignment). IWE
  avoids backtracking. mdschema counts. Both are defensible. Pick one and test
  it.

## 4. Design comparison

- A. Keep frontmatter-only. Owner unchanged: schema files own frontmatter.
  Cost: none. Removable: nothing. Risk: an agent bulk-edit tool lands later.
  Without the locator decision, ticket 34 must reopen.
- B. Seams only. This ticket names the heading input type, locator and delta
  key. The grammar stays fog. Cost: small type and locator design now.
  Benefit: tickets 34 and 35 freeze contracts once.
- C. Heading-only grammar. Adds which headings must occur, order, depth,
  patterns and bounds. Owner: schema files own the `sections` grammar. Cost:
  matcher plus TOML shape. It adds no stored fact, so it needs no epoch bump.
  It is additive in a Migratable format.
- D. Full grammar with blocks and token budgets. It needs paragraph and table
  facts. `Note` does not store them. The `NoteDoc` target does not carry them.
  Cost is largest. Precedent (IWE tokens) exists, but Traces has no block
  model.

Stress tests that try to disprove each option:

- A: the locator gap forces ticket 34 to reopen when an agent write tool lands.
- B: users cannot express rules. The pressure stays untested.
- C: two classes bind one note with conflicting heading rules. The order rule
  must answer at load, not per note.
- D: token budgets on stored facts change the fingerprint and force an epoch
  bump. The decision-9 measurement can kill this branch at low cost.

Prediction (not observation): C with the B seams decided first is the smallest
design that settles every downstream contract. D should wait for the decision-9
measurement.

## 5. Evidence gaps

- No full-builder measurement over a real vault for the body-check cost.
  Effect: decision 9 stays [H] until measured. The gate is named in the ticket.
- The mdschema claim is [V] at README level. Its source-level matcher
  semantics stay unread. Effect: low. IWE covers the algorithm precedent.
- The research has no precedent for delta keys across section moves. This gap
  does not affect the approved outline check. The check excludes body delta
  keys.

## 6. Conflicts and proposed ticket changes

- No conflict with any resolved decision. The committed rewrite (`2eced333`)
  already carries the interface and grammar split and the new questions.
- The approved scope selects a heading-only check. It excludes patterns, keeps
  the stored heading facts, and uses a fresh parse.
- The ticket cites the mdschema example for documented features [V]. It keeps
  the original Round 4 evidence tag [S].
