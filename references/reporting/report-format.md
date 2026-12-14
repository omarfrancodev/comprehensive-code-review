# User reports and public comments

Use one [canonical final record](../contracts/result-contract.md). For public comments load [their format](public-comment-format.md). Report in the user's language; internal enums remain stable. The optional renderer produces Spanish Markdown; other languages/requested formats map the same fields manually. Persist canonical JSON internally under artifacts.md; do not duplicate full JSON in the user response unless requested. Explicit full/brief project delivery uses delivery.md; the brief projection never replaces the required complete internal report or changes its verdict/coverage.

## Presentation rules

Use `**ID**` for check labels, unresolved finding labels and re-review ledger labels in both projections, keeping punctuation outside the bold span. Preserve the actual ID, link target, blank lines around HTML anchors and the established finding heading hierarchy. Escape supplied text separately from generated Markdown. Equivalent full/brief delivery labels follow the same convention; inline cross-references need not repeat label formatting. Historical IDs remain unchanged.

Public finding wording may use the optional source-bound editorial context in [publication.md](publication.md). This view never changes the source record or its technical decisions; omitted edits inherit original text. Use the same edited correction in the finding and its acceptance condition. Complete the single editorial pass even when the helper verifies body integrity; private reports and portable full/brief exports retain original finding text.

After the title, verdict first; one result per project/scope; one finding per cause. Use exact base/head/snapshot and verified links. Code needs a real version-specific file/line; description issues use the MR/PR section plus change evidence. Never link removed temporary workspaces.

With the [assessment extension](../contracts/assessment.md), show the scope of the verdict and inspected delta in the user response, report, public comment and delivery. Use the retained disposition and conditions when a finding is excluded from required resolution. Keep its ID, priority, confirmation and impact visible. Show the disposition in place of a required correction and leave the original decision source in the archive. A follow-up retains its bounded label even when a separate ancestor proves ordinary coverage for reuse.

Use H2 for the review title, H3 for verdict, Hallazgos and each icon/priority-name/code/ID block, H4 for its finding title. Hallazgos always includes confirmed P0/P1/P2/P3 counts with their respective colored circle, including zero; use the same summary in user reports, public comments and brief deliveries. Separate verdict reason from heading and use one metadata field per Markdown list item. Finding fields are list items too; plain consecutive newlines are soft breaks. Separate headings, paragraphs and lists with blank lines. Escape literal untrusted text. Translate user-facing values; internal enums remain in records. Manual rendering follows this contract.

After Escenario, show one Activación line when the confirmed code finding has a classification. Show the scenario kind and qualitative likelihood. The private archive report can append the short rationale. Public comments and portable Markdown show only the labels. The portable JSON sanitizes the rationale as review prose. Historical reports without activation keep their existing block. [Activation criteria](../contracts/assessment.md#finding-activation)

Confirmed findings appear as findings; unresolved claims/material limits appear as uncertainties. Rejected candidates stay internal unless withdrawing prior claims. Omit empty conditional sections, full logs, duplicate findings tables and speculative defects. Give observable corrections, not an unsolicited patch. Finding evidence is concise decisive static evidence or linked check IDs; Validación adds the existing meaningful check output/results, skipped checks, blockage and retained log references instead of copying scenario/impact paragraphs.

Priority labels: 🔴 P0 — Crítico; 🟠 P1 — Alto; 🟡 P2 — Importante; 🔵 P3 — Menor. Translate labels as needed, preserve circle/code. Apply the canonical [priority calibration](../contracts/priority-calibration.md), preserving its separate confirmation, origin and blocking decisions. New confirmed findings justify the chosen boundary once in existing Impacto, not in check purpose/result. Conditions come from actual blockers/nonblocking reservations, never silent acceptance of material unknown behavior.

## Canonical title

Select presentation once from scope/context, without extra discovery: kind review -> Code Review; rereview -> Re-review; complement -> Complement Code Review. subject is a short functional description of the reviewed change, not a worker/profile name or invented outcome. Render `## <kind label> — <subject>` in both projections. Re-review/complement meaning and continuity follow re-review.md. Preserve stable finding IDs separately from display ordinals. Legacy schemas 1–3 retain Code Review without guessed presentation; their current rendering uses the same heading hierarchy.

## User Report Format — fixed order

Required: verdict/reason; persistent review ID and relevant previous report links; project/mode/reference/version/target; MR/PR responsible person (local: Responsable); change authors; profile/reason and verification mode; MR/PR description result (local: No aplica; revisión local); Hallazgos with confirmed counts and blocks or clean-review sentence; meaningful validation and covered flows; ABCDE coverage matrix for new reviews. Preserve historical IDs and missing legacy fields honestly.

For final schemas 10/11, the private report states the initial and effective profiles separately. If the selection changed, it also lists each transition with phase and reason. The public comment omits profile history and fulfillment details; legacy reports retain their historical profile line.

Then conditional sections, in this order: uncertainties; conditions/reservations; re-review ID changes; residual resources or actual publication outcome. Omit successful cleanup mechanics. Residual resources need exact paths and next actions. Reused evidence/substantive reruns are identified. No executed checks means an explicit static-only statement.

See the [private report example](../../docs/examples/user-report.md) for the complete Markdown template.

Use review-areas.md states and scope rules; Cubierta means inspected, including any confirmed findings. Each row is concise and references existing findings. No overall risk level or quality score. Legacy version 1 records have no guessed matrix.

When no findings are confirmed, keep Hallazgos and four zero counts, then say no defects were confirmed within the reviewed scope. Target 60–120 words per finding without omitting decisive evidence. Validation summarizes checks.evidence and actual observed outputs; command text alone is insufficient. With no executions, state static-only and any unexecuted required checks. Report every prior ID's reassessed or not_reevaluated status and provenance in re-review changes, even when absent from findings.

## Execution information by audience

Final schemas 8–10 private metadata include “Ejecución del perfil: cumplida/degradada”, alongside actual verification. Public metadata omits both the profile and its fulfillment mechanics. Do not present a degraded requested strategy as fulfilled.

Schemas 8–10 keep typed limitations and execution provenance in the private report/record. Public/manual rendering follows [publication.md](publication.md): relevant product/check/gate impact, no review mechanics. Material ABCDE gaps remain visible without the matrix; deduplicate uncertainties/reservations. Historical public limitations require source-bound classification. One coordinator draft pass covers all public fields; helpers do not certify arbitrary prose as semantically safe.

Separate confirmation, priority and blocking when consolidating observations. Confirmed P3/nonblocking findings remain findings; relevant behavior/compatibility uncertainty uses the existing typed limitation and public_summary even when it does not block integration. Do not hide an observed issue only because exact production volume is unknown, and do not promote an unsupported suggestion to a defect. Rejected hypotheses remain private under the existing rule. Examples: [scenario disposition](../../docs/examples/review-scenario-disposition.md).

## Traceable validation, evidence and coverage

For each listed check show ID/state/revision, then nested **Propósito** and **Resultado** items, followed by any actual safe reference. Missing historical purpose displays `Propósito no registrado (resultado anterior)`; no inferred objective. Findings keep scenario/impact/correction and a nested evidence list. Group by the real check ID, link to its Validación anchor, omit an exact copy of that check's original result, retain distinct deltas as subitems and keep a link even when no delta remains. Different check IDs remain distinct even with identical outputs. Each distinct static observation remains an **Inspección estática** item without a fabricated check. Remove only exact duplicates from the same origin.

The same Markdown hierarchy applies to full reports and public comments. Private final 11/12 shows the five-area summary plus all 27 dimension rows, each with name, status, details and finding references; historical records get no invented dimension table. Public comments omit both internal matrices and present editorial product-flow summaries. Coverage always preserves each source element, its order and duplicates as a nested list:

```markdown
- **Evidencia:**
  - **[C001](#C001)** — Resultado en Validación.
    - La segunda reclamación conserva al primer propietario.
  - **Inspección estática** — src/jobs.py:cancel conserva el estado final.

- **Cobertura:**
  - Creación de trabajos
  - Cancelación
```

This is a partial presentation fragment, not a complete result. Escape all supplied prose separately from generated Markdown; encode legacy ID fragments. Purpose/result/impact remain different facts, rather than three restatements of the defect.

## Accredited checks

Final 12 uses the validated check-disclosure projection. Alongside purpose/result, show the sanitized command and eligible project resources when selected proof accredits the pinned input and executed bytes. A CCR-created/modified entrypoint or unknown origin uses a concrete explanation of method, scenario and result; do not label that invocation as a project resource. Remove sensitive path components/arguments and mark sanitized representations. The same decision applies across public comment, requested handoff and local full/brief/JSON, without reintroducing raw commands in evidence or prose.

## Schema 13 grouped coverage

Derive one ABCDE summary from grouped decisions. Show material pending dimensions and reasons where they affect uncertainty; do not render a second 27-row table or duplicate shared evidence prose. Preserve check purposes and source links. Historical 11/12 reports retain their original views. Public comments keep their existing source-bound disclosure and omit internal matrices.
