# Ticket 31 proposed answer (revision 2)

Ticket: [What is the template engine boundary with query, schema, temporal,
and the host?](../../arch-design/issues/31-template-engine-boundary.md)

This file is a proposal. It changes no ticket. Revision 2 follows a stress
test. Evidence sits in section 10 of [the research notes](./notes.md).

## Stress test findings

Revision 1 had six faults. Each fault is now fixed in the answers below.

- **F1. A wrapper breaks string equality silently.** `wrapper == "text"` is
  false, and so is `wrapper < "text"`. Two wrapper types also compare false.
  `minijinja` has no operator hook. Revision 1 said these raise a typed error,
  and that claim was wrong. Decision D1 covers it.
- **F2. Every `&str` filter breaks.** `date_format`, `date_add`, `weekday`,
  `timestamp`, and the `is_*` date tests fail on a wrapper.
- **F3. `{% if row.due %}` turns false.** A wrapper needs an `is_true`
  override. `length` also returns 0 without one.
- **F4. `to_yaml` writes `{}` for a wrapper.** The serializer cannot see the
  typed value.
- **F5. A lazy error can vanish.** `{{ poison() }}` prints a marker. The test
  `{% if poison() %}` takes the false branch. Only some terminals raise.
- **F6. Per-render inputs and a long-lived engine conflict.** The engine
  builds once and captures its services. A host render needs fresh inputs.

## Summary

The template engine becomes an adapter layer. It owns minijinja registration,
typed value wrappers, and error conversion. It owns no query, date, index, or
dialog logic.

One `RenderInputs` record carries every dependency into a render. The engine
builds a fresh `Environment` for each render. This costs about 19 us, so the
cost is small. Long-lived services stay outside the engine as shared handles.

## Decisions for you

- **D1. Mixed comparison with a string.** Three options exist.
  - A (recommended). Use typed wrappers. Add constructors `parse_date()`,
    `parse_datetime()`, and `parse_duration()`. Make `date.today()` and
    `date.now()` with no format return typed values. A comparison with a string
    literal stays false. Ship a change-table row and a documented rule.
  - B. Keep `Date`, `DateTime`, and `Duration` as display strings in
    templates. Type only `Link` and group keys. Nothing breaks, but ordering
    stays lexical and a mixed civil and instant sort stays wrong.
  - C. Use wrappers and also reject string comparison with a check on the
    template source. This needs the unstable parser of `minijinja`. Do not
    choose it.
  - A is the principled option. Its one hole is silent. Choose B if you cannot
    accept that hole.
- **D2. Raw path tests.** Today three tests take absolute paths. Ticket 32
  names one raw test.
  - A (recommended). Add three tests: `external_path_exists`,
    `external_file_path`, and `external_dir_path`. This keeps the frozen
    capability whole.
  - B. Add one test and drop two.

## Values and operators

- **Q1. Typed host objects (D1 option A).** `Date`, `DateTime`, `Duration`,
  and `Link` become minijinja `Object` wrappers. Each wrapper holds the typed
  value from ticket 30. A `Link` prints its target. `Int` renders `5`.
  Removable code: the `to_string()` arms of `field_value`. Each wrapper must
  do five things:
  - `render` prints the same text that `field_value` prints today.
  - `is_true` returns true. A null field stays none.
  - `custom_cmp` compares two wrappers of one type through ticket 19.
  - A serializer bridge writes the typed form (Q3).
  - Every filter and test that takes `&str` now takes `Value` and unwraps a
    wrapper. About 16 date items change.
- **Q2. Operators.** `sort`, `unique`, and `in` use the relation module for
  two wrappers of one type. `==` and `<` do the same. A mixed pair is false.
  Removable code: `custom_cmp` and `cmp_document_order` in `query.rs`. Test
  the mixed rule so it cannot change by accident.
- **Q3. `to_yaml` pre-walks the value.** A function `to_serializable` walks
  the value tree and maps each wrapper to its stored form. It then passes the
  result to `noyalib`. A date writes as an ISO date. A datetime writes as
  RFC 3339 with its offset. A duration writes as its `Display` text, which
  `DurationValue::from_str` reads back. A link writes as its source text.
  Test every form with a round trip, inside a list and inside a map.

## Query bridge

- **Q4. No wrapper logic.** The bridge is a newtype adapter. All behavior
  stays in the lazy set of ticket 29. It compiles under any crate cut.
- **Q5. Typed errors fail closed (fixes F5).** The wrapper stores the typed
  error and re-raises it at every terminal that can return a result. Three
  paths cannot return a result: `is_true`, `len`, and `render`. For these, the
  wrapper records the error in an error sink inside `RenderInputs`. The render
  checks the sink at the end. A non-empty sink fails the render with the first
  typed cause, even when the template hid the error. Test `if`, `length`,
  print, `for`, `include`, and `import`.
- **Q6. Typed group key.** A group exposes `key`, `rows`, `len`, `row_count`,
  and `entry_count` as ticket 29 fixes. Temporal and link keys are wrappers
  from Q1. A string or number key stays plain. A grouped set has no `sort`,
  `limit`, `where`, or `count`.
- **Q7. No `take_groups(n)`.** Nothing uses it. Add it when a template needs
  it.
- **Q8. Rebuild through the typed builder.** `with_children`,
  `with_descendants`, and the schema file-field filters build a new source.
  Removable code: `set_class_depth`.

## Render state and services

- **Q9. One `RenderInputs` record and one `Environment` per render (fixes
  F6).** Each render builds an `Environment` and registers every function
  with a handle to the record. The record is `Send + Sync`, so a host can
  render in parallel. Gate: a prototype must show that the handle works
  inside `include` and isolated `import`. The record holds:
  - the temporal frame and the generation source
  - the dialog provider and the entropy source
  - the regex cache, the write slot, and the error sink

  Long-lived handles stay outside the record: the schema service, the
  template loader, and the settings.
- **Q10. Schema is a shared handle.** The composition root builds the schema
  service once. Each render copies the `Arc`. Ticket 37 decides the
  internals.
- **Q11. `file.write_to()` writes a slot in `RenderInputs`.** The slot is a
  `Mutex<Option<PathBuf>>`. Removable code: `WRITE_TO_KEY`, `set_temp`, and
  `get_temp`.
- **Q12. Load schemas eagerly, once per service.** A render never loads
  schemas. Move to lazy loading only if a measurement shows a cost. Gate:
  measure schema load on a real vault.
- **Q13. The engine takes a generation source, not an indexer.** A host
  supplies the pinned generation of ticket 28. A cold render supplies a
  once-only lazy source. A template with no query then pays no refresh cost.
  The composition root of ticket 33 builds the source. Removable code:
  `IndexerService::from` in `engine.rs`.
- **Q14. No cross-render index cache.** The lazy source in Q13 holds one
  generation for one render. Ticket 28 bars any longer cache. Remove
  `cached()` for the index.
- **Q15. Pass plain settings.** `TemplateSettings` holds the project root, the
  class field, the schema directory, and the output directory. The composition
  root also passes `IndexPolicy`. Remove the `&Config` borrow.
- **Q16. Inject entropy.** `uuid()` reads an `EntropySource` from
  `RenderInputs`. The probe found no other ambient read in `src/template`.
  Production uses OS randomness. Tests use a seed.

## Errors

- **Q17. Callbacks return typed causes.** Every callback wraps its typed error
  as the source of a minijinja error. A callback sets a line only when it
  knows one. The VM stamps the template span when the error has no line. Query
  clause identities and atom spans stay in the cause. `classify` keeps walking
  the source chain. Gate: a test must show that `classify` still finds the
  cause through `include`. Ticket 34 owns the presentation.

## Writer, dialog, and inspection

- **Q18. Public split.** `TemplateService::render` returns a rendered result
  with the content and a planned target. `write` takes that result and a mode.
  Both are public at the outward boundary. The app layer runs the advisory
  check of ticket 20 between them. Ticket 35 sets the visibility.
- **Q19. Plan the final path once.** A planning step resolves the target and
  runs the collision prompt once. The check, the preview, `DryRun`, and
  `write` all read that one plan, so the user sees one prompt. `write` opens
  the file with create-new. A file that appears after the plan fails the
  write and is never overwritten.
- **Q20. Spellings (D2 option A).** `path_exists`, `is_file_path`, and
  `is_dir_path` stay confined. `external_path_exists`, `external_file_path`,
  and `external_dir_path` take raw paths. They read state and write nothing.
  Add a change-table row.
- **Q21. The raw tests accept only absolute paths.** A relative argument
  raises a typed error that names the confined test.
- **Q22. The engine takes a dialog provider and nothing else.** It never
  detects a terminal. The adapter picks interactive, unattended, or preset
  mode. The rule covers `select`, `text`, and `confirm`. Today `terminal.rs`
  falls back to index 0, empty text, and false. An unattended prompt with no
  authored default returns a typed prompt error. A new ADR supersedes
  ADR-0003. Ticket 33 decides the threading.

## Cost and duplication

- **Q23. Only adapters remain.** After Q1 and Q2, `engine/*` keeps wrappers,
  function registration, and error conversion. The Moment translator stays in
  `src/template/` as a compatibility adapter, as ticket 30 decides. All
  comparison, date, and string-key logic delegates.
- **Q24. No AST cache.** A per-render `Environment` cannot share compiled
  templates. Compile adds only about 1.4 us. A loader compiles an included
  template once per render, even in a loop. Revisit if a host profile shows
  compile time.
- **Q25. Cache regex per render.** `Regex::new` costs about 75 us. A template
  that matches 10,000 rows pays about 0.75 s. Keep a cache of 64 entries,
  keyed by pattern and flags, inside `RenderInputs`. Set a size limit on each
  pattern. Drop the cache when the render ends.

## Template-visible changes for the change table

- Wrapper values replace display strings (Q1). A comparison with a string
  literal is false.
- `date.today()` and `date.now()` without a format return typed values.
- The `parse_date()`, `parse_datetime()`, and `parse_duration()` constructors
  are new.
- Three `external_*` raw path tests are new (Q20).
- An unattended prompt with no authored default fails (Q22).
- Terminals on a failed query fail the render (Q5).

## Acceptance tests

- A wrapper through `if`, `length`, print, `sort`, `unique`, `in`, and
  `to_yaml`, including inside a list and a map.
- Each date filter with a wrapper and with a string.
- A failed lazy set through every path in Q5, including `include`.
- Two renders in parallel with different frames and generations.
- One collision prompt for a preview followed by a write.
- A bench gate: `render_to_file/list` stays within the noise band of 22.8 ms
  at 50 notes. Wrappers allocate only when a template reads a field.

## Gates that stay open

- Prototype: the `RenderInputs` handle inside `include` and `import`.
- Test: `classify` through an include error.
- Measurement: schema load cost on a real vault.
- Conflict for you: ticket 16 freezes exit codes. Ticket 20 wants a code for
  violations. Tickets 33 and 34 raise it.
