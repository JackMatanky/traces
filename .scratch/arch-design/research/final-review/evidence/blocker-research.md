# Blocker research: precedent, conventions and measurements

Status: proposal input. This file backs `../decisions.md`. Evidence tags
follow the map: [V] verified by me here, [P] primary source, [H] heuristic.
Dates: fetched 2026-12-03.

## 1. Freshness: racy timestamps and missed events (W01, W03, W07, G08, G09)

### Findings

| # | Finding | Source | Tag | Limit |
| --- | --- | --- | --- | --- |
| 1 | Git calls a file racily clean when its mtime equals or exceeds the timestamp of the index file itself. Both stamps come from the filesystem clock. Git then compares content. Git also truncates the cached size to zero for such entries so the next check must read. | git-scm.com/docs/racy-git | P | Describes git. Traces uses a different store. |
| 2 | Traces ticket 25 compares file mtime with `scan_start - 2 s`. Ticket 28 records `scan_start` on a monotonic clock. A monotonic clock has no relation to file mtimes. | tickets 25:239, 28:733 | V | |
| 3 | Watchman proves that its view is current with a sync cookie. It creates a file in the root and waits to observe the event. It errors after a timeout, 60 s by default. | meta.github.io/watchman/docs/cookies, cmd/query | P | A cookie writes into the vault. Sync clients may upload it. |
| 4 | Watchman and notify both signal a lapse in events. Watchman does a recrawl. The `notify` crate sets `Flag::Rescan`, readable with `Event::need_rescan`. Neither signals a loss that the OS never reports. | Watchman troubleshooting, docs.rs/notify | P | Ticket 33 already handles the signaled case. |
| 5 | jj snapshots the working copy at the start of each command. With Watchman it asks for changes since the last clock. When the answer is `None`, it scans the whole tree. | docs.jj-vcs.dev, `local_working_copy.rs` | P | |
| 6 | A warm scandir plus stat of 50,000 small files took 165 to 180 ms in Python on this machine (arm64, 5 runs). | probe, `/tmp/walk50k` | V | Warm cache only. Python overhead. A Rust walk is unmeasured. A cold cache is unmeasured. |
| 7 | rust-analyzer applies all pending file changes before it handles a request. Its database bumps a global revision on each change. | rust-analyzer architecture and guide | P | I read the architecture search excerpt, not the main loop code. |

### Options

| Option | Cost | Strength | Weakness |
| --- | --- | --- | --- |
| A. Complete walk at admission when age exceeds B | Up to about 170 ms extra on the first request after a quiet period (50k notes, warm, Python) | A request sees data no older than the walk | A visible stall on hover or completion |
| B. Serve the pinned view, start the walk in the background | No stall | Staleness is at most B plus walk time. No timer. Demand starts the walk. | One request can see stale data after a silent loss |
| C. Sync cookie before each request | One file write and one event | Proves watcher delivery | Writes into the vault. Does not prove that the OS reported every event. |
| D. Periodic timer | Idle cost | Simple | Breaks ticket 33's idle rule |
| E. No change | None | None | A silent loss lasts forever |

### Revised recommendation

Pick B for query admission. Pick A for disk commit and for proof
certification, because those need certainty. This gives a two-tier contract.

- Tier 1: a query sees data no older than B plus one walk time. The admission
  record carries `validated_at` and a typed `Stale` flag while a walk runs.
- Tier 2: a commit or a proof uses a complete synchronous check.

Reverse to A if a representative cold-cache vault walk stays under about 100 ms
and you prefer the simpler single path. Reverse to C only if the vault root is
not synced and a hard watcher proof matters. The 100 ms figure is my heuristic
[H], not a measured target.

For W07, keep ticket 25's wall-clock rule with its 2 s margin. Name the clock
in the ticket. Git's rule is an alternative that avoids clock skew: compare
against the store file's own mtime. Choose that rule if the store file always
sits on the same filesystem as the vault. I leave the choice to the spec,
because the redb file lives in a state directory that can sit elsewhere.
Proof paths read bytes and skip the stat shortcut in both cases.

## 2. Snapshots, revisions and typed outcomes (G01, G02, G05, W05, W06)

- rust-analyzer uses a global revision counter. A change bumps it and waits for
  readers or cancels them. Source: rust-analyzer architecture book [P]. This
  supports one admission record that carries a revision. It also supports
  rejecting results that carry an old revision (G05).
- The LSP specification defines `ContentModified` (-32801) for results that a
  document change made stale. It defines `ServerCancelled` only for requests
  that opt in to server cancellation, and the client then re-sends. Source: LSP
  3.17 and 3.18 specification, maintainer comment on
  microsoft/language-server-protocol [P]. Ticket 33's typed `Stale` for a late
  position query maps to `ContentModified`. The ticket 34 adapter must not use
  `ServerCancelled` for requests that do not opt in. This detail belongs in the
  ticket 34 mapping table.
- Limit: I did not read the rust-analyzer main loop source. The one-record
  design stays a Traces decision, not a copy of their code.

## 3. Dates and values (F01, F03, F04, C13, C14)

| Finding | Source | Tag |
| --- | --- | --- |
| Temporal separates `Plain` types, which carry no zone, from `Instant`. Converting between them is ambiguous because of DST. The caller must choose a zone and a disambiguation. | tc39.es/proposal-temporal/docs | P |
| RFC 3339 needs an offset on every timestamp. It reserves `-00:00` for an unknown offset. A civil datetime is outside RFC 3339. | rfc-editor.org/info/rfc3339 | P |
| Obsidian stores a date and time property as `2020-08-21T10:30:00`, with no offset. | Obsidian Tasks docs quoting Obsidian | P (secondary) |
| YAML 1.1 readers such as PyYAML resolve a timestamp without a zone as UTC. | yaml.org/type/timestamp.html and a crate note | P |
| A mixed civil and instant comparator panics `sort_by` in 15 of 200 runs across a DST gap. | ticket 29 probe | V (as reported by ticket) |

Conclusions.

- F03 and C14: write civil datetimes without an offset. This matches the vault
  ecosystem and RFC 3339's silence on civil values. The YAML 1.1 note is a risk.
  A strict YAML 1.1 reader reads such a value as UTC. Traces reads its own
  files as civil, so only outside tools can differ. Record the risk.
- F01: Temporal confirms that mixed comparison needs an explicit zone. Keep the
  pinned-zone comparison for filters, where the frame supplies the zone. Use a
  total class order for sorting. A sort cannot honor a non-transitive relation.
- A stronger option exists. Reject mixed civil and instant comparison in
  filters too, and ask for an explicit conversion. Ticket 19 chose the pinned
  zone, so I keep that. Reverse if mixed filters surprise users in practice.

## 4. Exit codes and closed pipes (E1 to E3, BND-08, BND-10)

| Finding | Source | Tag |
| --- | --- | --- |
| `ruff check` exits 0 for no violations, 1 for violations, 2 for abnormal termination, which includes invalid config. | docs.astral.sh/ruff/linter | P |
| ripgrep exits successfully and silently on a broken pipe. It states that this matches Unix convention, because Rust ignores SIGPIPE and returns an I/O error. | ripgrep `crates/core/main.rs` | P |
| Rust ignores SIGPIPE at startup. | rust-lang/rust#62569 | P |
| Traces exits 0 for success, 1 for any domain error and 2 for argument errors. A test pins exit 1 for an untrusted root. | `src/main.rs`, `tests/e2e/process_contract.rs` | V |
| Traces today panics on a closed pipe. Exit 134 in 3 of 3 runs. | earlier probe | V |

Conclusions.

- Ticket 33 C1 (exit 0, no message, side effects finish) matches ripgrep. Keep
  it.
- The new `check` command can follow ruff: 1 for rejected violations, 2 for
  invalid config or a broken schema. This supports ticket 34's split for
  `check`.
- Existing commands keep exit 1 for config failures. The cost is a mixed rule.
  `traces check` on a bad config exits 2 and `traces list` exits 1. Document
  that in the ticket 34 exit table. The alternative is one rule with a
  named exception. I recommend the split because a test pins today's behavior.
  Reverse if you want one rule and accept a test change.

## 5. Config and release (C09, C11, C19, C20, C23)

- `toml_edit` preserves comments, spacing and order. Ticket 22 and 39's
  comment-preserving migration is feasible. Source: docs.rs/toml_edit [P].
  I did not test a migration of a real Traces config.
- `cargo install --path` on a virtual workspace root fails, and the installer
  needs the member path. I saw this only in search result titles, not in a
  primary page. Treat it as [H] until the gate runs it. The C19 gate does
  exactly that test, so the claim does not change the plan.
- `build.rs` reading `Cargo.lock` by walking up from the manifest directory
  works in a git checkout. It does not work if a published member lacks a lock
  file. Ticket 39 installs from git, so the walk-up holds. A crates.io release
  is out of scope. Record that limit next to the gate.

## 5a. Probes run in this round

| Probe | Command and fixture | Result | Tag | Limit |
| --- | --- | --- | --- | --- |
| Virtual workspace install | `cargo install --locked --path .` on a two-level workspace in `/tmp/vw`, cargo 1.100.1 | Fails: "found a virtual manifest ... instead of a package manifest". `--path crates/cli` installs. `cargo package -p vwcli --list` works. | V | Toy crate. Confirms C19 as stated. |
| Rust walk | `read_dir` plus `metadata().modified()` over 50,000 files in 500 directories, release build, macOS arm64 | Run 0: 912 ms. Runs 1 to 4: 111 to 117 ms. | V | Run 0 followed a long idle gap, so the page cache was probably cold. I could not purge the cache (`sudo` is denied). Small files. No hashing. |
| Link equality | Read `src/note/links.rs` | `Link` derives `Eq` over target, text, kind and embed flag. A wikilink and a Markdown link to one target never compare equal today. | V | Source read only. I ran no test. |

Effect on the design.

- The 912 ms cold walk confirms option B for W01. A synchronous walk at
  admission would stall the first request for about a second on a cold cache.
  The warm figure is about 112 ms, so the stall is real even when warm.
- F07 needs an explicit rule. Derived `Eq` includes text and kind, so the
  select checker must not use it. It needs a named comparison key of folded
  target plus subpath. This supports the F07 fix and the F14 rule that
  rejects options with equal keys.
- C19 stays a blocker with the fix as proposed.

## 5b. Precedent from IWE and rust-analyzer

| Finding | Source | Tag |
| --- | --- | --- |
| IWE 0.29.2 fixed two bugs in its watcher path. A watcher change could replace a newer write to the same document. A watcher change could drop a document that was deleted and recreated. | iwe-org/iwe releases | P |
| The same release stopped a failed file write from leaving the graph with changes that never reached disk. | iwe-org/iwe releases | P |
| IWE skips an external update for a document that is open. It reloads other documents from disk. | iwe `router/server.rs` | P |
| rust-analyzer applies VFS changes in `process_changes` inside the main loop, only when the VFS finished loading. | rust-analyzer `main_loop.rs` | P |
| While the VFS is not ready, rust-analyzer answers non-latency-sensitive requests with a default result or `ContentModified`, so the client retries. | rust-analyzer `dispatch.rs`, PR 5693 | P |
| rust-analyzer fixed bugs where it answered cancelled requests when it retried them. | PRs 12508 and 13202 | P |

Effect on the design.

- IWE shows that the ticket 37 admission cases are real bugs in a comparable
  project. The cases are older after newer, delete then recreate, and a failed
  write against published state. Ticket 37 and G05 should list each as a named
  test.
- IWE's rule that open buffers beat disk events matches ticket 28's overlay.
  It does not match W08, where a rename of an open file leaves a ghost row.
  Keep the W08 rule that old-path absence is validated, not paired.
- rust-analyzer returns a typed retryable error during load. This supports
  the typed `Busy` and `Stale` outcomes in G01 and W01. It also warns that
  retry paths need their own tests, because both PRs fixed retry bugs.
- Limit: I read search excerpts of the rust-analyzer source. I did not read
  the full files.

## 6. What I did not research

- Other Rust LSP projects beyond IWE and rust-analyzer.
- A true cold-cache walk. I could not purge the cache without `sudo`.
  The gate must run it on a fresh boot or with a privileged purge.
- A test run for F07. I read the source only.
- A typed diagnostic envelope against SARIF or the LSP `Diagnostic` shape.
  Ticket 34 already maps to LSP. SARIF output for CI is an extension and has no
  current consumer, so I reject it for now.

## 7. Design principles that came out of the research

1. Prove freshness at the boundary that needs certainty. Do not pay for it on
   every read. (B plus A.)
2. Compare timestamps only on one clock domain. Name the domain in the rule.
3. Keep one owner for each published snapshot. Readers pin a record, and
   writers publish a new one.
4. Split orders by purpose. Filters may use a contextual comparison. Sorts
   need a total order.
5. Keep exit codes stable for existing commands. New commands can follow
   convention.
