import copy
from contextlib import redirect_stdout
import hashlib
from io import StringIO
import json
from pathlib import Path
import subprocess
import unittest
from unittest.mock import patch

from script_test_support import enable_package_imports
enable_package_imports()
import test_review_compact_archive as fixtures
from ccr.archive import compact, transactions
from ccr.reporting import render, delivery
from ccr.workflow.builders import build_check_disclosure
from ccr.shared.git import repository_identity
from test_review_coverage13 import record13

class ReviewFixTests(unittest.TestCase):
    setUp = fixtures.CompactPrepareTests.setUp
    prepare = fixtures.CompactPrepareTests.prepare
    record_and_sources = fixtures.CompactPrepareTests.record_and_sources

    def test_handoff_accepts_grouped_pending_dimensions(self):
        record = record13()
        group = record['coverage']['areas'][0]['groups'][0]
        group.update(status='partial', reason='Fallback pendiente')
        text = render.render_handoff(record)
        self.assertIn('Fallback pendiente', text)
        self.assertIn('A01', text)

    def test_promoted_writes_use_reserved_staging(self):
        run = self.root / 'full'
        run.mkdir()
        (run / '.review-restart-reservation.json').write_text('{}')
        with patch.object(transactions, 'atomic_write') as write:
            transactions._archive_write(run, {'compact_promotion': {'reservation_id': 'reserved'}}, 'cierre.json', b'{}')
        self.assertEqual(write.call_args.kwargs['staging_path'], run / '.cierre.json.reserved.tmp')

    def test_compact_alias_is_retained_and_read(self):
        proof = b'# inspection\nVerified flow'
        digest = hashlib.sha256(proof).hexdigest()
        index = {'schema_version': 1, 'aliases': {'evidence/original/nested.md': {
            'reference': 'evidence/proof.md', 'sha256': digest}}, 'inputs': []}
        raw = json.dumps(index).encode()
        inputs = dict(self.inputs, sources={'evidence/reference-index.json': hashlib.sha256(raw).hexdigest()})
        prepared = self.prepare(inputs=inputs)
        record, sources = self.record_and_sources(prepared)
        record['description'] = {'status': 'unverified', 'identity': None, 'details': 'No captured description'}
        context = json.loads(sources['evidence/context.json'])
        context['reference_index'] = 'evidence/reference-index.json'
        sources.update({'evidence/context.json': json.dumps(context).encode(),
            'evidence/reference-index.json': raw, 'evidence/proof.md': proof})
        record['coverage']['evidence'][0]['reference'] = 'evidence/original/nested.md#inspection'
        result = compact.create_compact(prepared, record, render.render(record), inputs, sources)
        self.assertEqual(compact.read_compact(result['run_dir'])['record']['review_id'], prepared['review_id'])

    def test_compact_retention_discards_old_model_fields_and_evidence(self):
        prepared = self.prepare()
        record, sources = self.record_and_sources(prepared)
        context = json.loads(sources['evidence/context.json'])
        context.update(model_usage_reference='evidence/model-usage.json',
                       model_usage_diagnostics=['retired-metadata'])
        sources['evidence/context.json'] = json.dumps(context).encode()
        sources['evidence/model-usage.json'] = b'legacy-model-metadata'
        result = compact.create_compact(prepared, record, render.render(record), self.inputs, sources)
        run = Path(result['run_dir'])
        retained = compact.read_compact(run)['sources']
        self.assertNotIn('evidence/model-usage.json', retained)
        self.assertEqual(json.loads(retained['evidence/context.json']),
                         {name: value for name, value in context.items() if not name.startswith('model_usage_')})
        self.assertNotIn('Modelos por participante', (run / 'informe.md').read_text(encoding='utf-8'))

    def test_legacy_compact_report_verifies_and_delivers_without_its_model_appendix(self):
        repo = self.root / 'repo'
        repo.mkdir()
        subprocess.run(['git', 'init', '-q', str(repo)], check=True, capture_output=True)
        prepared = self.prepare(repo_identity=repository_identity(repo), archive_root=self.root / 'archive')
        record, sources = self.record_and_sources(prepared)
        result = compact.create_compact(prepared, record, render.render(record), self.inputs, sources)
        run = Path(result['run_dir'])
        report = run / 'informe.md'
        appendix = ('\n### Modelos por participante\n\n'
                    'Harness: test-harness\n\n| observed-review-model |\n').encode('utf-8')
        original = report.read_bytes()
        legacy_report = original + appendix
        manifest_path = run / 'manifest.json'
        manifest = json.loads(manifest_path.read_bytes())
        marker_path = run / '.review-ownership.json'
        marker = json.loads(marker_path.read_bytes())

        def install_archived_report(raw):
            report.write_bytes(raw)
            manifest['hashes']['informe.md'] = hashlib.sha256(raw).hexdigest()
            manifest_bytes = json.dumps(manifest).encode('utf-8')
            manifest_path.write_bytes(manifest_bytes)
            marker['manifest_sha256'] = hashlib.sha256(manifest_bytes).hexdigest()
            marker_path.write_text(json.dumps(marker), encoding='utf-8')

        install_archived_report(legacy_report)
        self.assertEqual(compact.read_compact(run)['record']['review_id'], prepared['review_id'])
        for mode, name in (('brief', 'resumen.md'), ('full', 'informe.md')):
            with self.subTest(mode=mode):
                target = delivery.deliver(run, mode, repo, repo / mode)
                delivered = (target / name).read_text(encoding='utf-8')
                self.assertNotIn('observed-review-model', delivered)
                self.assertNotIn('Modelos por participante', delivered)
                self.assertNotIn('model_usage_sha256', json.loads((target / '.ccr-delivery.json').read_bytes()))
        self.assertEqual(report.read_bytes(), legacy_report)
        modified = b'# Modified verdict\n' + legacy_report
        install_archived_report(modified)
        with self.assertRaisesRegex(ValueError, 'canonical record'):
            compact.read_compact(run)

    def test_both_deliveries_use_retained_disclosure(self):
        repo = self.root / 'repo'
        repo.mkdir()
        subprocess.run(['git', 'init', '-q', str(repo)], check=True, capture_output=True)
        prepared = self.prepare(repo_identity=repository_identity(repo), archive_root=self.root / 'archive')
        record, sources = self.record_and_sources(prepared)
        record['compact_identity'] = compact._compact_identity(prepared['request'], prepared['logical_scope'], prepared['created_at'])
        identity = {'head': record['scope']['head'], 'snapshot': record['scope']['snapshot'], 'resource_manifest_sha256': None}
        sidecar = build_check_disclosure(record, identity, {}, sources)
        context = json.loads(sources['evidence/context.json'])
        context.update(check_disclosure_reference='evidence/check-disclosure.json', check_disclosure_input_identity=identity)
        sources.update({'evidence/context.json': json.dumps(context).encode(), 'evidence/check-disclosure.json': json.dumps(sidecar).encode()})
        result = compact.create_compact(prepared, record, render.render(record), self.inputs, sources)
        for mode in ('brief', 'full'):
            path = delivery.deliver(result['run_dir'], mode, repo, repo / mode)
            self.assertTrue((path / '.ccr-delivery.json').is_file())

    def test_automatic_report_renders_once_before_independent_readback(self):
        from ccr.cli.artifacts import main

        def write_json(name, value):
            path = self.root / name
            path.write_text(json.dumps(value), encoding='utf-8')
            return str(path)

        for with_disclosure in (False, True):
            with self.subTest(disclosure=with_disclosure):
                prepared = self.prepare(operation_id='report-' + str(with_disclosure))
                record, sources = self.record_and_sources(prepared)
                bound = compact.bind_compact_record(prepared, record)
                if with_disclosure:
                    identity = {'head': bound['scope']['head'], 'snapshot': bound['scope']['snapshot'],
                                'resource_manifest_sha256': None}
                    disclosure = build_check_disclosure(bound, identity, {}, sources)
                    context = json.loads(sources['evidence/context.json'])
                    context.update(check_disclosure_reference='evidence/check-disclosure.json',
                                   check_disclosure_input_identity=identity)
                    sources.update({'evidence/context.json': json.dumps(context).encode(),
                                    'evidence/check-disclosure.json': json.dumps(disclosure).encode()})
                with self.assertRaisesRegex(ValueError, 'canonical result'):
                    compact.create_compact(prepared, record, 'wrong report', self.inputs, sources)
                catalog = {}
                for reference, data in sources.items():
                    path = self.root / Path(reference).name
                    path.write_bytes(data)
                    catalog[reference] = str(path)
                args = ['retain-compact', '--prepared-input', write_json('prepared.json', prepared),
                        '--input', write_json('record.json', record),
                        '--current-inputs', write_json('inputs.json', self.inputs),
                        '--sources-input', write_json('catalog.json', catalog)]
                reads = dict.fromkeys(map(Path, catalog.values()), 0)
                original_open = Path.open

                def count_source_reads(path, mode='r', *args, **kwargs):
                    if path in reads and mode == 'rb':
                        reads[path] += 1
                    return original_open(path, mode, *args, **kwargs)

                with patch.object(render, 'render', wraps=render.render) as render_once, \
                        patch.object(Path, 'open', count_source_reads), redirect_stdout(StringIO()) as stdout:
                    self.assertEqual(main(args), 0)
                result = json.loads(stdout.getvalue())
                self.assertEqual(render_once.call_count, 2)
                self.assertEqual(set(reads.values()), {1}, reads)
                report = Path(result['run_dir']) / 'informe.md'
                written = report.read_bytes()
                legacy = compact.create_compact(prepared, record, render.render(bound), self.inputs, sources)
                self.assertEqual(result, legacy)
                self.assertEqual(report.read_bytes(), written)
