# Spec: Traces architectural redesign

Status: ready-for-agent

Source: the Wayfinder in `map.md` and the review in `research/final-review/`.
Baseline: `HEAD` `d593d3f0`. This spec collapses 39 decision tickets into one
buildable plan. Each decision lives in its ticket. This spec names the
decision and the ticket, and it does not restate the evidence.

## Problem Statement

Traces users query, validate and render notes from one workspace. They hit
five kinds of failure today.

- A closed pipe crashes the CLI. `traces table` piped into `head -c 1` exits
  134 with a panic message on a 3,001-note vault.
- Two reads of the same input give different answers. The index, the query
  engine, the schema checker and the template engine each interpret a field
  value on their own. A date can sort one way and filter another.
- A stale or damaged cache gives wrong results or a hard failure. A
  same-size edit with a restored mtime stays invisible to the index.
- Nothing can host the tool for an editor or an agent. Each command rebuilds
  its own world, with no shared generation, no live buffers and no safe
  recovery after an interrupted refresh.
- Maintainers cannot change one layer without touching five. Module rules are
  implicit, the public surface is wide, and one crate holds everything.

Users see this as unreliable output, surprising exit codes and slow cold
starts. Maintainers see it as a codebase where each fix risks a new conflict.

## Solution

Rebuild Traces around one set of contracts. Each contract has one owner, one
error behavior and one compatibility promise.

A user runs the same commands and gets the same payloads, with these changes.
Every read sees one coherent generation of schema, index, config and time.
Field, note, query and template code share one runtime value type, so the same
input gives the same answer everywhere. A damaged or stale cache repairs itself
quietly or falls back to a fresh parse with one notice. Diagnostics carry
stable codes and locations. A new `traces check` command validates notes,
schemas and templates with the same report format.

Inside, the code splits into three crates with a narrow public API. A cold
`WorkspaceHost` composes the layers and owns trust, admission, generations and
recovery. The CLI only parses arguments, calls the host and prints results.
The build lands as one thin vertical slice first, then widens, then splits the
CLI crate last.

## User Stories

1. As a user piping output to `head`, I want a closed pipe to end the command
   quietly, so that I never see a panic.
2. As a user, I want `table`, `list` and `task` to keep their current output
   shapes, so that my scripts keep working.
3. As a user, I want exit codes 0, 1, 2 and 130 to keep their meaning, so that
   my automation keeps working.
4. As a user, I want `traces trust` in a directory with no config to exit 1,
   so that a missing config is not mistaken for success.
5. As a user, I want a read that bypasses an unusable cache to give a complete
   fresh result with exit 0 and one stderr notice, so that a cache fault never
   blocks me. A quiet repair stays silent.
6. As a user, I want an explicit `traces index` that cannot persist to fail
   with exit 1, so that I know the store was not written.
7. As a user, I want an older binary to replace a newer store after one
   notice, so that a downgrade stays usable.
8. As a user, I want a read never to write a store from a newer epoch, so that
   a stale binary cannot damage newer data.
9. As a user, I want a same-size edit with a restored mtime to show up in
   query results on Unix, so that the index equals a fresh parse.
10. As a user, I want `traces index --verify` to check every file by content,
    so that I can close the Windows detection gap by hand.
11. As a user, I want a cold query on a large vault to finish in a stated
    time, so that I can rely on it in a prompt or a hook.
12. As a user, I want one request to see one generation of config, schema,
    index and time, so that a result never mixes two states.
13. As a user, I want a changed config to take effect on the next request
    after I trust it, so that an edit never half applies.
14. As a user, I want an untrusted or stale config to fail with the trust
    action named, so that I know how to fix it.
15. As a user, I want a config that appears in a nearer directory to produce
    one notice and no silent re-root, so that results stay predictable.
16. As a user, I want a broken schema to fail checks and class queries with a
    clear code and location, so that I can fix it fast.
17. As a user, I want queries that name no class to run when a schema is
    broken, so that one bad file does not stop all work.
18. As a user, I want a schema to describe fields, classes, inheritance and
    bindings, so that notes get their class from tags or paths as well as
    frontmatter.
19. As a user, I want a later binding inclusion to restore a path an earlier
    rule excluded, and a tag match to survive a path exclusion, so that rules
    read in file order.
20. As a user, I want an unknown explicit class to be reported as data, so
    that I can see which note names a missing class.
21. As a user, I want conflicting class declarations to produce one
    `schema.class.conflict` diagnostic for each note and class set, so that I
    see the cause once.
22. As a user, I want select options with equal link targets to stay valid and
    warn once with `schema.select.duplicate`, so that I find the duplicate
    without losing data.
23. As a user, I want a select option written as a wikilink and as a Markdown
    link to the same note to compare equal, so that link syntax does not
    matter.
24. As a user, I want a global schema to act as the lowest-precedence layer,
    so that I can set defaults for every note.
25. As a user, I want a field `description` to appear as a hint in violations,
    so that an agent can correct its input.
26. As a user, I want dates, datetimes and periods to keep their kind through
    filter, sort, display and `to_yaml`, so that values do not silently change
    type.
27. As a user, I want sorts across mixed date kinds to follow one total order,
    so that a sort never panics or reorders at random.
28. As a user, I want a coarse date literal such as a month to match every
    date inside it, so that month filters behave as I expect.
29. As a user, I want `filename_date` to read a date prefix from the file
    name by default, so that dated files sort without extra config.
30. As a user, I want a custom week start to be Monday or Sunday, so that week
    numbers are well defined.
31. As a user, I want one request to use one clock and zone reading, so that
    "today" never changes mid-query.
32. As a user, I want a template to render against one generation and one
    frame, so that its queries agree with each other.
33. As a user, I want a template that includes another template to see the
    same schema generation, so that an edit during a render never mixes
    states.
34. As a user, I want `traces check` to validate notes and report diagnostics
    in text or JSON, so that I can gate commits and CI.
35. As a user, I want `traces check --schema [path...]` to load schemas and
    report their diagnostics, so that I can lint schemas.
36. As a user, I want `traces check --template [path...]` to compile and
    dry-render templates without writing, so that I can lint templates.
37. As a user, I want an unanswered prompt in a check to appear as a
    diagnostic, so that a check never hangs on input.
38. As a user, I want an unattended run to use authored defaults and fail on a
    missing answer, so that scripts never block on a terminal.
39. As a user, I want a template write to plan its final path once, after the
    collision prompt, so that preview and write agree.
40. As a user, I want a template write to be all or nothing, so that a failure
    leaves no partial file.
41. As an editor user, I want edits in open buffers to appear in query results
    before I save, so that results match what I see.
42. As an editor user, I want a position query on a changed buffer to wait
    briefly and then say it is stale, so that I never get an answer for the
    wrong text.
43. As an editor user, I want recovery after a restart to meet a stated time,
    so that the editor never feels frozen.
44. As an agent author, I want every failure to carry a stable code, a message
    and a location, so that an agent can act on it.
45. As an agent author, I want multi-note writes to stay unavailable until
    recovery is proved, so that an interrupted edit never half applies.
46. As a maintainer, I want one crate for the core and one for the CLI, so
    that the public boundary is checked by the compiler.
47. As a maintainer, I want a public-API budget enforced in CI, so that the
    surface cannot grow by accident.
48. As a maintainer, I want an import rule check for each layer, so that a
    forbidden edge fails the build.
49. As a maintainer, I want no ambient clock, environment or cwd reads outside
    named adapters, so that tests control every input.
50. As a maintainer, I want `StdoutWriter` in the CLI crate, so that output
    errors map to one exit path.
51. As a maintainer, I want one release check that rejects a version that is
    not newer than the last tag, so that a release never repeats a version.
52. As a release manager, I want the install line for each tag to work, so
    that users can install what the notes advertise.
53. As a maintainer, I want diagnostics to be data that the host renders, so
    that CLI, LSP and MCP show the same finding.
54. As a maintainer, I want every ADR change recorded as a proposed ADR, so
    that I decide each one by hand.
55. As a contributor, I want one BDD suite that drives the binary, so that
    behavior has one place to be specified.
56. As a user, I want the parser to read inline datetimes, treat NaN as null
    and treat a naive datetime as civil, so that real vault values load. These
    are three named exceptions to the frozen parser rules.

## Implementation Decisions

Each item names the ticket that holds the evidence. Frozen items keep their
behavior unless a named exception says otherwise.

### Compatibility envelope (ticket 16)

- Frozen: output shapes for `list`, `table` and `task`, exit codes 0, 1, 2 and
  130, stdout carries payload only, stderr carries diagnostics.
- Named exceptions: flat and grouped `task` output use the new depth rule
  (ticket 29). Depth counts active preceding ancestors in the same list or
  group, and orphans start at zero.
  `traces trust` with no config exits 1. A read on a held
  cache exits 0 after a complete fresh parse. Exit 2 stays for invalid
  invocation and, on the new `check` paths, invalid config or a broken schema.
  Every other existing config and trust failure keeps exit 1.
- Parser exceptions: inline datetimes parse, NaN becomes null, a naive
  datetime is civil. A gate counts the affected values in a real vault.
- Index equivalence: results equal a fresh parse of one validated source
  snapshot. A changed file is detected by size, mtime and, on Unix, inode
  change time, outside the racy window. `traces index --verify` checks the
  rest.
- Free: `index.redb` layout, refresh strategy and glossary text. Migratable:
  the schema format. No release exists yet, so no user migration applies.
  The change table still lists every observable change. A change that the
  table omits is a regression. See the compatibility ledger below.

### Compatibility ledger (ticket 36)

Each row is an observable change. Ticket 16 treats a change absent from this
table as a regression. The feature column is a routing hint, not proof of
coverage. A row marked `check` needs a repository check, not a scenario.

The rows below are the changes that cross
tickets. Each of these tickets owns more rows in its own change table, and those
rows are part of this ledger: 18 (Deliberate behavior changes), 21 (Deliberate
behavior changes), 22 (Change-table rows for the spec), 23 (Change table), 28
(Change table), 29 (Change-table rows), 32 (Change table) and the rows named in
tickets 20, 25, 30, 31, 34, 36 and 39. A ticket that adds a change adds its row
to its ticket table.

Add a repository check with the first build slice. For each CLI behavior row,
including ticket-local rows, record the feature file path and scenario name.
For each other row, name the verification check. Mark a row with no verified
reference as unmapped. The gate fails on unmapped or unresolved references.

| Change | Tier | Ticket | Owner | Feature |
| --- | --- | --- | --- | --- |
| `traces trust` with no config exits 1 | Frozen exception | 22, 16 | host, config | trust |
| A held-cache read exits 0 after a complete fresh parse | Frozen exception | 25, 16 | index | index |
| A closed pipe ends output quietly and no longer exits 134 | Defect fix | 33, 34, 36 | CLI | process |
| Inline datetimes parse, NaN becomes null, a naive datetime is civil | Frozen exception | 19, 30 | note | note, temporal |
| Frontmatter and inline links of every type become `Link` values | Migratable | 18 | note | note |
| A same-size edit with a restored mtime shows up on Unix | Frozen (index equivalence) | 25 | index | index |
| The Windows detection gap stays open until `traces index --verify` runs | Recorded gap | 25 | index | index |
| Flat and grouped `task` output use the new depth rule | Frozen exception | 29 | query | query |
| Duplicate select links warn with `schema.select.duplicate` | Addition | 20, 37 | schema | schema |
| A broken schema fails class queries, and `check` exits 2 | Frozen exception on `check` | 20, 34 | schema, CLI | schema |
| `traces check` gains `--schema` and `--template` | Addition | 34 | CLI | schema, template |
| `traces check --note` adds advisory outline checks when the schema defines an outline | Addition | 34, 38 | CLI, schema | schema |
| Diagnostics carry stable codes and locations | Migratable | 34 | diag | process |
| Root-only trust grants and `MissingBaseline` go | Frozen exception (trust gate) | 22 | config | trust |
| `traces index` prints a replacement notice, then the failure on error | Migratable (asserted wording) | 25, 34 | index | index |
| Week start and `filename_date` follow the new defaults | Migratable | 30 | temporal | temporal |
| Each removed `pub` item and renamed module gets a row | Free surface, inventory row | 35 | all | check |
| The first release tag ends pre-release | Release boundary | 39 | release | check |
| A fingerprint change adds a row | Release boundary | 39 | index | check |

### Layering and crates (tickets 33, 35, 36)

- Three crates: a core crate, a CLI crate and a test-support crate.
- The CLI imports only the public core API. An `internals` feature stays off in
  the CLI.
- Domain modules do not import `config`. The host projects config into explicit
  inputs for the parser, the index policy and template settings.
- Only named adapters touch the OS: the host, the dialogs, the path I/O types,
  the redb index file, the select-file reader, the template I/O seam and the
  config state-home adapter.
- `schema` depends on the foundation and vocabulary layers only. The plain
  hierarchy type lives in the vocabulary layer. The host builds it. `schema`
  and `query` read it.
- `diag` stores a path locator as an owned canonical string.
- Crates live in a flat `crates/` directory. The test-support crate is a fixture
  leaf. Two snapshots, one for core and one for `internals`, cap the public
  list. Core denies `unreachable_pub`. A `ChangeSource` port keeps the watcher
  in the host crate. Core has no runtime feature. Add the `mise`, `hk`, CI and
  mutation changes that ticket 35 lists.
- Build order: baselines, then note and schema contracts, then index and query
  contracts, then one vertical slice through the host and one command, then
  the other commands, then release tasks, then the CLI split. The CLI split
  comes last. LSP and MCP delivery stay out of this build.

### Workspace host and admission (tickets 21, 22, 33)

- `WorkspaceHost` starts no thread and no watcher. The cold CLI builds one per
  process. This build adds the synchronous host core, overlay derivation,
  `ProofGate` and a no-op change source. Test overlay changes with a fake
  change source. Prepare a `HostRuntime` shell and a restart recovery harness.
- The later LSP host owns the watcher and workers. One owner serializes buffer
  changes and base publication. The first LSP release serves one root.
- The host publishes one admission record. It holds the config epoch, base
  id, schema state and epoch-stable temporal inputs. A request pins that
  record. It builds one frame with a fresh clock sample. Nested operations
  reuse the request frame.
- A request re-admits against local trust and content. `Current` keeps the
  record. `Changed` builds a new epoch, and the request waits for it. An error
  gives `NotAdmitted` with a typed cause. A trust failure names the action.
- Use one monotonic `request_budget` from receipt, before queueing. Each
  wait uses the smaller of its phase budget and the time left. A wake or retry
  never resets a budget. This deadline does not interrupt execution.
  - Queue: allow up to 8 running requests and 64 waiting requests. A full
    queue gives `Busy` at once. A queue timeout also gives `Busy`.
  - Admission: wait for an eligible record. Epoch wait and pin wait share
    one `admit_wait` budget. Expiry gives `Busy`. Keep the queue, epoch and
    pin causes distinct. A trust failure gives `NotAdmitted`.
  - Selection and pin: a position request selects its exact session and
    version before queueing. Pin only when eligibility holds at pin time.
    Selection waits at most the smaller of 250 ms and the time left on the
    request deadline, and a wake allocates no new budget. Selection expiry,
    a superseded target, a close or an edit all give `Stale`. Pin pressure
    uses the shared admission budget. Queue, epoch and pin wait expiry give
    `Busy`.
  - A non-position request skips the version selection. It pins the eligible
    current record.
  - Execution: a request never changes its pin. Do not revoke a pin to free
    capacity. The 2 s disk freshness flag starts no wait.
- Keep at most three generations and two old pins. At the cap, publication
  waits and coalesces. It never revokes a pin. A lazy result set inside
  a request holds its generation until it drops, and the cap counts it. No
  lazy set leaves a request.
- The host API returns materialized values only. `render` and `write` stay
  internal. The host exposes the checked operation.
- The host samples the global config stamp in the same admission step as the
  local config. The CLI forwards raw source only.
- A random `HostSessionId` marks outward results. The core stays synchronous.
  The later LSP runtime runs one message loop, one parse worker and one
  persist worker.

### Config and trust (ticket 22)

- `ConfigService` is the only writer. Three trust states remain: Untrusted,
  Stale and Trusted. Root-only grants and `MissingBaseline` go.
- `admit` re-verifies trust and content with no stat shortcut and returns
  current, changed or an error.
- A nearer config that appears later is a different workspace. The host
  reports one notice and does not re-root.
- `traces init` trusts the new workspace only if this run created `.traces/`
  with an atomic `create_dir` and wrote each file in it, and this run created
  the template directory or found it empty. Otherwise it leaves the workspace
  untrusted, prints the `traces trust` command to stderr and exits 0.

### Note model and parser (ticket 23)

- Target: add a `NoteDoc` type. It holds footnotes and callouts as flat
  ranges and a line index that is never persisted. The note facts hold status
  symbols. Store no slug. Derive it from the heading text, with `-1`, `-2` for
  duplicates. The footprint stays a gate. The current code has no `NoteDoc`.
- Frontmatter precedence stays as today. The parser accepts the three
  exceptions in the compatibility section.
- A task stores its status symbol and its status kind, and not its name. An
  unknown symbol keeps its symbol and resolves as an incomplete `Todo`. The
  parser keeps the status map to decide the kind and `fully_complete`. The
  `task` output prints the original symbol. The current parser already does
  this, and a unit test pins it (`src/note/parser/task.rs`). A BDD scenario
  must pin it before the rebuild.

### Value model and relations (tickets 18, 19, 29, 31)

- Two owned value types exist. `field::FieldValue` serves notes, queries and
  templates. A schema-local literal type serves schema options and values files.
  They share only the root `Link`. `FieldValue` covers text, `Int`, `Float`,
  bool, null, list, object, link, date, civil datetime, instant datetime, period
  and duration. A date carries a precision. A period is a date with coarse
  precision.
- A relation module owns equality, ordering and membership. The brackets are
  numeric (`Int`, `Float`), temporal (`Date`, `DateTime`, `CalendarPeriod`),
  duration, string, bool, link, list, object and null. Across brackets `==` is
  false, `!=` is true, and `<`, `<=`, `>` and `>=` do not match. `Null` never
  matches a relational operator. `null == null` is true, and a missing field
  equals `null`. `Int` and
  `Float` compare exactly. A `Date` and a civil `DateTime` compare at civil
  midnight.
- Sort, top-k and `unique` use a total sort key with the class order civil,
  then instant, then period.
- `==` checks exact date and precision. `in`, `not in` and `member_of` test
  membership of a point in a coarse period. `<`, `<=`, `>` and `>=` across
  different precisions compare span bounds. Two values of equal precision
  compare exactly.
- Link kinds (wikilink, Markdown link, embed) parse through one root parser. A
  select option compares by folded target plus subpath.
- Templates receive typed wrappers. `to_yaml` preserves kind, and direct
  interpolation is display only.

### Temporal frame (tickets 21, 30)

- One frame for each request holds `now`, the week rule and a lazily read
  zone. A standalone operation samples a frame. A hosted or nested call
  receives the admission frame.
- The frame memoizes the system zone on first use. A zone failure is pinned for
  the request.
- A week start must be Monday or Sunday when no minimum-days value exists.
  `filename_date` defaults to `prefix`.
- **Natural-language dates (ticket 30).** One closed English grammar anchors to
  the frame's today. It reads relative offsets and `this`, `next` and `last`
  with week, month, quarter and year. Query and template code call the same
  grammar.
- Keywords become calls. `today()` and `now()` take no argument. Edges compose,
  as in `eom(today())` and `sow(today())`.
- `in`, `not in` and `member_of(point, period)` test a date against a period.
  A period is a half-open calendar span derived on demand.
- **Periodic filenames (tickets 21, 30).** A filename pattern uses `strftime`
  when it has a percent sign. Otherwise it uses a Moment subset. Day, month,
  ISO week and quarter prefixes work. A bare year is opt-in.
- Three extraction modes exist: `off`, `basename` and `prefix`. The default is
  `prefix`. A separate extractor reads filename periods. The frozen note lexer
  does not change.
- `file.date` replaces `file.day`. A missing date is null. Creation time never
  falls back to modification time. The change gets a ticket 16 row.
- A naive datetime is civil. An offset datetime is an instant. Inline
  datetimes parse. The cache stores no machine zone.

### Schema (tickets 20, 37, 38)

- A schema bundle loads once for each workspace epoch. A broken bundle fails
  checks and class queries. Schema-free queries run.
- A new admission step publishes a schema generation. An older success never
  replaces a newer failure, and recovery after a correction publishes again.
- Bindings use `[binding]` rules with last-match-wins, so a later inclusion
  restores a path. A tag match survives a path exclusion. An unknown explicit
  class is data. Forward and reverse binding compare the unreduced class set in
  both directions. Conflict checks first reduce the set to its most-derived
  members, so an ancestor never conflicts with its descendant.
- Class conflicts give `schema.class.conflict`. Duplicate select links give
  `schema.select.duplicate` as a warning. The first entry wins and the entry
  carries an `ambiguous` flag. Surface rules cover CLI, LSP, MCP and JSON.
- The global schema is the lowest-precedence layer. A field `description`
  becomes a hint. The field check runs when any layer resolves.
- Hierarchy checks handle self-loops, separate cycles and non-members in
  declaration order. A cycle reports in a stable order.
- Select entries keep value, label and extra metadata. Validation and render
  read one generation, so they agree on an entry.
- Schemas support an advisory outline check for body sections (ticket 38). It
  matches heading display names. It supports an occurrence minimum, an optional
  maximum, an optional order list and optional nesting. It does not read
  section contents and never gates a write. TOML shape and composition stay
  open for the ticket that builds it. The `--note` check runs this outline
  pass after the frontmatter pass, over one schema resolution.

### Index and freshness (tickets 24 to 28, 32)

- The store has an identity: engine, canonical root, format epoch, extractor
  and policy. Any identity change rebuilds. A higher epoch is a read miss.
- Detect change by size, mtime and, on Unix, inode change time. The racy rule
  stores a `racy` bit in each file row. It sets the bit when
  `mtime >= scan_start - 2 s` on the wall clock. A future mtime stays racy. A
  racy file reads its bytes.
- Freshness has two tiers. A background walk checks sources. A typed `Stale`
  flag appears when the last full validation is older than 2 seconds. A scoped
  check never resets that age. A full walk also runs on watcher overflow,
  watcher failure or an unknown change, at most once for each bound. A query
  serves its pinned view with the flag until the walk ends. The bound applies
  only to paths without an open buffer. Commit and proof steps run a full check.
- A successful automatic repair is silent. If repair fails or writer admission
  is not available, parse fresh and print one cache notice to stderr. Return the
  full fresh result with exit 0 if the parse and the command succeed. Explicit
  `traces index` fails when it cannot persist.
- A write transaction compares the base identity, revision and policy
  fingerprint before it replaces any row. It replaces facets, task copies,
  keys, link edges, notices, meta and the store revision in one transaction. A
  mismatch replans or rebuilds. A missing or corrupt required facet voids the
  whole cached result.
- A read transaction lives for one cold query or one refresh plan. A published
  generation holds none.
- Every installed base and every overlay change gets a host-local
  `generation_id`. Memo keys and pins use it. Results report the base pair as
  provenance.
- A position query follows the selection phase above. A non-position
  query uses the last published view.
- No timer wakes a pending proof. Admission schedules one proof scan in
  the background and combines duplicate scans. The saved snapshot stays
  readable until the owner installs the verified base and removes it in one
  atomic step. Failed scans leave the snapshot in place.
- Ordinary reads never wait for proof. They use the pinned published view.
  The `ProofGate` capability serves future operations that need a proven
  base. A caller names its latency bound. `ProofGate` returns proven, `Busy`
  after the bound, or a typed proof failure. The caller owns its failure
  action. The build phase enables each consumer behind a measured gate. No
  operation reports success from an unproven snapshot.
- No replay journal now. `Immediate` is the robustness candidate for the
  durability default. Ticket 27 found that acknowledged `None` rows vanished
  on reopen after `ENOSPC` on the tested stack, so robustness rules out
  treating `None` acknowledgment as durable. Ticket 36 adopts no journal now.
  The adapter benchmark and restart recovery comparison report costs for both
  modes. A human decision sets the default from that evidence.

- The LSP effort sets two restart targets: first correct response and full
  index recovery. Base both on editor needs on a representative vault.
  Compare validated reopen and rebuild. Consider replay only if both paths
  miss a target and replay meets it.

### Query core (ticket 29)

- One query plan covers sources and filters. A plan has one source and filter
  representation. Plan errors surface before reads.
- Class axes stay frontmatter-only in the index. Binding by tag and path
  expands at query time.
- Memo keys are `(plan, frame, generation_id)`.
- **Grouping (ticket 29).** A grouped result is a distinct terminal step. It
  runs after filter, sort and limit. Each group has a typed key and an
  ordinary row set. A row that holds a list fans out to one group for each
  distinct element. Null groups come first in both directions.
- `--group-by FIELD` exists on `list`, `table` and `task`. A leading `-` sorts
  descending. Each group prints a level-two heading. An empty key prints
  `(none)`. `task --table` repeats its header for each group.
- `--count` with `--group-by` prints `n`, a tab and the key for each group.
  Without `--group-by`, `--count` prints a bare number. That shape stays
  frozen. `--count` is new on `list` and `table`.
- Group keys print with escapes for tabs, line breaks, bidi controls and
  backslashes. A property test checks heading output with `pulldown-cmark`.
- A template group has the shape `{key, rows}`. A group has `len`, `row_count`
  and `entry_count`.
- A task whose parent is absent starts at display depth zero. This corrects
  an old depth defect and gets a ticket 16 row.

### Template engine (tickets 31, 37)

- The template service stays free of `note`. An app-layer use case checks the
  rendered note between render and write.
- `RenderInputs` carry the frame, the dialog provider and an entropy source.
  Settings stay outside the record as shared handles. Tests seed the entropy.
- A write plans its final path once, after the collision prompt. Preview,
  dry run and write all read that plan.
- A hidden lazy error fails the render. A non-empty error sink gives the first
  typed cause, even when the template hid the error.
- An active render keeps its metadata, including includes. The next render
  uses the new generation. The checker accepts its own snapshot value and
  rejects any other.

### Diagnostics and exits (tickets 20, 34)

- Libraries return diagnostics as data with a stable code and a location. The
  host renders them. The CLI keeps `miette`, stderr and the exit mapping.
- `traces check` has three flags: `--note [path...]`, `--schema [path...]`
  and `--template [path...]`. With no path a flag covers every file of its
  kind. Bare paths without a flag check notes only, as today. All forms use
  one envelope, one JSON report and one exit mapping.
- `--note` checks frontmatter against the resolved fields. It then checks the
  body outline when the resolved schema defines outline entries. A note with
  no outline entries triggers no body parse. Confirmed severity rule: a
  reject-severity field violation exits 1. An outline warning alone exits 0.
- `traces check` also takes `--staged` and `--before` with `--after`. Each
  side carries a path and content. This is the `check_note(before, after)`
  contract of ticket 20. Git stays optional.
- `--template` compiles the template (syntax only) and then dry-renders it
  with the unattended dialog. An unanswered prompt gives
  `template.check.prompt_unanswered`. The dry run uses the no-write mode.
- A stale position query maps to the LSP `ContentModified` response.
- `traces index` prints its replacement notice to stderr before it replaces a
  store. The notice cannot be withdrawn. If replacement fails, it then prints
  the failure, prints no success line and exits 1.
- `StdoutWriter` lives in the CLI crate. A closed pipe ends output quietly.

### Paths and capabilities (ticket 32)

- A path type carries its confinement. Raw paths need an absolute form. A
  `.traces` link inside the root stays valid. The canonical root scopes a store.
  A scan excludes the metadata directory by filesystem identity. Rebuilding
  derived state never deletes a user file. The platform family does not.
- Path bindings do not apply when no path exists (stdin and dry run).
- A comparison key folds names by NFC and lowercase. An exact spelling wins.
  A unique fold match rewrites a query folder or `--from` literal at planning
  time. Link resolution prefers an exact spelling and then a fold match. The
  extractor fingerprint lists the fold dependency.
- Scan admission fixes a live defect. After `.traces` becomes `.Traces`, the
  scan indexes the metadata directory. The scan excludes the admitted
  metadata directory by identity before it enters. The `.traces` name check
  ignores case. Other ignored directories keep exact case.
- Stores and journals hold slash-separated UTF-8 paths. The format epoch bumps
  once for this change.

### Release (ticket 39)

- One version key. `release:check` rejects a version that is not newer than
  the newest tag that matches `^v[0-9]+\.[0-9]+\.[0-9]+$`, a shallow clone, a
  missing history, a newest tag outside the history of `HEAD`, a dirty tree
  and a stale lock (`cargo metadata --locked`). No release tag is allowed once.
  The install smoke test installs with `--locked` in a clean directory and runs
  `traces --version`.
- `release:tag` runs the check, creates an annotated tag with `git-cliff`
  notes and prints the push command. It never pushes.
- Bump rule: a minor bump when the change table gains a row or the format
  epoch changes, and a patch bump otherwise.
- Each tag advertises the install line it supports. Before the split the
  package is `traces`. After it, the CLI package is `traces-cli`.
- Add a `README` and a `LICENSE` file so `cargo package` passes.

### ADRs

- Draft as `proposed`: store identity and freshness, value model and
  relations, temporal frame, path capability, workspace host, diagnostics,
  crate topology and unattended prompts.
- Add update pointers to ADRs 0001 to 0008. Replace 0009. Supersede 0010 in
  part. Do not accept any ADR.

| Record | Action | Source tickets |
| --- | --- | --- |
| 0001 Minijinja lazy interactive functions | Update pointer | 21, 31 |
| 0002 Config trust and tracking | Update pointer | 22, 32 |
| 0003 Index-based dialog selection | New ADR, unattended prompts, and pointer | 21, 33 |
| 0004 CLI error presentation | New ADR, diagnostics, and pointer | 34 |
| 0005 redb index and QueryOps | Update pointer | 24, 29 |
| 0006 File class schemas | New ADR, class data and global layer, and pointer | 20 |
| 0007 Field inheritance resolution | Update pointer | 20 |
| 0008 Query source selection | Update pointer | 29 |
| 0009 Index refresh, proposed | Replace with the store identity ADR | 25, 32 |
| 0010 Filter date literals, proposed | Supersede in part | 19, 29 |
| New: value model and relations | Draft | 18, 19 |
| New: temporal frame and dialects | Draft | 21, 30 |
| New: path capability | Draft | 32 |
| New: workspace host | Draft | 33 |
| New: crate topology | Draft | 35 |

Ticket 39 needs no ADR. The "Index Fingerprint" glossary entry in
`src/index/GLOSSARY.md` is stale. Glossary edits wait for the cutover.

## Testing Decisions

- **Seam.** One acceptance seam for CLI behavior: Gherkin scenarios that spawn
  the shipped `traces` binary, in the existing BDD suite. Unit tests stay in the
  source files. Integration tests use the public host API. Host behavior reaches
  the suite through CLI commands first. A stdio driver joins the same suite when
  LSP or MCP work starts. No second acceptance seam is planned.
- **What a good test is.** It asserts external behavior only: stdout payload,
  stderr diagnostics, exit code and files on disk. It never asserts a private
  type, a module layout or a call count.
- **Isolation.** Each scenario gets its own vault, config and clock. Inject
  the clock and zone through the frame. Seed entropy. Use a deterministic
  schedule for reload and recovery cases.
- **Scenario list.** Cover each of these cases:
  - admission order (older success after newer failure, recovery after
    correction)
  - binding order and unknown classes
  - select links and duplicates
  - template render during publication
  - cycle order
  - date sort, filter and `to_yaml`
  - restored mtime, damaged cache, newer epoch and repeated recovery
  - closed pipe
  - exit-code exceptions
  - `check` for notes, schemas and templates
- **Existing tests.** The suite under the BDD directory already covers
  config, index, note, query, schema, template, temporal, tracking and trust.
  The e2e index test for a same-size edit with a restored mtime is the model
  for freshness cases. Extend these files and do not add a new harness.
- **Layers.** Gates own static rules. Property tests own laws such as
  ordering, grouping and folding. BDD owns stdout, diagnostic codes, exit
  status and project files. E2E owns process mechanics such as the closed
  pipe and signals. Integration owns in-process composition and fault
  injection. Unit tests cover the rest.
- **Benchmarks.** Record Criterion baselines and flamegraph profiles before
  the first change. Each performance-sensitive slice adds a bench with a doc
  contract. Compare against the baseline before the CLI split. Use
  `mise run bench --flamegraph`.
- **Verus.** Pure core code uses inline `verus!` blocks with specifications
  and proofs. A plain build erases the proof code.
- A `mise` task and a CI job run `cargo verus focus`. No proof may use
  `assume`, `admit` or `external_body` without a recorded reason.
- Verus candidates: lexical path confinement, comparator total order, period
  containment, last-match-wins, topological order with a cycle witness, and
  bounded queue counters.
- Verus cannot check serde, I/O, `redb`, `minijinja` or `pulldown-cmark`.
  Those stay outside the verified core. A proof change gets a benchmark check.
- **Boundary checks, not scenarios.** Import rules, the public-API budget and
  the install smoke test run as repository checks, not Gherkin.
- **Gates.** Each gate in the Further Notes table is a measurement or a fault
  test with an owner and a pass condition. A gate that has no value yet needs
  a first measurement before work that depends on it starts.

## Out of Scope

- LSP and MCP delivery. The host must support them. This build ships neither.
- Replay journal for index recovery. Ticket 36 adopts none now.
- Output formats beyond today's (`--format json|csv`), except the `check`
  report.
- Gating writes on the body outline. The outline check stays advisory.
- Agent workflows around the check: validated write commands, sessions with a
  gated merge, `traces merge` and `promote`, generated `AGENTS.md` snippets
  and the check watermark store. The `check_note` contract stays in scope.
- MCP edit tools and their guards. They wait for an MCP host.
- Live-editor wiring: watcher event delivery, debounce, midnight refresh,
  diagnostics coalescing, URI and UTF-16 mapping, and proof-scan scheduling.
  The host core, overlay derivation, `ProofGate` type and a no-op change
  source stay in scope as tested library code.
- Registry release of the crate. The name `traces` belongs to another project.
- `cargo-semver-checks`. Defer until a first external dependent exists.
- Accepting any ADR, and edits to glossary text before the cutover.
- Tactical defects in `findings-ledger.md`, such as the cycle order comment,
  unless a slice touches the same code.

## Further Notes

### Gates

Each gate has an owner, a prerequisite, a fixture, a pass condition and a
failure action. A missing value needs a first measurement before dependent
work starts. A ticket must not invent a threshold.

| Gate | Owner | Prerequisite | Fixture | Pass | Failure action |
| --- | --- | --- | --- | --- | --- |
| Adapter benchmark through store close | index | real adapter | one vault, `None` and `Immediate` | median, p95, memory and parity. Budget missing | revisit the default |
| LSP restart recovery harness | host | store adapter and host core | representative vault, interrupted refresh, both durability modes | times for first correct response and full recovery, fresh-parse parity, no unsaved buffers in index | keep replay deferred |
| MCP file-operation recovery | host | recovery policy | multi-note write | recovers | keep multi-note writes off |
| Link consistency | index | release build | edits, deletions, renames and additions that change resolution | incremental result equals a full rebuild | fix before the CLI split |
| Closed pipe, cache repair, restored mtime | CLI, index | release build | 3,001-note vault, 156 KB output, writer contention and injected replacement failure | no pipe panic. Silent repair on success. One cache notice on read bypass or failed repair. Explicit replacement failure prints the notice then the error, omits the success line and exits 1 | fix before the CLI split |
| Collation size and CLI split boundary | CLI | release builds before and after split | ICU and simpler comparator | compare size, sort cost and output. See issues 13, 51 and 50 | keep ICU unless evidence supports a change and frozen output stays intact or the maintainer approves an exception |
| Template parity and descendant storage | template, schema | generation-parity work | shallow, deep and dense | run hierarchy benchmarks and parity tests. See issue 37 | keep direct edges unless evidence supports a change |
| Request wait budgets | host | admission record and monotonic clock | representative vault plus a fake-clock schedule for queue, epoch, pin and position waits | name both values. Verify no wait resets, correct `Busy` cause or `Stale`, no stale admission and no repin | adjust the wait policy before the first working slice |
| Cold-cache walk cost | index | racy rule | 50,000 files | wall time reported. Rust walk baseline 912 ms cold, 111 to 117 ms warm | revisit two-tier freshness |
| Parser exception count | note | real vault | the maintainer vault | count of affected values reported | reclassify the exception |
| Template helper dry-run test | template | `check --template` | each file and dialog helper | no file write in `DryRun` | fix the helper |
| Lazy set escape | host | host API | each host operation | no operation returns a lazy set | change the API |
| Generation id parity | index, query | `generation_id` | two fallback snapshots | distinct ids | add a base-install counter |

### Barriers

- Set `request_budget` and `admit_wait` before the first working slice.
  Measure wait latency apart from restart time. The harness uses the approved
  500/250 ms profile. A human decision sets the production values from the
  release-mode measurement.
- Pin the missing-config `traces trust` behavior before it changes. Keep the
  approved exit 1 unless evidence of script dependence leads to a new decision.
- The durability default is open. The store-close benchmark and restart
  recovery comparison produce the evidence. `Immediate` is the robustness
  candidate and `None` keeps latency low. A human decision picks one.
- Pass the closed-pipe, link-consistency, cache-repair and restored-mtime
  gates on a release build before the CLI split.
- Recheck the schema boundary, class graph and data structures before final
  specification sign-off.
- MCP reads use the LSP recovery policy.
- Keep multi-note MCP edits, moves and deletes unavailable until the
  file-operation recovery gate passes.
- Compare store, fresh parse and pinned generation on stdout bytes, stderr
  notices and exit status. Include a closed pipe with a check violation.
- A directory at the store path stays intact. A read serves fresh results, and
  `traces index` fails.

### Cautions for the ticket split

- Put each gate with a missing value before any ticket that depends on it.
  The build still needs both wait budgets, the adapter budget, the collation
  limit and the descendant storage cutoff. The LSP and MCP efforts own their
  recovery targets and policy.
- Ticket 35 sets the CLI split last. Do not let a ticket move the CLI crate
  out before the vertical slice passes.
- The first vertical slice crosses the host, one CLI command and its
  diagnostic exit path. `list` is a candidate, and `check` is not.
- Two review notes need a fix when you start. The old review draft said exit
  codes wait on a human decision. Ticket 34 already decided them. The cycle
  order comment finding F1 edits source and belongs to a ticket.
- The spec and the 39 decision tickets share one folder. Number the new build
  tickets in a separate folder to avoid a clash.

### Delta list

| Delta | Baseline | Target | Fixture | Method | Pass |
| --- | --- | --- | --- | --- | --- |
| Store close cost | not measured | measured | one vault, both modes | adapter benchmark | evidence for the human default decision |
| LSP restart | not measured | harness records reopen and rebuild | large vault | interrupt refresh | the LSP effort sets the target |
| Collation size | not measured | measured | binary with ICU | size report to the split gate | gap: no limit, ICU is the reference |
| Descendant storage | not measured | direct edges first | shallow, deep, dense | peak memory, two generations | gap: no cutoff |
| Admission waits | harness 500/250 ms approved | production values measured on a release build | representative vault | host harness | a human decision sets the defaults |
| Cold-cache walk | 912 ms cold, 111 to 117 ms warm at 50k files | within staleness bound | 50k files | wall time | gap: no limit |
| Parser exception count | unknown | counted | real vault | scan | gap: no limit |

### Paper test of future change

| Change | Owners touched | Contracts touched | Result |
| --- | --- | --- | --- |
| New consumer, for example a second host | host, one adapter | admission record, capability set | 2 owners, 2 contracts. No change to `query` or `schema`. |
| New schema field kind | `field`, `schema`, one coercion rule | value model, relation module | 3 owners, 2 contracts. A new sort class touches the total sort order too. |
| Replace the persistence adapter | `index` | store trait, freshness contract | 1 owner, 2 contracts. The racy rule and the epoch rule move with the adapter. |

Findings: unknown-class handling sits in `SchemaService::matches` and in the
planned binding rule, so put it in one place. The value-kind plug-in point has
no current use and stays rejected. The descendant-storage gate covers the
untested allocation risk.

### Appendix A. Advisory body outline (ticket 38)

- Schemas gain an advisory outline check for body sections. It matches
  display names of headings.
- Rules: an occurrence minimum, an optional maximum, an optional order list,
  and optional nesting by depth or parent heading, not both.
- The check parses fresh content. The stored heading facet and the index
  format stay unchanged.
- Matching: trim the name, compare with case sensitivity, skip headings in
  quotes and lists, skip math-only headings, and treat an empty heading as a
  candidate with an empty name.
- Reports: a missing heading or parent reports at the note level. A duplicate,
  a wrong order position or a wrong depth reports at the heading line.
- Order rules cover only the named headings, one order list for each section
  table. Composition across classes stays open.
- A schema without the new rules behaves as before.
- Out of scope: section contents, tasks or links, block rules, token budgets.
- Open: the heading type home, cold and warm timing, and the test cases for
  Setext, empty, math-only, quote and list headings.

### Appendix B. Release handoff (ticket 39)

- Pre-release ends at the first release tag. A registry release is not the
  boundary, because the name `traces` belongs to another crates.io project.
- One version key: `version` under `[package]`, or
  `workspace.package.version` after the split. `release:check` reads it.
- Bump rule for 0.x: a minor bump when the change table gains a row or the
  format epoch changes, and a patch bump otherwise.
- `release:check` fails on a pre-release or build part, a version not newer
  than the newest `^v[0-9]+\.[0-9]+\.[0-9]+$` tag, a shallow clone, a missing
  `.git` and a stale `Cargo.lock`. It prints the epoch change as information.
- `release:tag` runs the check on a clean tree, creates the annotated tag
  with `git-cliff` notes and prints the push command. It never pushes.
- Install line: `cargo install --locked --git <repository> --tag vX.Y.Z`
  with `traces` before the split and `traces-cli` after it. A local build
  uses `--path .` before the split and `--path crates/traces-cli` after it.
- Add `README.md` and a `LICENSE` file that match the manifest. The
  `cargo package` command fails today without them.
- Defer `cargo-semver-checks` until the first external dependent.
- Prototypes in `research/39-prep/` are records, not repository code.
- Advisory or deferred: ticket 38, ADR text, change-table rows, glossary.
