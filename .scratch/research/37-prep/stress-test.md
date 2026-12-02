# Ticket 37 stress test

Keep the schema format and the existing storage for the first change. Strengthen
construction, binding, and reload. See `proposed-answer.md` for the full draft.

## Construction interface

[P] The composition root passes the schema location and the path authority
from ticket 32. Construction returns a complete publishable bundle or broken
schema diagnostics. A valid candidate can carry warnings. A broken candidate
cannot supply a publishable value.

[P] Keep builders, raw records, cache keys, field maps, and graph layout
private. Expose read operations, not the construction steps. Share resolved
field data between the checker and templates. The host owns publication and
admission. Do not add traits for internal stages with one implementation.

[V] The [Rust API Guidelines][rust-types] recommend distinct types for distinct
meanings. Apply this to the publishable bundle and the broken candidate. Do
not add a public type for each stage. Keep the existing diagnostic codes.

## Binding evidence

[V] The [IWE source digest][iwe] shows `SchemaBindings::compile` and
`schemas_for` at lines 2993–3025. IWE sorts schema names and reports invalid
patterns at construction. The last matching rule wins. Its tests cover a
positive rule after an exclusion. Copy rule ordering and early validation,
not the glob dialect.

[V] The [Git ignore specification][git] uses the last matching rule within one
precedence level. Git cannot include a file again if it excludes the parent
directory. Schema binding checks indexed paths. It does not prune traversal.

[V] The [FileClass source digest][fc] shows `collectBoundNames`, `mergeFields`,
and `resolveBinding` at lines 12613–12725. FileClass keeps a reason for each
binding and gives all notes a global baseline. Its last-class-wins merge and
multiple binding sources differ from ticket 20. Use the baseline and the
reason, not the class precedence.

[V] The [Metadata Menu docs digest][mm-doc] lists frontmatter, tag, and path
priority at lines 1169–1178. Its global class acts as a fallback. The
[source digest][mm-src] uses `startsWith` in
`resolveFileClassMatchingFilesPaths` at line 18485. Do not use a raw string
prefix for a folder match. The folder `work/a` must not claim `work/ab`.

## Binding design

[P] Compile ordered rules once per candidate. For one note, check path rules
from last to first until a rule matches. For queries, use the same compiled
rules with the existing path atom dialect. Apply union for each positive rule
and subtraction for each negative rule, in order. A union of all positive
matches minus all negative matches cannot restore a match after exclusion.

[V] A probe enumerated 9,841 sequences of up to eight match results. Each result
was no match, inclusion, or exclusion. A forward fold, a reverse search, and
the highest matching index agreed. An exclusion-always-wins rule differed in
4,414 sequences. This probe checks precedence, not path matching or speed.

[V] The [ripgrep globset source][rg] returns matching indices in ascending
order through `matches_into`. This shows how batching can preserve rule order.
It does not establish a speed gain or justify a new dependency.

[P] Keep the folder lookup from ticket 29 if it returns the same path set.
Batch the remaining globs only if measurements show a gain. Keep a tag match
when a path rule excludes the note. A known explicit class still suppresses
all defaults. Keep a reason available for diagnostics and tests. Do not store
a reason for each note by default.

[P] Report an invalid rule with the schema file, key, and rule position. Show
an example of inclusion after exclusion. Compare note and query membership on
the unreduced class set. Include `@class*`, a tag match with a path exclusion,
unknown and known explicit classes, and sibling folders.

## Publication and admission

[V] The [rust-analyzer source][ra] separates `AnalysisHost` mutation from
`Analysis` read snapshots. The host can cancel readers during a change. Use
the owner and reader split. Do not copy cancellation. Ticket 33 keeps an
admitted request on its bundle.

[P] Publish diagnostics and the admission decision as one host state. Read
that state once at admission. Do not read a validity flag and a bundle
separately. A failed reload blocks new checks. Existing requests keep the
bundle they already hold.

[P] Give reloads an order. A late success cannot clear a newer failure. A
late failure cannot block a newer success. Test both completion orders.
Keep stale browsing out of the first change. If the host adds it later, use
a separate read path and show the stale status.

[P] A generation identifies one published result. It does not make separate
file reads atomic. Keep the read cache local to one candidate. A watcher that
sees a new edit during a build must schedule another build or reject the old
result. Ticket 37 does not add a watcher.

## Cost checks

[P] Remove the duplicate engine load path. Avoid repeated reads of the same
select file within a build. Test two selectors on one file: share the read,
not the different results. A reverse rule scan can stop early, but its worst
case is the same as a forward scan.

[P] Keep ordered maps and CSR until an isolated profile identifies a cost.
Measure reads, parsing, merges, descendant construction, total build time,
peak memory, and request latency. Include a wide diamond, a deep chain,
repeated select files, many path rules, and a failed build.

[P] If descendant storage dominates, compare on-demand traversal before
changing direct edge storage. A chain has quadratic descendant output across
all roots. On-demand traversal can avoid unused output but adds query work.
Compare narrow lookups and repeated broad lookups. Preserve order and exact
cycle diagnostics.

No timing result ranks the storage alternatives. Confirm the ordered path rule
with the maintainer before implementation.

## Sources

[rust-types]: https://rust-lang.github.io/api-guidelines/type-safety.html#c-newtype

[iwe]: ../../../docs/digests/iwe-org-iwe-src-digest.txt

[git]: https://git-scm.com/docs/gitignore

[fc]: ../../../docs/digests/obsidian_mdelobelle-fileclass-src-digest.txt

[mm-doc]: ../../../docs/digests/obsidian_mdelobelle-metadatamenu-docs-digest.txt

[mm-src]: ../../../docs/digests/obsidian_mdelobelle-metadatamenu-src-digest.txt

[rg]: https://github.com/BurntSushi/ripgrep/blob/master/crates/globset/src/lib.rs

[ra]: https://github.com/rust-lang/rust-analyzer/blob/master/crates/ide/src/lib.rs
