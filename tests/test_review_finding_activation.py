"""Verify activation classification and exact historical rendering."""
import copy
import hashlib
import json
from pathlib import Path
import unittest

import test_review_archive_full13 as full_fixtures
import test_review_compact_archive as compact_fixtures
from test_review_assessment import assessed, guided_current, rendered
from test_review_assessment_authorizations_pr37 import root_v3
from test_review_assessment_lineage import following, root_v2
from test_review_packets import inputs

from ccr.archive import compact
from ccr.contracts import packets, review
from ccr.contracts.assessment import ASSESSMENT_VERSION, verify_sources
from ccr.reporting.delivery import _brief, deliver
from ccr.reporting.render import render
from ccr.shared.encoding import archive_bytes


RATIONALE = 'The supported recovery path needs an interruption; its frequency is unmeasured.'
ACTIVATION = dict(kind='edge', likelihood='unknown', rationale=RATIONALE)
LABEL = '**Activación** · Caso borde · Probabilidad no estimable'

# Exact Markdown produced by CCR 3.12.0 at c43f687 for the historical fixtures.
HISTORICAL_REPORTS = {
    'user': '3097144f92f83b28b00e381c4a62b07ccc894fc6a8e2fa957b4f72dbf48bf59c',
    'comment': 'f48bd9efbb36d1339b1cd88e9fd86f221c716fade1cd69b9c77eb37e7aaa1ca0',
}


def activate(record, **overrides):
    assessment = record['assessment']
    assessment['schema_version'] = ASSESSMENT_VERSION
    assessment['findings'][0]['verification']['activation'] = dict(ACTIVATION, **overrides)
    return record


def with_assessment(record):
    assessed(record)
    record['coverage']['evidence'][0]['reference'] = None
    assessment = record['assessment']
    assessment['scope']['delta'][0]['sources'] = []
    assessment['findings'][0]['resolution'] = None
    return guided_current(record)


class ActivationContractTests(unittest.TestCase):
    def test_assessment_requires_classification_only_for_current_confirmed_code(self):
        record = activate(root_v3())
        self.assertEqual(review.validate(record), [])
        verification = record['assessment']['findings'][0]['verification']
        del verification['activation']
        self.assertTrue(any('.activation: required field missing' in error for error in review.validate(record)))

        for field, value in [('kind', 'rare'), ('likelihood', 0.12), ('rationale', '  '),
                             ('rationale', 'x' * 321), ('rationale', 'two' + chr(10) + 'lines'),
                             ('rationale', 'trailing separator' + chr(0x2028))]:
            with self.subTest(field=field, value=value):
                verification['activation'] = dict(ACTIVATION, **{field: value})
                self.assertTrue(any('.activation.' + field in error for error in review.validate(record)))

        record = activate(root_v3(debt=False))
        record['findings'][0].update(type='description', location={
            'path': None, 'line': None, 'url': None, 'section': 'Compatibility'})
        verification = record['assessment']['findings'][0]['verification']
        self.assertTrue(any('.activation: unknown field' in error for error in review.validate(record)))
        del verification['activation']
        self.assertEqual(review.validate(record), [])

    def test_packet_keeps_classification_with_verified_decision(self):
        context, discovery, verification = inputs()
        decision = verification['decisions'][0]
        facts = dict(obligation='Return the identifier', trigger='Existing consumer navigates',
                     consequence='Navigation fails', consumer=None, question=None,
                     activation=dict(ACTIVATION, kind='ordinary', likelihood='high'))
        decision['assessment'] = dict(cause='missing-id', relation='in_scope', verification=facts)
        self.assertEqual(packets.validate(verification), [])
        bundle = packets.merge(context, [discovery], verification)
        self.assertEqual(bundle['assessments'][0]['verification']['activation'], facts['activation'])
        self.assertNotIn('activation', bundle['findings'][0])
        self.assertIsNot(bundle['assessments'][0]['verification'], facts)

        description = discovery['findings'][0]
        description.update(type='description', location={'section': 'Compatibility'})
        with self.assertRaisesRegex(ValueError, 'confirmed code finding'):
            packets.merge(context, [discovery], verification)
        decision['status'] = 'unresolved'
        self.assertTrue(any('.activation: unknown field' in error for error in packets.validate(verification)))

    def test_followup_adopts_v3_and_reassesses_classification_from_current_evidence(self):
        prior = root_v3()
        current, sources = following(prior, '3')
        activate(current)
        self.assertEqual(review.validate(current), [])
        verify_sources(current, sources.__getitem__)
        self.assertEqual(current['assessment']['authorizations'], prior['assessment']['authorizations'])
        later, sources = following(current, '4')
        activate(later, kind='ordinary', likelihood='high', rationale='All default consumers now follow this path.')
        self.assertEqual(review.validate(later), [])
        verify_sources(later, sources.__getitem__)
        self.assertEqual(later['findings'][0]['id'], 'F001')
        self.assertEqual(later['findings'][0]['priority'], current['findings'][0]['priority'])

    def test_historical_reports_and_comments_match_their_original_bytes(self):
        for make_record in (assessed, root_v2, root_v3):
            record = make_record()
            before = archive_bytes(record)
            for audience, expected in HISTORICAL_REPORTS.items():
                with self.subTest(version=record['assessment']['schema_version'], audience=audience):
                    output = rendered(record, audience).encode('utf-8')
                    self.assertEqual(hashlib.sha256(output).hexdigest(), expected)
            self.assertEqual(archive_bytes(record), before)

    def test_private_report_keeps_rationale_and_shared_views_use_labels(self):
        record = activate(root_v3())
        private = rendered(record, 'user')
        self.assertIn(LABEL + ' · ' + RATIONALE, private)
        for text in (rendered(record, 'comment'), _brief(record)):
            self.assertIn(LABEL, text)
            self.assertNotIn(RATIONALE, text)
        self.assertIn('Flujo ordinario · Probabilidad alta',
                      rendered(activate(root_v3(), kind='ordinary', likelihood='high'), 'user'))


class ActivationArchiveTests(unittest.TestCase):
    def test_compact_retain_and_read_stores_both_activation_fields(self):
        case = compact_fixtures.CompactPrepareTests()
        self.addCleanup(case.doCleanups)
        case.setUp()
        prepared = compact.prepare_compact(case.root, 'origin:https://example.test/team/repo', case.scope,
            None, case.inputs, case.selection, 'activation-contract', profile_input=case.profile_input,
            skill_version='3.13.0', harness='codex')
        record, sources = case.record_and_sources(prepared)
        with_assessment(record)
        with self.assertRaisesRegex(ValueError, 'require assessment version 4 with activation'):
            compact.create_compact(prepared, record, current_inputs=case.inputs, sources=sources)
        self.assertFalse(Path(prepared['run_dir']).exists())
        activate(record)
        retained = compact.create_compact(prepared, record, current_inputs=case.inputs, sources=sources)
        run = Path(retained['run_dir'])
        result = compact.read_compact(run)
        self.assertEqual(result['record']['assessment']['findings'][0]['verification']['activation'], ACTIVATION)
        self.assertIn(LABEL, (run / 'informe.md').read_text(encoding='utf-8'))
        self.assertEqual(compact.create_compact(prepared, record, current_inputs=case.inputs, sources=sources), retained)

    def test_full_retain_close_and_read_stores_both_activation_fields(self):
        case = full_fixtures.Full13ArchiveTests()
        self.addCleanup(case.doCleanups)

        def classify(record, repo):
            activate(with_assessment(record), rationale=f'No usage observations in {repo / "metrics.json"}.')

        fixture, run = case.complete_archive(repository_record_update=classify)
        result = json.loads((run / 'review.json').read_bytes())
        activation = result['assessment']['findings'][0]['verification']['activation']
        self.assertEqual(activation['kind'], 'edge')
        self.assertEqual(activation['likelihood'], 'unknown')
        self.assertEqual((run / 'informe.md').read_text(encoding='utf-8'), render(result))

        for mode, filename in [('full', 'informe.md'), ('brief', 'resumen.md')]:
            with self.subTest(mode=mode):
                target = deliver(run, mode, fixture.repo, fixture.repo / mode)
                output = (target / filename).read_text(encoding='utf-8')
                self.assertIn(LABEL, output)
                self.assertNotIn(activation['rationale'], output)
                if mode == 'full':
                    raw_portable = (target / 'review.json').read_text(encoding='utf-8')
                    portable = json.loads(raw_portable)
                    self.assertEqual(review.validate(portable), [])
                    self.assertNotIn(str(fixture.repo), portable['assessment']['findings'][0]['verification']['activation']['rationale'])
                    projected = portable['assessment']['findings'][0]['verification']['activation']
                    self.assertEqual(projected['kind'], 'edge')
                    self.assertEqual(projected['likelihood'], 'unknown')

    def test_both_deliveries_allow_redaction_to_expand_a_max_length_rationale(self):
        case = full_fixtures.Full13ArchiveTests()
        self.addCleanup(case.doCleanups)
        rationale = 'The private log /tmp records an interruption. '.ljust(320, 'é')

        def classify(record, repo):
            activate(with_assessment(record), rationale=rationale)

        fixture, run = case.complete_archive(repository_record_update=classify)
        source_files = ('review.json', 'informe.md', 'cierre.json')
        original = {name: (run / name).read_bytes() for name in source_files}
        record = json.loads(original['review.json'])
        self.assertEqual(review.validate(record), [])

        for mode, filename in [('full', 'informe.md'), ('brief', 'resumen.md')]:
            with self.subTest(mode=mode):
                target = deliver(run, mode, fixture.repo, fixture.repo / mode)
                text = (target / filename).read_text(encoding='utf-8')
                self.assertIn(LABEL, text)
                self.assertNotIn('/tmp', text)
                if mode == 'full':
                    portable = json.loads((target / 'review.json').read_bytes())
                    self.assertEqual(review.validate(portable), [])
                    projected = portable['assessment']['findings'][0]['verification']['activation']
                    self.assertEqual(projected['kind'], 'edge')
                    self.assertEqual(projected['likelihood'], 'unknown')
                    self.assertEqual(len(projected['rationale']), 320)
                    self.assertIn('[ruta privada]', projected['rationale'])
                    self.assertNotIn('/tmp', projected['rationale'])
                    self.assertTrue(projected['rationale'].endswith('…'))

        self.assertEqual({name: (run / name).read_bytes() for name in source_files}, original)
