# Design, behavior and testability dimensions

Load this reference for applicable architecture/design (A) dimensions or material behavior/business (B) questions. Apply the relevant prompts within the existing flow assignment.

## A — Architecture and design

- **A01 — Boundaries and ownership:** identify the component that owns each state transition or decision; trace producer, consumer and nearby unchanged code where responsibility crosses a boundary.
- **A02 — Dependency direction:** follow concrete calls/data from entry point to effect. Check whether the change introduces hidden coupling, a cycle, duplicated source of truth or a bypass around an established owner.
- **A03 — Lifecycle and state:** enumerate observable states and transitions relevant to the change. Inspect retry, cancellation, partial completion and cleanup only where those paths exist.
- **A04 — Failure isolation:** find what happens when a dependency fails, times out or returns partial data. Check whether one failure corrupts unrelated work or leaves unowned state.
- **A05 — Test seams:** determine whether the changed behavior can be exercised at its real boundary and whether existing tests distinguish the relevant outcomes. A missing test alone is not a product defect.

### Code quality within the reviewed flow

Start with the project's applicable instructions, architecture decisions and configured checks for the affected path. Cite their source and distinguish an explicit requirement or verified gate from a recurring local practice or an authorized exception. When guidance is missing, use comparable code in the same module as context and use general principles as heuristics. When applicable sources conflict, check their scope, authority and current applicability. Record any unresolved conflict that matters to the decision. Use the project's configured lint, layering or complexity thresholds for applicable questions. Cite decisive static evidence or revision-matched check results. Follow existing project-gate rules for required checks and gaps in their evidence.

| Dimension | Questions for the changed code |
|---|---|
| A01 | **SOLID, separation of concerns (SoC) and Curly's Law.** Which component owns each changed decision or side effect? Does the change mix responsibilities governed by different rules or introduce another owner for the same rule? |
| A02 | **DRY / WET.** Do the similar implementations express one rule that must evolve together? Compare their current consumers and outcomes. Check whether the project deliberately keeps them separate, such as versioned contracts that evolve independently. |
| A02 | **SOLID dependencies and the Law of Demeter (LoD).** Does the change depend on another component's internals, bypass its public boundary, or break a published contract for an existing caller? Evaluate dependency paths against the project's actual layering and interfaces. |
| A01–A05, as applicable | **KISS / YAGNI.** For a new layer, branch, configuration option or extension point, identify the current behavior, caller or supported extension contract it serves. Trace any added coordination, failure path or constraint on testing before recommending simplification. |
| A01–A05, as applicable | **Boy Scout Rule.** Check whether the change adds or worsens a design issue in the touched flow. Attribute adjacent debt against the baseline when available and keep unrelated cleanup outside the review scope. |

Record the applicable questions and decisive observations in the existing flow and coverage evidence, including supported design choices and relevant gaps. Confirm a finding under the [assessment rules](../contracts/assessment.md#confirming-a-code-finding). A verified project gate follows the existing verdict rules. A design improvement supported by current code can be a nonblocking suggestion when the evidence supports a useful change but establishes no violated obligation or gate. Keep suggestions advisory, outside priority grading, confirmed counts and verdict reservations.

For example, separate request types for two supported API versions can be consistent with an explicit compatibility policy. Two copies of the same eligibility rule that disagree on a supported input can establish a single behavior defect. Cite the policy for the first decision and both paths, the applicable contract and the divergent outcome for the second.

## B — Behavior and business rules

- **B01 — Preconditions and postconditions:** derive them from the actual requirement, API contract or established behavior; compare each branch and side effect against those conditions.
- **B02 — Validation and branching:** trace accepted, rejected, empty, malformed and boundary values that are reachable for the changed path.
- **B03 — Invariants and edge cases:** state the invariant in concrete terms (for example, an ID remains bound to its owner) and inspect the exact branch that could violate it.
- **B04 — Fallback behavior:** verify which fallback is taken and whether it preserves the required result, authority and visible error state.
- **B05 — User-visible outcome:** connect the triggering input to the response/state a caller sees. Use a short before/after example when it makes a behavior defect reproducible.

Record the relevant aspect names, flow, invariant and decisive source/check in existing brief and evidence fields. Keep findings tied to a concrete trigger and consequence.

For test seams, also compare the assertion's expected behavior with the requirement: a green test may explicitly require the wrong order, audit classification or fallback. For state changes, include a permitted state other than the nominal pair and a failure after an irreversible side effect. For new/default parameters, verify current call sites and omission consequences; a hypothetical future misuse alone is a recommendation, not a confirmed defect.
