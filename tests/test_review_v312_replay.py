"""Exercise byte-exact replay of old archives and selection of same-named material."""
import argparse
from contextlib import redirect_stderr, redirect_stdout
import hashlib
from io import StringIO
import json
from pathlib import Path
import unittest
from unittest.mock import patch

import test_review_checkpoints as full_fixtures
import test_review_closure_consistency as closure_fixtures
import test_review_compact_archive as compact_fixtures

from ccr.archive import compact, lifecycle, resources, retention
from ccr.archive import trace
from ccr.archive.checkpoints import checkpoint
from ccr.archive.legacy_model_appendix import append_v311_report
from ccr.cli.artifacts import main, preflight_run
from ccr.reporting.render import render
from ccr.shared.encoding import archive_bytes


REFERENCE = 'evidence/model-usage.json'
FRAGMENT = REFERENCE + '#observation'
INDEX = 'evidence/reference-index.json'
ALIAS = 'evidence/project/model-usage.json'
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


    def test_full_preserves_source_pinned_by_fragment_without_an_index(self):
        case = self.fixture
        external = case.write('model-usage.json', {'observation': 'selected project evidence'})
        material = external.read_bytes()
        run, context_path, packets = case.prepare_promotable_checkpoint(
            external_source=external, captured_hash=sha256(material), captured_reference=FRAGMENT)
        context = case.read(context_path)
        self.assertNotIn('reference_index', context)
        self.assertEqual(context['review_inputs']['sources'], {FRAGMENT: sha256(material)})
        context['model_usage_reference'] = REFERENCE
        context_path = case.write('fragment-context.json', context)
        final = run / 'pending/review.json'
        result, status = preflight_run(run, context_path, phase='retain', input_file=final,
                                       evidence_inputs=packets)
        self.assertEqual(status, 0, result)
        saved = checkpoint(run, context_input=context_path, input_record=final,
                           evidence_inputs=packets, phase='report')
        self.assertEqual(saved['gate_errors'], [])
        self.assertEqual((run / 'pending' / REFERENCE).read_bytes(), material)

        snapshot = case.snapshot(run)
        external.write_bytes(archive_bytes({'observation': 'altered bytes'}))
        options = dict(context_input=context_path, evidence_inputs=packets)
        with self.assertRaisesRegex(ValueError, 'differs from its captured SHA-256'):
            retention.retain(run, **options)
        self.assertEqual(case.snapshot(run), snapshot)

        external.write_bytes(material)
        retained = retention.retain(run, **options)
        self.assertEqual(retained['hashes'][REFERENCE], sha256(material))
        self.assertEqual((run / REFERENCE).read_bytes(), material)
        self.assertNotIn('model_usage_reference', case.read(run / 'evidence/context.json'))

    def test_full_replays_written_legacy_report_over_eight_mib(self):
        case = self.fixture
        run, context_file, packets = case.prepare_promotable_checkpoint()
        context = case.read(context_file)
        diagnostics = 'fixture has no model capture'
        context['model_usage_diagnostics'] = [diagnostics]
        context_file = case.write('large-context.json', context)
        record = case.final_record(run)
        record['verdict_reason'] = 'A' * (8 * 1024 * 1024)
        final = case.write('large-final.json', record)
        self.assertLess(final.stat().st_size, 16 * 1024 * 1024)
        original_report = render(record).encode('utf-8') + APPENDIX + ('- ' + diagnostics + '\n').encode('utf-8')
        self.assertGreater(len(original_report), 8 * 1024 * 1024)
        original_retain = retention._retain_data
        original_write = retention.atomic_write

        def old_retention(run, manifest, marker, contents):
            contents.update({'evidence/context.json': archive_bytes(context), 'informe.md': original_report})
            return original_retain(run, manifest, marker, contents)

        def stop_after_report(path, data, **kwargs):
            original_write(path, data, **kwargs)
            if path == run / 'informe.md':
                raise OSError('interrupted after large report')

        options = dict(input_file=final, context_input=context_file, evidence_inputs=packets)
        with patch.object(retention, '_retain_data', side_effect=old_retention), \
                patch.object(retention, 'atomic_write', side_effect=stop_after_report):
            with self.assertRaisesRegex(OSError, 'interrupted after large report'):
                retention.retain(run, **options)
        report_path = run / 'informe.md'
        planned = case.read(run / 'cierre.json')['planned_hashes']['informe.md']
        self.assertEqual(sha256(report_path.read_bytes()), planned)
        retained = retention.retain(run, **options)
        self.assertEqual(report_path.read_bytes(), original_report)
        self.assertEqual(retained['hashes']['informe.md'], planned)


class FullArchiveAliasAndCloseTests(unittest.TestCase):
    def setUp(self):
        self.fixture = closure_fixtures.ClosureConsistencyTests()
        self.addCleanup(self.fixture.doCleanups)
        self.fixture.setUp()

    def test_alias_pinned_material_survives_full_preflight_checkpoint_and_retain(self):
        self.assert_full_keeps_alias()

    def test_alias_only_target_survives_full_preflight_checkpoint_and_retain(self):
        self.assert_full_keeps_alias(alias_only=True)

    def assert_full_keeps_alias(self, *, alias_only=False):
        fixture = self.fixture
        case = fixture.make_guided_run(complete_capture=True, notes_name='model-usage.json',
                                       notes_alias=ALIAS, notes_alias_only=alias_only)
        run = case['run']
        context = fixture.read(case['context'])
        context['model_usage_reference'] = REFERENCE
        context_file = fixture.write('declared-context.json', context)
        self.assertEqual(ALIAS in context['review_inputs']['sources'], not alias_only)
        self.assertEqual(REFERENCE in {row['reference'] for row in case['index']['inputs']}, not alias_only)
        self.assertNotIn(REFERENCE, context['review_inputs']['sources'])
        inputs = sorted(case['evidence_inputs'], key=lambda path: path.name != 'model-usage.json')
        result, status = preflight_run(run, context_file, phase='retain',
                                       input_file=case['record'], evidence_inputs=inputs)
        self.assertEqual(status, 0, result)
        saved = checkpoint(run, context_input=context_file, input_record=case['record'],
                           evidence_inputs=inputs, phase='report')
        self.assertEqual(saved['gate_errors'], [])
        self.assertEqual((run / 'pending' / REFERENCE).read_bytes(), case['notes'])
        retention.retain(run, input_file=case['record'], context_input=context_file, evidence_inputs=inputs)
        self.assertEqual((run / REFERENCE).read_bytes(), case['notes'])
        self.assertNotIn('model_usage_reference', fixture.read(run / 'evidence/context.json'))

    def test_close_rebuilds_reserved_appendix_after_late_dispatch_identity(self):
        fixture = self.fixture
        case = fixture.make_guided_run(complete_capture=True, owned_session=True, late_dispatch=True,
                                       annotate_dispatch=False, capture_dispatch=True, profile='deep')
        run = case['run']
        context = fixture.read(case['context'])
        context['model_usage_diagnostics'] = ['fixture has no model capture']

        def historical_appendix(report, record, manifest):
            events = [json.loads(line) for line in (run / trace.NAME).read_bytes().splitlines()]
            return append_v311_report(report, context, lambda name: (run / name).read_bytes(),
                                      record, manifest['harness_id'], events)

        original_retain = retention._retain_data
        original_write = retention.atomic_write

        def old_retention(run, manifest, marker, contents):
            record = json.loads(contents['review.json'])
            contents['evidence/context.json'] = archive_bytes(context)
            contents['informe.md'] = historical_appendix(contents['informe.md'], record, manifest)
            return original_retain(run, manifest, marker, contents)

        with patch.object(retention, '_retain_data', side_effect=old_retention):
            fixture.retain(case)
        before_report = (run / 'informe.md').read_bytes()
        lifecycle.record_event(run, case['annotation'])
        resources.cleanup_workspace(argparse.Namespace(
            manifest=str(case['session'] / 'manifest.json'), run_dir=str(run)))
        manifest = fixture.read(run / 'cierre.json')
        record = fixture.read(run / 'review.json')
        record['resources'].update(cleanup='complete', residuals=[])
        expected = historical_appendix(render(record).encode('utf-8'), record, manifest)
        marker = b'### Modelos por participante'
        self.assertNotEqual(before_report.split(marker)[1], expected.split(marker)[1])

        def stop_before_report(path, data, **kwargs):
            if path == run / 'informe.md':
                raise OSError('interrupted before close report')
            return original_write(path, data, **kwargs)

        with patch.object(lifecycle, 'render_review', return_value=expected.decode('utf-8')), \
                patch.object(retention, 'atomic_write', side_effect=stop_before_report):
            with self.assertRaisesRegex(OSError, 'interrupted before close report'):
                lifecycle.close(run, cleanup='complete')
        planned = fixture.read(run / 'cierre.json')['planned_hashes']
        self.assertEqual(planned['informe.md'], sha256(expected))
        self.assertEqual((run / 'informe.md').read_bytes(), before_report)
        closed = lifecycle.close(run, cleanup='complete')
        self.assertEqual(closed['state'], 'complete')
        for name, digest in planned.items():
            self.assertEqual(sha256((run / name).read_bytes()), digest, name)
        self.assertEqual((run / 'informe.md').read_bytes(), expected)
        self.assertEqual(lifecycle.validate(run, require_complete=True)['state'], 'complete')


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

    def test_compact_cli_preserves_source_pinned_by_fragment_without_an_index(self):
        material = archive_bytes({'observation': 'selected project evidence'})
        inputs = dict(self.inputs, sources={FRAGMENT: sha256(material)})
        prepared = self.prepare(inputs=inputs)
        record, sources = self.record_and_sources(prepared)
        context = json.loads(sources['evidence/context.json'])
        context['model_usage_reference'] = REFERENCE
        self.assertNotIn('reference_index', context)
        sources.update({REFERENCE: material, 'evidence/context.json': archive_bytes(context)})
        catalog = {}
        for reference, data in sources.items():
            path = self.root / Path(reference).name
            path.write_bytes(data)
            catalog[reference] = str(path)
        args = ['retain-compact']
        for key, value in [('prepared-input', prepared), ('input', record), ('current-inputs', inputs),
                           ('sources-input', catalog)]:
            path = self.root / (key + '.json')
            path.write_bytes(archive_bytes(value))
            args.extend(['--' + key, str(path)])

        run = Path(prepared['run_dir'])
        source_path = Path(catalog[REFERENCE])
        source_path.write_bytes(archive_bytes({'observation': 'altered bytes'}))
        with redirect_stderr(StringIO()) as captured:
            self.assertEqual(main(args), 1)
        self.assertIn('pinned compact source is missing or differs', captured.getvalue())
        self.assertFalse(run.exists())
        self.assertFalse((Path(prepared['staging_dir']) / 'payload-intent.json').exists())

        source_path.write_bytes(material)
        with redirect_stdout(StringIO()) as captured:
            self.assertEqual(main(args), 0)
        receipt = json.loads(captured.getvalue())
        self.assertEqual(receipt['hashes'][REFERENCE], sha256(material))
        self.assertEqual(compact.read_compact(run)['sources'][REFERENCE], material)
        self.assertNotIn('model_usage_reference', json.loads((run / 'evidence/context.json').read_bytes()))

    def test_compact_cli_preserves_indexed_material_named_like_retired_ledger(self):
        self.assert_compact_keeps_material(REFERENCE)

    def test_compact_cli_resolves_pinned_alias_before_discarding_retired_ledger(self):
        self.assert_compact_keeps_material(ALIAS)

    def test_compact_cli_keeps_an_alias_only_target_and_verifies_its_digest(self):
        self.assert_compact_keeps_material(ALIAS, alias_only=True)

    def assert_compact_keeps_material(self, pinned_reference, *, alias_only=False):
        material = archive_bytes({'requirements': ['keep this source']})
        digest = sha256(material)
        aliases = {} if pinned_reference == REFERENCE else {pinned_reference: {
            'reference': REFERENCE, 'sha256': digest}}
        material_inputs = [] if alias_only else [{'reference': REFERENCE, 'purpose': 'requirements', 'sha256': digest}]
        index = archive_bytes({'schema_version': 1, 'aliases': aliases, 'inputs': material_inputs})
        inputs = dict(self.inputs, sources={INDEX: sha256(index)})
        if not alias_only:
            inputs['sources'][pinned_reference] = digest
            inputs['requirements_identity'] = 'sha256:' + digest
        prepared = self.prepare(inputs=inputs)
        record, sources = self.record_and_sources(prepared)
        record['description'] = {'status': 'unverified', 'identity': None, 'details': 'No captured description'}
        context = json.loads(sources['evidence/context.json'])
        context.update(reference_index=INDEX, model_usage_reference=REFERENCE)
        sources.update({REFERENCE: material, INDEX: index, 'evidence/context.json': archive_bytes(context)})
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
        if alias_only:
            # A fresh reservation exercises alias verification before publication.
            prepared_bad = self.prepare(inputs=inputs, operation_id='changed-alias-target')
            bad_record, bad_sources = self.record_and_sources(prepared_bad)
            bad_record['description'] = record['description']
            bad_context = json.loads(bad_sources['evidence/context.json'])
            bad_context.update(reference_index=INDEX, model_usage_reference=REFERENCE)
            bad_sources.update({INDEX: index, REFERENCE: b'changed',
                                'evidence/context.json': archive_bytes(bad_context)})
            with self.assertRaisesRegex(ValueError, 'alias bytes differ from the recorded original digest'):
                compact.create_compact(prepared_bad, bad_record, current_inputs=inputs, sources=bad_sources)
            self.assertFalse(Path(prepared_bad['run_dir']).exists())
        self.assertNotIn('model_usage_reference', json.loads((target / 'evidence/context.json').read_bytes()))
        self.assertNotIn(b'Modelos por participante', (target / 'informe.md').read_bytes())
