# Lookup, reuse and recovery

## Archive 8 lookup and historical sources

Current runs use logical selector folders and UTC/version run names from [artifacts.md](artifacts.md#current-archive-layout-schema-8-layout-2). `lookup` accepts `--logical-scope-input` for module/feature and partial local selectors. Its version 2 cursor binds repository, exact scope, logical selector and group; discard a version 1 cursor and restart the query. For MR/PR, revisions share one visible logical group and remain distinct candidates by full scope and run ID. `logical_scope_identity` is compared as an input identity; absent historical values remain unknown.

Lookup may list a bounded legacy header under the matching repository and old scope prefix as `historical_source/unsupported_layout`, with actions to preserve, port a verified report for consultation or start a fresh review. It reads only the bounded manifest header; it does not inspect old resource claims, pending transactions or workspaces and never offers resume/restart/recover for that source. Explicit inspection of such a path returns the same diagnostic. The old source stays unchanged. Historical consultation packages are separate from native candidate selection.

The default lookup only lists candidates; it does not select or show one. For an ordinary MR/PR review request, evaluate [effective changes and consumed context](../workflow/reuse.md) before offering reuse. A changed or unprovable scope starts a new review automatically; only `offer_choice` asks whether to repeat or consult. For other modes, keep exact-input comparison and apply the same changed/unknown vs. applicable routing. Existence of a run and commit identities alone are insufficient. For an explicit latest request, provide `--current-inputs` and add `--select latest`. This exhaustively scans at most 10,000 candidates in the exact logical group, selects only a complete native run with verified report hashes and a unique metadata timestamp, then rechecks that candidate before returning it. A tie, unverifiable candidate or scan limit returns no selection. Changed or unknown inputs remain visible in `applicability`/`differences`; present a changed result as historical evidence, never as current. Do not use name order, mtime, run ID or report dates. Latest selection does not dispatch, show or create a run by itself.

Use `--include-history` only when explicitly listing consultation packages. It exposes verified `historical_port` entries as `show_history` candidates; they are excluded from `--select latest` and cannot be resumed or used as a current review. To inspect/show one, use `scripts history inspect|show`; its presentation includes a historical warning and follows [historical consultation](history.md) for verified report bytes.

Load this reference only when a request may match an earlier review, when an archive is incomplete, or when a user asks to resume/recover a review. Lookup is read-only and local. It does not fetch remote data, dispatch agents, publish, modify, repair or clean resources.

## Before preparing another run

Registration, transfer, workspace artifact registration and workspace cleanup coordinate by canonical session identity; archive mutations also retain their run locks. Session lock files persist in the repository's Git common directory under `ccr-session-locks`; they are outside the disposable session and do not alter checkout status. The helper resolves either a relative or absolute `git rev-parse --git-common-dir` result without requiring `--path-format`. Session and coordination paths must still pass the existing link/reparse guards, including a linked Git common directory; resolving a Git path does not authorize bypassing those guards. A conflict fails without waiting: preserve the resources and retry the authorized operation after the holder finishes. Do not delete coordination files to bypass a conflict. Locks release on exception or process exit; lock files remain to keep a single coordination inode. Linked/reparse or multiply linked final lock files are refused before any coordination write.

Pin the repository and the exact requested scope first. When the same MR/PR or stable local target may already have a run, call the bounded lookup before creating a new archive. For unrelated new scopes, skip lookup. Each project is queried separately; never scan the global archive or another repository to infer a match.

```text
python /absolute/skill/scripts artifacts lookup \
  --repo /absolute/project \
  --scope-file /absolute/owned/session/scope.json \
  --current-inputs /absolute/owned/session/current-inputs.json \
  --limit 20
```

When the user explicitly asks for the latest prior result, use the same exact request inputs with:

```text
python /absolute/skill/scripts artifacts lookup \
  --repo /absolute/project \
  --scope-file /absolute/owned/session/scope.json \
  --current-inputs /absolute/owned/session/current-inputs.json \
  --select latest
```

`--current-inputs` is optional. Supplying it permits comparison; omitting it makes freshness unknown. Its `scope` must exactly equal the lookup scope. `sources` maps at most 64 retained source references to SHA-256. `source_set_complete` must be `true` to treat source equality as established. Optional identities are compared when both the archived run and current inputs preserve them:

```json
{
  "scope": {
    "repository": "group/project",
    "mode": "mr",
    "base": "<base-sha>",
    "head": "<head-sha>",
    "snapshot": null,
    "target": "develop",
    "reference": "https://git.example/group/project/-/merge_requests/42"
  },
  "sources": {
    "evidence/requirements.md": "<64-lowercase-hex-sha256>"
  },
  "source_set_complete": true,
  "description_identity": "<captured-description-identity>",
  "requirements_identity": "<captured-requirements-identity>",
  "plan_identity": "<captured-plan-identity>",
  "configuration_identity": "<captured-configuration-identity>",
  "profile": "standard"
}
```

Use only identities actually observed and retained. An omitted/unrecoverable identity stays unknown. The matcher compares all pinned scope fields, available source hashes, archived final description identity and archive-8 profile history. It does not infer hashes for unretained files or use finding IDs as a shortcut. Description/requirements/plan/configuration identities absent from a historical archive cannot be reconstructed from prose; report them as unknown. Current profile is shown when supplied, and is compared when its prior value is available.

The query opens only this repository's archive group and scope folders sharing the stable reference/target/snapshot. A merge request reference allows a changed base/head to appear as a candidate so the difference can be reported. Without a stable anchor, the query uses the exact scope group. Each page has 1–100 rows (default 20). `truncated: true` means more candidates exist; continue with the returned opaque cursor. A cursor is bound to the repository and exact scope; do not edit or reuse it for another request. The result never selects a candidate. Ordering is for pagination only and does not imply the newest run is correct.

Candidate `integrity` is `manifest_verified`, `report_verified`, or `invalid`. `report_verified` checks only the bounded retained final JSON/report bytes against the hashes in the owned closure; it does not replace full run inspection. A file over the lookup read limit, modified report, invalid final record, missing file, or untrusted closure cannot be offered as current. Select the exact `run_dir`/`CR-...` and inspect it before showing or continuing.

## Choose an explicit outcome

| Candidate | Safe next step |
|---|---|
| Complete, report verified, `applicable` | Show the exact archived report or create a new linked review. Use the caller's explicit request if it resolves that choice; otherwise ask. |
| Complete, `changed` or `unknown` | Label it historical, explain the differences/unknowns, and offer a new linked review. Do not present it as current. |
| Incomplete, manifest verified | Inspect the exact run and its phase/transactions, then decide whether to continue, recover, or restart. Do not infer that `processing` means a process is alive. |
| Invalid ownership/report/source | Preserve the run and any resources. Do not adopt, rewrite, show as verified, or clean it. Offer a fresh linked review if appropriate. |
| Several candidates or more pages | Ask which run the user means unless their request already identifies one. Never choose by timestamp or finding ID. |

Showing a report is read-only: inspect the selected run, verify it, and display its retained `informe.md`/record. It does not create a run, dispatch reviewers, resume checks, publish, export a delivery or clean workspaces. State the reviewed version and whether freshness is known.

## Inspect and recover an incomplete run

Use the exact returned path. Inspection has no write side effects:

```text
python /absolute/skill/scripts artifacts inspect \
  --run-dir /absolute/archive/repository/scope/date-run-id \
  --current-inputs /absolute/owned/session/current-inputs.json
```

`inspect` reports integrity, phase, disposition, retained/missing sources, owned resources, pending helper transaction, freshness and allowed actions. For a fully verified native schema 8/layout 2 run with no pending transaction, it also returns `operational_summary` with `disposition`, observed `phase`, durable `successor`, cleanup status and publication status/source/time/reason. A post-close publication comes from its verified trace event and does not rewrite `review.json`; without such an event the summary uses the retained publication snapshot. Historical or unverified sources never receive this projection. It does not infer worker liveness or fix errors. If there are pending helper-owned bytes, `recover` can complete only the recorded hash-bound transaction; otherwise it returns a bounded plan or provisional result and does not run commands, checks or agents.

Mutation commands require structured controller/authority/current-input files and an explicit user direction when the operation needs continuation authority:

```text
python /absolute/skill/scripts artifacts pause --help
python /absolute/skill/scripts artifacts block --help
python /absolute/skill/scripts artifacts resume --help
python /absolute/skill/scripts artifacts recover --help
python /absolute/skill/scripts artifacts restart --help
```

`pause` records an explicit user-directed stop; `block` records a failure actually observed by the harness. `resume` is limited to an intact archive-8 run whose exact scope and source hashes still match, and requires authority to continue a paused/blocked run or take over a different controller. It preserves old worker/executor events; it does not call them new independent work. `recover` consumes only an exact recorded helper transaction and never dispatches.

`restart` creates a fresh run ID linked to the selected source and can use a changed scope within the same repository. It does not copy findings, checks or execution results into the new run as current work. It transfers workspaces only when each exact owned path is explicitly selected and authority is recorded; otherwise preserve those resources for their owner.

For an unretained candidate with only `candidate.*` construction or serialization issues and applicable captured inputs, rebuild that candidate in the same run and rerun retain preflight. This is not a new review and does not dispatch discovery or verification again. A changed/unknown input, invalid captured profile, missing plan, or non-candidate gate keeps the source intact and calls for a linked restart plan. A pending helper transaction can be recovered only from its exact recorded bytes; a complete or superseded run is history. `continuation_decision` reports these options without executing them; existing preflight, resume, recover and restart commands remain the mutation gates.

`artifacts inspect --run-dir <run> --summary` gives the current gate, next action and the affected resource when known. To diagnose an unretained candidate, also pass `--current-inputs`, `--context-input`, `--input` and the selected `--evidence-input` paths. The summary uses retain preflight and distinguishes an applicable candidate repair from changed inputs. It reads the retained evidence gate before reporting a resource ready for workspace cleanup.

For a retained run, `artifacts finish` accepts the observed cleanup and receipts using the same options as `close`. After an interruption, invoke `finish --run-dir <run>` to replay an existing close observation or show the pending gate if one is still needed. The command uses the original close validation and reads the completed archive independently. Exit 0 confirms that the final gate passed. Exit 1 returns the pending gate and diagnostic. Physical cleanup and its receipts remain the responsibility of the ownership-checked `workspace cleanup` command.

The summary verifies an interrupted close transaction without changing its files, including a surviving prior manifest bound by the ownership marker. Close checks the requested observation against the durable state under the same run lock before replaying trace bytes or confirming that manifest. A rejected observation does not authorize recovery writes. Automatic replay also preserves the observed owner and requires the recorded terminal observation to agree with the retained cleanup or its exact pending predecessor. If a stop occurred earlier while changing a previously retained `not_needed` cleanup to `complete`, the summary preserves the archive: verify and supply the exact recorded observation explicitly. That explicit retry still verifies the retained evidence, ownership, resources, release receipts and completed-record consistency; it cannot substitute a different observation for the recorded transaction.

Once a close has an owned replacement plan, summary and close verify the full retained inventory outside that plan. They reconstruct the planned record and reports, including runs without disclosure, and check every planned digest before replay. Preserve the archive if any unplanned retained file is missing or the planned bytes cannot be reconstructed exactly.

If successive observations of pending cleanup changed the residual list, use the surviving previous review when its exact bytes match the previous digest. If the replacement has already reached disk, replay requires enough retained cleanup data to reconstruct the previous review and match that digest.

Before a replacement plan is saved, a run in `closing` can replay its recorded terminal observation when both the manifest and the hash-verified retained review still record pending cleanup. The retained review may already reflect a newer residual list. The observation and all registered resource checks still apply under the run lock.

When the summary returns `recover_cleanup`, use the exact recorded cleanup operation. Retry `workspace cleanup` while the claimed session remains. If the session was already removed, use the existing `artifacts recover` path to verify the remaining worktree inventory and persist the receipt. Without a matching intent, an absent claimed session remains `missing_unknown`.

### Recover or restart without duplicating a run

Treat recovery and freshness as separate decisions. `recover` may finish only the helper's exact hash-bound checkpoint/cleanup/transfer/restart transaction. It does not establish that the reviewed inputs are still current. If appraisal is `changed` or `unknown`, use the returned actions and start a linked run for the current scope; never mark the old bytes as current by updating only the head or description. A missing session without a cleanup receipt remains `missing_unknown`; preserve its source claim and do not report successful cleanup.

If a restart intent is pending, retry the exact captured request or call `recover` on its source with the same normalized captured inputs. The effective profile is fixed by the intent; recovery preserves the authority/controller of that recorded request. Exact equality permits transactional replay even when historical description/requirements/plan/configuration identities were not captured. The returned `input_appraisal` can remain `unknown`: completing the restart does not certify freshness or authorize a different request. A changed normalized input returns `restart_pending`, `replay_inputs_match: false` and the exact-retry action without dispatching work. The helper reuses its reserved successor. A different pending operation, a foreign occupied destination, or altered request is a conflict; preserve both runs instead of choosing a new path. While the intent is active, unrelated mutations, transfers and cleanup against that source are refused. Once it completes, continue work only from its returned successor `run_dir`.

During that transaction, when the owning source can be verified and has no known resource-exit plan, lookup/inspect/recover of the successor return `recover_source` with the exact owning `run_dir` and `operation_id`. Run recovery against that source; the successor does not invoke an independently forbidden transfer. If the source already has an abandonment or independent-review plan, the successor exposes that same action and recovery detail directly, with the exact source identity, rather than adding a recover_source hop. Errors for an incoming restart-owned transfer identify the same source/operation. A separate outgoing transfer identifies its actual source rather than a historical restart ancestor.

This historical lookup is optional: an absent, unreadable or unverifiable source archive does not invalidate an otherwise intact successor. Inspect/lookup/recover assess the successor's own bytes and pending transactions; they do not claim that the missing source was verified. A contradiction between the successor and an accessible, verified active source operation remains an error.

An incoming transfer still pending on that successor requires its exact source to finish. If that source cannot be verified, inspect/lookup/recover expose a preservation plan with recovery.status `source_unavailable`, can_complete false, and an explicitly authorized independent-review alternative using fresh resources. Local transfer gates continue to reject completion; the successor is never certified verified/ready by ignoring that dependency. Preserve its recorded transaction and resources. Contradictory source identity or corruption of the local run remains an error, not an alternative-work authorization.

Native restart intent v2 readers accept the original request encoding when its producer omitted the derived `logical_scope_identity`. All stored hashes, operation IDs and the reserved successor remain bound to the original bytes. Only the comparison copy derives the missing identity; new intent creation requires the fully canonical request. Exact retry also finds the original request file after its active descriptor is retired. Without an active descriptor, if both v2 encodings are occupied, preserve both reservations and report the ambiguity. This does not enable operations on unsupported historical archive layouts.

For compatibility, integrity.status `recoverable` means a preserved helper-owned transaction is pending, not that recover can finish it now. The optional recovery object states known feasibility: `cancellation_available`, `independent_review_required`, or `source_unavailable`; can_complete false means no automatic completion is claimed. cancellation_supported is separate from completion. blocked_by distinguishes present/releasing source claims (`source_claims_present`), a durable transfer (`transfer_in_progress`), successor claims/work (`successor_claims_or_work`) and an unavailable source. Missing/foreign resource lists describe why the original continuation is blocked; no cancellation blocker is reported when cancellation is available. Omission of this diagnostic detail is not a guarantee of success: the mutator still verifies all gates.

`recover` and `resume` record a durable takeover event when the coordinating controller changes; the authority must come from an explicit user direction. Passing the same controller does not create a takeover event. A completed source is immutable, including its controller, trace and report. The successor records the controller for the new work.

Restart resolves the harness from the current invocation. It never copies the source run's `harness_id` as if that ID had been declared for the new session. Without a current identity declaration or environment value, use `--harness unknown` and let the helper retain an unknown canonical ID. When a current canonical ID and its provenance are observed, provide them explicitly:

```text
python /absolute/skill/scripts artifacts restart \
  --run-dir /absolute/archive/exact-source-run \
  --profile-input /absolute/owned/session/profile-selection.json \
  --controller-input /absolute/owned/session/controller.json \
  --authority-input /absolute/owned/session/authority.json \
  --current-inputs /absolute/owned/session/current-inputs.json \
  --harness "Claude Code Desktop" \
  --harness-id claude-code-desktop \
  --harness-source-input /absolute/owned/session/harness-source.json
```

`harness-source.json` is an existing JSON object such as `{ "kind": "user", "reference": "--harness-id" }`; use `kind: platform` only for a source the harness actually exposes. The raw `harness` string stays as observed. An unknown or contradictory ID is retained as a diagnostic, not guessed from the model name. `--transfer-path` may be repeated for the exact active claims being transferred; transfers require the current source owner and all present claims. Never pass a missing path to imply cleanup.

Before closing any run, retain and validate the final result/evidence, then observe cleanup and require `validate --require-complete`. If a gate fails, preserve the exact run and registered resources and report the unfinished phase. Completed archives remain immutable. A post-close publication or delivery is a separate operation and cannot rewrite the original review.

### Missing resources, superseded cleanup and explicit abandonment

A claimed session absent without a release receipt is `missing_unknown`. Inspect, recover and resume use the same classifier: they never announce continuation for that state. Start an authorized linked restart without transferring the missing path. If a changed-scope restart leaves present owned sessions in the superseded source, dispose them with `scripts workspace cleanup --manifest <source-session>/manifest.json --run-dir <source-run>`; cleanup changes only that source claim/receipt, never the successor. Completed archives remain immutable.

A pending restart appears in `pending_transaction` with operation ID, exact intent path and reserved successor. Recover takes the source lock before any prepare/replay. The original authority/controller remain bound to the pending request.

Once that exact successor is prepared, retry/recover recognizes it before running a new resource-registration preflight. A partially moved workspace sidecar is replayed only through the recorded transfer or registration helper; it is not adopted as a new session. The successor is reread and its pending trace recovered under its own mutation lock. Hash-bound pending trace appends are recovered before integrity checks. Invalid identity or modified bytes still stop recovery.

A checkpoint interrupted before a successful restart remains provisional in its superseded source, including any missing planned bytes. `inspect` labels that checkpoint `superseded`; lookup/inspect/recover point to the recorded successor rather than offering `retry_checkpoint` or continuation on the source. Basic read-only `validate` verifies ownership, the transaction inventory and any existing bytes without committing it. This does not certify a final result: retained/complete gates and `--record-checkpoint` still reject that provisional source. Preserved source bytes are not copied into or certified by the successor.

If present claims remain with that source after a scope change, their verified cleanup and cleanup recovery remain available independently of the historical checkpoint. Neither operation commits its provisional inputs or changes the successor.

If the coordinator explicitly decides to abandon a pending restart **before** the successor has a manifest, use its exact `intent_path`. If that file is missing after the active descriptor was written, the helper reconstructs only that exact hash-bound intent under the source lock; an arbitrary missing path is refused:

```sh
python /absolute/skill/scripts artifacts abandon-restart \
  --run-dir /absolute/archive/exact-source-run \
  --intent-input /absolute/archive/exact-intent.json \
  --controller-input /absolute/owned/session/controller.json \
  --authority-input /absolute/owned/session/authority.json \
  --reason "Collect corrected inputs before a new review"
```

This records an idempotent abandonment receipt and preserves the immutable intent and any partial allocation. It deletes no directory. A prepared successor normally must be recovered. An exception handles a selected resource that is now absent or claimed by another review, while the exact successor still has only its initial prepare/profile trace and no work, evidence, assignments, executors, checkpoints, cleanup, transfers or own claims. No active source claim may remain present or releasing. The helper checks sidecars as well as manifest rows; a sidecar already owned by the successor prevents abandonment even if its row was not committed. Unknown files or ambiguous ownership also prevent this exception.

When a selected session is held by another verified review, or a missing selected workspace with a captured claim/transfer blocks the restart, inspect/lookup of the source and recover with the exact captured inputs return `abandon_restart` only when the current read-only preflight permits it. A foreign owner is verified by identity without certifying or recovering its work evidence. The action supplies the exact `run_dir`, `operation_id` and `intent_path`, and requires explicit authority; it does not perform cancellation. Invoke `abandon-restart` with that intent and the command above. The mutator rechecks eligibility under locks. A missing source claim remains `missing_unknown`; no cleanup receipt, released status or successful cleanup is invented. Once cancellation completes, a newly authorized selection can restart without the blocked path. An unclaimed path already handled as `missing_unclaimed` does not block the existing exact replay and does not trigger this exit plan.

That exit applies only before a transfer intent or an adoption sidecar is durable, while the prepared successor is otherwise empty, and when no active source claim remains present or releasing. The reason names remaining source claims separately from a durable transfer or successor claims/work. If these conditions prevent cancellation, the resource diagnostic returns `new_independent_review`: an explicitly authorized `prepare` without `--previous-run`, using fresh resources. The source and successor expose the same plan. The original restart remains pending and must be preserved and reported as unfinished. Cancellation in this phase returns a typed refusal with its exact phase and reason; changing the existing restart request is refused. The explicit recorded-refusal operation below can retain that decision, but does not roll back ownership. Local corruption still requires preservation rather than this alternative-work action. A recorded cancellation already in progress continues through `recover`, not a new decision. A resource-conflict error from the exact retry names inspect/recover of its source to discover the recorded plan.

**Committed multi-session adoption:** if a restart adopted one session's sidecar and another review then claimed a different selected session, cancellation is refused with `phase: adoption_committed`. This includes a successor-owned sidecar whose claim row was not yet persisted. Preserve both archives, all sessions and their ownership records; do not delete or clean another review's workspace to unblock this restart. A recorded refusal is the supported explicit decision for this protected phase, not a claim that ownership was rolled back. An authorized independent review can use a new `prepare` without `--previous-run` and fresh resources. The old restart remains pending. The other owner's normal cleanup removes its session; a later `missing_unclaimed` result does not recover the intended workspace and must not be pursued as a workaround.

Abandonment eligibility and pending-trace integrity are checked without applying trace events or reconstructing an intent file. Only an accepted cancellation writes them. Rejections preserve the domain files of source, successor and sessions; coordination lock files may be created. A valid pending helper event is replayed once as part of completing the authorized cancellation.

For that exception, abandonment retains the successor as terminal history: archive-8 stores the existing receipt in `restart_abandonment`, and `operation.disposition` is `blocked`. The receipt marker distinguishes terminal history from an ordinarily resumable blocker. All mutators refuse it, basic validation remains read-only, and lookup/inspect/recover direct to `inspect_source`. No claim or workspace belonging to the other review is modified. Ownership identity is checked independently of that review's pending work evidence; this does not certify, recover or permit cleanup of the foreign review.

The helper commits the terminal successor before the source receipt. If interrupted, `recover` on the source finishes only that already authorized cancellation, using the original receipt and without re-adopting; unknown/changed freshness cannot revive it. Inspect/recover on a successor with a still-pending source cancellation provide `recover_source` when that source can be verified. After completion they provide `inspect_source`, including when the source has another active restart. A replay of an old cancellation never retires that newer operation.

A new request after abandonment must have a new selection decision/reason/reference; replaying the abandoned request is rejected. Neither restart nor abandonment rewrites a completed/legacy source or gives it a synthetic run ID. Errors from strict mutators on a superseded source with a provisional checkpoint name its recorded successor instead of suggesting an impossible checkpoint retry.


### Recording a protected-phase refusal

`inspect`, bounded lookup and exact `recover` agree on `recovery.cancellation_denial`: `decision: refused`, the exact `phase`, its `reason`, `transaction_pending: true` and `resource_obligations_preserved: true`. A durable transfer intent is `transfer_durable`; the same verified source/successor observation is used by diagnostics, abandonment and the recorded refusal. Any pending entry for that exact transfer takes precedence, including a cut with source `complete` and successor `pending`. The phase is `transfer_committed` only when all available entries for that transfer are complete. If the successor is absent, durable proof in the source is still preserved; committed adoption is `adoption_committed`; present/releasing source claims are `source_claims_present`. A superseded source, successor work and a resource set that remains available have distinct refusals too. The CLI of `abandon-restart` preserves exit 1 and JSON without traceback and adds the same structured denial; a refusal does not write a decision or change ownership by itself.

For a verified resource conflict that cannot be cancelled, diagnostics additionally offer `record_restart_refusal` with the exact source, operation and intent. The operator may explicitly record that refusal:

```sh
python /absolute/skill/scripts artifacts record-restart-refusal \
  --run-dir /absolute/archive/exact-source-run \
  --intent-input /absolute/archive/exact-intent.json \
  --controller-input /absolute/owned/session/controller.json \
  --authority-input /absolute/owned/session/authority.json \
  --reason "Preserve the refused restart and its resource obligations"
```

This command returns exit 0 for **recording the refusal**, with `decision: refused`, `phase`, `cancellation_reason`, the operator's `reason`, `refusal_id`, `operation_id`, `intent_sha256`, `observation_sha256` and the original trace `event_id`/`receipt_sha256`. The trace event is the durable receipt: its actor, authority, reason and hash references bind the intent, source/successor resource states and selected session ownership observation. It uses the existing source trace transaction and schema; it creates no second journal and does not change profile, operation disposition, claims, transfer intent, cleanup receipts, successor or session files. Another review's work evidence is not recovered or certified.

The writer verifies the exact active intent under source/successor/session locks and refuses missing authority, wrong intents, corrupt local state or unverifiable ownership before writing. Repeating the same decision against the same resource state returns the original event without appending again; interrupted source trace commits recover through the existing hash-bound trace protocol. A changed resource observation or authority is a distinct decision, never proof that an old refusal remains current. Completed history is immutable.

The original restart and resource obligations remain pending after recording. `missing_unknown` stays unknown; no cleanup, release, rollback or successful cancellation is asserted. This is the explicit refusal alternative for unsafe committed phases, not a general rollback facility. Use fresh resources for an independently authorized review. Final retention and cleanup gates remain mandatory and are not satisfied by a refusal receipt.
