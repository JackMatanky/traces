# Ticket 33 proposed answer (revision 2)

Ticket: [What is the workspace host, and what is the CLI allowed to
own?](../../arch-design/issues/33-workspace-host-and-composition.md)

This file is a proposal. It changes no ticket. Evidence sits in
[the research notes](./notes.md). A number marked [P] is a tuning default with
a stated reason and an implementation gate. Order of the answer: Part A, then
Part C, then Part B, as the ticket says.

## Summary

Two layers replace the three private composition sites. A `WorkspaceHost`
composes config, policy, schema, index, query, and template services. It starts
no thread and no watcher. The cold CLI builds one per process.

A `HostRuntime` sits on top of it for the LSP. It owns the overlay, the
generation owner, the worker, and the watcher. The cold CLI never builds it.
Pure use cases stay functions with explicit inputs.

## Design goals check

Revision 2 tests each choice against five goals. A choice that fails a goal
changed.

| Goal | How the design meets it |
| --- | --- |
| Performance | The cold CLI loads lazily and skips no-op commits. The host shares `Arc` generations. It revalidates only changed paths and persists off the request path. |
| User friendly | One closed-pipe rule keeps correct exit codes. The terminal never blocks on the editor. Each typed outcome carries an action hint. |
| Flexible | All tuning numbers live in one `HostTuning` record. The adapter picks the dialog mode. |
| Maintainable | Two layers, one owner thread, one stdout writer, and one admission predicate. Clock and file-system ports let tests skip sleeps. |
| Expandable | The runtime keys workspaces by root and has a protocol-agnostic request API. A feature gate keeps the CLI binary small. |

## Stress test findings

I attacked the first design and found these faults. Each fault is fixed in the
answers below.

- **S1. A closed pipe can hide a failure.** `traces check | head` would exit 0
  on a broken pipe even when `check` finds violations. The exit code must come
  from the command outcome, never from the pipe.
- **S2. A retained store handle breaks the terminal.** redb rejects a second
  writer. A held handle makes `traces index` and `traces list` fail while an
  editor runs. Open the store for each persist and drop it.
- **S3. A release panic aborts the whole host.** The release profile sets
  `panic = "abort"`. One worker bug ends the language server. Ticket 26 already
  accepts this. The host restarts and validates the store before it publishes.
- **S4. The host would search for a stale answer on every request.** A walk
  costs about 110 ms at 50,000 notes. Revalidate in the background and serve the
  current generation meanwhile.
- **S5. Edits must never drop.** A bounded queue that drops an edit corrupts a
  buffer. Apply edits on the owner and let a full channel block the reader.
- **S6. Closed-pipe enforcement already exists.** The lint `print_stdout` is
  `deny`. Stdout call sites in 12 CLI files need a local exception today. A
  writer type removes those exceptions and keeps the lint as the guard.
- **S7. The default redb cache is 1 GiB.** No code sets a cache size. A host
  that persists often can grow to that figure.
- **S9. A polling bound wastes CPU when idle.** A full walk every 2 s costs
  about 5.5% of one core at 50,000 notes. Revalidation must follow demand and
  watcher events only. The index offers only a whole-vault refresh today [V].
  A path-scoped revalidation is a new requirement.
- **S10. A busy store makes the cold CLI print notices too often.** A short
  retry makes the fallback rare.
- **S11. Timers and waits make host tests slow and flaky.** Clock and
  file-system ports remove the sleeps.
- **S12. Host dependencies grow the CLI binary.** A feature gate keeps the
  `opt-level = "z"` size goal.
- **S8. A watcher is a new dependency.** The crate list has no watcher, `tokio`,
  or `arc-swap`. The design avoids `tokio` and `arc-swap`. It needs approval for
  a watcher crate.

## Decisions for you

- **D1. Exit code for violations.** Ticket 16 freezes codes 0, 1, 2, and 130.
  Ticket 20 wants a distinct code for violations.
  - A (recommended). Keep the frozen set. Schema errors exit 2, as ticket 20
    says. Violations exit 1. A JSON report names the violation kind.
  - B. Add code 3 for violations. This lifts a Frozen item and needs your
    explicit approval. Ticket 34 then adds the row.
- **D2. Watcher dependency.** The host needs file events.
  - A (recommended). Add one watcher crate, `notify`, behind the host feature.
    Events only signal "revalidate". If the watcher fails, the host polls on the
    bound B. `notify` 9.0.0 has the licence CC0-1.0, which `deny.toml` allows,
    and its minimum Rust version is 1.91. [V] Check the transitive crates at
    adoption.
  - B. Poll only, with no new dependency. Staleness equals B for every path.
- **D3. Store handle.**
  - A (recommended). Open for each persist, then drop. A persist costs about
    13 to 25 ms and coexists with the CLI.
  - B. Hold the handle. A commit costs about 18 us, but every CLI process that
    touches the store fails while the host runs.
  - Persist work runs on the persist worker, off the request path. The 13 to
    25 ms cost is not visible to the user. A lease that holds the handle during
    an edit burst can come later. It needs no API change.

## Part A: composition and the CLI remit

- **A1. Two layers.** `WorkspaceHost` is the headless composition type. It
  lives in the composition module, not in domain core, because ticket 22 says
  core holds no workspace object. Private CLI helpers fail because three sites
  build `IndexerService` today and none is testable alone. The cold CLI builds
  one `WorkspaceHost` and starts no daemon. These cold-path rules apply [P]:
  - Load the generation lazily. A command that reads no notes pays no
    refresh.
  - Skip the store commit when the refresh finds no change. Ticket 29 measured
    about 10 to 11 ms.
  - Skip the drop of the in-memory index at exit. Ticket 29 measured 22 to
    31 ms at 50,000 notes.
  - Build entries only for the selected rows, as ticket 24 says.
- **A2. The query service decides schema loading.** The CLI forwards the raw
  source and a lazy schema handle. The service loads schemas only when the
  source names a class. Removable code: `has_classes` in the CLI.
- **A3. `WorkspaceHost::open` builds `IndexPolicy` once.** It passes the policy
  to the index service and to the template service.
- **A4. `WorkspaceHost::render` composes a render.** It builds the
  `RenderInputs` record of ticket 31: frame, generation source, dialog
  provider, entropy source, schema handle, and settings.
- **A5. A host method sequences scaffolding.** The CLI prompts and passes plain
  data. A core use case plans and applies the scaffold and returns what it
  created. `WorkspaceHost` then calls `ConfigService::trust` under ticket 22's
  two conditions. A trust failure reports and does not roll back.
- **A6. Core normalizes source input.** The CLI passes the raw text and the
  root. Removable code: `normalize_source_input` in the CLI.
- **A7. The fold map belongs to the query service.** It builds the map lazily
  from the `files` keys of the pinned generation on a miss. A host never keeps a
  map across generations, as ticket 28 forbids.
- **A8. Core calls the typed builder.** The CLI passes a plain
  `TaskFilter { status }`. Removable code: the string synthesis in
  `TaskFilterArgs::status_filter`.
- **A9. The CLI parses grouping flags into a plain `GroupSpec`.** The query
  service maps it to ticket 29's grouped query. The CLI owns no query logic.
- **A10. The host passes the dialog provider.** It supplies the provider to the
  template through `RenderInputs`. Core scaffolding takes plain data.
- **A11. The adapter selects a `DialogMode`.** The modes are interactive,
  unattended, and preset. The CLI detects a terminal once and selects the mode.
  A provider never changes its mode when a preset queue runs out. Unattended
  mode allows authored defaults and fails on a missing answer.
- **A12. A new ADR supersedes the non-TTY fallback of ADR-0003.** ADR-0003
  gets an `**Update:**` pointer, as ADR-0002 did. The selection contract stays.
  Ticket 36 owns the ADR change.
- **A13. Core owns the use cases.** `traces check` calls `check_note`. `index
  --verify` calls an index check use case. The CLI maps outcomes to exit codes
  that ticket 34 allocates under D1.
- **A14. The host builds the temporal frame.** It builds one frame for each
  request, acquires the zone lazily, and supplies `DateConfig` from `Config`.

## Part C: the closed pipe

- **C1. Behavior.** A closed stdout stops further output. The command still
  finishes its side effects. The exit code is the code of the command outcome,
  so `check | head` still exits 1 on violations. A closed stdout with no
  failure exits 0. The CLI prints no message. This covers stdout only. A write
  error on stderr is ignored without a panic.
- **C2. Mechanism.** Use in-band detection. A `StdoutWriter` maps
  `ErrorKind::BrokenPipe` to a closed state and drops later writes. A SIGPIPE
  reset needs `unsafe` code, which the crate denies, or an unstable compiler
  flag. It also kills the process before side effects finish.
- **C3. Ticket 35 places the writer in the output module.** Every stdout site
  uses it. The `print_stdout` lint stays as the guard. A test closes stdout
  for each command that prints.

## Part B: the long-lived host

### Held workspace and admission

- **B1. A held workspace exists.** `HostRuntime` holds one workspace for each
  canonical root. It lives with the host layer, not in domain core.
- **B2. Admit again for each new request.** `ConfigService::admit` reads the
  content again. On "changed", build a new workspace epoch: config, policy,
  schema bundle, and parser settings. On an error, refuse new requests with a
  typed error and stop persists. Admitted requests finish with their own
  `Arc<Config>`. A refused request returns `NotAdmitted` with the action
  `run traces trust`. The LSP adapter shows it once as a message.
- **B3. A nearer config is a different workspace.** The host does not re-root
  silently. It reports one notice and keeps the current workspace. A global
  config change shows in the stamp and follows B2. A host input change builds a
  new `ConfigService` and a new epoch.
- **B4. The core stays synchronous.** The host runs a message loop on
  `lsp-server`-style threads, one owner thread, one parse worker, and one
  persist worker. No async runtime enters core. An HTTP host wraps blocking
  calls later. `lsp-server` 0.10.0 is MIT or Apache-2.0 and has no async
  runtime. [V] Check the crate choice at implementation.
- **B5. No transport choice now.** The LSP uses stdio, which clients expect. The
  MCP transport waits for a specified MCP host (see B30).

### Generations, writers, and freshness

- **B6. One writer gate for each root in a process (D3 option A).** A mutex in
  the workspace admits one persist. Across processes, redb admits one writer. On
  `DatabaseAlreadyOpen`, retry after 50, 100, and 200 ms. Then mark "persist
  deferred" and keep serving from memory. A cold CLI read that finds the store
  busy retries twice within 100 ms. It then parses fresh and prints one notice.
- **B7. One owner serializes everything.** A single owner thread holds the
  buffer map. It also publishes the base and replays. Every other thread sends
  it a message. Readers clone an `Arc` snapshot from a
  `RwLock<Arc<Generation>>`.
- **B8. Staleness bound B is 2 s [P].** It matches the 2 s racy margin of
  ticket 25. Revalidation follows demand. An idle host runs no timer and no
  walk. A watcher event names the changed paths, and the host revalidates only
  those paths. A full walk runs on watcher overflow, watcher failure, or an
  unknown change, and at most once for each B. Staleness stays below B plus
  one walk, about 0.11 s at 50,000 notes. The index needs a path-scoped
  revalidation, which ticket 35 places. Gate: measure on a real host.
- **B9. Drop the handle and the plan after an uncertain commit.** Keep serving
  the in-memory generation. The next persist reopens, validates the store
  against sources and base, then replays or rebuilds. It retries on the B6
  schedule. The store has no unwritable latch.
- **B10. A higher epoch is never written.** The host serves from memory. With
  no generation, it parses fresh. It prints one notice for each session.
- **B11. Report heal outcomes.** The outcomes are `Healed`, `Repeated(n)`, and
  `Failed(cause)`. A heal is quiet. Two heals within 60 s report `Repeated`
  once, because alternating policies cause them. A failure reports once and
  keeps serving from memory. Ticket 34 maps the outcomes.
- **B12. `Arc<ParserSettings>` is built once for each epoch.**
- **B13. Memory rule.** A held generation retains about 41.8 MB at 50,000 notes
  in a synthetic probe. A host holds at most three generations: the base, the
  derived generation, and old ones that pinned requests still use. At most two
  old pins live. A third pin returns `Busy`. Expect about 125 MB at 50,000
  notes. Set the redb cache to 64 MiB [P] for each persist open. Gate: repeat on
  a real vault.

### Open buffers and the LSP

- **B14. The overlay container is per root.** It lives with the owner and
  survives a workspace epoch. An epoch change rebuilds the derived generation
  from the same buffers.
- **B15. Worker wiring.** The owner applies every edit in order and never drops
  one. The channel holds 1,024 messages. A full channel blocks the reader. The
  parse worker keeps one running job and one latest pending snapshot. Results
  carry base, overlay token, document session, and version, and the owner
  rejects obsolete ones. At most 8 requests run at once, and 64 more may wait.
  Then the host returns `Busy`. The wait budget for `Stale` is 250 ms [P]. It
  exceeds the 173 ms full-rebuild fallback at 50,000 notes. A targeted patch for
  one note costs about 0.15 ms.
- **B16. Debounce diagnostics at 300 ms [P].** IWE and markdown-oxide use the
  same figure. Do not debounce parsing or publication.
- **B17. The scan sends a completion event to the owner.** The owner installs
  the validated base and removes closed-snapshot proofs in one step, which is
  atomic because one thread does it. A failed scan sends `ScanFailed`. The owner
  then releases nothing.
- **B18. Re-push rule.** After a publish, push diagnostics for each open
  document whose result changed. Ask pull clients to refresh. Map `Stale` to the
  LSP `ContentModified` code. A request never gets positions from an older
  version.
- **B19. Watcher wiring (D2 option A).** Coalesce events in 100 ms windows into
  one "revalidate" signal that lists the changed paths. The signal never trusts
  content. A failed watcher falls back to polling on B.
- **B20. Midnight.** The owner computes the next local midnight from the frame
  zone and sets one timer. On fire, or on the first request after a wake past
  the deadline, it builds a new frame. It then re-runs date-dependent
  diagnostics and re-pushes them. A zone change at a request does the same.
- **B21. Host-session identity.** The host mints a random 128-bit
  `HostSessionId` at open. Outward results carry it with the generation triple.
- **B22. A render reads the pinned derived generation.** The request captures
  the `Arc` at admission. Includes and imports share it. The per-render cache
  never outlives it.
- **B23. One URI mapping and one admission predicate.** `ProjectRoot` maps a
  client URI to a `RelativePath` once at `didOpen`. One predicate does the
  lexical check and the existing-node check. Scan, watcher, overlay, and
  template inspection all call it.
- **B24. The admission predicate carries finding F11 and ticket 32's D10.**
  Trust stays keyed by root. A `.traces` link stays only if its target is
  strictly inside the root. The host reuses ticket 32's alias and TOCTOU policy.
- **B25. Cancellation is out of scope.** Fences reject obsolete results and
  nothing interrupts a job. The host does recheck trust before each persist,
  which costs about 0.13 ms [H]. Privileged writes wait for B30.
- **B26. A schema reload builds one `SchemaBundle`.** It holds the service, the
  checker, and the hierarchy. The owner swaps it as one unit. A request pins
  the bundle at admission.
- **B27. Changed parser settings start a new epoch.** The epoch enters the
  overlay token, so pending work is rejected. The store fingerprint then heals.
  Admitted requests keep their pinned inputs.
- **B28. Resolver state is never host-global.** Cache only for an exact base and
  effective path set. Drop the cache at each publish.
- **B29. `ProjectRoot` host requirements.** Build it once for each epoch from
  the canonical root. It is `Send + Sync` and cheap to clone. It carries
  `WorkspaceIdentity` and reads no ambient working directory. Ticket 35 picks
  the home.
- **B30. Deferred.** MCP edit ranges and `expect` guards wait for a specified
  MCP host. Ticket 17 treats MCP as likely, not committed.

## Cross-cutting rules

- **X1. One `HostTuning` record.** It holds B, the wait budget, the debounce,
  the queue bounds, the retry schedule, the generation cap, and the cache size.
  The defaults sit above. A test can override them. Add no user config key
  until a measurement shows a need, because ticket 22 owns the config surface.
- **X2. Test ports.** `HostRuntime` takes a `Clock` port and a file-system
  port. Tests then run debounce, midnight, stale waits, and failed scans
  without sleeps. Tickets 26 and 27 already use a simulated host.
- **X3. Protocol-agnostic API.** The runtime answers typed requests and returns
  typed outcomes: `Ok`, `Stale`, `Busy`, and `NotAdmitted`. The LSP adapter maps
  them to protocol codes. A future MCP adapter reuses the same API.
- **X4. Feature gate.** The host layer and its crates, `lsp-server` and
  `notify`, sit behind a feature. The CLI-only binary keeps its small size.
  Ticket 35 decides the crate cut.
- **X5. Multi-root shape.** The runtime keys workspaces by `CanonicalRoot`. The
  first release runs one root. Adding a root adds an entry and changes no API.
  Ticket 21 defers the registry.

## Handoffs

- Ticket 31: the host supplies `RenderInputs`. Its lifetime ends with the
  request.
- Ticket 34: the outcome contracts of B11 and B18, the exit-code rule of D1,
  and the busy and stale outcomes.
- Ticket 35: the module for `StdoutWriter`, `ProjectRoot`, `derive`, and the two
  layers. It also places the path-scoped revalidation and the feature gate.
- Ticket 36: the ADR changes of A12, the ADR-0009 gap, and the open gates.

## Implementation gates

Run these before cutover. Do not claim an unrun gate passes.

- Measure B8 and the overlay lifecycle on a real host at `opt-level = "z"`.
- Measure drift-heal cost and held-generation memory on a real vault.
- Test a config change, a trust revocation, and a schema reload during a
  request.
- Test two policies at one root and a second process that holds the store.
- Test an uncertain commit and a higher-epoch store.
- Test ordered edits, close and reopen, a stale worker result, and a failed
  scan.
- Close stdout for every printing command and check each exit code.
