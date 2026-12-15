# Identifiable project checks

This is a synthetic, maintained example for new final-schema-12 reviews. Model IDs below are fictitious fixture values, not observations about a real harness or a historical run. Start with the owned-session and archive lifecycle in [archive8-lifecycle.md](archive8-lifecycle.md). Keep the selected review inputs, context, receipt streams and proof bytes before cleanup.

## Project checks and CCR reproductions

For an original project test, the captured invocation might be `pytest C:\Users\example\repo\tests\test_queue.py -k retry`. When selected proof binds the original test content to the pinned input and the executed bytes, the portable/public view retains `pytest tests/test_queue.py -k retry`. It preserves the tool, selector and project resource, omitting the local checkout prefix. A project task such as `npm test -- --runInBand` requires the original task definition and its execution binding; recognizing a familiar command name is insufficient.

A reproduction at `python <owned-session>/repro_retry.py` is created by CCR. Its public/portable view does not claim that script is a project asset. Instead it explains the actual method, for example: “Se simuló una respuesta vacía durante el reintento y se comprobó si conservaba el identificador”, followed separately by the observed result. If the reproduction inspected an original project resource, that resource may be named separately only when its origin is accredited. The explanation must describe the actual check, not infer a successful outcome.

A check that overwrote a tracked project script cannot claim execution of the original script merely because the path is tracked. Missing proof, opaque nested shells and unknown origin use a concrete explanation. Credentials, tokens, sensitive URL values and private path components remain withheld in every field even when the containing script belongs to the project. A sanitized representation is labeled accordingly; it is not a promise that the displayed string is an exact runnable command in another environment.

The same validated decision belongs in comment, full, brief, requested handoff and portable JSON. Canonical review bytes retain the original command. Draft 3 and delivery receipt 2 bind the new projection to selected proof; historical drafts and deliveries retain their original policies. Examples are exercised by `test_review_check_disclosure` and `test_review_disclosure_integration`.

## Selecting capture evidence before cleanup

`setup context` obtains `check_disclosure_input_identity` from the workspace’s initial resource baseline and pinned head/snapshot. Register that context before review work; preserve the returned identity. For each captured check retain the returned input/resource and literal-execution evidence, not just the purpose/result text.

```sh
python /absolute/skill/scripts setup check-disclosure \
  --input /absolute/owned/session/evidence/disclosure-request.json \
  --output /absolute/owned/session/evidence/check-disclosure.json
```

The request uses `{session, arguments}`. Supply `input_identity` (the initially pinned identity), `execution_observations`, `sources`, and either `record` (the current final object) or `record_source: {reference, sha256}` for the same record in the owned session. For a bound compact candidate, use its evidence reference and the digest from the binding receipt. Each observation is keyed by the actual check ID and selects the captured execution/input references plus a safe specific explanation. Each source selects an owned-session `reference` and exact `sha256`; these are supplied from observed capture, not guessed fixture hashes. Set `context.check_disclosure_reference` and retain the sidecar plus every selected proof source before cleanup. These paths are exercised in `test_review_disclosure_integration` and `test_review_compact_cli_output`.

For standalone comment/render, use paired `--check-disclosure-context` and `--check-disclosure-sources`. The source catalog contains initially pinned `input_identity` and `sources` mapping logical references to `{path, sha256}`; snapshots additionally require `run_dir` so the loader verifies that original registration and selected inventory. A standalone commit source needs the retained commit/tree/blob chain. Rehashing a fabricated sidecar and fabricated resource map together cannot establish original membership.
