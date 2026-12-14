# ABCDE coverage matrix

Use these lenses to assign affected mechanisms explicitly, then consolidate coverage in the final user report. Applicable letters alone add no sessions/checks, change-risk rating or quality scores. Profile selection and independent verification follow profiles.md; verdict rules remain unchanged.

Use the aspect names below in the existing discovery brief and flow notes. Select only aspects connected to observed code, requirements, interfaces or operational boundaries; load the linked dimension reference for applicable A dimensions and for other material aspects. Dimension IDs refine inspection questions and evidence; they create no automatic checks or reviewer assignments.

| Area | Applicable mechanisms |
|---|---|
| A — Architecture/design | Boundaries and ownership; dependency direction; lifecycle/state; failure isolation; test seams; code quality within affected flows. See [design and testability](../dimensions/design-testability.md). |
| B — Behavior/business | Preconditions and postconditions; validation/branching; edge cases and invariants; fallback behavior; user-visible outcomes. See [design and testability](../dimensions/design-testability.md). |
| C — Contracts/integration | API/event shape; producer-consumer agreement; serialization and defaults; compatibility/versioning; ordering and rollout. See [contracts and data](../dimensions/contracts-data.md). |
| D — Data/persistence | Identity and ownership; query/filter semantics; transaction boundaries; constraints and migration; consistency and recovery. See [contracts and data](../dimensions/contracts-data.md). |
| E — Security/operation | Authentication/authorization; tenant/resource isolation; trust boundaries and validation; error disclosure; concurrency/idempotency; lifecycle/cleanup; measured performance risk. See [security and operation](../dimensions/security-operation.md). |

Discover applicability once in common context; assign every applicable mechanism to a named flow owner using reviewers.md. Briefs declare areas/aspects, files/interfaces, questions/invariants and expected evidence/coverage. Group areas sharing a flow; split when independent mechanisms/perspectives justify it within profile limits. Focused/standard can cover all applicable areas through one discovery reviewer. A dedicated reviewer per area is allowed when supported by distinct needs, including extended eligibility, never a default five-agent plan. Workers return existing flow coverage/limitations; the coordinator derives the final matrix from evidence, not assignments. Each common check still has one executor.

The rendered matrix has one summary row per area:

- covered: applicable aspects were inspected within scope; details cite decisive paths/checks. Findings may exist.
- partial: some applicable aspects remain pending; details state what was covered and what remains.
- not_evaluated: applicable coverage could not be performed; details explain the constraint.
- not_applicable: no affected mechanism within scope; details justify that conclusion.

Mark a pending gap material when it prevents establishing required affected behavior or meeting a verified gate. Missing execution alone is not a gap when static evidence is decisive. Material gaps follow insufficient-evidence precedence unless a confirmed blocker already determines the verdict.

Use canonical finding IDs as cross-references. A cause spanning areas may be referenced in multiple rows; retain one finding block. Description consistency remains its existing check, not five new checks. Re-review refreshes only affected rows with justified evidence reuse.

The user report includes the matrix. Public comments include the existing findings/validation and material uncertainty needed to explain the verdict; they omit the matrix, area labels and classifications. Covered means inspected, not defect-free or a production guarantee.

Derive covered rows from inspected scenarios, not the assignment's area list or test count. State relevant accepted/rejected/fallback states, failure transitions, compatibility windows and resource lifecycle boundaries when the change owns them. The existing packet flow notes and limitation fields are sufficient; no new matrix columns, automatic five-agent topology or quality score is introduced.

## Coverage in new reviews

Use [schema 13 grouped coverage](../contracts/result-contract.md#schema-13-shared-evidence-and-grouped-coverage) for new final records. Include A01–A05, B01–B05, C01–C05, D01–D05, and E01–E07 exactly once in the groups for their respective areas. Reference decisive observations from `coverage.evidence` by ID. Record the reason for partial, not evaluated, or not applicable decisions and reconcile them before retention.

## Historical coverage in schemas 11 and 12

Schemas 11 and 12 stored each dimension as an individual row with `{id, status, details, material, finding_ids}`. Apply the [historical coverage contract](../contracts/result-compatibility.md#schema-11-required-purpose-and-dimensions) when interpreting these records. Their parent status excludes not-applicable dimensions. It is not applicable when none remain, covered when all are covered, not evaluated when all are not evaluated, and partial otherwise. The parent material flag is true when any dimension has a material gap. Its finding IDs are the sorted distinct union of dimension finding IDs.

Schemas 1–10 retain their original coverage shape and bytes. Evaluate historical reuse under its existing applicability rules.
