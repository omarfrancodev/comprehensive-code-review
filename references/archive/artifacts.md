# Review archive

Load this guide before the first review artifact write. After pinning scope, inputs and profile, select a route and read only its guide. Open recovery or archive-format details when their condition applies.

| Condition | Load |
|---|---|
| Compact selection | [Compact archive](compact-artifacts.md) |
| Full selection or compact promotion to full | [Full archive](full-artifacts.md), then [trace](lifecycle-trace.md) before recording work |
| Existing candidate or interrupted run requiring action | [Recovery](recovery.md#inspect-and-recover-an-incomplete-run), only the applicable action |
| Native fallback, catalog maintenance or exact on-disk contracts | [Archive details](artifact-details.md) |
| Capturing local check proof or building a disclosure sidecar | [Project-resource disclosure](check-disclosure.md) before local work that needs the initial binding |

## Proportional persistence for new schema 13 reviews

Automatically choose before discovery/dispatch. Every successful review keeps a verified result. Base the decision on observed obligations, independent of harness, diff size, scope type and explicit full/brief delivery. Unknown facts select full.

Run `artifacts select-persistence --facts-input <facts.json>` with the selected `profile` and booleans `inputs_pinned`, `scope_identified`, `requirements_known`, `consumers_known`, `bounded_flows`, `evidence_preservable`, `privacy_preservable`, `full_archive_required`, `granular_recovery_required`, `independent_verification_required`, plus integer `discovery_assignments`. Compact requires the first seven booleans true, the last three false and one discovery assignment. Use full for deep/extended, local or writing executors, registered temporary resources, or any unmet compact criterion. Derive obligations before checking dispatch availability, including independence and project gates. An observed fallback does not relax the original obligations.

## Current archive layout (schema 8, layout 2)

The stable repository and logical scope group precede the exact-input UTC/version/run directory. Use the returned `run_dir` and `CR-<run_id>` through retain, cleanup and recovery. Never reconstruct/rename paths, reuse history as a cache or rewrite finished runs. Re-reviews use distinct linked runs. Selectors bind exact commits/ranges, canonical MR/PR references or explicit relative boundaries. Module/feature and partial local scopes need `--logical-scope-input`. See [layout and selector fields](artifact-details.md#current-archive-layout-schema-8-layout-2). Pre-layout-2 archives use verified [historical consultation](history.md), never native mutation.

## Root and run identity

Prepare in the current invocation. Archive root precedence is explicit `--output-root`, then `CCR_ARTIFACTS_DIR`, then `<home>/.comprehensive-code-review/reviews/`. An unwritable implicit home triggers an actual write attempt in `<main-checkout>/.comprehensive-code-review/reviews/`, even from a linked worktree. The local root must be Git-ignored and free of tracked files. Explicit/configured roots stop on their own error. Reject links, reparse points and execution-session overlaps. Report actual failed paths/errors from `archive_attempts` after allowed attempts. The request convention `--output` selects only a delivery root.

## Lookup and applicability

If the same logical scope may have a run, use read-only `artifacts lookup --repo <repo> --scope-file <scope.json> --current-inputs <inputs.json>` (add the explicit logical selector where required). An explicit latest/last adds `--select latest` and uses its verified unique complete candidate, keeping the actual scope and applicability warning. Ties, unverifiable candidates and incomplete scans cannot choose a current result. For ordinary MR/PR reuse follow [effective changes](../workflow/reuse.md). In other modes, only verified exact-input applicability permits offering reuse. Changed/unknown inputs require a new run for a review request. Recover only the exact recorded operation for its pinned inputs.

Automatic lookup/assess-reuse searches home and local roots read-only. Use `--archive-root` for an explicitly scoped search. `--include-history` also considers verified consultation packages in both locations on the first bounded page. Unreadable locations or requested historical groups/packages mark the search incomplete. Inspect a verified candidate explicitly and preserve freshness/applicability constraints under [recovery](recovery.md#before-preparing-another-run). Retry with the exact prepared location and operation. Read [compact allocation and retries](artifact-details.md#compact-allocation-and-retries) if the route receipt, local fallback or publication needs diagnosis.

## Bootstrap and temporary evidence

Keep the user checkout, persistent archive and exclusive owned evidence/execution session distinct. Honor no-create and write permissions. Before preparation, use only the bounded bootstrap in the owned session: pinned `scope.json`, validated initial profile, selected `reference-index.json` and [`setup inputs`](artifact-details.md#input-builders) output with exact digests. For MR/PR reuse, capture/index the required material and effective diff by [reuse.md](../workflow/reuse.md) before preparing a new run. For actual writing executors read [workspaces.md](../execution/workspaces.md) before work. A static coordinator can use a native owned evidence session without creating a Git worktree. Keep candidates/catalogs on disk and pass paths to helpers. Keep review-created evidence in the correct owned session. The coordinator alone writes durable metadata and serializes mutations for one run.

Use `python <absolute-skill-path>/scripts <area> ...` and `--help`. For `--skill-version` use the metadata of the loaded skill. Try an installed Python 3.10+ entry point, including `py -3` on Windows, if the default command is unavailable. When the helper cannot execute, use [native fallback](artifact-details.md#native-fallback) only with equivalent verifiable gates. A failed helper validation must be addressed at its gate. Preserve the exact run and evidence at failure. Report the judgment, retention and cleanup separately whenever persistence remains incomplete.

## Harness identity — resolve once at preparation

Keep the raw harness name and resolved ID/source throughout the run. The helper resolves explicit `--harness-id`, then session `CCR_HARNESS_ID`, then exact catalog name/ID/alias. Empty configuration is unset and an empty explicit ID is invalid. Keep unknown IDs null and report conflicts as archive diagnostics. Retain actual actor/executor identities separately. See [identity declarations and catalog rules](artifact-details.md#harness-identity--resolve-once-at-preparation) for declarations, conflicts, native fallback and compatibility.
