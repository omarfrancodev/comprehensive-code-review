# Packet consolidation

Coordinator reference. Open when assembling briefs, fulfillment evidence or the final record. The [worker envelope](worker-packets.md) and assigned stage define what workers return. Read the [selected archive guide](../archive/artifacts.md) before writing evidence or dispatching work.

## Coordinator merge

Preserve raw packets; map provisional IDs consistently before verification. Supply context.json with context_id, complete scope and referenced neutral checks projection:

```text
python /absolute/skill/scripts packets validate --input /absolute/discovery.json
python /absolute/skill/scripts packets merge --context /absolute/context.json --discovery /absolute/discovery.json --verification /absolute/verification.json
```

Merge emits a consolidation bundle, not a canonical/final record. Evidence/check revisions remain; amendments retain superseded claim fields and missing judgments stay absent. Map verification activation to its final finding ID and complete missing classifications for confirmed code findings. Complete final fields through actual assessment, then validate under result-contract.md; amendments stay internal. Keep raw packets. For clean scopes eligible to skip verification, omit --verification; candidates/material questions require an explicit packet. Without helpers use the same contracts in supported structured tools/chat.

## Coordinator fulfillment record

Schemas 8–10 coverage.execution belongs to the coordinator and links these existing packets/results. Workers retain packet version 1, never add required execution IDs, infer other workers, delegate or write durable trace. The coordinator records observed reviewer contexts separately from shared context_id and classifies limitation deltas when completing the final result. Schema 10 also binds assignments to the applicable profile selection; workers still do not own that history.

The coordinator uses `scripts setup profile` before prepare and `scripts setup context` after reading the exact returned cierre.json. The context builder preserves profile history, captured inputs and the selected reference-index digest; the coordinator runs phase preflight before registration or dispatch. `scripts setup event` builds only observed assignment milestones. Every agent/discovery/grouped-verification work event, including completion, retains the active required brief reference in `evidence`, with an observed result reference added when available. These helpers do not change packet fields or dispatch workers.

For an independent `agent/started`, the coordinator records the observed executor name; an unknown provider ID stays null. If an earlier dispatch was already run without an executor identity, the coordinator may add one `dispatch-identity/unchanged` annotation tied to the original start and a selected local dispatch/result metadata object. Workers do not add packets or repeat work to recover that identity. The annotation does not create another start or result, and the same replay is a no-op.

Workers keep assigned check ownership/observed execution facts in packets; the coordinator binds final schemas 9/10/11/12 check.execution to registered executor identities. A role or trace actor is not automatically a writing executor. No new required worker field or workspace per worker.

## Traceability without a packet migration

Packet version 1 stays unchanged. Put dimension IDs and inspected flows/pending reasons into existing coverage.flows/limitations text; report decisive static evidence with check_id=null and executed evidence with its real assigned check ID. The coordinator consolidates all 27 decisions in [schema 13 coverage groups](../contracts/result-contract.md#schema-13-shared-evidence-and-grouped-coverage) and keeps purpose in the neutral check ledger. For current check fields, supply `context.check_schema_version=13` when merging packets. A missing selector still uses schema 2. Do not add required dimension/purpose fields to packet 1 or fabricate separate checks for static observations. An unbound legacy provisional check ID may still be canonicalized before capture; receipt-bound IDs remain stable across merge and retention.
