# Audit table: tickets 01 to 39

Baseline `f2f5c219`. Evidence column: V means I checked it. A means auditor
claim that I did not check. Linked contracts name the tickets that share an
interface. Dispositions: holds, code drift, target conflict, unrun gate,
editorial gap.

| # | Controlling decision | New evidence | Linked | Disposition | Ev |
| --- | --- | --- | --- | --- | --- |
| 01 | Use corrected scout claims | `Passthrough`, `drift`, `QuerySet` Arc exist | 25 | holds | V |
| 02 | One owned value, comparison apart | Two owned types still exist | 18 | holds (18 refines) | V |
| 03 | Coerce at binding, validate on demand | `classify_literal` in `filter.rs` | 19, 20 | holds | V (symbol) |
| 04 | Explicit execution context | Fallible zone helpers exist | 21, 22, 33 | holds | V (symbol) |
| 05 | Type-owned fingerprint | Fingerprint built | 25 | holds | V (symbol) |
| 06 | Source is a predicate subset | Source and filter IR still apart | 29 | holds | A |
| 07 | Bound handle for template bridge | Date engine drifted heavily | 31 | code drift | V (symbol) |
| 08 | Struct errors, narrow crates | One package today | 34, 35 | holds | A |
| 09 | Capability path types | `RelativePath` crate-private | 32 | holds | V (symbol) |
| 10 | Document model with spans | No `NoteDoc` | 23 | holds | A |
| 11 | Performance evidence | Not rerun | 26, 36 | unrun gate | A |
| 12 | IWE core and hosts | `read_all_notes`, `run_with_config` exist | 28, 35 | holds | V |
| 13 | IWE query and write gating | Precedent only | 20, 29, 38 | holds | A |
| 14 | Fileclass binding | No checker or binding in code. Ticket 34 sets exits 0, 1, 2, 130 and a diagnostic code tells the cases apart | 20, 31, 34, 37 | code drift | V |
| 15 | Schematter validator | Precedent only | 20 | holds | A |
| 16 | Freeze vault meaning, exit codes, trust | Ticket 16 row for restored mtime says the edit stays stale. Ticket 25 line 264 detects it with ctime on Unix | 20, 22, 25, 34 | editorial gap (16 vs 25). Exit-code conflict with 20 is closed by ticket 34 | V |
| 17 | Forward consumers | LSP and MCP deferred | 28, 33, 35 | holds | A |
| 18 | Owned `field::FieldValue`, no mirrors | `Number(f64)` and mirrors remain. Ticket names two target types | 19, 23 | code drift, editorial gap | A |
| 19 | Separate equality, relation, sort | Eager typing and sort sniffing remain | 20, 29, 30 | code drift | A |
| 20 | Advisory checker, bindings | No checker or binding in code | 31, 34, 37 | code drift, target conflict (exit codes) | V |
| 21 | Snapshot host inputs once | No request frame | 22, 30, 33 | code drift | A |
| 22 | Config lifecycle and trust | Ticket 22 line 275 changes `trust` without a config from exit 0 to 1. Ticket 16 freezes exit codes | 16, 21, 33 | code drift, target conflict (C9) | V |
| 23 | Span-free `Note`, flat `NoteDoc` | No `NoteDoc`. Frontmatter precedence holds | 28, 33, 34 | holds and code drift | A |
| 24 | One plan, pinned snapshot | `run_from_store` reads separately. `read_batch` skips corrupt rows. Addendum limits parity to one validated snapshot | 25, 28, 29 | code drift, addendum applied | V |
| 25 | Store identity, racy check | Wall-clock racy rule named. Ticket 16 row aligned. Cold-cache walk cost is a gate. Restored-mtime test documents the old blind spot | 24, 26, 36 | code drift, addendum applied | V |
| 26 | Journal cost is historical | `Durability::None` in `configure_cache_txn`. Old-layout numbers are [H] inputs, not scan cost | 25, 27 | holds, wording fixed in 25 | V |
| 27 | No journal now | Probe not rerun. Adapter benchmark stays a gate | 26, 28, 36 | unrun gate | A |
| 28 | Pinned generation with buffers | `cached_index` takes no buffer input. Addendum fixes clocks, scoped checks, publish point, base ids | 24, 33 | code drift, addendum applied | V |
| 29 | Query core and plan | Source and filter IR apart in code. Sort uses total class order (19 addendum) | 6, 19, 31 | code drift, addendum applied | V |
| 30 | One temporal frame | `DatePrecision` has two levels. Week-start rule added. `filename_date` default prefix | 19, 21 | code drift, addendum applied | V |
| 31 | Template engine boundary | Input carrier and write plan absent. Relations and display rules added. Dry-run safety is a gate | 20, 37 | code drift, addendum applied | V |
| 32 | Path and capability model | Rule 7 adapter list now covers path I/O types | 9, 33, 35 | holds | V |
| 33 | Cold `WorkspaceHost` | Admission record, two-tier freshness, pin cap, eager schema loading. `StdoutWriter` moved to CLI crate | 35, 36 | conflicts fixed (C1, C6), wait bound unnamed | V |
| 34 | `Diagnose` data, host renders | `pub-tokens` deletion noted. `check --schema` and `--template`, `schema.select.duplicate` added | 35 | conflicts fixed (C2), addendum applied | V |
| 35 | Three crates, narrow API | Vertical slice first, CLI split last. Rule 7 lists adapters. Hierarchy type in vocabulary | 33, 36, 39 | conflicts fixed (C6, C7) | V |
| 36 | Reconcile, gates, order | Research path fixed (C5). Gates unrun. New gates listed in decisions.md | all | conflicts fixed, gates open | V |
| 37 | Schema internals | See `evidence/ticket-audits.md` and F1 to F3 | 20, 31, 33, 36 | holds, editorial gap, unrun gates | V |
| 38 | Body sections advisory | Not rechecked | 34, 35 | holds, handoffs open | A |
| 39 | Tags and `traces-cli` install | No tag, `README`, or `LICENSE` at `HEAD` | 35 | target conflict (C4), unrun gate | V |

## Reading notes

- Rows marked A are auditor claims. I checked 14 named symbols by search
  (rows 03, 04, 05, 09, 12, 22, 24, 29, 30, 33). All exist as claimed. Rows
  23 and 38 have no `NoteDoc` or body-section code, as claimed. `V (symbol)`
  means the symbol exists. It does not prove the disposition.
- The 207cc3fb recheck is stale for rows 07, 24 to 31 because source drifted.
- Ticket 16 versus ticket 20 on exit codes is closed. Ticket 34 decided it.
- Ticket 16 versus ticket 22 on the `trust` exit code is open (C9).
