# Coherence findings

Baseline `HEAD` `f2f5c219`. Each finding quotes both sides. [V] means I read
both lines myself. [H] means inference.

## Mechanical checks (all passed)

- Every ticket link target and anchor exists. No link text names the wrong
  ticket number. [V]
- Ticket 35 claims three edges break its direction rules: `note` to `config`,
  `index` to `config`, `template` to `config`. Source imports match.
  `index` to `query` and `schema` to `template` appear only in doc comments.
  [V]

## Found by hand

| ID | Finding | Sides | Kind |
| --- | --- | --- | --- |
| K1 | My contract map said `schema` may depend on `note`. Ticket 35 rule 3 says they stay independent. Ticket 38 says the same. | spec "May depend on" vs ticket 35 L285, ticket 38 L26 | my error, fixed in `../specification.md` |
| K2 | Ticket 33 decides the memory rule in B13 with a synthetic 41.8 MB figure. Its evidence section still says no figure exists. | ticket 33 L223 vs L548, L798 | stale text in a resolved ticket |
| K3 | Ticket 33 allows three generations and two old pins. Ticket 37 measures "an old snapshot" during a reload. It does not say whether that is two or three live. | ticket 33 L223 vs ticket 37 L153 | ambiguity for a gate |
| K4 | Three words for one idea. `format epoch` (ticket 25), `workspace epoch` (ticket 33 B2, B7), `generation` (tickets 24, 28, 33, 37). No ticket defines how they relate. | tickets 25, 28, 33, 37 | undefined term |
| K5 | Ticket 22 admits "nobody knows if a user runs `traces trust` on a directory without a config", yet it changes that exit code from 0 to 1. Ticket 16 freezes exit codes. | ticket 22 L269 and L275 vs ticket 16 | C9, evidence supports keeping exit 0 |
| K6 | Ticket 16 says a restored-mtime edit stays stale. Ticket 25 detects it with ctime on Unix. | ticket 16 table vs ticket 25 L264 | C8 |
| K7 | Tickets 34, 35, 39 cited the old research path. | tickets 34 L152, 35 L185, 39 L299 | fixed |

## Subagent coherence audit (five boundaries)

Method: five read-only scouts audited one boundary each. Every cited quote was
checked against the ticket text by script. All quotes exist at the cited
lines, except short ellipsis or paraphrase cases (G19 split across lines, four
in BND, two in C). "Read" means I read both sides and agree the conflict is
real. "Quote" means only the quotes are verified. The scout reached the
conclusion. Severity is the scout label. A blocker means incompatible
implementation choices. It does not mean the design is wrong.

Totals: 91 findings, 60 blockers.

| ID | Boundary | Severity | Finding | Checked |
| --- | --- | --- | --- | --- |
| G01 | generations at admission | blocker | No joint request pin | Quote |
| G02 | generations at admission | blocker | Changed local config: refuse or rebuild | Quote |
| G03 | generations at admission | blocker | Global stamp has no refresh owner | Quote |
| G04 | generations at admission | blocker | Broken schema and lazy query admission | Quote |
| G05 | generations at admission | blocker | Diagnostic fence omits schema identity | Quote |
| G06 | generations at admission | blocker | Frame sampling at two entry points | Quote |
| G07 | generations at admission | blocker | Lazy zone timing and lifetime | Quote |
| G08 | generations at admission | blocker | No admission outcome when disk validation misses B | Quote |
| G09 | generations at admission | blocker | Idle closed-snapshot proof has no wake-up | Quote |
| G10 | generations at admission | blocker | Store identity does not identify every base pin | Quote |
| G11 | generations at admission | blocker | Store handle lifetime differs | Quote |
| G12 | generations at admission | blocker | Pin cap has no unit or publication outcome | Quote |
| G13 | generations at admission | blocker | No default for other week starts | Quote |
| G14 | generations at admission | editorial | Unconditional fresh-parse promise | Quote |
| G15 | generations at admission | editorial | Removed platform-family field still listed | Quote |
| G16 | generations at admission | editorial | Extractor dependency list missed a handoff | Quote |
| G17 | generations at admission | editorial | Period value became a span helper | Quote |
| G18 | generations at admission | editorial | Midnight exception absent from idle rule | Quote |
| G19 | generations at admission | editorial | Incorrect index handoff owners | Read |
| F01 | field, note, query, template | blocker | Civil/instant total order | Quote |
| F02 | field, note, query, template | blocker | Missing period field variant | Quote |
| F03 | field, note, query, template | blocker | Civil datetime YAML round-trip | Read |
| F04 | field, note, query, template | blocker | Mixed template sorting | Quote |
| F05 | field, note, query, template | editorial | Direct template comparison exception | Quote |
| F06 | field, note, query, template | editorial | Link subpath identity | Quote |
| F07 | field, note, query, template | blocker | Markdown Link select checks | Quote |
| F08 | field, note, query, template | blocker | Direct Link display loses type on reparse | Quote |
| F09 | field, note, query, template | blocker | Inline list membership migration | Quote |
| F10 | field, note, query, template | editorial | Singleton sequences | Quote |
| F11 | field, note, query, template | blocker | Post-render skip and class defaults | Read |
| F12 | field, note, query, template | editorial | Dry-run destination | Quote |
| F13 | field, note, query, template | editorial | Several known explicit classes | Quote |
| F14 | field, note, query, template | blocker | Select acceptance versus entry metadata | Quote |
| F15 | field, note, query, template | blocker | Outline composition handoff | Quote |
| W01 | watcher, overlay, recovery | blocker | Silent event loss defeats B. | Read |
| W02 | watcher, overlay, recovery | blocker | A scoped check does not meet the commit check. | Quote |
| W03 | watcher, overlay, recovery | blocker | No wake-up for idle proof validation. | Quote |
| W04 | watcher, overlay, recovery | editorial | Parity needs a validated snapshot qualifier. | Quote |
| W05 | watcher, overlay, recovery | blocker | Current buffer and last published buffer differ. | Quote |
| W06 | watcher, overlay, recovery | blocker | A close certificate lacks a query-visible publish point. | Quote |
| W07 | watcher, overlay, recovery | blocker | The racy timestamp rule does not prove a save. | Read |
| W08 | watcher, overlay, recovery | editorial | Clean rename and clean deletion overlap. | Quote |
| W09 | watcher, overlay, recovery | blocker | Volatile bases lack distinct outward IDs. | Quote |
| W10 | watcher, overlay, recovery | editorial | The pin and request caps count different things. | Quote |
| W11 | watcher, overlay, recovery | editorial | Writer hold spans different phases. | Quote |
| W12 | watcher, overlay, recovery | blocker | Uncertain-commit recovery lists replay without a journal. | Read |
| W13 | watcher, overlay, recovery | blocker | No-op time is stated as recovery time. | Read |
| W14 | watcher, overlay, recovery | blocker | Repair and bypass lack a priority rule. | Quote |
| W15 | watcher, overlay, recovery | editorial | Repeated failure has no notice lifetime. | Quote |
| W16 | watcher, overlay, recovery | editorial | The journal window starts too early. | Quote |
| W17 | watcher, overlay, recovery | editorial | The write-path headline implies a ranking. | Quote |
| W18 | watcher, overlay, recovery | editorial | Build peak is still labeled pinned memory. | Quote |
| BND-01 | dependency, types, diagnostics, paths | blocker | OS-access whitelist omits the two template exceptions. | Quote |
| BND-02 | dependency, types, diagnostics, paths | blocker | config's state-home adapter outside the whitelist. | Quote |
| BND-03 | dependency, types, diagnostics, paths | blocker | lazy schema loading wrong caller / no legal boundary type. | Quote |
| BND-04 | dependency, types, diagnostics, paths | blocker | shared hierarchy type has no assigned home. | Quote |
| BND-05 | dependency, types, diagnostics, paths | blocker | public render/write vs. composed host seam. | Quote |
| BND-06 | dependency, types, diagnostics, paths | blocker | diagnostic path locator vs. foundation direction. | Quote |
| BND-07 | dependency, types, diagnostics, paths | blocker | heading-check input placement missing. | Quote |
| BND-08 | dependency, types, diagnostics, paths | editorial | EPIPE writer contradictory location. | Quote |
| BND-09 | dependency, types, diagnostics, paths | editorial | "core" alternates between crate and domain layer. | Quote |
| BND-10 | dependency, types, diagnostics, paths | blocker | reject-only exit status vs. every violation. | Quote |
| BND-11 | dependency, types, diagnostics, paths | blocker | shared admission may conflate confined inspection with scanner eligibility. | Quote |
| BND-12 | dependency, types, diagnostics, paths | editorial | delta row substitutes Comparison Key for metadata admission. | Quote |
| BND-13 | dependency, types, diagnostics, paths | editorial | parse rules normalize vs. reject empty segments. | Quote |
| BND-14 | dependency, types, diagnostics, paths | editorial | baseline cutover regenerate vs. delete. | Quote |
| BND-15 | dependency, types, diagnostics, paths | editorial | `SchemaService::new` feature-cutover ambiguity. | Quote |
| BND-16 | dependency, types, diagnostics, paths | editorial | midnight timer vs. no-idle-timer rule. | Quote |
| C01 | compatibility, release | blocker | A ledger row cannot authorize a frozen exit change | Read |
| C02 | compatibility, release | blocker | Held-cache fallback also changes a frozen exit | Read |
| C03 | compatibility, release | blocker | Invalid-config exit group has no before and after check | Quote |
| C04 | compatibility, release | blocker | Init hint has no output channel | Quote |
| C05 | compatibility, release | blocker | Freshness guarantee has the wrong connective and a stale Unix note | Quote |
| C06 | compatibility, release | editorial | Obsolete platform-family row survives its amendment | Quote |
| C07 | compatibility, release | editorial | Engine filename migration row is overbroad | Quote |
| C08 | compatibility, release | blocker | A patch with unchanged probes can still invalidate the store | Quote |
| C09 | compatibility, release | blocker | Schema format called Free, and no concrete row | Quote |
| C10 | compatibility, release | blocker | More frozen parser changes than the named exceptions | Quote |
| C11 | compatibility, release | blocker | Date config replacement lacks a migration row | Quote |
| C12 | compatibility, release | blocker | Dry-run and real writes disagree about binding input | Quote |
| C13 | compatibility, release | blocker | Date equality scope unclear across 19 and 30 | Quote |
| C14 | compatibility, release | blocker | Civil datetime YAML output has no representation given | Quote |
| C15 | compatibility, release | blocker | Diagnostic spelling has two candidates, and code rows are not concrete | Quote |
| C16 | compatibility, release | blocker | Bulk-index notice timing can contradict sink timing | Quote |
| C17 | compatibility, release | editorial | Query task-depth entry records a repair without matching T16 authorization | Quote |
| C18 | compatibility, release | blocker | Documented Git install and acceptance gate target different packages | Read |
| C19 | compatibility, release | blocker | Local install and package gate target a virtual root | Quote |
| C20 | compatibility, release | editorial | Release scope appears to ban the needed store build script | Quote |
| C21 | compatibility, release | blocker | The extractor row versus "no bump rule" | Quote |
| C22 | compatibility, release | editorial | Tag type is not specified by tag selection | Quote |
| C23 | compatibility, release | blocker | Root-only grant migration is not stated | Quote |

Raw scout text is in the retention-managed artifacts of workflow
`3d1e484c-3690-46e7-8163-9be4fbc9c442`. Each finding carries a verbatim quote
pair and a smallest fix in that text.
