# Ticket 36 Rust precedents and stress tests

## Precedents

- The [Rust API naming guide][naming] calls for `UpperCamelCase` on types and
  `snake_case` on modules. Both candidate type names comply. The semantic
  reason for `field::FieldValue` is that query and schema use the runtime type
  without a note. Keep the schema literal type distinct. The rename alone
  does not change performance.
- Rust Analyzer's [`AnalysisHost`][ide] owns the current database and hands
  out an `Analysis` snapshot. It cancels outstanding snapshots on change.
  This supports a narrow host boundary, not the same cancellation policy.
  Traces must keep its accepted generation and admission rules.
- [ripgrep][pipes] treats `BrokenPipe` as a normal end to output. It
  propagates other output errors. Traces must still keep the command outcome
  that tickets 33 and 34 assign. A closed pipe cannot turn a failed check
  into a successful check.
- [bat][assets] distinguishes compiled assets from cached custom assets.
  Its cached asset reader distinguishes a read error from a parse error.
  Its [CLI][bat-cli] selects the asset source. This supports presentation
  at the CLI boundary. Traces can go further for derived data because the
  original note files can supply a fresh result.

## New probes

- A subprocess started with no reader on stdout. The existing Traces debug
  completion binary panicked and returned 101. The release binary ended with
  `SIGABRT`. ripgrep 16.0.0 returned 0 with empty stderr on a matching search
  in the same setup. This checks the failure case, not a Traces fix.
- bat 0.27.0 returned 0 with an empty cache directory. With invalid bytes
  in `syntaxes.bin`, it returned 1 and no stdout. It named the affected
  cache on stderr. The probe used a temporary cache and one Rust input line.
- A decision-table model checked 16 combinations of cache validity, fresh
  parse success, persist success, and explicit index intent. Every row kept
  the recovery and notice count at one or less. A fresh query could succeed
  without a cache write. An explicit index command could not. This model
  checks the outcome table only. It does not exercise locks or store I/O.

## Reconciliation and acceptance tests

Ticket 24 gives a cache miss one notice after a successful fresh parse.
Tickets 25 and 33 keep a successful heal quiet. These outcomes differ. Use
these cases to make the distinction explicit:

| Case | Expected result |
| --- | --- |
| A writer rebuilds an eligible cache and publishes it | Quiet on success. Keep the cause in the host outcome. |
| A read bypasses a held, corrupt, unwritable, or newer cache | Evaluate fresh source after admission. Give one notice on stderr. Do not mutate a newer cache. |
| A refresh fails to persist, but a host has a valid base | Publish only a coherent new generation. Keep the persist failure visible. Do not merge from the uncertain store. |
| `traces index` cannot persist | Return failure. Do not claim that the cache is ready. |
| Source validation or admission fails | Return the typed failure. Do not publish a partial result. |

Use ticket 33's wait and retry budgets. Do not add a second retry loop in the
CLI. Use one read snapshot for identity and facets. Compare cold store, fresh
parse, and host output on the same fixture. Assert stdout bytes, notice count,
and exit status separately. Add a case with a closed pipe and a check violation.

Keep `None` and no journal as the provisional cache policy. Test failed commit,
reopen, and required-facet loss on the real adapter. Compare both durability
settings under the same dataset and filesystem. Report warm reads, one-edit
refresh, forced reopen, and rebuild through final store close. Report median and
p95 wall time, peak memory, and whether the result matches a fresh parse.

Revisit the default if `Immediate` avoids a costly rebuild within the accepted
latency budget. Never use cache persistence as evidence of source freshness.

## Second pass: release CLI on a real store

The existing Traces 0.1.0 release binary ran on APFS. The temporary vault
held 5,000 small notes. Each case had five sequential subprocess runs with
warm filesystem caches. The probe included startup, query, and output capture.
It did not compare durability settings. The timings do not estimate p95.

| Store before `traces list` | Median | Range | Exit | Exact stdout match |
| --- | ---: | ---: | ---: | --- |
| Valid | 31.3 ms | 29.6 to 31.6 ms | 0 | Yes |
| Missing | 165.1 ms | 159.7 to 167.0 ms | 0 | Yes |
| Invalid bytes | 161.6 ms | 158.4 to 166.1 ms | 0 | Yes |
| Directory at the store path | 16.5 ms | 16.1 to 17.1 ms | 1 | No |

A missing or corrupt file led to a new store and no cache notice. The occupied
path stayed a directory. Both `list` and `index` failed in that case.

The proposed read fallback closes that gap. Do not remove the directory. Keep
`index` strict. Benchmark a parse-only bypass separately from repair.

A second fixture changed `#alpha` to `#bravo` at the same byte length and
restored mtime. The current binary returned the old tag until a forced miss.
This reproduces the gap that ticket 25 records. Test its Unix `ctime` and
racy-row rules before the new store ships. Do not use durability as a freshness
signal or add a full content read to every warm query without measurements.

### More Rust precedents

- [sccache][sccache] maps cache read errors to `MissType::CacheReadError`.
  Its compiler path can still compute the result. This supports separating
  cache failure from command failure when source computation can succeed.
- The [Cargo SemVer guide][semver] treats a public item move or rename as
  breaking for consumers of that API. Settle `field::FieldValue` before the
  first tag. Check the final public path if the facade exposes the type. Do
  not add an alias just to bridge different names in design drafts.

[sccache]: https://github.com/mozilla/sccache/blob/main/src/compiler/compiler.rs

[semver]: https://doc.rust-lang.org/cargo/reference/semver.html#item-remove

[naming]: https://rust-lang.github.io/api-guidelines/naming.html
[ide]: https://github.com/rust-lang/rust-analyzer/blob/master/crates/ide/src/lib.rs
[pipes]: https://github.com/BurntSushi/ripgrep/blob/master/crates/core/main.rs
[assets]: https://github.com/sharkdp/bat/blob/master/src/assets.rs
[bat-cli]: https://github.com/sharkdp/bat/blob/master/src/bin/bat/app.rs
