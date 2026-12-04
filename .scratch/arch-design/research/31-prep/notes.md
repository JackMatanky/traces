# Ticket 31 research notes (prep)

Ticket: [What is the template engine boundary with query, schema,
temporal, and the host?]
(../../../.scratch/arch-design/tickets/31-template-engine-boundary.md)

## 1. Code check on `main` at `a2affae3`

The ticket's "Facts verified on main" section lists facts from `cf6d79bd`. I
re-checked each load-bearing fact on the current head. All hold. Citations use
paths and symbols. Code drift alone is not a decision conflict.

- `field_value` at `src/template/engine/query.rs:638` stringifies `Duration`,
  `Date`, `DateTime`, and `Link` with `to_string()`. `Link` becomes its target.
  Question 1 evidence holds. [V]
- `WRITE_TO_KEY` stays a string-keyed temp slot.
  `src/template/engine/file.rs:44,80,189` sets it. `src/template/engine.rs:213`
  reads it. Question 11 evidence holds. [V]
- The typed `State` extension cache `cached()` lives at
  `src/template/engine/cache.rs:49`. It clones the cached value on each call.
  Questions 9, 10, and 14 evidence holds. [V]
- `TemplateEngine::render` compiles on each call through
  `template_from_named_str` at `src/template/engine.rs:209`. Question 24
  evidence holds. [V]
- `src/template/engine/string.rs:206,219` compiles a regex on each call.
  Question 25 evidence holds. [V]
- `uuid()` calls `Uuid::new_v4()` at `src/template/engine.rs:239`. Question 16
  evidence holds. [V]
- `QueryRow::get_value` at `src/template/engine/query.rs:572` returns `None`
  for a bad path and maps `field(key).ok()`. `FileFields` and `ListFields`
  convert without an error path. Question 5 evidence holds. [V]
- `RenderFailureKind::classify` at `src/template/error.rs:190` walks the source
  chain. It downcasts `DialogError`, `QueryError`, `IndexError`, and
  `io::Error`. Question 17 evidence holds. [V]
- `minijinja` stays at `3.0.1` in `Cargo.toml`. [V]
- Drift since `cf6d79bd`: 12 files under `src/template/engine` changed. The
  diff shows about 426 insertions and 362 deletions. The named mechanisms
  survived. No fact in the ticket is stale. [V]

## 2. Dependency change: ticket 30 is resolved

`30-temporal-boundary-and-dialects.md` has `Status: resolved`. The ticket text
gates questions 1, 2, 6, and 23 with "Needs 30". Those gates are satisfied.

The ticket text needs no edit. A gate on a resolved ticket is already
satisfied, so the "Needs 30" suffixes stay as they are. Ticket 30's Answer
gives the typed value model (`NoteFieldValue::Date`, `DatePoint::Calendar`)
and the translator home (`src/template/`). Questions 1, 2, 6, and 23 are
decidable now.

One stale premise: question 3 says "Skip this question if question 1 keeps
strings". Question 1 now points at typed `NoteFieldValue` variants from ticket
30. The skip rule still works. Keep it.

## 3. Design comparison for the largest decisions

### Q1, Q2, Q6, Q23 - typed host objects versus strings (needs a decision)

- Keep as is: strings at the boundary (`field_value`). Cost: lossy `Number`
  floats (`5` renders as `5.0`), no typed comparison, no lossless group keys.
  Ticket 29 needs a typed and lossless key. Keep-as-is fails Q6 by
  construction. [V]
- Plain data with conversion helpers. Values stay strings. Helpers convert on
  demand. Cost: two sources of truth. The relation module of ticket 19 cannot
  own template operators. Removable code: none.
- Typed host objects (newtype wrappers that implement minijinja `Object`).
  Wrappers for `Date`, `DateTime`, `Duration`, and `Link` carry the typed
  value. The relation module owns `==`, `<`, `sort`, `unique`, and `in`
  through the wrappers.
  - Cost: each wrapper is new surface. There is an E0117 risk if `query` and
    `template` split crates. Ticket 20 reproduced the error, and a newtype
    compiled. [V: ticket facts]
  - [P] Preferred, because Q2 and Q6 cannot hold under strings.
- Invariant owner under typed objects: `template` owns the wrappers.
  `temporal` and `query` own the value semantics. `to_yaml` (Q3) serializes
  the typed value, not the display string.

### Q5 - the lazy-error channel (needs a decision)

- Keep as is: `None` on bad paths. Cost: `QueryError::FieldPath` never
  surfaces. Ticket 21 needs zone failures to stop renders. [V]
- `Value::from(Error)` invalid values. The VM checks them in `Iterate` and in
  serialization. But `get_value`, `enumerate`, `is_true`, and `render` cannot
  return `Result`, so boolean and count terminals stay unreachable. [V]
- [P] Preferred: store the typed error in the object. Re-raise it at `call` /
  `call_method` terminals and through `Value::from(Error)` where the VM checks
  it. Ticket 29's memoized typed error supplies the cause. Every terminal in
  the "Checks before resolution" list needs a test.
- Invariant owner: `template` owns the re-raise rule. `query` owns the error
  type.

### Q24, Q25 - caches (measured, see section 8)

The CLI renders one template per process at 28 to 30 ms base cost
(`research/11` section 8). Section 8 prices template compile at about 1.4 us
and regex compile at about 75 us per call. A CLI run pays each cost once per
call site, so a cache saves little there. [P] Keep compile-per-render for the
CLI. A long-lived host (ticket 33 Part B) renders many times. Decide the cache
key, lifetime, and size bound with that decision.

## 4. Grilling rounds

Each round is one list. A question waits for the round that names it.

- Round 1 (independent): Q1 typed objects, Q5 error channel, Q18 render/write
  split, Q22 dialog contract, Q16 entropy source.
- Round 2 (needs round 1): Q2 relation operators, Q3 `to_yaml`, Q6 group key,
  Q9 render-scoped carrier, Q11 write path slot, Q17 error locations.
- Round 2 also holds Q7 `take_groups(n)` and the host case of Q13. Ticket 29
  assigns the group value form to this ticket. Ticket 28 fixes the pinned
  generation for a host.
- Round 3 (needs ticket 33 direction): the cold case of Q13, Q14 render cache,
  Q12 eager or lazy schema load, Q8, Q15, Q19, Q20, and Q21.
- Round 4 (needs rounds 1 to 3): Q23 duplication, Q24 AST cache, Q25 regex
  cache. Section 8 gives the cost figures.

## 5. Conflicts, gaps, and no-evidence routes

- Conflict: none found between this ticket and resolved answers. Ticket 30
  hands this ticket the translator move and the `UnsupportedToken` error
  shape. The ticket text already names them.
- Closed gap: section 8 measures template compile and regex compile. These
  figures come from a micro probe. They do not cover a target vault size.
- Closed gap: section 8 records how `Value::from(Error)` behaves through
  nested includes. No committed test pins it. The "Checks before resolution"
  list still needs that test.
- Route stopped: minijinja internals beyond 3.0.1 documented behavior. The
  ticket pins 3.0.1. Newer upstream versions cannot change a decision here
  unless the project bumps the version. [V]
- Route stopped: crate-split orphan rule detail. Ticket 35 owns placement.
  This ticket only needs adapters that compile under any cut.

## 6. Cross-checks against resolved answers

- Ticket 29 names ticket 31 as the owner of the group value form and of the
  lazy-error channel. It fixes the grouped accessors: `len` is the group
  count, `row_count` is the distinct row count, and `entry_count` is the
  membership count. A grouped set has no `sort`, `limit`, `where`, or
  `count` method. Q4, Q5, Q6, and Q7 must answer against that contract. [V:
  ticket 29 Answer]
- Ticket 21 gives the render frame contract: a query service owns a frame
  source, a query set keeps its creator's plan and frame, and the engine must
  not read the ambient clock. Template UUIDs need an explicit entropy
  capability. Q9, Q13, and Q16 inherit these rules. [V: ticket 21 Answer]
- Ticket 28 forbids a render-scoped cache that outlives its generation. Q14
  inherits that rule. A host render reads the pinned derived generation. [V:
  ticket 28 Answer]
- `set_class_depth` in `src/template/engine/query.rs` mutates class names
  and depth in place. Ticket 29 makes them immutable in the IR. Q8 must decide
  the rebuild path. [V]
- Ticket 30 hands over the Moment translator home (`src/template/`) and the
  `UnsupportedToken` error shape. Q23 duplication shrinks to the wrappers
  that Q1 creates. [V: ticket 30 Answer]

## 7. Critique of the earlier draft

- The draft said Q7 (`take_groups(n)`) waits for ticket 33 direction. That is
  wrong in one direction: ticket 29 assigns the group value form to this
  ticket. Section 4 now puts Q7 in round 2. [V]
- The draft listed Q13 in round 3. The pinned-generation contract of ticket 28
  already fixes the host case. Only the cold-path read contract needs ticket 33
  composition. Section 4 now splits Q13 into a host case and a cold case. [V]

## 8. Measured evidence for the closed gaps

The numbers come from throwaway probes on this machine (Apple M4 Pro). I
deleted the probe files after the runs. [V]

### Error channel (Q5)

- `Value::from(Error)` does not raise. A `{{ invalid() }}` call that returns
  an invalid value renders the marker string
  `<invalid value: invalid operation: probe-sentinel>`.
- Iterating that value raises a generic kind error. The original message does
  not appear in the error chain.
- This supports the round 1 design: re-raise at `call` and `call_method`.
  Do not rely on `Value::from(Error)` alone. [V]

### Cache pricing (Q24, Q25, Q23)

- Template compile plus render per call: about 2270 to 2667 ns.
- Compiled template render: about 857 to 923 ns. Compile adds about 1.4 us.
- `regex::Regex::new` per call: about 75 us. Compiled match: about 14 ns.
  Compile costs about 5000 times a match. [V]
- End-to-end `TemplateService::render_to_file` in quick-mode bench:
  `refresh_floor/50` about 19.2 ms, `list/50` about 22.8 ms,
  `refresh_floor/200` about 18.2 ms, `list/200` about 17.3 ms.
  These include the `IndexerService::refresh` floor. The rolling-baseline
  deltas in the bench log are machine noise, not regressions. [V]

## 9. Coverage of every question

Each entry names the keep-as-is option, a preferred option [P], the owner,
and the removable code. A question marked "ready" has no open dependency.
Questions 1, 2, 3, 5, 6, 23, 24, and 25 appear in sections 3 and 8.

### Query bridge

- Q4 (ready, but ticket 35 can change it). No wrapper type exists today.
  `impl Object` sits on `QuerySet`, `QueryRow`, and `SourceSelector` in
  `src/template/engine/query.rs`. Keep-as-is compiles in one crate. [P] Use a
  newtype adapter in `template`, because it compiles under any crate cut
  (ticket 20 reproduced E0117). Owner: `template`. Removable code: none.
- Q7 (ready). No template, test, or document in the repository calls
  `take_groups`. Ticket 29 adds it only when a template needs it. [P] Do not
  add it now. Keep-as-is is the answer.
- Q8 (ready). `set_class_depth` mutates class names and depth in place. The
  immutable IR of ticket 29 forbids this. [P] Rebuild the source through the
  typed builder. Owner: `query`. Removable code: `set_class_depth`.

### Render state and services

- Q9 (needs round 1). Three carriers exist today: the typed `cached()`
  extension, `SchemaServiceCache`, and the string-keyed `WRITE_TO_KEY` slot.
  A caller cannot seed a `State` (`research/21-prep/brief.md`). Options are
  typed extensions, closures that capture the inputs, or a bound handle
  (`research/07`). [P] Use one typed render-input record. Capture it in the
  functions at engine build. Owner: `template`.
- Q10 (needs Q9). The typed `SchemaServiceCache` already reaches the schema.
  Ticket 37 decides the internals. Keep-as-is works. [P] Keep the typed
  extension and change only how the carrier supplies it.
- Q11 (needs Q9). `file.write_to()` stores its path with `State::set_temp`.
  `TemplateEngine::render` reads it with `get_temp`. Keep-as-is is safe but
  string-keyed. [P] Move it to a typed extension. Removable code:
  `WRITE_TO_KEY`.
- Q12 (needs ticket 33). `TemplateEngine::new` loads schemas once. A
  registry-wide error fails `TemplateService::new`. Lazy loading moves that
  failure to the first `schema.get()` call. Nobody measured the load cost.
  Keep eager loading until a measurement shows a cost.
- Q13 (host case ready, cold case needs ticket 33). See section 4.
- Q14 (ready). `cached()` already holds an `Arc<WorkspaceIndex>` for one
  render. The `cached()` doc says `T` must be cheap to clone. Ticket 28 bars
  any cache that outlives its generation. [P] Add no cross-render cache.
- Q15 (ready). The engine reads four config values: the root, the class
  field, the schema directory, and the output directory. [P] Pass these four
  values and the shared `IndexPolicy` as plain data. Remove the `&Config`
  borrow. Owner: the composition root of ticket 33.
- Q16 (ready). `uuid()` calls `Uuid::new_v4()` at
  `src/template/engine.rs:239`. Ticket 21 needs an explicit entropy
  capability. [P] Inject an entropy source. Tests can then seed it.
  Keep-as-is breaks reproducible tests.

### Errors, writer, dialog, and inspection

- Q17 (needs Q5). `RenderFailureKind::classify` walks the source chain. The
  VM stamps the template span only when the error has no line. A callback
  error that carries its own line keeps it. [P] Make every callback return a
  typed cause. Keep clause identities and atom spans in the cause.
- Q18 (ready). `render()` and `write()` are `pub(crate)` in
  `src/template/service.rs`. The app layer needs both. [P] Expose the split
  at the narrowest outward-facing boundary. Ticket 35 sets the visibility.
- Q19 (needs Q18). The collision prompt runs inside
  `TemplateWriteTarget::resolve`, after the advisory check. A rename can
  change the class binding. [P] Resolve the final path before the check.
  Keep preview and write resolution identical.
- Q20 and Q21 (ready). `path_exists`, `is_file_path`, and `is_dir_path`
  accept absolute paths today. Ticket 32 proposes to reject them [P].
  Q20 needs only names. Keep-as-is accepts absolute paths and conflicts with
  ticket 32.
- Q22 (ready). `TerminalDialogProvider::select` returns index 0 when stdin is
  not a terminal (`src/dialog/terminal.rs`). `NotInteractive` comes only from
  `pick_template`. [P] Fail with a typed prompt error when no authored
  default exists. Ticket 33 decides the threading.

### Gaps that stay open

- Q12 needs a schema-load measurement.
- Q9 needs a prototype that shows whether a typed render-input record works
  with includes and imports. No one built it.

## 10. Stress test of the proposed answer

The numbers come from a throwaway probe with `minijinja` 3.0.1. I deleted the
probe after the run. Each test used a typed `Object` wrapper with a `render`
method and a `custom_cmp` method. [V]

### Operators and filters on a wrapper

- `wrapper == "text"` and `"text" == wrapper` both give false. No error.
- `wrapper < "text"` gives false. A wrapper of one type against a wrapper of
  another type also gives false. `custom_cmp` runs only for two wrappers of
  one type. `minijinja` has no hook to change an operator.
- `{% if wrapper %}` gives false unless the type overrides `is_true`.
- `wrapper | length` gives 0 with no error.
- A filter that takes `&str` fails with "value is not a string". The `date_*`
  filters, `weekday`, `timestamp`, and the `is_*` date tests all take `&str`.
- `upper`, `string`, `~`, and `default` work through `render`.
- `sort`, `unique`, and `in` work for two wrappers of one type.
- `noyalib::to_string` writes `{}` for a wrapper, and `- {}` inside a list.
  The `to_yaml` filter would lose every typed value silently.

### Lazy errors

- `{{ poison() }}` prints the marker `<invalid value: ...>`. No error.
- `{% if poison() %}` takes the false branch. No error.
- `poison() | length` and `{% for %}` over it fail, with a generic message
  that does not name the cause.

### Cost

- Building an `Environment` with 60 functions and debug mode costs about
  19 us.
- An `include` inside a 1,000-pass loop calls the loader once. One render
  with 1,000 includes takes about 0.45 ms.
- `DurationValue` displays through a `jiff` printer, not as ISO 8601.
  `date.now()` and the other generators return formatted strings.
