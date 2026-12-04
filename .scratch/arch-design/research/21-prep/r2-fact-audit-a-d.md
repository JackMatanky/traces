# Round-2 fact audit: a-code-inventory, b-prior-decisions, c-digest-lessons, d-external-precedent

Adversarial re-verification of round-1 evidence for
[explicit execution context and ambient state](../../tickets/21-ambient-environment-and-execution-context.md),
to the round-2 standard of [the prep brief](./brief.md), sections 0 and 0.1.
Every repo claim was re-derived from source this session; every external claim
was checked on docs.rs or the cited primary page unless the verdict says
otherwise. Counts were recounted at HEAD `6cfd8b52` (the brief cites `d6b63e0d`;
no audited claim drifted between the two).

Verdicts: CONFIRMED (reproduced from source), CONFIRMED-WITH-CAVEAT (true as
stated, wording or a sub-part needs correction), WRONG (false as stated),
UNSUPPORTED (could not reproduce from the cited source this session; may still
be true). Provenance: (R) ratified by the user, (D) derived by an agent, (C)
contradicted by code. "Brief" is [brief.md](./brief.md).

## 1. Claim table

### From a-code-inventory

| # | Claim | Cited | Verdict | Re-derivation |
|---|---|---|---|---|
| a1 | 24 direct production `local_zone()` sites: 3 datetime, 1 point, 9 filter, 11 template date | a:23, brief:60 | CONFIRMED | Recount identical: `datetime.rs` 128,192,342; `point.rs` 780 (in `local_zone_for_calendar`); `filter.rs` 386,399,411,435,640,646,673,699,761; `template/engine/date.rs` 121,132,184,254,346,449,474,697,799,928,987. All other `local_zone()` matches are in test modules. |
| a2 | 3 production `Timestamp::now()`, all template date, at 162,1010,1026 | a:24,62 | CONFIRMED | 162 (shorthand anchor), 1010 (`is_past`), 1026 (`is_future`); line 2326 is a test. |
| a3 | Only three direct `std::env::var*` expressions in `src`: `dirs.rs:193`, `env_vars.rs:9,29` | a:17 | CONFIRMED | `git grep std::env::var -- src` returns exactly those three lines. |
| a4 | Those reads cover nine keys plus two `TRACES_*` keys | a:17 | CONFIRMED | `dirs.rs` reads HOME, USERPROFILE, HOMEDRIVE, HOMEPATH (62-79), XDG_CONFIG_HOME (93,104), APPDATA (117), XDG_STATE_HOME (128,140), LOCALAPPDATA (153), TRACES_STATE_DIR (163); `env_vars.rs` reads TRACES_CEILING_DIRS (9), TRACES_IGNORED_DIRS (29). |
| a5 | ZoneGuard: 98 call sites in 87 enclosing functions; per-file 33/33 datetime, 26/24 point, 17/8 mod, 14/14 template date, 3/3 zone, 2/2 filter, 2/2 date, 1/1 field | a:122,131-139 | CONFIRMED | Script recount exact on every number. Textual occurrences at `mod.rs` 55,78,81 and `datetime.rs` 55 are doc-comment examples; excluding them (as the inventory does) reproduces 98/87. |
| a6 | ZoneGuard is test-only/test-utils and thread-local | a:23,122 | CONFIRMED | `mod.rs:57` `#[cfg(any(test, feature = "test-utils"))]`; `thread_local!` at 198-203. "Test-only" is right for the shipped binary; a `test-utils` build also carries it. |
| a7 | CwdGuard: 29 sites / 29 functions, test-only; init 8, mod 10, completions 3, cwd/index/table/task/template/trust/untrust 1 each, `index/entry.rs` same_dir 1 | a:121,141-148 | CONFIRMED | Grep recount = 29; struct and `CWD_TEST_LOCK` are `#[cfg(test)]` (`cwd.rs`:55-67). |
| a8 | `Cwd::new` is the only production `env::current_dir` call, clippy-enforced | a:68 | CONFIRMED | `cwd.rs`:27-33 (`#[expect(clippy::disallowed_methods)]`); `clippy.toml`:93 bans `std::env::current_dir`. |
| a9 | `clippy.toml` bans only `current_dir`/`set_current_dir` among ambient reads; no `env::var*`, `Timestamp::now`, or `try_system` bans | brief:81-82 | CONFIRMED-WITH-CAVEAT | `clippy.toml`:90-98 bans seven methods; the two env/cwd entries are the only ambient ones, but the file also bans `process::exit`, `mem::forget`, `fs::canonicalize`, `thread::sleep`, `panic::catch_unwind`. The brief's sentence is right in context; quote it with that scope. |
| a10 | `ConfigService::at` replaces only the two store roots; `load` and static `trust_subjects` each build `ConfigLocator::from_env` | a:156, brief:70-71 | CONFIRMED | `service.rs`:60-65 (`at`), 97-100 (`load` calls `from_env`), 194-199 (`trust_subjects` is an associated function without `&self` and calls `from_env`). |
| a11 | Two walkers share the global ignore set: index scan and trust subtree discovery | a:155, brief:72-73 | CONFIRMED | `index/service.rs`:425 and `config/discovery.rs`:158 both call `env_vars::is_ignored_dir`; the set is the `LazyLock` `IGNORED_DIRS` (`env_vars.rs`:25-38). The walk root is exempt from pruning only in discovery (`discovery.rs`:143-145); the index scan does prune by name at every node. |
| a12 | `FileMeta.day` is zone-derived at index time (filename date prefix, else creation time through the local zone) | a:26,154 | CONFIRMED | `file.rs`:74,88-98; `DateValue::try_from(SystemTime)` converts to "the calendar day `time` falls on in the local zone" (`temporal/date.rs`:172-192); runs inside `scan_file_metadata` on `par_iter` (`service.rs`:437). |
| a13 | Naive frontmatter datetimes resolve to instants during parallel index parse on Rayon workers | a:31,154 | CONFIRMED | `service.rs`:331-337 `par_iter` → `parse_markdown` → `metadata.rs`:56-74 `FieldValueRef::from` (`field.rs`:769-798, `DateTimeCoercion::Classify` at 782) → `DateTimeValue::parse_iso` → `DateTimeInput::resolve` → `from_local` in the process zone (`datetime.rs`:559-572); explicit offsets bypass (`Absolute`, 564-566). |
| a14 | This contradicts a literal reading of [coercion and comparison policy](../../tickets/19-coercion-and-comparison-policy.md) as current behavior; it is a future cutover | a:154 | CONFIRMED | Ticket 19's Answer lists "naive datetimes are civil" under "Deliberate behaviour changes" (:180-188) and "The cache holds no machine state" (:94-100) is the destination. The code contradicts the decision, not the ticket's own text; a and the brief word this correctly, b does not (see R1). |
| a15 | A main-thread ZoneGuard does not reach Rayon workers; TLS overrides cannot supply worker zone | a:31,103,158 | CONFIRMED, sharpened | The override is `thread_local!` (`mod.rs`:198-203), so workers fall through to `TimeZone::try_system`. Sharpening round 1: zone-dependent code runs on Rayon workers only in the index build path (a12, a13). The query read path is zone-free: postcard deserialization uses the default `Passthrough` coercion (`field.rs`:971-978), and stored `DateTimeValue` payloads are offset-bearing timestamps. The `rayon::join` in `query/service.rs`:139-159 is therefore not a zone hazard today, though it is a placement hazard for any future zone read inside store reads. |
| a16 | `QueryService::run` evaluates its plan eagerly; `QuerySet::filter` appends a transform that runs on first read through a `OnceLock` | a:87, brief:74-75 | CONFIRMED | `service.rs`:113 `QuerySet::new(plan.run(rows))` is eager; `results.rs`:467 `OnceLock` field, 484-491 `get_or_init`, 538-541 `filter` pushes. Nuance: every `push` (520-529) installs a fresh `OnceLock`, so the first read after appending re-runs the whole plan. |
| a17 | 10 named subcommands; only Init and Template consume the dialog provider; eight match arms ignore it; `-i` also supplies it to Template | a:78 | CONFIRMED | Variants at `cli/mod.rs`:149-173; dispatch 181-208 forwards the provider only to Init (187) and Template (203); the `-i` arms are 129-134. |
| a18 | (brief) "dialog Arc passed to 10 arms, 2 use it" | brief:63 | WRONG | The Arc is a parameter of the two dispatch functions and is forwarded to 2 of 10 match arms plus the two `-i` arms. a's own text is correct; the brief's compression overstates today's threading. Correct before H5 quotes it. |
| a19 | Composition root is `cli/mod.rs`:223-227 | a:78,95 | CONFIRMED | `pub fn run()` at 224-228 (attribute at 223): `Arc<TerminalDialogProvider>`, `ConfigService::new()`, `Cli::parse()`. |
| a20 | Index database is project-local `.traces/index.redb`; the state dir holds only trust/tracker stores | a:74, brief:68-69 | CONFIRMED | `index/mod.rs`:48; scan skips it (`service.rs`:423,433); `TRACES_STATE_DIR` feeds only `TRACKED_CONFIGS`/`TRUSTED_CONFIGS` (`dirs.rs`:162-190). |
| a21 | e2e Sandbox: `env_clear`, PATH/SystemRoot/TEMP/TMP passthrough, `TRACES_STATE_DIR`, `TZ=UTC`, child cwd pinned | a:124 | CONFIRMED | `tests/e2e/support.rs`:266,281 (`("TZ", OsString::from("UTC"))`), 293 `env_clear`, 234 SystemRoot/TEMP/TMP. |
| a22 | env_policy has five ordinary and two ignored child-only tests | a:124 | CONFIRMED | Recount: 7 `#[test]`, 2 `#[ignore]` in `tests/e2e/env_policy.rs`. |
| a23 | No serialized nextest group; no `serial_test`/`temp-env` | a:125 | CONFIRMED | `.config/nextest.toml` has no serialized section; both crates are absent from Cargo.toml and Cargo.lock. |
| a24 | Sort precomputes one sort key per row per term; the comparator uses precomputed keys | a:27 | CONFIRMED | `sort.rs`:63-95 `keys_for`/`key_for_term`; 103-133 `compare_keys`; 137-145 `sort`. |
| a25 | `file.cday`/`file.mday` convert to the local date at field resolution; ctime/mtime stay instants | a:27 | CONFIRMED | `results.rs`:281-298 (`DateValue::try_from` → `local_date`); 271-280 and 299-306 use `DateTimeValue::try_from` (no zone). |
| a26 | Commit `0dce868d` removed the process-wide RwLock override, `ZONE_LOCK`, and `ThreadZoneRestore`; the override is now TLS | a:158 | CONFIRMED | `git show 0dce868d`: removed `static ZONE_OVERRIDE: RwLock<Option<TimeZone>>`, `ZONE_LOCK: Mutex<()>`, `ThreadZoneRestore`; the commit message reports nextest process isolation had masked a same-process zone race. |
| a27 | Test HOME hack at `dirs.rs`:81-83 | a:11,123 | CONFIRMED | `#[cfg(test)] static HOME = CARGO_MANIFEST_DIR/test`. |
| a28 | `SystemTime::now()` at `file.rs`:114,135 is gated to test fixtures | a:26,62 | CONFIRMED | Both sit inside `#[cfg(any(test, feature = "test-utils"))]` constructors. |
| a29 | "20+ signatures if threaded everywhere" is a scenario, not a measured codemod count | a:89,115 | CONFIRMED | Correctly self-labeled; keep it labeled. |
| a30 | Query path is about 9-11 frames from command helper to deep evaluation | a:85 | CONFIRMED-WITH-CAVEAT | Chain endpoints verified (`cli/mod.rs`:335-365, `query/service.rs`:105-170, `plan.rs`, `grammar/filter.rs`); the number is a reasoned chain length, not a measured diff. |
| a31 | Date namespace registers free functions that constructor injection cannot reach | a:112 | CONFIRMED | `is_past`/`is_future` are free functions (`date.rs`:1009-1027) called by namespace object methods without engine state. |
| a32 | Template index cache lives in render-local typed extensions, reset per render | a:71,159 | CONFIRMED | `template/engine/query.rs`:205-234 doc plus `cache::cached(state, ...)`. |

### From b-prior-decisions

| # | Claim | Cited | Verdict | Re-derivation |
|---|---|---|---|---|
| b1 | [Schema note typing and validation](../../tickets/20-schema-note-typing-and-validation.md) Answer (:66-72) says "Use cases are functions with explicit inputs, not a held context object" | b:23-24 | CONFIRMED (text), status flaw | Verbatim at :72. Provenance (D-leaning): its only upstream, [IWE core and hosts research](../12-iwe-core-and-hosts-architecture.md):278-279, says "explicit functions **or thin structs** (`DocumentFinder`), not heavy context objects" (verbatim, verified); the Answer dropped "or thin structs". Brief 0.1 withdraws the functions-only reading, but b still encodes it (b:26-27, and item 18 at b:109-111). See E1. |
| b2 | Ticket 19 (:94-100) makes naive datetimes civil and puts an explicit zone at sort-key/operand build; (:190-201) hands zone, `today`/`now`, and the default zone to ticket 21 | b:30-35 | CONFIRMED | Both ranges read; :200-201 names ticket 21 explicitly. |
| b3 | [Compatibility envelope](../../tickets/16-grilling-compatibility-envelope.md):20-53: sole consumer, Frozen/Migratable/Free tiers, trust-before-parse Frozen, index layout Free | b:11-16 | CONFIRMED | Answer table at :28-45 matches each assignment; visibility rule at :47. |
| b4 | [Trust and tracking ADR](../../../../docs/adr/0002-config-trust-and-tracking.md):105-116: trust checked before parsing; both stores injectable at a temp state dir | b:52-54 | CONFIRMED | :107-111 (gate at config load), :116 verbatim "Both stores are injectable (test point at a temp state dir)". |
| b5 | [Interactive functions ADR](../../../../docs/adr/0001-minijinja-interactive-functions.md):28-42: lazy interactive functions via `DialogProvider`; `PresetDialogProvider` for tests/MCP/CI | b:54-56 | CONFIRMED | :30-42, including the `is_terminal()` fallback living in the terminal provider. |
| b6 | [Error presentation ADR](../../../../docs/adr/0004-cli-error-presentation.md):35-45,63-67: CLI owns miette presentation and exit; no new exit taxonomy | b:56-57 | CONFIRMED | Decision :35-45; :63 states the closed exit set. |
| b7 | `IndexFingerprint` covers ten of fifteen settings; schema files excluded; `Config::hash` is dead | b (items 13, 34) | CONFIRMED | `SETTING_COUNT = 10` (`index/fingerprint.rs`:38); bundle slots: 1 root + 3 templates + 2 schemas + 7 frontmatter + 2 tasks = 15 (`digest.rs`, `frontmatter.rs`:322-353, `schemas.rs`:132-135, `tasks.rs`:174-177, `templates.rs`:83-87); `Config::hash` is `cfg_attr(not(test), expect(dead_code))` (`config/model.rs`:152-162). |
| b8 | Jiff system-zone discovery has an internal RwLock/TTL cache, not a fresh OS call per leaf; 5 minute TTL | b:38-39 (item 10), brief:79-80 | CONFIRMED | jiff 0.2.38 source `tz/system/mod.rs`: `static TTL: Duration = Duration::new(5 * 60, 0)` and `static CACHE: RwLock<Cache>`. Note there is a short RwLock critical section per `system()` call; and because the cache expires, a long-lived host's system zone can silently change mid-session. |
| b9 | Ticket 21's question describes `Cwd`/`CwdGuard` as "judged sound as a single audited boundary" | b:59-60 | CONFIRMED (text), status flaw | The phrase is in the open ticket's Question facts ([ticket 21](../../tickets/21-ambient-environment-and-execution-context.md):17-18), i.e. (D), not a user ruling. Research 04's removal proposal is also (D). No (R) ruling exists in either direction. See E2. |
| b10 | Ticket 21 :31-43 records the old zone-persisted premise and the ticket-19 correction | b (item 31) | CONFIRMED | :33-35 (old premise), :38-43 (correction: civil, evaluation-only, no clock/zone in comparisons, decide default zone). |
| b11 | A zone change should not force cache invalidation | b:87-89 (item 13) | REASONING GAP | True only after ticket 19's cutover. Today a zone change does alter persisted derived data (a12, a13) with no invalidation trigger; b states the post-cutover rule without the interim hazard. See E4. |

### From c-digest-lessons

| # | Claim | Cited | Verdict | Re-derivation |
|---|---|---|---|---|
| c1 | Obsidian Tasks reconstructs the query after midnight to re-apply relative dates | c:4-10,56-64 | CONFIRMED | Digest 19364-19388: "Reloads the query after midnight ... Creating a new query object from the source re-applies the relative dates to 'now'"; local midnight via `setHours(24,0,0,0)` plus a 1000 ms buffer; the timeout re-arms itself. |
| c2 | Tasks `DateParser.parseDate` calls `moment(chrono.parseDate(...)).startOf('day')` | c:30 | CONFIRMED | Digest 4934-4944. |
| c3 | Dataview `DATE_SHORTHANDS` call `DateTime.local()` per shorthand | c:29 | CONFIRMED | Digest 7642-7666. |
| c4 | `datePlus` invokes shorthands at parse time | c:29 | CONFIRMED | Digest 7950-7954 maps to `DATE_SHORTHANDS[d]()` inside the parser combinator. |
| c5 | Parsed explicit zones use `setZone(..., keepLocalTime)` | c:29 | CONFIRMED | Digest 7938-7942. |
| c6 | Dataview's refresh gate is the index revision; midnight alone does not satisfy it | c:7-10 | CONFIRMED-WITH-CAVEAT | Digest 11993-12009: predicate is `lastReload != index.revision && isShown() && refreshEnabled`. A DOM re-insertion (`onNodeInserted`) also triggers refresh; still non-temporal, so the midnight conclusion holds. The summary should mention the second trigger. |
| c7 | IWE note creation samples one `Local::now()` and formats four `today`/`now` variables from it | c:31,47-55 | CONFIRMED | Digest 13818-13833; it also reads a configured locale. |
| c8 | IWE's LSP `Server` holds `override_now: Option<SystemTime>` | c:31 | CONFIRMED-WITH-CAVEAT | Digest 39262-39272 (struct field). The attach-action call sites (40201-40203, 42338-42341) were not opened this session. |
| c9 | IWE `load_config` resolves from `env::current_dir()`; `schemas_dir_in`/`workspace_path_in` accept explicit paths | c:31 | CONFIRMED | Digest 1274-1301. |
| c10 | IWE's LSP uses cwd even after parsing initialize params | c:76-85 | CONFIRMED | Digest 38803-38822: `env::current_dir()` is read after `InitializeParams` is deserialized and becomes the workspace base. |
| c11 | zk has live and frozen date providers; `TimeFromNatural` still reads ambient `time.Now()` and `time.Local` | c:32,65-75 | CONFIRMED | Digest 19565-19626. Sharpening: `TimeFromNatural` takes no provider argument, so the provider is bypassed, not partially eliminated. |
| c12 | zk `NewContainer` loads global config and mutates `ZK_NOTEBOOK_DIR` | c:32,66-70 | CONFIRMED-WITH-CAVEAT | Digest 12539-12559 (`os.Setenv`). The `OSEnv` callback claim (12650-12664) was not opened. |
| c13 | markdown-oxide samples `Local::now()` once per completion | c:33 | CONFIRMED-WITH-CAVEAT | Digest 3892. The "samples again per formatting call" claim (4679-4692) was not opened. |
| c14 | Marksman accepts all workspace folders, falls back to `RootUri` then `RootPath` | c:34,76-85 | CONFIRMED | Digest 11027-11050. |
| c15 | rumdl dates lint-cache entries with `Utc::now().timestamp()` | c:35 | CONFIRMED | Digest 757. |
| c16 | Templater `tp.date.now/tomorrow/yesterday` call ambient Moment when the function runs; optional reference for `now` | c:37 | CONFIRMED | Digest 2464-2510; `moment(undefined)` is current time, each call independent. |
| c17 | obx pins the Obsidian settings path in `OnceLock<PathBuf>` | c:41 | CONFIRMED | Digest 165-185. |
| c18 | Dataview preview calls `DateTime.now()` (932-966) | c:29 | UNSUPPORTED here | Range not opened this session. |
| c19 | Tasks tests use jest fake timers (full digest 53572-53577) | c:30,65-70 | UNSUPPORTED here | Range not opened; the src-digest citations above all stand. |

### From d-external-precedent

| # | Claim | Cited | Verdict | Re-derivation |
|---|---|---|---|---|
| d1 | Traces locks jiff 0.2.38 | d:12 | CONFIRMED, sharpened | Cargo.lock pins 0.2.38; Cargo.toml:128 is `jiff = { version = "=0.2.38", default-features = false, features = ["std", "tz-system", "tzdb-bundle-always"] }`. |
| d2 | `Timestamp::now` samples system time; `Zoned::now` samples time and the system zone (via `TimeZone::system` internally) | d:12-15 | CONFIRMED | docs.rs: `now()` "Returns the current system time as a timestamp"; `Zoned::now` "Returns the current system time in this system's time zone"; TimeZone page: "`TimeZone::system` is what's used internally for retrieving the current zoned datetime via `Zoned::now`". |
| d3 | `Timestamp::now().to_zoned(zone)` is a documented specified-zone alternative | d:13-17 | CONFIRMED-WITH-CAVEAT | `to_zoned(Self, tz: TimeZone)` exists and the Timestamp page says a timestamp "needs to be combined with a `TimeZone` ... via `Timestamp::in_tz` or `Timestamp::to_zoned`". The docs never print the literal idiom; drop the quote marks. |
| d4 | Instant-to-zone conversion is unambiguous; civil-to-instant may gap or fold; `to_zoned` uses `Compatible` disambiguation | d:18-23 | CONFIRMED | "attaching a time zone to a timestamp is always unambiguous"; "`TimeZone::to_zoned` ... automatically uses the `Disambiguation::Compatible` strategy". |
| d5 | `Zoned::start_of_day` returns the first instant, not necessarily midnight; São Paulo 2015-10-18 began at 01:00; fallible | d:24-28 | CONFIRMED | "returns the first instant of a day, which might not be midnight"; parse example `2015-10-18[America/Sao_Paulo]` → `01:00:00-02:00`; signature `Result<Zoned, Error>`. |
| d6 | `try_system` reports failure; `system()` returns the unknown zone on failure or disabled `tz-system`; unknown is zero-offset, prints `Etc/Unknown`, and is not explicit UTC | d:29-34, brief:78-80 | CONFIRMED | Source: `system()` = `try_system` or `TimeZone::unknown()` with a `WARN`; doc: "An unknown time zone behaves like `TimeZone::UTC`, but will print as `Etc/Unknown`". |
| d7 | (new) jiff 0.2.38's `try_system` doc says `system()` "falls back to `TimeZone::UTC` automatically" | NEW finding | WRONG in the upstream docs; d is right | The `try_system` doc text contradicts the implementation (`system()` falls back to `TimeZone::unknown()`, warning "falling back to `Etc/Unknown` (which behaves like UTC)"). Anyone auditing d against `try_system`'s doc will see a false contradiction. Cite the source lines, not that sentence. See E6. |
| d8 | Detection probes `TZ` (all platforms; IANA name, TZif path, or POSIX rule), `/etc/localtime` on Unix, platform-specific otherwise; invalid `TZ` makes `try_system` fail; containers may lack zoneinfo | d:35-38 | CONFIRMED | Source docs: TZ overrides on all platforms; "When `TZ` is set to an invalid value, then this routine returns an error"; `/etc/localtime` on Unix, Android property, Windows API plus CLDR; platform notes recommend installing tzdb or enabling `tzdb-bundle-always`. |
| d9 | `TimeZone` is immutable, cheaply cloneable; changed tzdb data is visible only after re-requesting | d:40-43 | CONFIRMED | TimeZone page sections. |
| d10 | Convenience lookups use the global database; a custom database can be supplied to parsers | d:44-48 | CONFIRMED-WITH-CAVEAT | `in_tz` takes a name (global db); TimeZoneDatabase docs confirm custom copies via `parse_zoned_with`/`to_zoned`. `from_dir` was not pinned this session. |
| d11 | Jiff 0.2.38 default features include `tz-system`, `tzdb-zoneinfo`, `tzdb-concatenated`, `tzdb-bundle-platform`, `tz-fat`; `tzdb-bundle-always` bundles everywhere; WASM clock needs `js` | d:49-53 | CONFIRMED for the crate, WRONG-IN-CONTEXT for Traces | The docs.rs feature matrix matches. But Traces disables defaults and enables `std`, `tz-system`, `tzdb-bundle-always` (d1). Consequences: the release artifact bundles the tzdb, so IANA identifiers resolve without system zoneinfo (the stripped-container worry in brief Q2/T3b-B is already answered by this project's own features, at the price of bundled-tzdb staleness); `tzdb-zoneinfo` is off; `tz-fat` is off. See E3. |
| d12 | Chrono 0.4.45 `Local::now`; `TimeZone` is a conversion trait, not an injectable clock | d:54-60 | CONFIRMED-WITH-CAVEAT | Semantics standard; the exact patch version was not pinned this session. |
| d13 | time 0.3.55 `now_local() -> Result<_, IndeterminateOffset>`; `refresh_tz_unchecked` documents global soundness limits | d:61-64 | CONFIRMED | docs.rs time latest is 0.3.55; `refresh_tz_unchecked` page sections: "Safety", "Soundness is global", "Forward compatibility". |
| d14 | dirs 7.0.0 `state_dir()` is `None` on macOS and Windows; Linux uses `XDG_STATE_HOME` or `~/.local/state` | d:80-83 | CONFIRMED | docs.rs table. |
| d15 | dirs 7.0.0 `config_dir()` on macOS is `$HOME/Library/Application Support` | d:80 | CONFIRMED | docs.rs table. Traces's macOS `STATE_HOME` fallback (`dirs.rs`:138-142) matches the `dirs` config convention, not a `dirs` state API. |
| d16 | etcetera 0.11.0 `choose_base_strategy()` picks Xdg off Windows, "the convention used by most CLI applications" | d:89-94 | CONFIRMED | docs.rs page; not Traces's macOS default. |
| d17 | home 0.5.12 exposes `env::Env { home_dir, current_dir, var_os }`; Cargo/rustup-scoped stability | d:99-103 | CONFIRMED | docs.rs trait page (three required methods) and crate docs. |
| d18 | Rust 2024 makes `set_var`/`remove_var` unsafe; Traces is edition 2024 | d:104-108 | CONFIRMED | Edition guide; Cargo.toml `edition = "2024"`. |
| d19 | Nextest runs each test in a separate process and names env/global-state tests as beneficiaries | d:113-116 | CONFIRMED-WITH-CAVEAT | Design doc not opened this session; consistent with the repo's process-per-test usage (a23). |
| d20 | LSP 3.17 `InitializeParams` includes `rootUri`, `workspaceFolders`, `initializationOptions`; `workspace/didChangeConfiguration`; `workspace/diagnostic/refresh` exists | d:167-184 | CONFIRMED | Spec pages and lsp-types `InitializeParams`; refresh request referenced in client implementations. |
| d21 | tower-lsp 0.20.0, async-lsp 0.2.4, lsp-server 0.10.0, lsp-types 0.97.0 | d:172-175 | CONFIRMED | All four version-pinned on docs.rs. |
| d22 | MCP 2026-07-28 is stateless: request carries its context; no inference of identity/capabilities/version from connection or prior requests; `_meta` per request; spanning state needs an explicit client-passed identifier | d:185-190 | CONFIRMED | Spec: "all the information needed to process a request is contained in the request itself"; "Servers MUST NOT rely on prior requests over the same connection to establish context (e.g., capabilities, protocol version, client identity)"; "Every request supplies this metadata in its `_meta` field"; "State that needs to span multiple requests ... MUST be referenced by an explicit identifier the client passes on each request." Also: an open stdio process is explicitly not a session. |
| d23 | The MCP tools list may vary by per-request authorization, not connection history | d:191-195 | CONFIRMED, stronger than stated | Spec: the set "MUST NOT vary per-connection or as a side effect of other requests on the connection" and "MAY vary by the authorization presented on the request ... since credentials are per-request input, not connection state". |
| d24 | DuckDB `today()` and `now()`/`current_timestamp` are transaction-start stable; `today()` uses the local time zone | d:257-261 | CONFIRMED | Date functions page: "today() | Current date (start of current transaction) in the local time zone"; timestamptz page: "current_timestamp | Current date and time (start of current transaction)". |
| d25 | PostgreSQL: `now()` = `transaction_timestamp()`; `statement_timestamp()` at statement start; `clock_timestamp()` changing; date-to-timestamptz uses the session `TimeZone` | d:262-267 | CONFIRMED | functions-datetime: current-date/time functions "return values based on the start time of the current transaction"; `clock_timestamp` returns the actual changing time; session-zone cast per datatype-datetime. |
| d26 | SQLite `'now'` comes from VFS `xCurrentTime`, is UTC by default, and is exactly stable within one `sqlite3_step()` call; `localtime` modifier exists | d:268-272 | CONFIRMED | lang_datefunc: "'now' ... obtained from the xCurrentTime method of the sqlite3_vfs object in use"; "always returns exactly the same value for multiple invocations within the same `sqlite3_step()` call. Universal Coordinated Time (UTC) is used." Per-step, not per-statement; d's warning against the stronger claim is correct. |
| d27 | Taskwarrior: `now` current local time, `today` local 00:00, `sow` Monday 00:00; timestamps stored as UTC epochs | d:277-279 | CONFIRMED-WITH-CAVEAT | Dates page: "now - Current local date and time", "today - Current local date, with time 00:00:00", "sow - Local date for the start of the current week, Monday with time 00:00:00"; "Taskwarrior resolves it to a UTC epoch value". Caveat: a Taskwarrior workweek RFC on the develop branch makes week start configurable (Sunday or Monday), so "Monday" is version/config-dependent. d's inference (week start is a product choice) survives. |
| d28 | Git `-C`/`--git-dir`/`--work-tree`; jj `-R`; Cargo `-C` unstable behind `-Z unstable-options` | d:141-147 | CONFIRMED-WITH-CAVEAT | Standard CLI references, not opened this session. |
| d29 | cap-std 4.0.3: directory handles as capabilities; `open_ambient_dir` marks authority acquisition | d:136-140 | CONFIRMED | docs.rs cap-std latest is 4.0.3. |
| d30 | Salsa 0.28.5, tokio 1.53.2, tracing 0.1.44, xdg 3.0.0, temp-env 0.3.6, serial_test 4.0.1 (versions and semantics) | d:95-111,237-247 | UNSUPPORTED here | Exact patch versions not verified this session. The behavioral claims are standard and low risk, but the grilling should not cite these patch numbers as checked. |

## 2. Errata, ordered by consequence for the grilling

- **E1. The ticket-20 layering line is still treated as a functions-only ruling
  inside b.** The text exists
  ([schema note typing and validation](../../tickets/20-schema-note-typing-and-validation.md):72),
  but its upstream
  ([IWE research](../12-iwe-core-and-hosts-architecture.md):278-279) says
  "explicit functions **or thin structs**", and brief 0.1 withdraws the
  functions-only reading. b:26-27 ("an app service holding `ExecutionContext`
  cannot be assumed compatible") and b:109-111 (item 18: an omnibus host object
  "violates the explicit-input use-case principle") still encode the withdrawn
  reading, and the grilling script's F1 default (brief:196-198) would import it
  through the back door. Re-read the ruling as "no service-locator mega-context
  at leaves"; whether the app layer is objects or functions belongs to
  [workspace host and composition](../../tickets/33-workspace-host-and-composition.md).
- **E2. "Judged sound" for `Cwd`/`CwdGuard` is a (D) premise doing (R) work.**
  The phrase is the open ticket's own framing
  ([ticket 21](../../tickets/21-ambient-environment-and-execution-context.md):17-18);
  b item 9 and d's transfer paragraph (d:159-163) cite it as if an audit had
  happened. Round 1 contains no failure-mode analysis beyond a:121's [H] note
  that a non-cooperating relative-path reader can still race. H4 must be grilled
  on the defect class (process-global cwd vs explicit search start), with the
  verified 29-test migration cost reported separately, never as a selector.
- **E3. d's jiff feature paragraph answers the wrong question for this repo.**
  The crate defaults d lists are real, but Traces sets
  `default-features = false` with `tzdb-bundle-always` (Cargo.toml:128). The
  shipped artifact bundles the tzdb, so IANA identifiers resolve without system
  zoneinfo; the stripped-container scenario behind T3b-B/brief Q2 is already
  mitigated for the binary. The live residual questions are tzdb staleness in
  the bundle and the failure policy for system-zone detection (`TZ`,
  `/etc/localtime`).
- **E4. The interim zone-vs-cache hazard is unstated in b.** b:87-89 asserts a
  zone change should not invalidate the cache; that is only true after
  [coercion and comparison policy](../../tickets/19-coercion-and-comparison-policy.md)'s
  cutover. Today the index persists zone-derived `day` and naive-derived
  instants (a12, a13) with no zone-aware invalidation, so a machine-zone change
  can produce mixed-zone rows silently. T6/F6 needs an explicit interim row:
  reindex on zone change, or accept mixed-zone data until the cutover lands.
- **E5. The brief's "dialog Arc passed to 10 arms, 2 use it" is wrong (a18).**
  Actual: parameter on two dispatch functions, forwarded to 2 of 10 arms plus
  the two `-i` arms (`cli/mod.rs`:129-134,187,203). Low stakes, but the
  corrected sentence weakens any "dialog already threads everywhere" argument in
  H5.
- **E6. jiff's own `try_system` doc contradicts its code on the fallback.** The
  doc sentence claims a UTC fallback; the code falls back to `Etc/Unknown` (d7).
  Since T3b turns on exactly what an unavailable zone yields, the grilling
  should cite the source behavior, and anyone re-checking should expect the doc
  to mislead.
- **E7. Taskwarrior's `sow` Monday anchor is version/config-dependent.** The
  workweek RFC on the develop branch makes week start Sunday-or-Monday by
  configuration. Do not cite `sow` as a stable cross-tool Monday default; c/d's
  underlying point (week start is a product choice) is unaffected.
- **E8. Unverified residue to downgrade in citations.** Patch versions d30; c
  rows c8 (call-site lines), c12 (OSEnv range), c13 (per-format call range),
  c18, c19. None is load-bearing alone, but none should be quoted as
  independently checked.

## 3. Reasoning flaws (with file:line)

- **R1. Constraint-status laundering in b.** b:29-31 places ticket 19's
  destination ("the cache holds no machine state") under the heading
  "Constraints already decided" without noting that a-code-inventory proves the
  current cache is zone-bearing (a12-a14). A reader of b alone would believe the
  cutover landed. The brief handles this correctly (brief:12-18); b was never
  patched.
- **R2. Churn as a design argument persists in three files.** a:84 ("explicit
  constructor + `scan` seam is the lower-bound change"), a:88-89 (removal "needs
  a concrete defect or test-value gain"), brief:132 ("worth the dispatch
  churn"), d:159-163 ("Keep audited `Cwd`/`CwdGuard` ... if its single-process
  assumptions still hold"). Reporting cost is required; letting it select is
  not. The brief's own 0.1 rule is violated by its remaining H4 phrasing.
- **R3. Circularity in d's keep-as-is transfer.** d:159-163 conditions keeping
  the guard on "its single-process assumptions still hold", but whether the
  process must host multiple policies is precisely the open grilling fact (brief
  Q1). The sentence assumes the answer it should test.
- **R4. T1 vs T5 inconsistency on scoped overrides.** brief:117 rejects "scoped
  override or task-local" for the evaluation carrier (Rayon, lazy `QuerySet`),
  while brief:119 lists "thread-local scope" as a live T5 option for tests. Both
  are defensible in their contexts (production evaluation vs test migration),
  but the script must not let T1's reject be quoted against T5's option; they
  govern different lifetimes.
- **R5. c's pattern 6 overstates its evidence.** c:95-103 moves from three
  observed aggregates (Dataview evaluator context, zk `Container`→`ServerOpts`,
  Marksman `State`) to "a composition-root aggregate can be broad if it is not
  passed through every leaf". The examples show existence, not safety under
  Traces's lazy `QuerySet` and minijinja callbacks. Keep it tagged [H] and at
  existence-strength.
- **R6. The Jiff TTL fact is cited to the wrong authority and its implication is
  inverted in one place.** The 5 minute TTL is real but lives in jiff's source
  (b8), not in research 04. More important, the TTL means a long-lived host's
  "system zone" can silently change mid-session, which strengthens
  sampling-per-evaluation (T2); the precedent file's framing is fine, but any
  "startup pin" argument should be marked dead by this same fact.
- **R7. "Per row" phrasing in T2 (brief:116) can mislead.** Zone reads in query
  evaluation happen per evaluated filter expression and once per row at sort-key
  materialization (a24, a25); nothing samples per comparison. The rejected "per
  row" option should say "per row within an evaluation" to avoid re-deciding a
  non-existent behavior.

## 4. The five errors that would most mislead the grilling if uncorrected

1. **E1 (functions-only constraint).** It pre-decides D0 and topology B/E, and
   it is wired into F1's default wording rather than sitting in the
   withdrawn-leans section.
2. **E2 ("judged sound" `CwdGuard`).** It converts an unexamined (D) premise
   into the H4 default; combined with R2's churn framing it makes "keep" win by
   default without a defect analysis.
3. **E4 (interim zone-cache hazard).** T6/F6 would be answered with the
   post-cutover model while the code being grilled is pre-cutover; the
   mixed-zone-data question would never get asked.
4. **E3 (jiff features in context).** T3b's failure-policy debate (stripped
   container, UTC fallback) would proceed against crate defaults Traces does not
   use, missing that the shipped binary bundles the tzdb.
5. **E6 (jiff doc-vs-code contradiction on unknown).** The T3b question is
   exactly "what does an unavailable zone yield"; a participant who checks
   `try_system`'s doc would conclude an explicit UTC fallback already exists and
   mis-grade the options.

Not audited here: e/f/g design files, the brief's `render_captured`/`State`
claim, the md-pkm-lsp sibling tickets (b items 27-29), the temporal divergence
register, and `lib.rs` fixture helpers (a:123). Counts in section 1 reflect HEAD
`6cfd8b52`.
