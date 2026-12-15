# Canonical review record — schema version 13

The coordinator completes and validates one final record. Worker [packet version 1](../execution/worker-packets.md) remains independent. Use [historical result contracts](result-compatibility.md) only when reading or recovering published schemas 1–12. Fields below are required in applicable objects. Use explicit null/empty arrays for unknown or inapplicable values. Use actual pinned revisions or snapshots and specific evidence.

## Canonical envelope

- `schema_version: 13` and `stage: final`. Include [assessment version 3](assessment.md) for new guided finals.
- `review_id` is `CR-` followed by the actual 20 lowercase hex run ID. Native retention binds it to its reservation.
- `previous_reviews` contains verified {review_id, reference, verified: true} with an actual durable archive reference or verified URL. Use null ID only for verified legacy unknown. New unlinked reviews use an empty array. `grandfathered_ids: {findings, checks}` declares only genuine IDs evidenced in linked sources. New IDs follow [identifiers](identifiers.md).
- `presentation: {kind, subject}` uses review/rereview/complement and a nonempty single-line functional title selected from scope. Preserve the label and subject across views and closure.
- `scope` contains repository, mode (pr/mr/commit/range/staged/unstaged/working/module/feature), base/head/snapshot/target/reference (text/null). Include head or snapshot.
- Include `findings`, `checks` and `coverage`. Coverage contains flows (strings), limitations ({kind, detail, material, public_summary}), adequate/stale (booleans), verification (independent/same_session/skipped/unavailable), execution, areas and evidence. Limitations use behavior/validation/execution, text detail, boolean material and text/null public summary. Public output projects material product/check/gate impact. Private execution mechanics stay in typed execution/trace/limitations. A material coverage gap still affects the verdict when absent from the limitations array.

## Findings

Fields: id (stable text), type code/description, status candidate/confirmed/rejected/unresolved, priority P0/P1/P2/P3, blocking (boolean), blocking_reason (text/null), origin introduced/preexisting/unknown, title, location, scenario, impact, evidence, correction.

Discovery emits candidates, not confirmation. Suspected blockers remain blocking=false until confirmed; capture their potential consequence in impact. Final has no candidate state. Blocking requires confirmation and a reason; severity does not determine it automatically.

location: path/line/url/section (text/null except positive integer/null line). Code requires actual path/line; description requires section without invented code lines. Use exact-version links when available.

evidence: nonempty array with kind static/executed, details text, check_id (null for static; included ID for executed). Confirmation requires decisive static flow or actual supporting execution; fixture/environment failures alone cannot prove a product defect. Structural relationships do not establish truth.

For new confirmed findings, existing impact also contains a concise consequence-based priority justification under [priority calibration](priority-calibration.md): damage, scope, recovery and the relevant boundary. This is a producer instruction, not a new field or parser inference. Do not put it in check purpose/result or require it retroactively in historical records.

## Checks

Fields: id, purpose (see below), command, revision (actual execution head/base/snapshot, or prior revision for justified reuse), status passed/failed/blocked/not_run, failure_kind (product/fixture/environment if failed; otherwise null), evidence (text; nullable only if not_run), reused (boolean), reuse_reason (nonempty text if reused, otherwise null), rerun_reason (text/null).

`checks[].purpose` is required nonblank single-line UTF-8-encodable text (maximum 4000 characters, no control characters). It states the behavior, condition or hypothesis the check verifies and why it is relevant. Declare it before execution in the exact request; capture preserves it unchanged in receipt schema 2, the coordinator copies it into the neutral ledger and final 13, and retention validates exact equality when that receipt is selected. `purpose` describes the question; `evidence` describes the observed result; finding scenario/impact describes the defect and consequence. Do not copy the finding interpretation into a check purpose. A command name alone is not a purpose.

Include reference (text/null): retained source of the actual execution. Reused checks require a durable reference and retain the original revision. Keep meaningful output, test result, skipped/blockage reason and selected log references in evidence; render those in Validación rather than repeating finding scenario/impact. Public projection redacts private commands/paths while preserving check ID, revision and useful result.

Include execution: {kind: local/static/external/reused, executor: identity/null}. Local covers actual isolated commands (build/test/install/reproduction); passed/failed require an executor ID. A blocked/not_run local check may use null when no workspace ran; a supplied ID still needs a binding. Static inspection and observed external CI use null; external passed/failed require an actual source reference. Reused kind exactly matches reused=true and preserves its original version/reference/justification. Never create an executor solely for static/CI/reuse.

Local IDs bind to context.executors and cierre.executors with the actual head/base or pinned snapshot. An executor with a snapshot requires check.revision equal to that snapshot identity; clean baseline uses its actual base HEAD and snapshot null, never local snapshot evidence. Retention verifies registered workspace Git provenance before disposal. Subsequent validation uses retained sources after cleanup, without requiring deleted worktrees. Portable records preserve execution IDs/kinds; private workspace provenance remains in the source archive, outside public comments.

An optional local command receipt is referenced as `evidence/<attempt>-<check-id>-receipt.json`. New capture writes receipt schema 2, with the exact declared purpose, and binds exact argv, workspace cwd, revision, executor, observed start/finish/exit, and stdout/stderr descriptors. The source check's `command` must equal `shlex.join(argv)`, and receipt `cwd` must equal the registered executor's `workspace`; capture and retained validation enforce both bindings. Select the receipt and both log files as evidence separately; each stream reference is flat, such as `evidence/<attempt>-<check-id>-out.log`. Retain preflight and the final source gate validate the receipt bytes, hashes, check ID, executor and revision. Empty logs are valid when their observed hashes and byte counts match. A missing exit code cannot support passed/failed. Each retry uses a new attempt directory and new flat filenames, preserving the earlier receipt and logs.

The shared ledger additionally keeps executor and fixture/configuration identities; worker packets use this compact projection. Reuse identifies unchanged relevant inputs/configuration and keeps the original revision; it never relabels old execution as current. Reruns record reason. Baseline evidence refers to actual base, not new-head execution. Static-only review legitimately has no checks.

## Final-only fields

- profile focused/standard/deep/extended, with profile_reason giving original selection source, concrete basis and observed escalation. Normalize economy → focused and balanced → standard only for new requests. Assignment justifications stay in context/briefs.
- responsible: name/username/source (text/null), verified boolean. Username has no @ prefix. Mentions require an actual verified account; verified display name is sufficient without an account. Unknown renders No identificado.
- change_authors: identity array, empty for unknown. Each entry has name/username/source (text/null), verified boolean, commits (nonempty distinct reviewed commit identities; an explicitly attributed local snapshot may use its snapshot identity). Verified entries need an identity/source; usernames use the responsible-account rules. Commit membership and account mapping are coordinator evidence checks, not established by structural validation. Exact duplicate entries are invalid. Separate this attribution from MR/PR assignment, creator and committer. Unknown identities never become mentions.
- description: status aligned/needs_update/unverified for MR/PR, otherwise not_applicable; identity (captured text/hash identity or null when unavailable); details text.
- verdict approvable/approvable_with_reservations/not_approvable/insufficient_evidence; verdict_reason text; reservations (concrete nonblocking text array). Use profiles.md precedence; reservations cannot waive material uncertainty.
- rereview: id/status/details array; status is resolved/still_valid/withdrawn/new/not_reevaluated. Each row also requires previous_review_id, previous_reference, previous_finding_id, previous_title, previous_url (text/null), and check_ids (array). Prior rows reference verified previous_reviews lineage and retain the actual source ID/title; previous_reference exactly matches its source reference. Legacy unknown review IDs stay null. Only verified public source URLs populate previous_url. New rows have all previous_* null. Resolved/withdrawn/not_reevaluated IDs need not remain in current findings. Untouched prior claims are explicitly not_reevaluated, never silently resolved.
- aliases: object mapping duplicate IDs directly to surviving finding/re-review IDs; empty when none. Preserve it in the final record for incremental reviews, including historical aliases explicitly declared in grandfathered_ids.findings and linked directly to a survivor with verified prior finding provenance, never chains or self-aliases. Workers do not supply this coordinator registry.
- resources: cleanup complete/not_needed/pending; residuals (exact path array); publication not_requested/draft/published/failed. Residuals require pending cleanup. Published needs actual remote evidence retained outside disposable resources.

The durable run/skill version, file inventory and closure belong in cierre.json under the selected [archive guide](../archive/artifacts.md); optional evaluation measurements remain in measurements.json, outside this final schema. A retained report/fixture is not a pending temporary residual. Complete cleanup does not mean deleting the archive. Retain final records before disposal; update resources only from observed cleanup evidence.

## Execution and profile history

Use [profiles](../workflow/profiles.md) for required assignment counts, fallback rules and verdict precedence. The plan binds required discovery, verification and independent project gates to active briefs/policy sources. Retain completed passes from actual reviewer contexts and source references. Reusing the packet context ID, reviewer or provider does not establish independence. Separate unmet obligations and observed tool/restriction/dispatch/quota fallbacks from completed results. A missing subagent request or a small slot count alone is not fallback evidence.

`coverage.execution` contains `selection_source` (explicit/automatic), `status` (fulfilled/degraded), and arrays `plan`, `results`, `fallbacks` and `profile_history`.

- Plan row {id, role, independent, required, reference, selection_id, superseded_by}. Use a unique nonempty ID, role discovery/verification/project_gate, booleans for independent/required, the active source reference, authorizing selection ID and nullable superseding ID.
- Result row {assignment_id, reviewer_context, provider_id, reference}. Include only completed passes. Provider ID may be null. Fallback row {assignments, reason, detail, source} names affected IDs and an observed tool_unavailable/explicit_restriction/dispatch_failed/quota_exhausted reason.
- History row {id, profile, selection_source, reason, reference, phase, actor, authority, affected_assignments, changed_from, event_id}. Use exact helper-returned sequence S001 onward. The initial `prepare` row is immutable and matches the original selection source. Later observed changes retain authority, phase, affected IDs and trace/source bindings. The last profile must match the effective `profile`. Preserve already incurred obligations and started/completed/project-gate rows. Supersede only eligible unstarted rows and mark them no longer required.

Final batches follow all active discovery. Partition extended batches only into separately assigned candidates and invariants. The originally bound dispatch establishes freshness, including when a later identity annotation supplies evidence. Degraded final events still obey ordering. An observed coordinator fallback without agent dispatch needs its assignment's observed stage start. Classify a verification row as historical only with a valid lower-profile binding or completion at/before the last discovery completion. Other active rows are final, including missing results. Apply final counts after classification. Aggregate **all active rows**: any missing result yields unavailable, otherwise fallback/lost independence yields same_session, otherwise independent. Standard may skip when no verification is required. Active project gates remain separate. A later independent pass does not erase historical fallback/absence.

## Guided retained reference index

New guided runs may select `evidence/reference-index.json` with schema 1 `{schema_version, aliases, inputs}`. This private sidecar binds renamed sources and material inputs to retained bytes.

`aliases` maps one original local evidence path to one flat retained evidence path and the SHA-256 observed for the original bytes. The destination bytes must match that digest. Aliases cannot target another alias, form a cycle, self-reference, contain a URL, or grant access to an unselected path. A nested original path is permitted only as an alias key; the canonical destination remains a selectable flat evidence file.

`inputs` records selected `{reference, purpose, sha256}` rows. Purposes are `description`, `requirements`, `notes`, `plan`, `configuration`, or `other`. The index is selected and hashed through `review_inputs.sources`, but never lists itself as one of its inputs. A guided context declares `reference_index="evidence/reference-index.json"`; validation checks the captured digest and selected bytes. Aligned or updated descriptions require exactly one selected `purpose=description` input whose content hash matches both the index and `description.identity` (hex or `sha256:<hex>`).

Three guarantees remain separate: archive integrity confirms retained files match their closure hashes; the guided reference index verifies declared aliases and selected material inputs; semantic checks validate typed IDs and explicit links in the record and selected briefs/results. A valid hash does not prove that a review claim is true. For historical results without the selected index, apply the original integrity contract.

## Schema 13: shared evidence and grouped coverage

New guided writes use [assessment version 3](assessment.md), including cumulative member identities, last material outcomes, observed hashes and immutable authorization history. Its current dispositions preserve independent decisions and their original validity; historical versions 1 and 2 remain readable without rewriting their bytes. A tracking result cannot remove a still-valid confirmed finding from the verdict or close it using only inconclusive evidence.

Each of A–E appears once in `coverage.areas` as `{area, applicability, applicability_reason, groups}`. Applicability is `applicable`, `not_applicable` or `undetermined`; the latter two require a reason. Each group is `{ids, status, reason, evidence_ids, finding_ids, material}`. Its `ids` contains one or more dimensions of that area; every one of the 27 IDs must appear exactly once. Status is `covered`, `partial`, `not_evaluated` or `not_applicable`. Covered requires evidence and a null reason; other states require a reason. A material gap is permitted only for partial/not-evaluated coverage. Do not group dimensions whose real status or materiality differs.

`coverage.evidence` is an array of unique `{id, kind, detail, check_id, reference}` entries, with IDs `EV001` onward. Kind `static` requires null `check_id`; kind `check` refers to an existing check. `reference` may be null or a selected source/location. Groups reference these entries by ID and known findings by ID, without repeating their prose. The ABCDE summary is derived, never a separate competing input. Uncertainty and material gaps remain explicit in the report and verdict. Full archives and compact records use the same final schema; delivery does not change coverage.

Only compact finals carry `compact_identity: {inputs_sha256, logical_scope_identity, created_at}`. The compact writer inserts and verifies it against the reservation. Follow [compact binding](../archive/compact-artifacts.md) before building a final-dependent sidecar.

### Reconciling applicability before retention

Before retention, reconcile each proposed `not_applicable` dimension with the scoped flows, confirmed findings, worker invariant observations and observed checks. Attach the existing evidence ID when it establishes the behavior. Use partial or not evaluated when relevant behavior still needs evidence. Apply the same rule on clean reviews and on failed checks.

Before marking an A dimension covered, check that the retained observations answer its applicable [code quality questions](../dimensions/design-testability.md#code-quality-within-the-reviewed-flow) for the assigned flow. Cite applicable project guidance where it governs the decision. If a relevant question remains unanswered, use partial or not evaluated and assess materiality under the existing verdict rules. Close clean design decisions with the same evidence standard.

B02 includes reachable empty inputs and boundary values even when the implementation handles them without an explicit branch. E04 applies when the changed path delivers an error to the inspected caller. Record the observed disclosure at that boundary and distinguish it from any unknown handling or logging beyond it. Keep `not_applicable` for a dimension outside the inspected scope.

## Mechanical tools

Run python /absolute/skill/scripts contract validate --input /absolute/record.json. render-user/render-comment produce Spanish Markdown; read errors and repair the record, not product code. Without Python/filesystem, enforce the same contract through supported structured tools or an in-chat record; honor no-create instructions.

Optional deduplicate consumes a findings array plus --groups containing explicitly selected same-cause ID arrays. It preserves all scenarios. Coordinator/verifier decides equivalence; matching titles do not.
