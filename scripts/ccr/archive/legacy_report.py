"""Keep historical report bytes verifiable while omitting their retired appendix."""
import hashlib

from ccr.shared.json_io import read_bounded


_APPENDIX = '\n### Modelos por participante\n\n'.encode('utf-8')
_EMPTY_APPENDIX = _APPENDIX + b'Modelo no registrado.\n'


def without_retired_model_summary(report):
    """Omit the final appendix produced by older renderers."""
    body, _, appendix = report.partition(_APPENDIX)
    if appendix.startswith((b'Modelo no registrado.', b'Modelo no registrado;', b'Harness: ')):
        return body
    return report


def replay_planned_report(run, manifest, report, *, name='informe.md'):
    """Reuse legacy bytes only when the exact report hash was already reserved."""
    expected = manifest.get('planned_hashes', {}).get(name)
    if expected is None or hashlib.sha256(report).hexdigest() == expected:
        return report
    empty_legacy = report + _EMPTY_APPENDIX
    if hashlib.sha256(empty_legacy).hexdigest() == expected:
        return empty_legacy
    path = run / name
    if not path.is_file():
        return report
    existing = read_bounded(path, 8 * 1024 * 1024)
    if hashlib.sha256(existing).hexdigest() not in {expected, manifest.get('hashes', {}).get(name)}:
        return report
    _, marker, appendix = existing.partition(_APPENDIX)
    replayed = report + marker + appendix
    if hashlib.sha256(replayed).hexdigest() == expected:
        return replayed
    return report
