"""Pure audience projections and publication-boundary policies."""
import hashlib
import json
import re
from urllib.parse import urlsplit

from ccr.reporting.markdown import markdown_text, one_line
from ccr.contracts.assessment import RESOLUTION_LABELS, resolution_decisions

CHECK_PUBLICATION_FIELDS = {'id', 'evidence', 'reuse_reason', 'rerun_reason', 'reference'}

PUBLIC_CHECK_FIELDS = {'id', 'revision', 'status', 'failure_kind', 'evidence', 'reused',
                       'reuse_reason', 'rerun_reason', 'reference'}

def publication_digest(record):
    return hashlib.sha256(json.dumps(record, ensure_ascii=False, sort_keys=True,
        separators=(',', ':'), allow_nan=False).encode('utf-8')).hexdigest()


def resolution_by_id(record):
    return {row['id']: resolution_decisions(row['resolution']) for row in record.get('assessment', {}).get('findings', [])
            if row['resolution'] is not None}


def activation_by_id(record):
    """Read classification from the current verified finding decisions."""
    result = {}
    for row in (record.get('assessment') or {}).get('findings', []):
        verification = row['verification']
        if verification is not None and 'activation' in verification:
            result[row['id']] = verification['activation']
    return result


def activation_line(activation, *, include_rationale=False):
    kinds = {'ordinary': 'Flujo ordinario', 'edge': 'Caso borde', 'unknown': 'Escenario indeterminado'}
    likelihoods = {'high': 'alta', 'medium': 'media', 'low': 'baja', 'unknown': 'no estimable'}
    line = '- **Activación** · ' + kinds[activation['kind']] + ' · Probabilidad ' + likelihoods[activation['likelihood']]
    if include_rationale:
        line += ' · ' + one_line(activation['rationale'])
    return line


def assessment_lines(record, *, format_text=markdown_text, format_id=markdown_text):
    assessment = record.get('assessment')
    if assessment is None:
        return []
    from ccr.workflow.reuse import coverage_reuse_issue
    if record['presentation']['kind'] in ('rereview', 'complement'):
        label = 'Seguimiento acotado'
    else:
        label = 'Revisión completa' if coverage_reuse_issue(record) is None else 'Revisión con cobertura limitada'
    lines = ['- **Alcance del dictamen:** ' + label, '- **Delta revisado:**']
    lines.extend('  - ' + format_text(entry['detail']) for entry in assessment['scope']['delta'])
    for identifier, decisions in resolution_by_id(record).items():
        for decision in decisions:
            lines.append('- **' + format_id(identifier) + '** · ' + RESOLUTION_LABELS[decision['status']])
            lines.extend('  - Condición: ' + format_text(text) for text in decision['conditions'])
    return lines


def _text_values(value):
    if isinstance(value, str):
        yield value
    elif isinstance(value, dict):
        for item in value.values():
            yield from _text_values(item)
    elif isinstance(value, (list, tuple)):
        for item in value:
            yield from _text_values(item)


def public_sensitive_values(record, view=None, sources=None, *, editorial_texts=()):
    """Learn from original selected inputs before any editorial replacement."""
    from ccr.contracts.check_disclosure import private_values, projected_sensitive_values
    values = private_values(record, view, sources or {})
    for text in set(_text_values(record)) | set(_text_values(editorial_texts)):
        values.update(projected_sensitive_values(text))
    return values

def public_url(value):
    if not isinstance(value, str):
        return False
    try:
        parsed = urlsplit(value)
        return parsed.scheme in {'http', 'https'} and bool(parsed.netloc) \
            and not parsed.username and not parsed.password
    except ValueError:
        return False

def _needs_check_classification(check):
    if check.get('reuse_reason') is not None or check.get('rerun_reason') is not None:
        return True
    evidence = check.get('evidence')
    if not isinstance(evidence, str):
        return False
    command = check.get('command')
    reference = check.get('reference')
    return ('evidence/' in evidence
            or isinstance(command, str) and bool(command) and command in evidence
            or isinstance(reference, str) and bool(reference) and reference in evidence
            or bool(re.search(r'(?i)(?:[A-Z]:[\\/]|\\\\[^\\\s]+\\[^\\\s]+|(?<![\w:])/(?:[^\s/]+/)+[^\s]+)', evidence)))

def public_checks(record: dict, classification: dict | None = None) -> list[dict]:
    """Project check facts for comments, with source-bound editorial summaries."""
    checks = record.get('checks') if isinstance(record, dict) else None
    if not isinstance(checks, list):
        raise ValueError('checks must be an array for public projection')
    current = record.get('schema_version') in (11, 12, 13)
    if classification is None:
        if (current and checks) or any(_needs_check_classification(check) for check in checks if isinstance(check, dict)):
            raise ValueError('check publication context required for free-text reasons or internal evidence')
        rows = None
    else:
        if (not isinstance(classification, dict)
                or set(classification) != {'source_sha256', 'checks'}
                or classification.get('source_sha256') != publication_digest(record)
                or not isinstance(classification.get('checks'), list)
                or len(classification['checks']) != len(checks)):
            raise ValueError('check publication context does not match the source record')
        rows = {}
        for row in classification['checks']:
            if (not isinstance(row, dict) or set(row) != CHECK_PUBLICATION_FIELDS | ({'purpose'} if current else set())
                    or not isinstance(row.get('id'), str) or row['id'] in rows):
                raise ValueError('check publication context requires exact unique check rows')
            rows[row['id']] = row
        if set(rows) != {check.get('id') for check in checks if isinstance(check, dict)}:
            raise ValueError('check publication context must cover every source check exactly once')

    selected = []
    for check in checks:
        if not isinstance(check, dict):
            raise ValueError('source check must be an object')
        row = rows.get(check['id']) if rows is not None else None
        if row is None:
            evidence = check.get('evidence')
            reuse_reason = check.get('reuse_reason')
            rerun_reason = check.get('rerun_reason')
            reference = check.get('reference') if public_url(check.get('reference')) else None
        else:
            evidence = row.get('evidence')
            reuse_reason = row.get('reuse_reason')
            rerun_reason = row.get('rerun_reason')
            reference = row.get('reference')
            original_evidence = check.get('evidence')
            if original_evidence is None:
                if evidence is not None:
                    raise ValueError('check publication context cannot invent evidence')
            elif not isinstance(evidence, str) or not evidence.strip():
                raise ValueError('check publication context must retain or summarize existing evidence')
            if check.get('reused') is True:
                if not isinstance(reuse_reason, str) or not reuse_reason.strip():
                    raise ValueError('reused check needs a public reuse summary')
            elif reuse_reason is not None:
                raise ValueError('check publication context cannot add a reuse reason')
            if check.get('rerun_reason') is None and rerun_reason is not None:
                raise ValueError('check publication context cannot add a rerun reason')
            original_reference = check.get('reference')
            expected_reference = original_reference if public_url(original_reference) else None
            if reference != expected_reference:
                raise ValueError('check publication context cannot add or change a public URL')
            for name, value in (('reuse_reason', reuse_reason), ('rerun_reason', rerun_reason)):
                if value is not None and (not isinstance(value, str) or not value.strip()):
                    raise ValueError(name + ' must be nonempty public text or null')

        if evidence is not None and (not isinstance(evidence, str) or not evidence.strip()):
            raise ValueError('public check evidence must be nonempty text or null')
        if current and (not isinstance(row.get('purpose'), str) or not row['purpose'].strip()):
            raise ValueError('check publication context requires a nonempty public purpose')
        selected.append({
            'id': check['id'],
            'revision': check['revision'],
            'status': check['status'],
            'failure_kind': check.get('failure_kind'),
            'evidence': evidence,
            'reused': check['reused'],
            'reuse_reason': reuse_reason,
            'rerun_reason': rerun_reason,
            'reference': reference,
            **({'purpose': row['purpose']} if current else {}),
        })
    return selected

def public_coverage(record: dict, classification: dict | None = None) -> list[str]:
    """Require an editorial summary for every source flow, bound by digest/index."""
    flows = record['coverage']['flows']
    if classification is None:
        if flows:
            raise ValueError('coverage publication context required for source flows')
        return []
    if (not isinstance(classification, dict) or set(classification) != {'source_sha256', 'flows'}
            or classification['source_sha256'] != publication_digest(record)
            or not isinstance(classification['flows'], list) or len(classification['flows']) != len(flows)):
        raise ValueError('coverage publication context does not match the source record')
    indexed = {}
    for row in classification['flows']:
        if (not isinstance(row, dict) or set(row) != {'index', 'summary'}
                or type(row['index']) is not int or not 0 <= row['index'] < len(flows)
                or row['index'] in indexed or not isinstance(row['summary'], str) or not row['summary'].strip()):
            raise ValueError('coverage publication context requires each index and nonempty summary exactly once')
        indexed[row['index']] = row['summary']
    return [indexed[i] for i in range(len(flows))]


def public_limitations(record, classification=None):
    original = record['coverage']['limitations']
    if record['schema_version'] in (8, 9, 10, 11, 12, 13):
        if classification is not None:
            raise ValueError('schemas 8–10 already contain limitation classification')
        rows = original
    elif classification is None:
        if original:
            raise ValueError('historical public limitations require bound publication context')
        rows = []
    else:
        if (not isinstance(classification, dict) or set(classification) != {'source_sha256', 'limitations'}
                or classification['source_sha256'] != publication_digest(record)
                or not isinstance(classification['limitations'], list)
                or len(classification['limitations']) != len(original)):
            raise ValueError('publication context does not match the source record')
        indexed = {}
        for row in classification['limitations']:
            if (not isinstance(row, dict) or set(row) != {'index', 'kind', 'public_summary'}
                    or type(row['index']) is not int or not 0 <= row['index'] < len(original)
                    or row['index'] in indexed):
                raise ValueError('publication context requires each original index exactly once')
            indexed[row['index']] = row
        rows = [dict(item, kind=indexed[i]['kind'], public_summary=indexed[i]['public_summary'])
                for i, item in enumerate(original)]
    # Merge evidenced material gaps by original detail before selecting audience text.
    # No semantic classification of unmatched prose; area-only gaps remain publishable.
    rows = [dict(row) for row in rows]
    key = lambda detail: ' '.join(detail.split())
    areas = record['coverage'].get('areas', [])
    if record['schema_version'] == 13:
        # A grouped area's private details may combine material and unrelated
        # execution notes. Publish only a source-bound impact summary for each
        # material decision, never the combined private aggregate.
        for area in areas:
            for group in area['groups']:
                if not group['material']:
                    continue
                matches = [row for row in rows if key(row['detail']) == key(group['reason'])
                           and isinstance(row.get('public_summary'), str) and row['public_summary'].strip()]
                if not matches:
                    raise ValueError('material coverage group requires a matching public impact summary')
                for row in matches:
                    row['material'] = True
        areas = []
    for area in areas:
        if not area['material']:
            continue
        matching = [row for row in rows if key(row['detail']) == key(area['details'])]
        if matching:
            for row in matching:
                row['material'] = True
        else:
            rows.append(dict(kind='validation', detail=area['details'], material=True, public_summary=None))
    selected = []
    indexed = {}
    for row in rows:
        if row['kind'] not in ('behavior', 'validation', 'execution'):
            raise ValueError('invalid public limitation kind')
        summary = row['public_summary']
        if summary is not None and (not isinstance(summary, str) or not summary.strip()):
            raise ValueError('public_summary must be nonempty text or null')
        if row['kind'] == 'execution':
            if row['material']:
                if summary is None:
                    raise ValueError('material execution requires a public impact summary')
            else:
                if summary is not None:
                    raise ValueError('nonmaterial execution must not have a public summary')
                continue
        detail = summary if summary is not None else row['detail']
        if key(detail) in indexed:
            selected[indexed[key(detail)]]['material'] |= row['material']
        else:
            indexed[key(detail)] = len(selected)
            selected.append(dict(detail=detail, material=row['material']))
    return selected

def public_reservations(record, limitations):
    """Exclude exact source/projected duplicates, retaining unrelated conditions."""
    key = lambda detail: ' '.join(detail.split())
    seen = {key(row['detail']) for row in record['coverage']['limitations'] + limitations}
    selected = []
    for reservation in record['reservations']:
        if key(reservation) not in seen:
            selected.append(reservation)
            seen.add(key(reservation))
    return selected

def public_projection(text, record, check_disclosure_context=None, check_disclosure_sources=None):
    """Exclude recorded raw commands and private absolute paths from publication."""
    if check_disclosure_context is not None or record.get('schema_version') == 13:
        from ccr.contracts.check_disclosure import safe_text, private_values
        typed_lines = {'  - **Comando saneado:** ' + markdown_text(row['command'])
                       for row in (check_disclosure_context or {}).get('checks', []) if row['command']}
        lines = []
        for line in text.splitlines(keepends=True):
            if line.rstrip('\r\n') not in typed_lines:
                for check in record.get('checks', []):
                    command = check.get('command', '')
                    if command:
                        line = line.replace(command, '[comprobación registrada]')
                        line = line.replace(markdown_text(command), '[comprobación registrada]')
            lines.append(line)
        text = ''.join(lines)
        return safe_text(text, private_values(record, check_disclosure_context, check_disclosure_sources or {}))
    for check in record.get('checks', []):
        command = one_line(check.get('command', ''))
        if command:
            text = text.replace(command, '[comprobación registrada]')
            text = text.replace(markdown_text(command), '[comprobación registrada]')
    urls = []

    def preserve_url(match):
        urls.append(match.group(0))
        return f'PUBLICURLPLACEHOLDER{len(urls) - 1}END'

    text = re.sub(r'https?://[^\s<>)\]]+', preserve_url, text)
    text = re.sub(r'(?i)(?<![a-z0-9])[a-z]:[\\/][^\s;|<>)]+', '[ruta privada]', text)
    text = re.sub(r'(?<![\w:#/<])/(?!/)[^\s;|<>)\]]+', '[ruta privada]', text)
    text = re.sub(r'\\\\[^\s;|<>)]+', '[ruta privada]', text)
    for index, url in enumerate(urls):
        text = text.replace(f'PUBLICURLPLACEHOLDER{index}END', url)
    return text
