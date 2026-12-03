# Decisions

Every blocker and conflict decision from the review, with the evidence for each.
Part 1 covers the 60 scout-rated blockers. Part 2 covers the nine addendum
conflicts (A1 to A9).

## Blocker decisions: proposed fixes for the 60 scout-rated blockers

Status: proposal. Nothing here changes a ticket. Each fix needs your approval.
The ID keys match `evidence/coherence-findings.md`.

Method. I read both quoted sides of every blocker in the ticket text. For the
frozen-behavior items I also read the source and the tests. I weighed the
smallest correction, the strongest alternative and no change. Where evidence
could reverse a recommendation, the row says so.

### New facts that I verified [V] at `f2f5c219`

1. **Exit status today.** `src/main.rs:19-34` maps only success and Escape to 0,
   Control-C to 130 and every other error to 1. Exit 2 comes only from the
   argument parser. The test `domain_failure_exits_code_one_for_untrusted_root`
   in `tests/e2e/process_contract.rs` pins exit 1 for an untrusted root. I ran
   a bad config probe and got exit 1. An unknown flag gave exit 2.
2. **Staleness bound.** Ticket 33 B8 sets B to 2 s and allows a full walk at
   most once per B. Ticket 25 line 272 left the value open for ticket 33, so the
   value exists. The gap in W01 is the trigger, not the number.
3. **Schema loading.** Ticket 31 row 12 says "Load eagerly once per service" and
   "Lazy loading needs a new decision". Ticket 33 A2 decides lazy loading
   with no reference to that rule. This is a direct conflict.
4. **The `filename_year_prefix` key never existed.** `git log --all -S` finds it
   only in ticket 30 docs commits. Source has no such key. Today `file.day`
   always prefers the filename date (`src/file.rs:85-206`, the Dataview rule).
   So Q32's "replace the bool" has nothing to replace, and an `off` default
   would change today's behavior.
5. **Ticket 35 rule 7.** After my edit, rule 7 names the redb file and
   select-file reads. It still omits the template I/O seam and the config
   state-home adapter that ticket 32 names.

### Decisions that need you (frozen behavior)

| # | Item | Today | Ticket says | Recommendation | Evidence that reverses it |
| --- | --- | --- | --- | --- | --- |
| E1 | `traces trust` in a directory with no config (C01) | Exit 0, grants a root-only record | Exit 1 with a hint to run init (ticket 22) | **Approve the exception.** Root-only grants go away, so exit 0 would claim a grant that does not exist. Ticket 22 admits that nobody knows whether anyone runs this command. You are the only user. | You script `trust` in bare directories. Then keep exit 0 and print a stderr warning. |
| E2 | Read on a held cache store (C02) | Exit 1 | Fresh parse, exit 0 (ticket 25) | **Approve, but limit it.** Only a complete fresh read that succeeds changes. Explicit `traces index` and parse failures keep exit 1. | You want a held store to stay visible as a failure. Then keep exit 1 and print the notice. |
| E3 | Invalid config exit (C03) | Exit 1 (pinned test) | Exit 2 (ticket 34, "No Frozen item changes") | **Do not approve.** Keep exit 1 for every existing config and trust failure. Use exit 2 for invalid invocation, which already works, and for a broken schema or invalid config on the new `check` paths. That matches your earlier choice and the precedent of `ruff check` (1 for violations, 2 for invalid config). The cost is a mixed rule across commands, so ticket 34's exit table must say so. | You want one clean "bad setup is 2" rule and accept a test change. Then record it as a named exception and update the pinned test. |
| E4 | Parser meaning changes (C10) | Inline `2026-07-04T10:00` is text. `.nan` stays a float. Huge YAML integers drop the frontmatter | Datetime recognition, NaN becomes Null, integers survive (tickets 18, 19, 30) | **Approve three named exceptions**: inline datetime recognition, NaN to Null, and civil naive datetime. The huge-integer fix counts as a defect repair. Add a conformance case for each. | You prefer a stored string that the query layer coerces. Then drop the three exceptions and give up datetime sort on inline fields. |

Probe at `f2f5c219` on `/tmp/e4` with the release binary [V]:

- A YAML integer of 30 digits drops the whole frontmatter. Every other key in
  that block reads empty.
- Frontmatter `.nan` reads as `NaN`, and `nn == nn` matches nothing.
- Frontmatter `d: 2026-07-04T10:00:00` is a datetime and `d < 2026-07-05`
  matches.
- Inline `w:: 2026-07-04T10:00` stays text and `w < 2026-07-05` matches nothing.
- Inline `y:: 2026-07-04` already compares as a date.
- `traces trust` in an empty directory exits 0.

So E4 changes real behavior. The inline datetime change makes an inline field
behave like its frontmatter twin.

If you approve E1, E2 and E4 and decline E3, tickets 22, 25, 19 and 34 each
need one sentence. Ticket 16 gets one exceptions list that names each row.

### Proposed fixes, by cluster

"Real" means both sides conflict as written. "Reclassify" means I rate the item
lower than the scout did.

#### Admission and generations

| ID | Verdict | Proposed fix | Rejected alternative |
| --- | --- | --- | --- |
| G01 | Real | The owner publishes one admission record with config epoch, base id, schema state and frame. A request pins that record. A request arriving during an epoch change waits for the new record within a bound. Past the bound it gets a typed `Busy`. | Pin each input separately. That allows old index with new config. |
| G02 | Real | `Changed` means verified inputs differ. Untrusted bytes or a revoked grant give `NotAdmitted` with the trust action. A verified change rebuilds the epoch. The triggering request waits for it. | Reject every change. That breaks reload after a legitimate edit. |
| G03 | Real | The config service samples the global config stamp in the same admission step as the local file. Appearance, disappearance and change start a new epoch. A read error gives `NotAdmitted` with a typed cause. | Add a global watcher. That adds a source for no gain. |
| G04, BND-03 | Real | Follow ticket 31 row 12. The host loads schemas eagerly once per epoch. A broken bundle fails checks and class queries closed. Schema-free queries run. The CLI passes the raw source only. Ticket 33 A2 needs amendment. | Keep the lazy handle. It needs a new decision and a boundary type that rule 3 forbids. |
| G05 | Real | Tag each diagnostic job with a schema state id. A reload bumps that id. The host drops a result with an old id. | Fence by admission only. A schema-only reload slips through. |
| G06 | Editorial in effect | Only standalone operations sample a frame. A hosted or nested call receives the admission frame. | none |
| G07 | Real | The frame gets the zone on first use and memoizes it. A lazy result is consumed inside its request, so it never outlives the frame. State this in ticket 21. | Sample at admission. That adds a cost to requests that need no zone. |
| G08 | Real | See W01. | |
| G09, W03 | Real | No timer. A pending close proof resolves on the next admission. The admission step runs the eligible scan first. Midnight stays the one timer (BND-16, G18). | A one-shot deadline per proof. It adds timer state that nothing needs, because a closed buffer shows no diagnostics. |
| G10, W09 | Real | Each installed base gets a host-local id. The durable pair stays as the write precondition and as provenance. | Use the durable pair as identity. Two memory-only bases collide. |
| G11, W11 | Real | State two phases. A read-open serves refresh planning. A write transaction serves commit. No handle stays open during request reads. | |
| G12, W10 | Real | Count distinct retained generations, not requests. Requests have their own cap of 8 plus 64 waiting. At three generations, publication waits and coalesces. It never revokes a pin. Lazy results do not pin generations. | A hard third-pin `Busy`. It rejects requests that share the current generation. |
| G13 | Real | After merge, reject a custom week start other than Monday or Sunday when no minimum days value exists. | Invent a default. Ticket 30 gives none, and I will not make one up. |

#### Freshness, overlay and recovery

| ID | Verdict | Proposed fix | Rejected alternative |
| --- | --- | --- | --- |
| W01 | Real | Two tiers. A query serves the pinned view. If the last complete validation is older than B, it starts a background walk and the record carries a typed `Stale` flag until the walk ends. A scoped check never resets that age. Disk commit and proof certification run a complete synchronous check. See `evidence/blocker-research.md` section 1. | A synchronous walk at admission. A warm 50k-file walk took about 170 ms in my Python probe, which stalls the first request after a quiet period. A timer breaks the idle rule. A watcher cookie writes into the vault. Trusting the watcher alone lets a silent loss last forever. |
| W02 | Real | A scoped check plans in-memory work only. Disk commit and proof certification need a complete snapshot check, as ticket 25 line 209 says. | |
| W05, W06 | Real | A non-position query uses the last published view. Position queries wait up to 250 ms, then return `Stale`. A close step installs the base, retires proved snapshots and publishes the matching effective view in one fenced step. | Publish the bare base. That hides other open buffers. |
| W07 | Real | Name both clocks. Racy bit: wall clock against file mtime, with the 2 s margin. Proof gate: monotonic clock. For each proof path, read and compare bytes without the stat shortcut. Open buffers are few, so the cost is small. Git's rule is a stronger variant: compare mtime against the store file's own mtime, so both stamps share one clock. Choose it in the spec if the store sits on the vault filesystem. | Use one clock for both. They measure different things. |
| W12 | Real | Classify a reopened store as current, fit for replan or in need of rebuild. List replay only if a journal is adopted later. Mark `Durability::None` provisional in ticket 24 line 406. | Keep "replays". Ticket 36 adopts no journal. |
| W13 | Real | Relabel 12 to 65 ms as the old-layout no-change control. Measure first fresh query, first usable store and first durable store after an interrupt. Scope the 31-row loss claim to the tested stack. | |
| W14 | Real | A read that holds writer admission repairs quietly. A read that cannot get admission bypasses with one notice. A higher epoch never writes. Explicit `traces index` fails closed. | Repair in every reader. That makes readers race for the writer. |

#### Values and dates

| ID | Verdict | Proposed fix | Rejected alternative |
| --- | --- | --- | --- |
| F01 | Real | Sort and top-k use a total class order: civil, then instant, then period. Pinned-zone mixed comparison serves filters only. Ticket 29's probe shows a mixed comparator panics `sort_by` in 15 of 200 runs. | Convert civil to instant for sorting. No total order exists across a DST gap. |
| F02 | Reclassify to editorial | Ticket 30 already puts precision on `NoteFieldValue::Date`. Fix ticket 19 line 161 to say so. | |
| F03, C14 | Real | Write a civil datetime with no offset. Write an instant with its offset. Test fractional seconds in both. | Add an offset to civil values. Reparse then turns them into instants. |
| F04 | Real | `==`, `<` and `in` use the relation module, and mixed types give false. `sort` and `unique` use the total `SortKey` order. | |
| F07 | Real, gate | The select checker parses option text with the root `Link` parser. It compares by target plus subpath. A Markdown link and a wikilink to one target compare equal. Add a check case and a query case. | Wikilink only. Notes now produce all three syntaxes. |
| F08 | Real | Direct interpolation is display-only. `to_yaml` is the kind-preserving path. Test that `to_yaml` reparses to the same kind. | |
| F09 | Real | List membership is the existing `contains` operator. `in` stays for temporal period membership. Fix ticket 23 line 337. Define element-wise literal adaptation and null behavior. | A new operator. It adds surface for nothing. |
| F11 | Real | The guard checks for resolved layers, not for a class field. The global layer counts. Outline validation has its own guard. | |
| F14 | Real | Look up select metadata by entry, not by accepted value. Reject two options that compare equal as Links at construction. Keep value, label and extras per entry. | Allow duplicates with a first-wins rule. That hides a typing error. |
| F15 | Reclassify to deferred | Outline composition belongs to ticket 38, which is advisory. Add one handoff line. | |
| C13 | Real | A coarse literal against a point field means membership. Two values of the same precision compare exactly. Show one before-and-after row. | |
| C11 | Real, new shape | Drop "replace". Add `filename_date` as a new key. The default must keep today's filename-first `file.day`. Confirm what `derive_day` parses, then choose the default. An `off` default would change behavior. | |
| C09 | Real | Mark the schema format Migratable. The change ledger lists `description`, `[binding]`, global layer and values-file reads as rows. | |
| C15 | Real | One spelling: `schema.class.conflict`. Ticket 34 owns the registry. Ticket 20 maps its internal name to that code. | |

#### Boundaries and types

| ID | Verdict | Proposed fix | Rejected alternative |
| --- | --- | --- | --- |
| BND-01, BND-02 | Real | Rewrite rule 7: no module discovers ambient state. Named adapters touch the OS with paths their caller gives them. The list is: host, dialog, path I/O, redb adapter, select-file reader, template I/O seam and config state-home adapter. | A longer exhaustive list in each ticket. Rule 7 is the one owner. |
| BND-04 | Real | Put a plain `ClassName` and hierarchy type in the vocabulary layer. Both `schema` and `query` read it. The host builds it. | Let `query` own it. Then `schema` imports an engine. |
| BND-05 | Real | Keep `render` and `write` internal. The host exposes the checked operation. A public `write` could skip the check. | |
| BND-06 | Real | `diag` stores the path locator as an owned canonical string. This keeps `diag` in Foundation. | Import `RelativePath`. That is an upward edge. |
| BND-07 | Reclassify to deferred | Heading checks are advisory in ticket 38. Name the DTO home when that work is adopted. | |
| BND-10 | Real | Ticket 33 line 183 becomes: reject-severity violations exit 1. | |
| BND-11 | Real | Share native validation and confinement only. Scan, watcher and overlay apply scan eligibility. Inspection can name the project root. | |

#### Compatibility and release

| ID | Verdict | Proposed fix | Rejected alternative |
| --- | --- | --- | --- |
| C04 | Real | The init hint goes to stderr. Init keeps exit 0. | |
| C05 | Real | Copy the unchanged predicate into ticket 16. Mark the restored-mtime canary as old behavior on Unix. Add the Windows gap and the verify path. | |
| C08 | Real | Promise no rebuild only when the store identity matches. A dependency patch can change the fingerprint. Qualify ticket 39 lines 167 to 169. | |
| C12 | Real | Ticket 31's final planned path governs preview, check, dry run and write. Mark ticket 20 lines 278 and 279 superseded. | |
| C16 | Real | `traces index` prints its replacement notice before it replaces the store. If replacement fails, it prints the failure instead. | |
| C18, C19 | Real | Each tag's README advertises the command that its tag supports. Before the split: root package `traces`. After: `--path crates/traces-cli` and `cargo package -p traces-cli --list`. The gate tests the advertised line. | Block the first release on the split. That delays release for no reason. |
| C21 | Real | Crate-list changes follow the normal next-release rule. A change-table row means a minor bump. The check enforces order only. | |
| C23 | Real | A legacy root-only grant becomes Untrusted when a config appears. The user runs `traces trust`. Existing config grants stay valid. Test a missing file, a new file and an unchanged hashed grant. | Migrate the grant. That could admit an unchecked config. |

### What I rate editorial among the 60

F02, F15, BND-07 and G06 are lower than the scout rated them. About 40 of the
60 reduce to a missing sentence or a stale cross-reference. About 8 are real
design gaps: G01, G04, W01, W07, W12, W14, F01 and F14. The four items in the
first table need you.

### Not verified

I ran `traces trust` in an empty directory and got exit 0 (E1). I did not probe
the E4 parser claims. They come from tickets 18, 19 and 30 only.

I did not run a probe for the timing and memory claims. The gate list still
holds those. I did not test the F07 equality case on source. I did not read the
tickets cited only in the scouts' quote pairs outside those quotes.

## Addendum audit (second scout pass)

Source: scout run b4f34a43, output artifact copied from the session store.
Quotes were not re-verified by script. Only the rows below were read by me
from the scout table. Status: proposals. No ticket text changed from this pass.

### Pattern

Each addendum says it supersedes older conflicting text. The scout found 23
rows where older text still says the opposite. Two classes exist.

1. **Stale text that the addendum supersedes.** A reader meets the old line
   first. Fix: edit or strike the old line in place.
2. **True conflicts.** The addendum clashes with a decision in another ticket.
   These need a choice before the edit.

### True conflicts (need a decision)

| ID | Addendum | Conflicting text | Question |
|---|---|---|---|
| A1 | 25: no handle open during request reads (G11) | 24:433-437 pins one read transaction through candidate selection and fingerprint validation | Keep the read pin inside one query. Narrow G11 to "no handle outlives the request". |
| A2 | 25: higher epoch never writes | 34:101-102,217 and 25:448-449 let an older binary replace a newer store after one notice | Pick one. Option 1: explicit `traces index` replaces with notice. Option 2: it fails closed. |
| A3 | 28: derived id is host-local | 29:1379-1380 memo key uses the base pair and `derived_id` | Keep the durable pair in the memo key. Use the host-local id for pins only. |
| A4 | 31: dry run opens no prompt | 31:166-169 plans the path once after the collision prompt | The check dry run must skip the collision prompt. Say so in ticket 31. |
| A5 | 31: `sort` uses total key order | 31:185 sends sort and unique through the relation module | Fix 31:185. Sort and unique use the sort key. |
| A6 | 21/31: lazy result consumed inside request | 21:111-114 and 31:481-486 let lazy results keep the frame | Keep the older rule. Drop the claim from the 21 addendum. |
| A7 | 33: verified change builds a new epoch | 21:99-102 rejects a changed local config | Narrow 21: a changed config is rejected only when unverified. |
| A8 | 34: `check --template` runs a static check | 20:188-190 and 31:464-465 reject static template analysis | Reverse the old rejection. The user approved the check. |
| A9 | 25: freshness row | 16:79 says restored mtime stays stale | Update ticket 16. This is the old C8 item. |

### Stale text (edit in place)

F01 (30:690-692), F02 (21:157 `CalendarPeriod`), C13 (29:104-106), F11
(20:186-187 and 31:462-463), C15 (20:95-96,111-113 spelling), standalone frame
(31:480-482), legacy grant (22:128-129), snapshot wording (24:109-110, 25:9-10),
W14 (24:371-375), idle proofs (28:739-740,1058-1060, 25:576-577, 33:540-541),
publish wait (28:674-675), week start (30:814-816), rule 7 text (35:293-296),
hierarchy home (20:166-169), install lines (39:303-307,331,381-384, 35:439-440).

### Limits

Install lines (39) and the C19 install fix remain unresolved in text.

### Research on the nine conflicts (proposals, not applied)

Evidence tags: [V] verified in source or by probe, [P] proposed target.

#### A1 read handle (G11)

- Ticket 24:433-437 [V text] pins one read transaction per cold query. A host
  snapshot cannot read facets lazily from a newer store generation.
- My addendum sentence "No handle stays open during request reads" is wider
  than the evidence. Ticket 28 gives host generations rows that own
  `Arc<FileEntry>`, so a published generation needs no handle.
- **Recommend:** replace the sentence with "A read transaction lives for one
  cold query or one refresh plan. A published host generation holds none."
  Add a test that asserts no open transaction after a host generation
  publishes. Reverse if a host generation must read facets lazily.

#### A2 higher epoch and `traces index`

- Tickets 16 (change row), 25:448 and 34:101,217 already decide that an older
  binary replaces a newer store after one stderr notice. My addendum
  contradicted three decided sources with no new evidence.
- The store is derived and rebuildable. Fail-closed leaves a downgraded user
  with a command that refuses and no repair path except deleting the file.
- **Recommend:** a read never writes a higher-epoch store. Explicit
  `traces index` replaces it after one notice, and fails only when it cannot
  persist. Remove "fails closed" from the 25 addendum.

#### A3 base identity

- [V text] 28:573-574 says a persisted revision alone cannot identify a
  fresh-parse fallback snapshot. 28:1028-1030 says a result without an overlay
  names the base pair. Two fallback snapshots then share one name.
- `derived_id` is already a process-wide, never-reused counter (28:1032-1034).
- **Recommend:** allocate a host-local `generation_id` at every base install
  and every overlay change. Memo keys and pins use only this id. Results report
  the durable base pair as provenance. This removes the `derived_id` value 0
  special case. Smallest alternative: add a base-install counter as a fourth
  triple element. It keeps 0 and costs one more field in each key.

#### A4 dry run prompts

- [V] `src/template/service.rs:30-36,48`: `WriteMode::DryRun` skips file
  writes only. Every `ui.*` call still reaches the `DialogProvider`, and the
  docs say "Do not use DryRun for this purpose". My addendum claim was wrong.
- [V] The collision prompt never runs in dry run (service.rs:176-190), so
  ticket 31's plan-once rule does not conflict.
- **Recommend:** `check --template` uses `WriteMode::DryRun` together with the
  unattended `DialogProvider` from ticket 21/33 A11. An unanswered prompt
  becomes a `template.check.prompt_unanswered` diagnostic, with the check of
  later content marked "not checked". Fix the wording in tickets 34 and 31.

#### A5 sort

- [V] Earlier probe: a non-transitive comparator panicked `sort_by` in 15 of 200
  shuffles (F01). Ticket 31:185 routes `sort` through a mixed-false relation.
- **Recommend:** `==`, `<` and `in` use the relation module. `sort` and `unique`
  use the total sort key. Edit 31:185 in place.

#### A6 lazy results

- Ticket 21:111, 29:76 and 31:481 keep the frame and plan on a lazy set. 29:18
  says a lazy set holds an `Arc` of the base. A held `Arc` keeps a generation
  alive, so my "does not pin a generation" is false.
- **Recommend:** keep the 21/31 rule. A lazy set holds frame and generation
  until it drops. The generation cap counts every live generation. The host API
  returns materialized values only, so no set escapes a request. Add a gate
  that fails if a host operation returns a lazy set. Remove the sentence from
  the 21 and 33 addenda.

#### A7 changed config

- 22:128 gives trust states Untrusted, Stale, Trusted. A content change makes
  a grant Stale. `admit` returns current, changed or an error (22:190).
  Changed therefore means a trusted state with a new digest, for example after
  a fresh `traces trust`.
- Ticket 21:99-102 "Reject changed or revoked local config" reads as a ban on
  using the old parsed value. It does not ban a new epoch.
- **Recommend:** narrow 21 to "Reject a Stale, Untrusted or revoked config.
  Use a trusted changed config only through a new epoch (ticket 33 B2)."

#### A8 static check

- Ticket 20:188-190 rejects static analysis of frontmatter in template source.
  My addendum's "static check" parses the template and checks helper calls,
  which is a different thing but invites the same rejection.
- minijinja reports syntax errors when it compiles the template. Unknown
  helpers fail only on an executed path.
- **Recommend:** define "static" as template compile (syntax) only. The dry
  run supplies the rest. State that ticket 20's rejection of frontmatter
  analysis stands. Reverse if the user wants helper-name checks on untaken
  branches. That needs an AST walk and costs a new maintained surface.

#### A9 restored mtime

- [V] Probe on macOS (this machine): after a same-size edit and `touch -r`
  restore, mtime is equal and ctime advances by one second.
- [V] The source has no inode ctime today. The `ctime` query alias means
  `created_at`. Ticket 25 is a target, not a current pass.
- **Recommend:** edit the ticket 16 row. A restored-mtime edit is detected on
  Unix through inode change time, the Windows gap stays, and the canary changes
  to expect detection on Unix. Name the field `inode change time` in tickets to
  avoid the `ctime` alias clash.
