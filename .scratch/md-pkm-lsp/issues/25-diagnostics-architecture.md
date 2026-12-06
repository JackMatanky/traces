# Diagnostics architecture: sourcing, publishing, and rumdl non-overlap

Type: grilling
Status: resolved
Blocked by: 03, 15, 20, 21, 22, 23

**Research**: consolidated findings live in
[research/25-diagnostics-architecture.md](../research/25-diagnostics-architecture.md):
§0 to §9 cover codebase/framework/ecosystem grounding and the measured rumdl
overlap; §10 covers round-1 review consolidation (three parallel passes); §11
covers round-2 review consolidation (conflict stress-test, internet-confirmed
performance benchmarks, CodeGraph design alternatives) plus the strengthened
decision set. All review part files are deleted; the research file is the single
source. Resolved 2026-10-15 across two grilling rounds (Q1 to Q16, all reviewed
and locked). Amendments were applied to tickets 12, 14, 15, 17, 18, 19, 20, 21,
22, 23, 33, map.md corrections, and inputs appended to 29, 31, 32, 34, 41.

## Question

Once link/reference resolution (ticket 15), schema validation (ticket 20), and
query diagnostics (ticket 21) are each settled, decide the *unifying*
diagnostics architecture:

- Decide aggregation: how per-feature diagnostic sources (unresolved links,
  ambiguous headings, schema violations, malformed queries, malformed templates)
  merge into one `textDocument/publishDiagnostics` payload per document. Decide
  the severity levels and the diagnostic-code namespacing. A client or user can
  distinguish a Traces diagnostic from a rumdl diagnostic on the same line.
  Consult the rumdl boundary research (ticket 03) for its diagnostic-code
  convention, as precedent to avoid collision.
- Decide push (`publishDiagnostics`) vs pull (`textDocument/diagnostic`, LSP
  3.17+) model. Check `docs/refs/lsp_spec.md` for the pull-diagnostics
  capability. Decide which model Traces implements, or whether it implements
  both, gated by client capability negotiation (ticket 29).
- Decide debounce/recompute triggers: every `didChange` keystroke, or `didSave`,
  or a settle-timer. Stay within the performance targets ticket (33) and the
  concurrency model (ticket 12).
- Decide workspace-wide vs open-document-only diagnostics. Does an
  unresolved-link diagnostic fire for every note in the workspace on startup
  (expensive, but complete)? Or does it fire only for currently-open documents
  (cheap, but backlink-target notes that reference a broken link elsewhere stay
  silent until opened)?
- Confirm explicit non-overlap with rumdl: from ticket 03's findings, list the
  diagnostic categories rumdl already owns (its MD-rule lint catalogue). Make
  Traces' diagnostic set overlap it by zero, by design. Document the split for
  users who configure both servers.

## Decisions

### Round 1

Decision date: 2026-10-15. Research §10 records three parallel review passes.

1. **Scope (Q1-R)**: option B: push open docs + pull workspace with
   dirty-set/resultIds/refresh. Phase A is **document-level pull** (push only as
   fallback for pull-incapable clients; pushing non-empty to a pull-capable
   client clobbers pull). Phase B adds workspace pull + bounded ~10MB warm-up
   cache. All workspace-scoped decisions are conditional on open ticket 30
   (multi-root).
2. **Push gate (Q2-R)**: gate push off when the client pulls (rumdl/ty pattern);
   publish empty once to invalidate; `workspace/diagnostic/refresh` is
   unconditional with swallowed error.
3. **Debounce (Q3-R; amended by Q3-R')**: T1 content/index 100ms;
   **T2 per-document publish ~50ms typical** (adaptive clamp [50ms, measured
   compute, 500ms], clangd D73949 shape; coalesced per URI; never republish an
   identical set; strengthened from 150ms on external evidence: clangd 50ms
   floor, Zed client 50ms, gopls tens of ms, ty 1 to 4ms; ts-ls is 200+50ms;
   client debounces stack, so a small server budget is mandatory); T3 workspace
   event-driven, with no timer. No `sleep` in any handler. Generalize 22's β
   publisher as-is for MVP; generation counters arrive with scope B inside the
   diagnostics module; separate lane and facade DirtySet are rejected. Workspace
   warm-up bypasses β's FIFO. Explicit rejections: on-type workspace sweeps
   (luau-lsp #1076), in-handler synchronous recompute (markdown-oxide #473 crash
   loop).
4. **Aggregation (Q4-R)**: no Pipeline abstraction; use plain fold functions
   over a protocol-free diagnostic type following `SchemaConstruction`'s
   collect-then-emit shape; `ls-types::Diagnostic` conversion happens only at
   the LSP boundary; module home pending ticket 34.
5. **Severity (Q5-R)**: 25 calibrates **only undeclared severities** (17, 18,
   22's phase-1 classes, other §6.1 gaps); locked severities (22 Error
   import/from, 23 C-rules Information, etc.) are carved out. "Cannot
   parse/analyze at all" = Error for new decisions.
6. **Namespace (Q6-R)**: Scheme C: one `source: "traces"` + hierarchical
   `<feature>.<rule>` codes + pull `identifier: "traces"` + per-rule
   `codeDescription.href`. Use a single static registry table with
   `resolve(code, &OverrideSet)`; 15's `UnresolvedLinkPolicy` is demoted to
   override-key sugar (that wording is superseded by Q15-R2: the enum is deleted
   outright); per-ticket severity config types are rejected.
7. **Config (Q7-R)**: R-A: defaults in registry; overrides via editor-sourced O1
   only in v1; project `[lsp.diagnostics]` defers to 31. 20's
   `[schemas.diagnostics]` gates emission, and the registry resolves severity
   (orthogonal).
8. **MD057 cession (Q8-R)**: cede standard-link existence (incl. image targets)
   to rumdl MD057, **plus a full 15 amendment**. Drop or repoint the code
   action. Flip the `15:198` flag. Make `.rumdl.toml` disable guidance the
   primary path (`15:209-213`). Narrow 15's "embed" to `![[..]]` only.
9. **MD066 cession (Q9-R)**: cede footnote undefined/unused/duplicate to MD066
   (drop those three from 17). Footnote **self-reference** and
   **blockquoted-definition** stay Traces-owned (rumdl does not rule them).
10. **Cross-file anchors (Q10-R)**: claim them for Traces;
    suppress-when-target-missing (no double-report with `links.unresolved`);
    this needs ticket 11 spans + slug machinery.
11. **Change summary (Q11-R; primary reversed by Q11-R')**: reject expanding
    `RefreshReport` (Copy, baseline-pinned), and reject the raw-target reverse
    map (parallel `LinkResolver`). **Primary: facade old/new Arc snapshot-diff**
    (zero core changes): dirty set = FileMeta symmetric difference over
    `entries()` (pub, src/index/entry.rs:108); referrer set = union of old/new
    `FileEntry::inlinks()` (pub, entry.rs:168) per dirty path; retarget
    soundness: any edge move without the referrer changing implies a candidate
    file changed, observable in that dirty path's inlink union. O(N) per refresh
    rides the whole-tree scan `RefreshPlan::collect` already does.
    `FileDelta`/`InlinkDelta` `pub(crate)` widening is **demoted to fallback**
    (the value remains for exact-edge consumers like 41); facade-only
    trigger-list derivation is rejected (it misses retargets).
12. **Day rollover (Q12-R)**: ticket 18 is already resolved, so 25 **amends 18**
    to carry the timer/invalidation decision instead of deferring to a closed
    ticket.

### Round 2

Decision date: 2026-10-15. Research §11 records the conflict, performance,
and design reviews.

13. **Frontmatter Error (Q13-R2)**: keep 19's frontmatter-missing-delimiter
    Error; premises are corrected (MD041 Warning always fires, MD065 Warning on
    missing-closing shape only, "unsuppressible" softened to "suppressible only
    by disabling the rule"); Traces' Error is a frontmatter-parse code
    (`frontmatter.missing-delimiter`), not a heading judgment, so there is no
    duplication of ceded MD041/MD065; ship it as a one-paragraph coexistence
    note into 32.
14. **Docs href (Q14-R2)**:
    `codeDescription.href = https://github.com/JackMatanky/traces-pkm/blob/main/docs/diagnostics.md#<fragment>`,
    with `<fragment>` an explicit registry field equal to the code.
    docs/diagnostics.md carries one raw `<a id="<code>">` per rule (GitHub
    preserves dots in raw anchors). The rule table is generated from the
    registry with a golden-diff cargo test (public-api baseline pattern), so
    drift is impossible. One live browser check of dotted-fragment click-through
    is a pre-adoption task; fallback = shared slug function. No docs site
    exists, and the repo is public, so blob hrefs resolve.
15. **Escalation keys (Q15-R2)**: the registry enumerates link codes per kind
    (`links.wikilink.unresolved`, `links.wikilink.heading-ref.missing`,
    `links.wikilink.embed.missing`; `links.unresolved` is superseded and
    survives only as a docs grouping heading; there is no `links.markdown.*`,
    which is ceded to MD057). Override vocabulary is `hint|info|warn|error|off`
    on every key. `UnresolvedLinkPolicy` is deleted from the design outright
    (supersedes Q6-R's "sugar" wording; 15:155-166 amended). Registry shape =
    `enum DiagnosticRule` with `code()`, `default_severity()`, and `const ALL`
    (CliError precedent: exhaustiveness forces a severity on every new rule).
    Keep the dotted `<feature>.<rule>` spelling (do not inherit miette's `::`);
    disjointness = cheap ALL-iteration test. `OverrideSet` stays a deliberately
    thin boundary-built type that reuses only the `merge_optional` precedence
    idiom (NOT ConfigService machinery; `deny_unknown_fields` blocks smuggling
    O1 keys pre-31); record it as the exact type 31 must extend. Placement is
    inputs-pending on 34, with the constraint that the registry must be a leaf
    module reachable from feature modules and the LSP boundary. Adopt the
    BrokenLink side-channel as designed: shared internal parse returns
    `(Note, Vec<BrokenLinkRef>)`, `parse_markdown` wraps and discards. Sole
    production caller src/index/service.rs:276 is unaffected. Callback returns
    `None` never resolves, owner 15, coordination note to 11. Pseudo-outlinks
    and post-hoc second parse are rejected.
16. **Amendment list (Q16-R2)**:
    - Outbound amendments to 12 (§1 owed by 22), 14 (§2 superseded, not
      scope-limited), 15 (cession, policy-enum deletion,
      `links.reference-undefined` scope question), 17, 18, 19 (record Q13-R2),
      20 (source to Scheme C, debounce default 300ms to ~50ms-class T2 value,
      per-source severity to per-code keys), 21 (300ms to T2, Phase-2 pull
      deferral withdrawn).
    - To 23: 25 adopts 23's proposed severity set verbatim, closing "23
      proposes, 25 decides". A1 Hint, B1/B2/B3/B5/D1/D2/C1 Warning, C2/C4/C5/C6
      Information, B4 dropped, B6 default-off. Source `traces-tasks` moves to
      Scheme C. Delivery line moves to Q1-R transport. Per-source override
      precedent moves to per-code keys.
    - To 22: beta generalized beyond templates; 22:34 citation map.md:31
      corrected to :32; the 14 amendment is worded as superseding.
    - To 33: transient tier moves to bounded ~10MB cache, workspace-scoped,
      conditional on 30.
    - map.md corrections: :32, :34, :52, :75, :80, :81, :82, :83, :87, :88, :90.
    - Input receipts answering 22:72, 22:64, 21:68, 23:37.
    - Appends to open tickets: 29 (capability fields and push gate on
      pull-capability detection), 31 (per-code override schema lands here). 32
      (post-cession ownership table and coexistence notes), 34 (diagnostics fold
      home). 41 (byte-precision link ranges and the optional blake3 sidecar
      question, which routes here and NOT to resolved 13).
    - Status sweep correction: open tickets are 26, 27, 28, 29, 30, 31, 32, 34,
      41.

Performance budgets (strengthened by the round-2 perf review): document pull
**warm p95 ≤10ms** (cache hit, µs in-lane), **cold p95 ≤100ms**, 300ms absolute
ceiling; workspace first pull is served as streamed partials during warm-up with
a **~50ms flush throttle** (ty #19657); scope-B options: **long-polling**
(ty #19670) and server-initiated `$/progress` every ~50 to 100ms (ty #19616);
warm-up 1.5 to 2s @20K pending bench owed to 33 (bracketed by external data:
rumdl 0.45ms/file incl. startup, 53-rule lint 1.46ms/file upper bound); per-file
<20ms, ~10MB cache, cold start <2s are all confirmed top-tier; the optional
blake3 sidecar cache routes to open ticket 41 (resolved 13 unchanged: a sidecar
is not a redb table).

### Amended by 26 (2026-10-18)

- **Three-state pins (26's blocker B1)**: the resolver consumed by diagnostics
  must be genuinely three-state (`Unresolved | Unique | Ambiguous`), not an
  `Option` that conflates ties with zero-match. `links.wikilink.unresolved`
  fires **only on `Unresolved`**. **No registry key fires on `Ambiguous`** (15
  forbids diagnosing ambiguity). The cross-file-anchor suppression gains the
  symmetric **suppress-when-ambiguous** clause (no double-report against the
  ambiguous-candidates affordance).

---

**Amendment 2026-12-29 (publication and codes)**. Keep the push gate and the
pull model. Debounce diagnostics, not publication. Publication follows host
generations, so a generation change triggers a pull refresh. Diagnostic codes
come from the shared schema
([arch-design ticket 34](../../arch-design/tickets/34-error-and-diagnostic-architecture.md)),
and proof timing follows `ProofGate`. Push stays the fallback for clients
without pull.
