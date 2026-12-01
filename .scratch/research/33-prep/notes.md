# Ticket 33 research: workspace host

Source: [ticket 33](../../arch-design/issues/33-workspace-host-and-composition
The map and resolved tickets 16, 17, 21, 22, 25, 28, 29, and 32 set the
constraints. Ticket 17 commits the LSP. MCP remains design pressure.

## Evidence and options

- [V] `src/cli/mod.rs::refresh_query` creates an indexer and refreshes the
  store. `src/cli/index.rs::Index::run` creates another indexer.
  `src/template/engine.rs::TemplateEngine::new` also creates an indexer.
  These paths do not share a held generation.
- [V] `src/cli/template.rs::pick_template` creates `NotInteractive`.
  The terminal provider does not need to produce that error itself.
- [V] `src/cli/template.rs` uses `println!` for listing and `print!` for
  previews. A fix at one query writer would miss these paths.
- [P] Keep command-local composition for the short CLI lifetime. Put shared
  composition behind a host interface. Keep pure use cases on explicit inputs.
  An ambient context in core hides which config and generation a call uses.
- [P] Close stdout cleanly on BrokenPipe. Keep other I/O errors visible.
  The CLI owns exit status and rendering. This can replace direct stdout
  macros as each command uses the writer contract.
- [P] Use one owner per admitted root to serialize publication, buffer edits,
  and replay. Keep the store handle lifetime separate from the workspace
  lifetime. A held writer helps commit latency but can block a second process.
- [H] The measured build peak does not establish retained generation memory.
  Section 8 gives a first figure for a held generation. It uses synthetic
  notes. Repeat it on a real vault before setting a memory rule.
- [H] The staleness bound B8 still needs a measurement on a real host with
  concurrent edits.

## Ticket text

Current: "Answer the parts in this order: A, then C, then B."
Proposed: no change. Make runtime measurements follow structural decisions.
Keep the known contract tensions in the ticket. Do not treat source drift
as a new conflict.

## Question order

1. Which composition inputs does the host own, and which stay explicit?
2. What does the CLI do on a closed pipe during a read or after a write?
3. Who owns admission and publication for each canonical root?
4. What happens when admission changes or a commit has an uncertain result?
5. What does a request pin when schema or config changes during buffer work?
6. What measurements set the wait budget, memory limit, and debounce?

## Cross-checks against resolved answers

- Ticket 22 makes `ConfigService` the only trust writer. It keys the Trust
  Store by canonical root and leaves three trust states. B2 and B3 inherit
  this contract. A host that re-runs admission on a config event uses the same
  states. [V: ticket 22 Answer]
- Ticket 28 fixes the generation triple: pinned base, derived generation, and
  overlay. One owner serializes every generation change. Core supplies a pure
  `derive(base, current_buffers)`. B7 has its owner rule. This ticket decides
  which host type plays the owner. [V: ticket 28 Answer]
- Ticket 27 fixes the commit durability rule. `Durability::Immediate` commits
  survive an abort. `Durability::None` commits lose acknowledged rows. B9 and
  B10 inherit this rule. Journal adoption stays with ticket 36. [V: ticket 27
  Answer]
- Ticket 32 makes `ProjectRoot` the confinement owner and the carrier of
  `WorkspaceIdentity`. B23 and B29 place the host use of it. The type design is
  fixed. [V: ticket 32 Answer]
- Tickets 26 and 27 find that no journal policy beats no-journal `Immediate`.
  B7 need not adopt a journal. [V]
- The ticket says redb rejects a second writer while a handle is open. B6 must
  reconcile a retained handle with multi-process access. Ticket 25 opens the
  store only to refresh and persist. Research 11 shows a 25 ms commit floor
  for each open. These two facts pull in opposite directions. [H]

## Coverage of every part

Each entry names the keep-as-is option, a preferred option [P], and the
owner. Items that need a measurement name it.

### Part A: composition and the CLI remit

- Target-only names. `ConfigService::admit`, `IndexPolicy`, and a
  `--group-by` flag do not exist in `src` today. They come from tickets 22
  and 29. Treat them as target design, not code drift. [V]
- A1 and A4. Three call sites build `IndexerService::from(&Config)`:
  `refresh_query` (`src/cli/mod.rs`), `Index::run` (`src/cli/index.rs`), and
  `TemplateEngine::new` (`src/template/engine.rs`). Keep-as-is repeats the
  composition three times. [P] A headless session type holds the policy once.
  Per-command helpers fix only the CLI copy. Judge both by testability.
- A2. `refresh_query` calls `source.has_classes()` and decides to load
  schemas. `QueryService::resolve_source_classes` also checks it. [P] Move
  the decision into the query service. The CLI then forwards the source.
- A3. `IndexPolicy` does not exist yet. [P] The composition root builds it once
  and passes it to the index and the template engine.
- A5. `cli::init` prompts, writes the config, and removes what it created on
  failure. Ticket 22 settled the core use case. [P] The CLI only sequences
  prompts and calls core with plain data.
- A6 and A7. `normalize_source_input` calls `is_file()` on the file system and
  adds `.md`. [P] Core owns the rule. The CLI passes the raw text and the
  root. Removable code: `normalize_source_input` in the CLI.
- A8. `TaskFilterArgs::status_filter` builds the text
  `list.status_symbol == "<char>"` with `char::escape_default`. Ticket 29
  supplies a typed builder. [P] Call the builder. Removable code: the string
  synthesis.
- A9. No `--group-by` flag exists. `--count` exists in `src/cli/task.rs`.
  [P] Map flags to the grouped queries of ticket 29 in the CLI adapter only.
- A10 and A11. `TerminalDialogProvider::select` returns index 0 without a
  terminal. `NotInteractive` comes only from `pick_template`. [P] The adapter
  chooses the unattended mode and the core returns a typed error.
- A12. ADR-0003 is accepted and ticket 21 changes its non-TTY fallback. Do not
  edit the ADR silently. [P] Add a superseding ADR in the specification
  hand-off.
- A13 and A14. Ticket 34 owns the exit codes of `traces check`. The host
  builds the temporal frame and passes `DateConfig`. Keep-as-is has no
  `TemporalFrame` in the CLI. [P] Build one frame per request in the host.

### Part B: the long-lived host

- B1 to B5 (admission). Ticket 22 gives the trust states. [P] One held
  workspace type owns the config and policy for one generation. Keep-as-is
  means no held state. That option fails ticket 17, which commits the LSP.
  Ticket 17 keeps the core synchronous. The async bridge sits at the host.
- B6 to B13 (generations and writers). Section 8 prices the memory and the
  heal. [P] One owner per canonical root serializes writes. A retained store
  handle blocks a second process. An open-per-commit handle costs about 25 ms.
- B14 to B22 (buffers and the LSP). Ticket 28 fixes the overlay semantics.
  The numeric bounds B8 and B16 need a real host. A prototype result does not
  measure the final host.
- B23 to B30 (identity and policy). Ticket 32 fixes `ProjectRoot` and the
  confinement rules. The host decides only the wiring. Defer B30 (MCP edit
  ranges) until an MCP host exists, as ticket 17 says.

### Part C: the closed pipe

- C1. Choose the behavior and the exit code. A Unix filter exits quietly on a
  closed pipe. Ticket 16 freezes codes 0, 1, 2, and 130. A new code needs
  your explicit decision.
- C2. In-band detection maps `ErrorKind::BrokenPipe` to a quiet exit. A
  SIGPIPE reset needs the unstable `-Zon-broken-pipe=kill` flag or `unsafe`
  code. The crate denies `unsafe_code`. The pinned toolchain is
  `nightly-2026-10-01`. [P] Use in-band detection.
- C3. Name the writer contract once. Ticket 35 places the module.

## Critique of the earlier draft

- An earlier draft says the closed-pipe path dies by SIGPIPE. That claim is
  wrong. The path panics, as the measured evidence shows. [V]
- An earlier draft treats the exit-code conflict as settled context. It is a
  real gate. Ticket 16 freezes exit codes 0, 1, 2, and 130. Ticket 20 wants a
  distinct code for violations. Only the user can lift a Frozen change. The
  grilling must raise this decision. [V]
- An earlier draft omits the measurement gates. B8, B16, and the overlay
  lifecycle cost still need numbers. The ticket lists them under "Evidence the
  owner needs". The Answer can fix the contracts and name the gates. [V]

## Measured evidence for the closed gaps

The numbers come from throwaway probes on this machine (Apple M4 Pro). I
deleted the probe files after the runs. Each synthetic note has one class
field, one heading, one task, and one link. [V]

### Closed pipe (Part C)

- `traces --help` and `traces --version` exit 0 with a closed stdout.
  `clap` handles that write. [V]
- `traces completions --shell bash` panics in `print!`. The message reads
  `failed printing to stdout: Broken pipe (os error 32)`. [V]
- The debug and test profiles exit with code 101. The release profile sets
  `panic = "abort"` and dies with SIGABRT. [V]
- The std library sets SIGPIPE to ignore before `main`. A write then returns
  `EPIPE`, and `print!` panics on that error ([Rust unstable book,
  on-broken-pipe][bp] and the `println!` docs). [V]
- So the shipped binary has no single closed-pipe behavior. Part C needs one
  contract. No committed test pins it, and the ticket needs one.

[bp]: https://doc.rust-lang.org/nightly/unstable-book/compiler-flags/on-broken-pipe.html

### Held generation memory (Part B, B13)

- At 5k notes, a held refreshed generation retains about 4.15 MB of net
  heap. A second refresh while the first is pinned allocates about the
  same again (about 2x). [V]
- At 50k notes, the held generation retains about 41.8 MB, and the pinned
  extra is about 41.8 MB again (about 2x). [V]

### Drift heal cost ("Evidence the owner needs")

- Unheld refresh: about 38 to 42 ms at 5k notes, about 247 to 275 ms at
  50k notes.
- A fingerprint-drift heal is a full rebuild plus persist by construction
  (`src/index/service.rs`, the Drifted arm of `refresh_with_report`).
  Measured heal: about 129 to 132 ms at 5k notes (about 3.4x the unheld
  refresh), about 1.17 to 1.20 s at 50k notes (about 4.4x). [V]

## Stress test of the proposed answer

The checks below come from the code and the crates.io index on 2026-12-01. [V]

- `Cargo.toml` sets `print_stdout = "deny"`. Stdout call sites exist in 12 CLI
  files. A writer type can replace them, and the lint stays as the guard.
- No code sets a redb cache size. The default is 1 GiB (ticket 27).
- `notify` 9.0.0 has the licence CC0-1.0 and a minimum Rust version of 1.91.
  `deny.toml` allows CC0-1.0. The crate is not a dependency yet.
- `lsp-server` 0.10.0 has the licence MIT or Apache-2.0 and no async runtime.
- Finding F11 says trust stays keyed by root. Ticket 32 D10 sets the `.traces`
  link rule.
- A closed pipe must not change the exit code of the command outcome. Otherwise
  `traces check | head` hides a violation.
