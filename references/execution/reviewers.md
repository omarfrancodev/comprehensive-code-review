# Independent discovery and verification

## Assignments

The selected profile requests its necessary native delegation. Preserve the plan before dispatch; independence requires an actual separate reviewer context with neutral inputs and source access, not a second mental pass or a new label for the coordinator. Shared input `context_id` may remain identical. Queue fresh contexts in batches when slots are limited. No separate authorization phrase is required; explicit restrictions and actual tool permissions still govern execution.

Record assignments/results/fallback in `coverage.execution` under [result-contract.md](../contracts/result-contract.md), linking existing briefs/results and trace milestones. Only completed observed results count; failed attempts belong in trace/fallback. A native tool without a provider ID can still supply an observed independent context; keep the ID null. Do not retry indefinitely or reconstruct history. Project gates require their own verified policy source, separate from discovery limits.

The coordinator preserves actual worker/session names and provider IDs available from dispatch/results for compact trace milestones; unavailable identities/times remain unknown. Shared packet schema 1 stays unchanged. Workers do not write the durable trace, query provider history or infer links to other agents' work. See [lifecycle-trace.md](../archive/lifecycle-trace.md).

One reviewer can combine functional, data/architecture and integration/security perspectives. Use profiles.md for discovery limits and automatic extended eligibility. In existing context, map every applicable ABCDE mechanism and affected flow/interface to a primary owner, including adjacent unchanged code and consumers. Name only the relevant subaspects in the existing brief and load the corresponding [dimension reference](../dimensions/design-testability.md), [contract/data reference](../dimensions/contracts-data.md) or [security/operation reference](../dimensions/security-operation.md) as directed by [review-areas.md](../workflow/review-areas.md). Group areas sharing a flow, sources and questions. Split only for a distinct mechanism/perspective or verified independent gate; one reviewer per area is permitted when justified, never automatic. Each brief names its areas, specific aspects and expected coverage. Report unowned mechanisms for targeted reassignment; overlapping areas are valid when boundaries are explicit, overlapping work requires a named cross-interface risk/gate.

One existing owner checks the MR/PR description using collected evidence. Other observations stay independent until collection; consolidate afterward. Each common check has one executor; reuse neutral revision/configuration/fixture-matched evidence. Repeat only for distinct scenarios, changed inputs, unreliable evidence or required gates, recording why. Every building/writing executor needs its own owned workspace.

## Discovery brief

```text
Assignment: [owner ID; ABCDE areas and specific aspects; required depth]. Do not delegate.
Scope: [owned flows, files/symbols and adjacent producer/consumer interfaces].
Questions: [observable requirements, questions and named invariants to settle].
Return: [decisive paths/check IDs, inspected flows/aspects and remaining gaps;
         discovery packet under worker-discovery.md, no full matrix/report].
Inputs: [pinned scope, context record or relevant embedded subset].
Workspace/permissions: [actual path or immutable objects; assigned safe checks].
Validation: [owned check IDs and reusable neutral evidence].
Use shared facts; inspect raw assigned code independently. Do not read other
findings or existing review comments until collection. Do not fix code or
mutate remote systems. Record owned fixtures before cleanup.
Load the [common envelope](worker-packets.md) and [discovery packet](worker-discovery.md) with this brief. Return
one compact discovery packet: candidates, check IDs, covered flows and
material limitations. No full user report.
```

For each flow with an applicable A dimension, include the applicable [code quality questions](../dimensions/design-testability.md#code-quality-within-the-reviewed-flow) and project guidance sources in the brief or coordinator's own flow notes. Return the inspected decision and evidence, or the specific gap, using existing packet text.

Fresh contexts exclude coordinator hypotheses/full transcript. Preserve raw observable requirements, defer diagnoses. Area assignments define responsibility, not findings or final covered status. The coordinator derives matrix rows from returned evidence; use flow-specific coverage/limitations in existing packets without adding fields or duplicate area packets. Coverage is inspected flows, not headcount.

## Group before verification

Preserve role packets, then contrast collected external note claims with independently discovered evidence before grouping and verification. For each pertinent note, retain author/source, native ID/link and known revision in existing evidence context; distinguish matching, contradicted and unsettled claims. A resolved thread does not prove a fix. Confirm through current code/requirements or actual checks, regardless of author, tool or numeric confidence. No fixed model quota, confidence cutoff or per-note/per-issue validator applies.

Group only evidenced shared root causes, including matching external/internal claims. Map provisional finding IDs once into canonical coordinator IDs under identifiers.md. Allocate canonical check IDs before capture; keep receipt-bound check IDs unchanged. Keep source IDs, distinct scenarios and evidence; similar titles/locations/consequences alone are insufficient. Distinct causes remain separate. Preserve surviving historical IDs and evidenced duplicate aliases for re-review.

Optional `python <skill-path>/scripts contract deduplicate` preserves explicit same-cause groups; it does not infer equivalence. The verifier may split a group. Grouping never upgrades status.

## Verification packet

Include the applicable [priority calibration](../contracts/priority-calibration.md) rules in the existing verifier brief. Confirm the obligation and reachable consequence before grading; assess origin and blocking separately. Return existing priority/impact deltas when needed; the coordinator completes the final impact justification. Preserve the current grouped pass, profile and independence requirements.

Supply minimal shared facts, exact version, groups, baseline access, decisive paths, referenced checks and assigned material questions/invariants. Validate/refute groups while preserving distinct scenarios; this is bounded verification, not another full discovery sweep.

Trace actual requirements/mechanisms, registration conventions and consumers. Use baseline for introduced/preexisting/unknown origin. Reproduce when evidence is insufficient; decisive static flow is acceptable. Validate fixtures before interpreting failures. In-memory stores do not establish relational translation, constraints or credible-scale performance.

Load the [common envelope](worker-packets.md) and [verification packet](worker-verification.md). Return decisions for assigned IDs, decisive evidence and only changed assessments; unchanged candidate prose/check records stay referenced. Independence follows profiles.md; same-session fallback is disclosed. Decisions account for all assigned IDs; final rejected-claim retention stays limited to material uncertainty, withdrawal or likely repeat investigation. Preserve raw packets.

Grouped verification includes pertinent external claims and material questions after the contrast, with source provenance available to the verifier. Verify their mechanism/severity instead of adopting their conclusion. Missing tests or manually managed migrations are not automatically defects. Keep deployment prerequisites and uncertain business rules distinct; retain evidenced state/input defects. CI evidence must name its actual revision and result.

## Questions that prevent shallow coverage

Within each existing flow owner, derive a short scenario set from observed mechanisms: the complete validation order and audit side effects; allowed non-nominal states and cross-store failure; producer-before-deploy versus current reader; resource creation/renewal/logout/expiry/cleanup; and operations per request or N-element batch. A correction to an earlier finding introduces its own contracts and side effects: inspect adjacent consumers and defaults, not only the original failing line. These are flow questions, not extra reviewers or mandatory benchmarks.

For green tests, inspect what the assertions actually require. An assertion can preserve a behavior that contradicts the requirement; cite the contract and reachable consequence rather than treating the test count as approval. Separate observation, confirmation, priority and blocking. A confirmed limited defect remains a nonblocking finding when appropriate; a relevant unresolved compatibility condition remains a typed public behavior limitation. Lack of measured latency does not erase decisive static evidence of unbounded accumulation or N repeated operations; do not invent measured impact.

For a guided reusable MR/PR result, return the compact inventory of complete Git files actually read to the coordinator through the assigned evidence context (side=base/head, byte path, mode, digest). Keep packet version 1 and existing flows/limitations; no new required packet fields. Unknown inventory completeness prevents reuse, without claiming that the historical review was invalid.

## Dimension decisions and check ownership

Each brief identifies the assigned dimension IDs from review-areas.md, concrete flows, hypotheses and expected evidence. Workers record inspected/pending/not-applicable decisions in existing packet text; the coordinator records each dimension through [schema 13 coverage groups](../contracts/result-contract.md#schema-13-shared-evidence-and-grouped-coverage). Assigning a dimension is not evidence that it was inspected. Allocate a canonical check ID and declare its purpose before capture; give shared checks one executor and reference the same ledger entry from every relevant finding. Purpose asks what is verified, result states what happened, and the finding explains the problem/impact. Preserve one finding per cause even when many dimensions or checks contribute evidence.

## Final batches in schema 12

Deep has exactly two independent discoverers and one final verifier. Extended has three to five independent discoverers for either selection source, then one combined final batch or two justified batches partitioned into candidates and assigned invariants. Both final batches start after the last discovery completion; separate independent contexts may execute in parallel. Brief IDs V-candidatos and V-invariantes are a convention, not proof of partitioning. Preserve historical verification rows and their original bindings/results; they remain in the scalar aggregate, while final-batch cardinality applies only to the final cohort. A real fallback keeps its source and does not bypass event ordering or turn a second start into the original dispatch.
