"""Keep historical report bytes verifiable while omitting their retired appendix."""
import hashlib
import json

from ccr.shared.json_io import read_bounded


_APPENDIX = '\n### Modelos por participante\n\n'.encode('utf-8')
_EMPTY_APPENDIX = _APPENDIX + b'Modelo no registrado.\n'


def without_retired_model_summary(report):
    """Omit the final appendix produced by older renderers."""
    body, _, appendix = report.partition(_APPENDIX)
    if appendix.startswith((b'Modelo no registrado.', b'Modelo no registrado;', b'Harness: ')):
        return body
    return report


def empty_legacy_report(report):
    return report + _EMPTY_APPENDIX


def replay_planned_report(run, manifest, report, *, name='informe.md', legacy=None,
                          limit=8 * 1024 * 1024):
    """Reuse legacy bytes only when the exact report hash was already reserved."""
    expected = manifest.get('planned_hashes', {}).get(name)
    if expected is None or hashlib.sha256(report).hexdigest() == expected:
        return report
    empty_legacy = empty_legacy_report(report)
    if hashlib.sha256(empty_legacy).hexdigest() == expected:
        return empty_legacy
    path = run / name if run is not None else None
    # Large full reports were valid in 3.11. Verify a rebuilt candidate
    # against the plan without loading an oversized copy just for its suffix.
    if path is not None and path.is_file() and path.stat().st_size <= limit:
        existing = read_bounded(path, limit)
        if hashlib.sha256(existing).hexdigest() in {expected, manifest.get('hashes', {}).get(name)}:
            _, marker, appendix = existing.partition(_APPENDIX)
            replayed = report + marker + appendix
            if hashlib.sha256(replayed).hexdigest() == expected:
                return replayed
    if legacy is not None:
        try:
            replayed = legacy()
        except (OSError, KeyError, TypeError, ValueError, AttributeError) as exc:
            raise ValueError('cannot replay the reserved legacy report from its selected inputs') from exc
        if hashlib.sha256(replayed).hexdigest() == expected:
            return replayed
    return report


def replay_full_report(run, manifest, contents, record, report):
    """Replay a native archive report from its selected context and trace."""
    def legacy():
        from ccr.archive.evidence import selected_source_bytes
        from ccr.archive.legacy_model_appendix import append_v311_report
        from ccr.archive.trace import NAME

        def source(name):
            return selected_source_bytes(run, manifest, contents, name)

        context = json.loads(source('evidence/context.json'))
        events = [json.loads(line) for line in source(NAME).splitlines()]
        return append_v311_report(report, context, source, record, manifest.get('harness_id'), events)

    return replay_planned_report(run, manifest, report, legacy=legacy)
