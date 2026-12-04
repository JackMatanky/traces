# Traces architecture build issues

Review this breakdown against the [design spec](../arch-design/spec.md).
The CLI stays in its current crate until the vertical slice and gates pass.
No issue starts LSP or MCP delivery.

## Build order

### Baselines

- [01: Pin frozen behavior and check the ledger](issues/01-pin-frozen-behavior-and-check-the-ledger.md).
  Design decisions:
  [16](../arch-design/tickets/16-grilling-compatibility-envelope.md),
  [36](../arch-design/tickets/36-reconcile-decisions-and-audit-coverage.md).
- [02: Add the Verus verification gate](issues/02-add-the-verus-verification-gate.md).
  Design decisions:
  [36](../arch-design/tickets/36-reconcile-decisions-and-audit-coverage.md).
- [03: Record performance baselines](issues/03-record-performance-baselines.md).
  Design decisions:
  [26](../arch-design/tickets/26-measure-index-recovery-journal.md),
  [36](../arch-design/tickets/36-reconcile-decisions-and-audit-coverage.md).
- [04: Guard layer direction and public API](issues/04-guard-layer-direction-and-public-api.md).
  Design decisions:
  [35](../arch-design/tickets/35-crate-topology-and-public-surface.md),
  [36](../arch-design/tickets/36-reconcile-decisions-and-audit-coverage.md).
- [05: Draft design records](issues/05-draft-design-records.md). Design
  decisions:
  [36](../arch-design/tickets/36-reconcile-decisions-and-audit-coverage.md).

### Foundations

- [06: Handle closed pipes at the output boundary](issues/06-handle-closed-pipes-at-the-output-boundary.md).
  Design decisions:
  [16](../arch-design/tickets/16-grilling-compatibility-envelope.md),
  [33](../arch-design/tickets/33-workspace-host-and-composition.md),
  [34](../arch-design/tickets/34-error-and-diagnostic-architecture.md).
- [07: Define diagnostics and exits](issues/07-define-diagnostics-and-exits.md).
  Design decisions:
  [20](../arch-design/tickets/20-schema-note-typing-and-validation.md),
  [34](../arch-design/tickets/34-error-and-diagnostic-architecture.md).
- [08: Constrain project paths](issues/08-constrain-project-paths.md). Design
  decisions: [32](../arch-design/tickets/32-path-and-capability-model.md).
- [09: Resolve exact and folded names](issues/09-resolve-exact-and-folded-names.md).
  Design decisions:
  [24](../arch-design/tickets/24-index-read-model-and-query-execution.md),
  [32](../arch-design/tickets/32-path-and-capability-model.md).
- [10: Exclude the admitted metadata directory](issues/10-exclude-the-admitted-metadata-directory.md).
  Design decisions:
  [25](../arch-design/tickets/25-index-freshness-and-invalidation.md),
  [32](../arch-design/tickets/32-path-and-capability-model.md).
- [11: Pin the temporal frame](issues/11-pin-the-temporal-frame.md). Design
  decisions:
  [21](../arch-design/tickets/21-ambient-environment-and-execution-context.md),
  [30](../arch-design/tickets/30-temporal-boundary-and-dialects.md),
  [33](../arch-design/tickets/33-workspace-host-and-composition.md).
- [12: Introduce the runtime value model](issues/12-introduce-the-runtime-value-model.md).
  Design decisions: [18](../arch-design/tickets/18-value-model.md),
  [19](../arch-design/tickets/19-coercion-and-comparison-policy.md).
- [13: Define relations and ordering](issues/13-define-relations-and-ordering.md).
  Design decisions:
  [19](../arch-design/tickets/19-coercion-and-comparison-policy.md),
  [29](../arch-design/tickets/29-query-core-and-plan.md),
  [31](../arch-design/tickets/31-template-engine-boundary.md).
- [14: Unify date format parsing](issues/14-unify-date-format-parsing.md).
  Design decisions:
  [21](../arch-design/tickets/21-ambient-environment-and-execution-context.md),
  [23](../arch-design/tickets/23-note-document-model.md),
  [30](../arch-design/tickets/30-temporal-boundary-and-dialects.md).
- [15: Parse natural-language dates and periods](issues/15-parse-natural-language-dates-and-periods.md).
  Design decisions:
  [19](../arch-design/tickets/19-coercion-and-comparison-policy.md),
  [29](../arch-design/tickets/29-query-core-and-plan.md),
  [30](../arch-design/tickets/30-temporal-boundary-and-dialects.md).
- [16: Extract periodic filenames and expose file.date](issues/16-extract-periodic-filenames-and-expose-file-date.md).
  Design decisions:
  [21](../arch-design/tickets/21-ambient-environment-and-execution-context.md),
  [23](../arch-design/tickets/23-note-document-model.md),
  [30](../arch-design/tickets/30-temporal-boundary-and-dialects.md).

### Notes and schemas

- [17: Build the note document contract](issues/17-build-the-note-document-contract.md).
  Design decisions: [23](../arch-design/tickets/23-note-document-model.md).
- [18: Unify field, link, and task facts](issues/18-unify-field-link-and-task-facts.md).
  Design decisions:
  [17](../arch-design/tickets/17-grilling-forward-consumers-and-design-pressure.md),
  [18](../arch-design/tickets/18-value-model.md),
  [23](../arch-design/tickets/23-note-document-model.md),
  [24](../arch-design/tickets/24-index-read-model-and-query-execution.md).
- [19: Extend schema format and select entries](issues/19-extend-schema-format-and-select-entries.md).
  Design decisions:
  [20](../arch-design/tickets/20-schema-note-typing-and-validation.md),
  [37](../arch-design/tickets/37-schema-internals-simplification.md).
- [20: Resolve and check schema fields](issues/20-resolve-and-check-schema-fields.md).
  Design decisions:
  [20](../arch-design/tickets/20-schema-note-typing-and-validation.md),
  [37](../arch-design/tickets/37-schema-internals-simplification.md).
- [21: Resolve class bindings](issues/21-resolve-class-bindings.md). Design
  decisions:
  [20](../arch-design/tickets/20-schema-note-typing-and-validation.md),
  [37](../arch-design/tickets/37-schema-internals-simplification.md).
- [22: Validate hierarchy and publish generations](issues/22-validate-hierarchy-and-publish-generations.md).
  Design decisions:
  [20](../arch-design/tickets/20-schema-note-typing-and-validation.md),
  [33](../arch-design/tickets/33-workspace-host-and-composition.md),
  [37](../arch-design/tickets/37-schema-internals-simplification.md).
- [23: Check advisory body outlines](issues/23-check-advisory-body-outlines.md).
  Design decisions: [38](../arch-design/tickets/38-body-section-schemas.md).

### Index query and template

- [24: Project config and index policy](issues/24-project-config-and-index-policy.md).
  Design decisions:
  [21](../arch-design/tickets/21-ambient-environment-and-execution-context.md),
  [22](../arch-design/tickets/22-config-ownership-and-lifecycle.md),
  [25](../arch-design/tickets/25-index-freshness-and-invalidation.md).
- [25: Keep trust and init predictable](issues/25-keep-trust-and-init-predictable.md).
  Design decisions:
  [16](../arch-design/tickets/16-grilling-compatibility-envelope.md),
  [22](../arch-design/tickets/22-config-ownership-and-lifecycle.md).
- [26: Make unattended prompts deterministic](issues/26-make-unattended-prompts-deterministic.md).
  Design decisions:
  [21](../arch-design/tickets/21-ambient-environment-and-execution-context.md),
  [31](../arch-design/tickets/31-template-engine-boundary.md).
- [27: Fence store identity and freshness](issues/27-fence-store-identity-and-freshness.md).
  Design decisions:
  [24](../arch-design/tickets/24-index-read-model-and-query-execution.md),
  [25](../arch-design/tickets/25-index-freshness-and-invalidation.md),
  [26](../arch-design/tickets/26-measure-index-recovery-journal.md),
  [28](../arch-design/tickets/28-live-buffer-and-persisted-index-consistency.md).
- [28: Store facets and expose snapshot reads](issues/28-store-facets-and-expose-snapshot-reads.md).
  Design decisions:
  [24](../arch-design/tickets/24-index-read-model-and-query-execution.md),
  [25](../arch-design/tickets/25-index-freshness-and-invalidation.md),
  [28](../arch-design/tickets/28-live-buffer-and-persisted-index-consistency.md).
- [29: Repair or bypass a damaged cache](issues/29-repair-or-bypass-a-damaged-cache.md).
  Design decisions:
  [25](../arch-design/tickets/25-index-freshness-and-invalidation.md),
  [26](../arch-design/tickets/26-measure-index-recovery-journal.md),
  [34](../arch-design/tickets/34-error-and-diagnostic-architecture.md).
- [30: Measure durability through store close](issues/30-measure-durability-through-store-close.md).
  Design decisions:
  [25](../arch-design/tickets/25-index-freshness-and-invalidation.md),
  [26](../arch-design/tickets/26-measure-index-recovery-journal.md),
  [27](../arch-design/tickets/27-index-replay-prototype-and-fault-tests.md),
  [36](../arch-design/tickets/36-reconcile-decisions-and-audit-coverage.md).
- [31: Unify query planning and predicates](issues/31-unify-query-planning-and-predicates.md).
  Design decisions:
  [19](../arch-design/tickets/19-coercion-and-comparison-policy.md),
  [29](../arch-design/tickets/29-query-core-and-plan.md).
- [32: Group query rows and count results](issues/32-group-query-rows-and-count-results.md).
  Design decisions: [29](../arch-design/tickets/29-query-core-and-plan.md).
- [33: Render groups and escape output](issues/33-render-groups-and-escape-output.md).
  Design decisions: [29](../arch-design/tickets/29-query-core-and-plan.md),
  [33](../arch-design/tickets/33-workspace-host-and-composition.md),
  [34](../arch-design/tickets/34-error-and-diagnostic-architecture.md).
- [34: Correct orphan task display depth](issues/34-correct-orphan-task-display-depth.md).
  Design decisions:
  [16](../arch-design/tickets/16-grilling-compatibility-envelope.md),
  [29](../arch-design/tickets/29-query-core-and-plan.md).
- [35: Pass typed values to templates](issues/35-pass-typed-values-to-templates.md).
  Design decisions:
  [19](../arch-design/tickets/19-coercion-and-comparison-policy.md),
  [30](../arch-design/tickets/30-temporal-boundary-and-dialects.md),
  [31](../arch-design/tickets/31-template-engine-boundary.md),
  [37](../arch-design/tickets/37-schema-internals-simplification.md).
- [36: Plan template writes and dry runs once](issues/36-plan-template-writes-and-dry-runs-once.md).
  Design decisions:
  [20](../arch-design/tickets/20-schema-note-typing-and-validation.md),
  [31](../arch-design/tickets/31-template-engine-boundary.md).
- [37: Test generation parity and measure descendants](issues/37-test-generation-parity-and-measure-descendants.md).
  Design decisions:
  [36](../arch-design/tickets/36-reconcile-decisions-and-audit-coverage.md),
  [37](../arch-design/tickets/37-schema-internals-simplification.md).

### Host and commands

- [38: Admit requests through the workspace host](issues/38-admit-requests-through-the-workspace-host.md).
  Design decisions:
  [21](../arch-design/tickets/21-ambient-environment-and-execution-context.md),
  [22](../arch-design/tickets/22-config-ownership-and-lifecycle.md),
  [33](../arch-design/tickets/33-workspace-host-and-composition.md).
- [39: Prepare runtime and proof boundaries](issues/39-prepare-runtime-and-proof-boundaries.md).
  Design decisions:
  [25](../arch-design/tickets/25-index-freshness-and-invalidation.md),
  [28](../arch-design/tickets/28-live-buffer-and-persisted-index-consistency.md),
  [33](../arch-design/tickets/33-workspace-host-and-composition.md).
- [40: Derive overlay facts without persisting them](issues/40-derive-overlay-facts-without-persisting-them.md).
  Design decisions:
  [28](../arch-design/tickets/28-live-buffer-and-persisted-index-consistency.md),
  [33](../arch-design/tickets/33-workspace-host-and-composition.md).
- [41: Set wait budgets and prepare recovery](issues/41-set-wait-budgets-and-prepare-recovery.md).
  Design decisions:
  [28](../arch-design/tickets/28-live-buffer-and-persisted-index-consistency.md),
  [33](../arch-design/tickets/33-workspace-host-and-composition.md),
  [36](../arch-design/tickets/36-reconcile-decisions-and-audit-coverage.md).
- [42: Run list through the workspace host](issues/42-run-list-through-the-workspace-host.md).
  Design decisions:
  [33](../arch-design/tickets/33-workspace-host-and-composition.md),
  [35](../arch-design/tickets/35-crate-topology-and-public-surface.md),
  [36](../arch-design/tickets/36-reconcile-decisions-and-audit-coverage.md).
- [43: Run table and task through the host](issues/43-run-table-and-task-through-the-host.md).
  Design decisions: [29](../arch-design/tickets/29-query-core-and-plan.md),
  [33](../arch-design/tickets/33-workspace-host-and-composition.md),
  [36](../arch-design/tickets/36-reconcile-decisions-and-audit-coverage.md).
- [44: Run templates through the host](issues/44-run-templates-through-the-host.md).
  Design decisions: [31](../arch-design/tickets/31-template-engine-boundary.md),
  [33](../arch-design/tickets/33-workspace-host-and-composition.md),
  [36](../arch-design/tickets/36-reconcile-decisions-and-audit-coverage.md).
- [45: Expose check flags and JSON](issues/45-expose-check-flags-and-json.md).
  Design decisions:
  [20](../arch-design/tickets/20-schema-note-typing-and-validation.md),
  [34](../arch-design/tickets/34-error-and-diagnostic-architecture.md),
  [38](../arch-design/tickets/38-body-section-schemas.md).
- [46: Route index trust and init through the host](issues/46-route-index-trust-and-init-through-the-host.md).
  Design decisions:
  [22](../arch-design/tickets/22-config-ownership-and-lifecycle.md),
  [25](../arch-design/tickets/25-index-freshness-and-invalidation.md),
  [33](../arch-design/tickets/33-workspace-host-and-composition.md),
  [34](../arch-design/tickets/34-error-and-diagnostic-architecture.md).
- [47: Define the before and after note check](issues/47-define-the-before-and-after-note-check.md).
  Design decisions:
  [20](../arch-design/tickets/20-schema-note-typing-and-validation.md),
  [38](../arch-design/tickets/38-body-section-schemas.md).

### Release

- [48: Run release-build compatibility gates](issues/48-run-release-build-compatibility-gates.md).
  Design decisions:
  [16](../arch-design/tickets/16-grilling-compatibility-envelope.md),
  [25](../arch-design/tickets/25-index-freshness-and-invalidation.md),
  [34](../arch-design/tickets/34-error-and-diagnostic-architecture.md),
  [36](../arch-design/tickets/36-reconcile-decisions-and-audit-coverage.md),
  [37](../arch-design/tickets/37-schema-internals-simplification.md).
- [49: Add release checks and tag tasks](issues/49-add-release-checks-and-tag-tasks.md).
  Design decisions:
  [35](../arch-design/tickets/35-crate-topology-and-public-surface.md),
  [39](../arch-design/tickets/39-codebase-versioning-and-release.md).
- [50: Split the CLI crate last](issues/50-split-the-cli-crate-last.md). Design
  decisions:
  [35](../arch-design/tickets/35-crate-topology-and-public-surface.md),
  [36](../arch-design/tickets/36-reconcile-decisions-and-audit-coverage.md),
  [39](../arch-design/tickets/39-codebase-versioning-and-release.md).
- [51: Compare performance and proof cost](issues/51-compare-performance-and-proof-cost.md).
  Design decisions:
  [26](../arch-design/tickets/26-measure-index-recovery-journal.md),
  [35](../arch-design/tickets/35-crate-topology-and-public-surface.md),
  [36](../arch-design/tickets/36-reconcile-decisions-and-audit-coverage.md),
  [37](../arch-design/tickets/37-schema-internals-simplification.md).
- [52: Align help migration docs and vocabulary](issues/52-align-help-migration-docs-and-vocabulary.md).
  Design decisions:
  [16](../arch-design/tickets/16-grilling-compatibility-envelope.md),
  [35](../arch-design/tickets/35-crate-topology-and-public-surface.md),
  [36](../arch-design/tickets/36-reconcile-decisions-and-audit-coverage.md),
  [39](../arch-design/tickets/39-codebase-versioning-and-release.md).

## Research inputs

[Research tickets 01 to 15](../arch-design/map.md#decisions-so-far) supply
precedents. They do not add build scope. The build issues link to the decisions
that control behavior and verification.

## Scope and review notes

- Human decisions cover ADR acceptance, durability, and admission budgets.
- The LSP effort owns the restart target and live-editor wiring.
- The MCP effort owns file-operation recovery and multi-note write guards.
- Descendant storage changes wait for parity and measurements.
- The [extraction ledger][ledger] is a review aid. Its proposed owners and
  source lines reflect the extraction date. Ticket text and design decisions
  control the build scope. A mapped row does not show that a test passed.

[ledger]: ../arch-design/research/to-tickets/coverage.tsv
