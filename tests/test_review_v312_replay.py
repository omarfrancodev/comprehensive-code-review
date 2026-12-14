"""Exercise byte-exact replay of old archives and selection of same-named material."""
from contextlib import redirect_stdout
import hashlib
from io import StringIO
import json
from pathlib import Path
import unittest
from unittest.mock import patch

import test_review_checkpoints as full_fixtures
import test_review_compact_archive as compact_fixtures

from ccr.archive import compact, lifecycle, retention
from ccr.cli.artifacts import main, preflight_run
from ccr.reporting.render import render
from ccr.shared.encoding import archive_bytes


REFERENCE = 'evidence/model-usage.json'
INDEX = 'evidence/reference-index.json'
# Frozen from CCR 3.11.0 with observed participants and no captured model.
APPENDIX = """
### Modelos por participante

Modelo no registrado; participantes observados sin captura de modelo.
Harness: codex

| Participante / asignación | Fase | Configurado | Observado | Estado | Procedencia / ausencia |
| --- | --- | --- | --- | --- | --- |
| coordinator | coordination | no disponible | no disponible | unknown | Modelo no expuesto; captura no disponible |
| coordinator / D1 | discovery | no disponible | no disponible | unknown | Modelo no expuesto; captura no disponible |
| coordinator / V1 | verification | no disponible | no disponible | unknown | Modelo no expuesto; captura no disponible |
""".encode('utf-8')


def sha256(raw):
    return hashlib.sha256(raw).hexdigest()


class FullArchiveReplayTests(unittest.TestCase):
    def setUp(self):
        self.fixture = full_fixtures.CheckpointTests()
        self.addCleanup(self.fixture.doCleanups)
        self.fixture.setUp()

    def test_full_replays_legacy_participants_and_measurements_from_inputs(self):
        case = self.fixture
        run, context_file, packets = case.prepare_promotable_checkpoint()
        context = case.read(context_file)
        context['model_usage_diagnostics'] = ['fixture has no model capture']
        context_file = case.write('legacy-context.json', context)
        raw_models = [None, 'fixture-model']
        inputs = [case.write(f'measurement-{i}.json', {'execution_id': str(i), 'model': model})
                  for i, model in enumerate(raw_models)]
        options = dict(context_input=context_file, evidence_inputs=packets, measurement_inputs=inputs,
                       unavailable_reason='fixture lacks observed counters')
        body = render(case.read(run / 'pending/review.json')).encode('utf-8')
        original_report = body + APPENDIX + b'- fixture has no model capture\n'
        original_write = retention.atomic_write
        original_retain = retention._retain_data

        def legacy_retention(run, manifest, marker, contents):
            measurements = json.loads(contents['measurements.json'])
            self.assertTrue(all('model' not in row for row in measurements['runs']))
            for row, model in zip(measurements['runs'], raw_models, strict=True):
                row['model'] = model
            contents.update({'informe.md': original_report, 'measurements.json': archive_bytes(measurements),
                             'evidence/context.json': archive_bytes(context)})
            return original_retain(run, manifest, marker, contents)

        def interrupt_before_report(path, raw, **kwargs):
            if path == run / 'informe.md':
                raise OSError('interrupted before report')
            return original_write(path, raw, **kwargs)

        with patch.object(retention, '_retain_data', side_effect=legacy_retention), \
                patch.object(retention, 'atomic_write', side_effect=interrupt_before_report):
            with self.assertRaisesRegex(OSError, 'interrupted before report'):
                retention.retain(run, **options)
        manifest = case.read(run / 'cierre.json')
        self.assertFalse((run / 'informe.md').exists())
        self.assertEqual(manifest['planned_hashes']['informe.md'], sha256(original_report))
        snapshot = case.snapshot(run)
        case.write('measurement-1.json', {'execution_id': '1', 'model': 'different'})
        with self.assertRaisesRegex(ValueError, 'exact planned inventory'):
            retention.retain(run, **options)
        self.assertEqual(case.snapshot(run), snapshot)

        case.write('measurement-1.json', {'execution_id': '1', 'model': raw_models[1]})
        retained = retention.retain(run, **options)
        for name, digest in manifest['planned_hashes'].items():
            self.assertEqual(sha256((run / name).read_bytes()), digest, name)
            self.assertEqual(retained['hashes'][name], digest, name)
        self.assertEqual([row['model'] for row in case.read(run / 'measurements.json')['runs']], raw_models)
        self.assertTrue(lifecycle.validate(run, require_retained=True)['retained'])

    def test_full_keeps_pinned_material_with_same_name_as_retired_ledger(self):
        case = self.fixture
        material = case.write('model-usage.json', {'requirements': ['keep this source']})
        raw = material.read_bytes()
        run, context, packets = case.prepare_promotable_checkpoint(
            external_source=material, captured_hash=sha256(raw))
        self.assertEqual((run / 'pending/evidence/model-usage.json').read_bytes(), raw)
        final = case.write('selected-final.json', case.final_record(run))
        result, status = preflight_run(run, context, phase='retain', input_file=final, evidence_inputs=packets)
        self.assertEqual(status, 0, result)
        measurements = case.write('current-measurements.json', {'execution_id': 'current', 'model': None})
        retention.retain(run, context_input=context, evidence_inputs=packets, measurement_inputs=[measurements],
                         unavailable_reason='fixture lacks observed counters')
        self.assertEqual((run / REFERENCE).read_bytes(), raw)
        self.assertNotIn('model', case.read(run / 'measurements.json')['runs'][0])
        self.assertNotIn(b'Modelos por participante', (run / 'informe.md').read_bytes())


class CompactArchiveReplayTests(unittest.TestCase):
    setUp = compact_fixtures.CompactPrepareTests.setUp
    prepare = compact_fixtures.CompactPrepareTests.prepare
    record_and_sources = compact_fixtures.CompactPrepareTests.record_and_sources

    def test_compact_replays_legacy_intent_and_published_receipt(self):
        prepared = self.prepare()
        record, sources = self.record_and_sources(prepared)
        bound = compact.bind_compact_record(prepared, record)
        original_report = render(bound).encode('utf-8') + APPENDIX
        with patch.object(compact, 'replay_planned_report', return_value=original_report), \
                patch.object(compact, '_write_exact', side_effect=OSError('interrupted before payload')):
            with self.assertRaisesRegex(OSError, 'interrupted before payload'):
                compact.create_compact(prepared, record, current_inputs=self.inputs, sources=sources)

        intent_path = Path(prepared['staging_dir'], 'payload-intent.json')
        intent_bytes = intent_path.read_bytes()
        intent = json.loads(intent_bytes)
        self.assertEqual(intent['hashes']['informe.md'], sha256(original_report))
        target = Path(prepared['run_dir'])
        self.assertFalse(target.exists())
        self.assertFalse((intent_path.parent / 'payload/informe.md').exists())
        changed = dict(sources, **{'evidence/briefs.json': sources['evidence/briefs.json'] + b' '})
        with self.assertRaisesRegex(ValueError, 'durable intent'):
            compact.create_compact(prepared, record, current_inputs=self.inputs, sources=changed)
        self.assertFalse(target.exists())

        caller_report = render(bound) + '\n### Modelos por participante\n\nModelo no registrado.\n'
        result = compact.create_compact(prepared, record, caller_report, self.inputs, sources)
        self.assertEqual(result, compact.create_compact(prepared, record, current_inputs=self.inputs, sources=sources))
        self.assertEqual(intent_path.read_bytes(), intent_bytes)
        self.assertEqual(compact.read_compact(target)['manifest']['hashes'], result['hashes'])
        for name, digest in intent['hashes'].items():
            self.assertEqual(sha256((target / name).read_bytes()), digest, name)
        with self.assertRaisesRegex(ValueError, 'different bytes'):
            compact.create_compact(prepared, record, current_inputs=self.inputs, sources=changed)
        intent['hashes']['manifest.json'] = '0' * 64
        intent_path.write_bytes(archive_bytes(intent))
        with self.assertRaisesRegex(ValueError, 'durable intent'):
            compact.create_compact(prepared, record, current_inputs=self.inputs, sources=sources)
        self.assertEqual(sha256((target / 'informe.md').read_bytes()), result['hashes']['informe.md'])

    def test_compact_cli_preserves_indexed_material_named_like_retired_ledger(self):
        material = archive_bytes({'requirements': ['keep this source']})
        index = archive_bytes({'schema_version': 1, 'aliases': {}, 'inputs': [
            {'reference': REFERENCE, 'purpose': 'requirements', 'sha256': sha256(material)}]})
        inputs = dict(self.inputs, sources={INDEX: sha256(index), REFERENCE: sha256(material)},
                      requirements_identity='sha256:' + sha256(material))
        prepared = self.prepare(inputs=inputs)
        record, sources = self.record_and_sources(prepared)
        record['description'] = {'status': 'unverified', 'identity': None, 'details': 'No captured description'}
        context = json.loads(sources['evidence/context.json'])
        context.update(reference_index=INDEX, model_usage_reference=REFERENCE)
        sources.update({INDEX: index, REFERENCE: material, 'evidence/context.json': archive_bytes(context)})
        catalog = {}
        for name, raw in sources.items():
            path = self.root / Path(name).name
            path.write_bytes(raw)
            catalog[name] = str(path)
        args = ['retain-compact']
        for key, value in [('prepared-input', prepared), ('input', record), ('current-inputs', inputs),
                           ('sources-input', catalog)]:
            path = self.root / (key + '.json')
            path.write_bytes(archive_bytes(value))
            args.extend(['--' + key, str(path)])
        with redirect_stdout(StringIO()) as stdout:
            self.assertEqual(main(args + ['--summary']), 0)
        target = Path(json.loads(stdout.getvalue())['run_dir'])
        self.assertEqual(target, Path(prepared['run_dir']))
        self.assertEqual(compact.read_compact(target)['sources'][REFERENCE], material)
        self.assertNotIn('model_usage_reference', json.loads((target / 'evidence/context.json').read_bytes()))
        self.assertNotIn(b'Modelos por participante', (target / 'informe.md').read_bytes())
