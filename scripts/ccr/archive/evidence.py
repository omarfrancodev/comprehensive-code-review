"""Bounded capture and preparation of archive evidence bytes."""
import copy
import hashlib
import json
import os
from pathlib import Path
import stat

from ccr.archive.integrity import CHECKPOINT_EVIDENCE_LIMIT, _evidence_name, _retained_name
from ccr.contracts.references import parse_reference
from ccr.contracts.reference_index import reference_source_paths, REFERENCE_SOURCE_BYTES_LIMIT
from ccr.contracts.receipts import is_receipt_reference
from ccr.shared.encoding import decode_json
from ccr.shared.json_io import read_bounded, read_json
from ccr.shared.paths import safe_path
from ccr.workflow import inputs as review_inputs


RETIRED_MODEL_REFERENCE = 'evidence/model-usage.json'
REFERENCE_INDEX = 'evidence/reference-index.json'


def retired_model_reference(context, captured_inputs, *, read_index=None):
    """Recognize the obsolete ledger while preserving captured and indexed evidence."""
    reference = RETIRED_MODEL_REFERENCE
    if context.get('model_usage_reference') != reference:
        return None
    pinned = (captured_inputs or {}).get('sources', {})
    for pinned_reference in pinned:
        path, _ = parse_reference(pinned_reference, field='captured source', allow_alias_key=True)
        if path == reference:
            return None  # Capture binds the whole file, including when it selects a fragment.
    if read_index is not None and context.get('reference_index') == REFERENCE_INDEX and REFERENCE_INDEX in pinned:
        raw = read_index(REFERENCE_INDEX)
        if isinstance(raw, bytes) and _digest(raw) == pinned[REFERENCE_INDEX]:
            try:
                selected = reference_source_paths(decode_json(raw))
            except (TypeError, ValueError):
                return reference  # The ordinary input gates diagnose an invalid index.
            if reference in selected:
                return None  # The ordinary input gates verify the selected bytes.
    return reference


def retired_model_reference_for_files(run, manifest, context, inputs, *, max_bytes=REFERENCE_SOURCE_BYTES_LIMIT):
    """Look only at the index among the selected or already inventoried files."""
    def read_index(name):
        filename = name.split('/', 1)[1]
        for raw in inputs:
            if _evidence_name(Path(raw).name) == filename:
                return read_bounded(raw, max_bytes)
        for inventory, path in (('planned_hashes', name), ('hashes', name),
                                ('pending_hashes', 'pending/' + name)):
            if path in manifest.get(inventory, {}) and (run / path).is_file():
                return read_bounded(run / path, max_bytes)
        return None

    return retired_model_reference(context, manifest.get('review_inputs'), read_index=read_index)


def discard_retired_model_fields(context):
    initial_size = len(context)
    context.pop('model_usage_reference', None)
    context.pop('model_usage_diagnostics', None)
    return len(context) != initial_size


def _digest(data):
    return hashlib.sha256(data).hexdigest()


def selected_source_bytes(run, manifest, contents, name):
    """Prefer explicit candidates; otherwise read only exact, hash-bound inventory."""
    if not _retained_name(name):
        raise ValueError('execution reference must identify retained local evidence')
    if name in contents:
        raw = contents[name]
        if not isinstance(raw, bytes):
            raise ValueError('selected execution source must contain bytes')
        return raw
    if name not in manifest['hashes']:
        raise ValueError('execution source is not selected for retention: ' + name)
    raw = read_bounded(run / name, REFERENCE_SOURCE_BYTES_LIMIT)
    if _digest(raw) != manifest['hashes'][name]:
        raise ValueError('retained execution source differs from its inventoried SHA-256: ' + name)
    return raw


def select_preflight_sources(run, manifest, contents, context, record=None):
    """Load the bounded index selection and selected check receipts without scanning."""
    selected = dict(contents)
    index_reference = context.get('reference_index') if isinstance(context, dict) else None
    if index_reference is not None:
        if index_reference != 'evidence/reference-index.json':
            raise ValueError('guided reference_index must use evidence/reference-index.json')
        raw = selected_source_bytes(run, manifest, selected, index_reference)
        selected[index_reference] = raw
        try:
            index = json.loads(raw.decode('utf-8'))
            paths = reference_source_paths(index)
        except (UnicodeDecodeError, json.JSONDecodeError, TypeError, ValueError):
            # Preserve the pure preflight's structured index diagnostics.
            return selected
        size = len(raw)
        for name in paths:
            raw = selected_source_bytes(run, manifest, selected, name)
            size += len(raw)
            if size > REFERENCE_SOURCE_BYTES_LIMIT:
                raise ValueError('selected reference sources exceed the 64 MiB input limit')
            selected[name] = raw
        if record is not None and any(row.get('reference') in (
                'evidence/effective-changes.json','evidence/reuse-materials.json')
                for row in index.get('inputs', [])):
            name='evidence/review-context.json'
            selected[name]=selected_source_bytes(run,manifest,selected,name)
            if size+len(selected[name])>REFERENCE_SOURCE_BYTES_LIMIT:
                raise ValueError('selected reference sources exceed the 64 MiB input limit')
    for check in record.get('checks', []) if isinstance(record, dict) else []:
        if not isinstance(check, dict) or not is_receipt_reference(check.get('reference'), check.get('id')):
            continue
        name = check['reference']
        raw = selected_source_bytes(run, manifest, selected, name)
        selected[name] = raw
        try:
            receipt = json.loads(raw.decode('utf-8'))
        except (UnicodeDecodeError, json.JSONDecodeError):
            continue
        if isinstance(receipt, dict):
            for stream in ('stdout', 'stderr'):
                row = receipt.get(stream)
                if isinstance(row, dict) and isinstance(row.get('reference'), str):
                    name = row['reference']
                    selected[name] = selected_source_bytes(run, manifest, selected, name)
    return selected


def _input_object(value, label, *, max_bytes=None):
    result = read_json(value, max_bytes=max_bytes) if isinstance(value, (str, os.PathLike)) else copy.deepcopy(value)
    if not isinstance(result, dict):
        raise ValueError(label + ' must be a JSON object')
    return result

def _capture_review_inputs(raw, scope, profile, label, *, logical_scope_identity=None):
    """Read an optional input document and validate it against captured identities."""
    if raw is None:
        return None
    return review_inputs.capture_review_inputs(
        _input_object(raw, label), scope, profile, label,
        logical_scope_identity=logical_scope_identity)


def _check_evidence_target(run, manifest, name):
    target = safe_path(run / name)
    if target.exists() and name not in manifest['hashes'] and name not in manifest.get('planned_hashes', {}):
        raise ValueError('refusing to clobber foreign evidence: ' + name)

def _evidence_contents(run, manifest, inputs, *, reserve_context=False, context_bytes=None,
                       retired_reference=None):
    contents = {}
    seen = {'evidence/context.json'.casefold()} if reserve_context else set()
    remaining = CHECKPOINT_EVIDENCE_LIMIT

    def read_source(path):
        nonlocal remaining
        if manifest['schema_version'] != 8:
            return path.read_bytes()
        data = read_bounded(path, remaining)
        remaining -= len(data)
        return data

    for raw in inputs or []:
        source = safe_path(raw)
        name = 'evidence/' + _evidence_name(source.name)
        if (name == retired_reference
                and name not in manifest.get('planned_hashes', {})):
            continue
        if not stat.S_ISREG(source.stat().st_mode):
            raise ValueError('selected evidence must be a regular file')
        if name.casefold() in seen:
            raise ValueError('duplicate selected evidence name: ' + name)
        seen.add(name.casefold())
        _check_evidence_target(run, manifest, name)
        contents[name] = read_source(source)
    # A retry must finish every previously selected artifact. Existing matching
    # planned bytes are reusable; missing sources require explicit resubmission.
    for name, expected in manifest.get('planned_hashes', {}).items():
        if name.startswith('evidence/') and name not in contents:
            if name == 'evidence/context.json' and context_bytes is not None:
                if _digest(context_bytes) != expected:
                    raise ValueError('interrupted selected context differs from its reserved hash')
                contents[name] = context_bytes
                continue
            try:
                data = read_source(safe_path(run / name))
            except FileNotFoundError as exc:
                raise ValueError('interrupted selected evidence requires its input again: ' + name) from exc
            if _digest(data) != expected:
                raise ValueError('modified interrupted evidence: ' + name)
            contents[name] = data
    return contents
