"""Admission rules for new guided records, separate from historical reading."""


import re

from ccr.contracts.assessment import ASSESSMENT_VERSION, AUTHORIZATION_VERSIONS

_RELEASE = re.compile(r'v?([0-9]{1,4})\.([0-9]{1,4})\.[0-9]+(?:[-+][0-9A-Za-z.+-]+)?')


def require_finding_activation(record, producer_version):
    """Gate confirmed final-13 findings from the release that introduced activation."""
    match = _RELEASE.fullmatch(producer_version) if isinstance(producer_version, str) else None
    if (match is None or tuple(map(int, match.groups())) < (3, 13)
            or record.get('schema_version') != 13):
        return
    findings = record.get('findings')
    if isinstance(findings, list) and any(isinstance(row, dict) and row.get('type') == 'code'
                                         and row.get('status') == 'confirmed' for row in findings):
        assessment = record.get('assessment')
        if not isinstance(assessment, dict) or assessment.get('schema_version') != ASSESSMENT_VERSION:
            raise ValueError('confirmed code findings require assessment version 4 with activation')


def require_followup_assessment(record):
    if (isinstance(record, dict) and record.get('schema_version') == 13
            and 'assessment' in record
            and (not isinstance(record['assessment'], dict)
                 or record['assessment'].get('schema_version') not in AUTHORIZATION_VERSIONS)):
        raise ValueError('guided writes require assessment version 3 or 4; versions 1 and 2 are historical')
    if (isinstance(record, dict) and record.get('schema_version') == 13
            and isinstance(record.get('presentation'), dict)
            and (record['presentation'].get('kind') in ('rereview', 'complement')
                 or record.get('rereview') or record.get('previous_reviews'))
            and 'assessment' not in record):
        raise ValueError('guided follow-up requires the source-bound assessment')
