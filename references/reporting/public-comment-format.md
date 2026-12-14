# Public comment format

Read [common presentation and title](report-format.md#presentation-rules) and [validation/evidence](report-format.md#traceable-validation-evidence-and-coverage) for the shared format. Use [publication](publication.md) for draft, source-bound summaries and verification gates.

Reuse the canonical title/hierarchy, verdict, review ID, scope/version/reference, **MR/PR responsible person and change authors**, description result, Hallazgos/counts, confirmed blocks and validation. Public validation includes check IDs, actual execution revision, meaningful public-safe output/results, blockage and safe evidence links. Keep private commands, paths, worker mechanics and raw logs in internal/user records. Then conditional uncertainties, conditions/reservations and re-review changes with safe source links. Omit ABCDE, profile selection, archive paths and measurements. Material gaps still explain the verdict. Use the same finding block.

Variants:

- Clean: metadata, description, clean-review sentence, validation/limits.
- Findings: metadata, description, confirmed blocks, validation, uncertainties/conditions if applicable.
- Insufficient evidence: metadata, description, validation and specific material uncertainty/pending proof; no invented defect heading. Confirmed nonblockers can still appear.

Responsibility is operational MR/PR assignment: explicit verified user mapping, otherwise assignee(s), otherwise MR/PR creator as a disclosed source fallback, otherwise No identificado. It does not establish change authorship. Multiple assignees use a verified designated account or verified display names. Local responsibility needs a supplied/verified mapping; do not assign uncommitted changes to the HEAD author automatically.

Change authors are separately collected once from actual version-bound platform commits or the selected Git range. Retain each identity source and relevant commit IDs under result-contract.md. Co-author trailers can supply declared display-name provenance; mentions require a verified platform account mapping. Git author metadata proves recorded attribution, not real-world identity or account ownership. Deduplicate only identities with supported equivalence. The MR/PR creator, assignee, committer and reviewers are not automatically authors. Uncommitted local authors stay unknown unless an explicit attribution maps them to the reviewed snapshot. Always render the schemas3–10 authors slot; unknown is No identificados. Mention only verified accounts; never derive @usernames from names/emails. Missing identity alone is not a code defect or reason to repeat discovery.

Publishing uses [publication.md](publication.md). Public validation is projected from typed check fields before rendering: it keeps IDs, source revisions, statuses, failure kinds and product evidence, while omitting local execution references. Free-text reuse/rerun reasons and evidence containing internal paths or commands need a source-bound `check-publication-context`; this is separate from historical limitation classification. A draft must be prepared and verified against the exact UTF-8 body before an already-authorized send. A draft or description correction does not authorize a remote edit.
