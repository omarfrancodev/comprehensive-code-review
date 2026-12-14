"""Archive preparation verifies writable destinations before allocating a run."""
from concurrent.futures import ThreadPoolExecutor
from contextlib import contextmanager, redirect_stderr, redirect_stdout
import errno
import io
import json
import os
from pathlib import Path
from threading import Event
import unittest
from unittest.mock import patch

import test_review_artifacts as archive_tests
import test_review_compact_archive as compact_tests
from ccr.archive import compact, history, lifecycle, lookup, roots
from ccr.archive.reader import _repository_group
from ccr.cli import artifacts
from ccr.execution.locks import LockConflictError
from ccr.shared.git import git, repository_identity
from recovery_fixtures import selection_input
from test_review_coverage13 import record13


class ArchiveLocationTests(unittest.TestCase):
    setUp = archive_tests.ArchiveTests.setUp
    git = archive_tests.ArchiveTests.git
    write = archive_tests.ArchiveTests.write
    read = archive_tests.ArchiveTests.read
    retain = archive_tests.ArchiveTests.retain
    close = archive_tests.ArchiveTests.close

    @property
    def home(self):
        return self.root / 'home'

    @property
    def global_root(self):
        return self.home / '.comprehensive-code-review' / 'reviews'

    @property
    def local_root(self):
        return self.repo / '.comprehensive-code-review' / 'reviews'

    @contextmanager
    def default_home(self):
        environment = {key: value for key, value in os.environ.items() if key != 'CCR_ARTIFACTS_DIR'}
        with patch.dict(os.environ, environment, clear=True), patch.object(Path, 'home', return_value=self.home):
            yield

    @contextmanager
    def deny_writes(self, *locations):
        real = roots.tempfile.NamedTemporaryFile

        def open_probe(*args, dir, prefix, **kwargs):
            if prefix == '.write-probe-' and any(location in Path(dir).parents for location in locations):
                raise PermissionError(errno.EACCES, 'harness denied probe writes', dir)
            return real(*args, dir=dir, prefix=prefix, **kwargs)

        with patch.object(roots.tempfile, 'NamedTemporaryFile', side_effect=open_probe):
            yield

    def prepare(self, repo=None):
        return Path(lifecycle.prepare(repo or self.repo, self.scope, '3.10.0', 'codex',
                    profile_input=selection_input()))

    def reserve_compact(self, operation, output_root=None, *, coordinated=True):
        scope = record13()['scope']
        inputs = {'scope': scope, 'sources': {}, 'source_set_complete': True}
        return compact.prepare_compact(output_root, repository_identity(self.repo), scope, None,
            inputs, {'mode': 'compact', 'reason': 'Bounded review'}, operation,
            profile_input=selection_input('focused', 'explicit'), skill_version='3.10.0', harness='codex',
            repo=self.repo if coordinated else None)

    def invoke(self, command, scope, *extra, output_root=None):
        scope_path = self.write('cli-scope.json', scope)
        profile = self.write('cli-profile.json', selection_input('focused', 'explicit'))
        inputs = self.write('cli-inputs.json', {'scope': scope, 'sources': {}, 'source_set_complete': True})
        argv = [command, '--repo', str(self.repo), '--scope-file', str(scope_path),
                '--profile-input', str(profile), '--current-inputs', str(inputs),
                '--skill-version', '3.10.0', '--harness', 'codex', *map(str, extra)]
        if output_root is not None:
            argv.extend(('--output-root', str(output_root)))
        with redirect_stdout(io.StringIO()) as stdout, redirect_stderr(io.StringIO()) as stderr:
            code = artifacts.main(argv)
        return code, json.loads((stdout if code == 0 else stderr).getvalue())

    def test_full_review_uses_local_archive_on_first_attempt_and_completes(self):
        linked = self.root / 'executor'
        self.git('worktree', 'add', '--detach', str(linked), 'HEAD')
        with self.default_home(), self.deny_writes(self.global_root):
            run = self.prepare(repo=linked)
            self.assertEqual(run.parents[2], self.local_root)
            self.assertEqual(self.read(run / 'cierre.json')['archive_root'], str(self.local_root))
            self.retain(run)
            self.close(run)
            self.assertEqual(lifecycle.validate(run, require_complete=True)['state'], 'complete')
        self.assertEqual(git(self.repo, 'status', '--porcelain', '--untracked-files=all'), '')
        self.assertFalse((linked / '.comprehensive-code-review').exists())
        self.assertEqual(list(self.local_root.rglob('.write-probe-*')), [])

    def test_compact_replays_local_reservation_after_home_becomes_writable(self):
        scope = record13()['scope']
        selection = self.write('compact-selection.json', {'mode': 'compact', 'reason': 'Bounded review'})
        argv = ('--selection-input', selection, '--operation-id', 'retry-same-operation')
        with self.default_home():
            with self.deny_writes(self.global_root):
                code, prepared = self.invoke('prepare-compact', scope, *argv)
            self.assertEqual(code, 0, prepared)
            self.assertEqual(prepared['request']['archive_root'], str(self.local_root))
            self.assertEqual(self.invoke('prepare-compact', scope, *argv), (0, prepared))
            self.assertFalse(list(self.global_root.rglob('.compact-*')))
        record, sources = compact_tests.CompactPrepareTests.record_and_sources(self, prepared)
        inputs = {'scope': scope, 'sources': {}, 'source_set_complete': True}
        result = compact.create_compact(prepared, record, current_inputs=inputs, sources=sources)
        self.assertEqual(lifecycle.validate(result['run_dir'], require_complete=True)['state'], 'complete')

    def test_two_denied_roots_are_reported_without_allocating_a_run(self):
        with self.default_home(), self.deny_writes(self.global_root, self.local_root):
            code, result = self.invoke('prepare', self.read(self.scope))
        self.assertEqual(code, 1)
        self.assertEqual([row['source'] for row in result['archive_attempts']], ['default', 'local'])
        self.assertEqual([row['path'] for row in result['archive_attempts']],
                         [str(self.global_root), str(self.local_root)])
        self.assertFalse(list(self.root.rglob('cierre.json')))

    def test_configured_and_explicit_roots_keep_precedence(self):
        explicit = self.root / 'explicit'
        with self.default_home(), patch.dict(os.environ, {'CCR_ARTIFACTS_DIR': str(self.output)}):
            code, result = self.invoke('prepare', self.read(self.scope), output_root=explicit)
            self.assertEqual(code, 0, result)
            self.assertEqual(Path(result['run_dir']).parents[2], explicit)
            with self.deny_writes(self.output):
                code, result = self.invoke('prepare', self.read(self.scope))
            self.assertEqual(code, 1)
            self.assertEqual([row['source'] for row in result['archive_attempts']], ['CCR_ARTIFACTS_DIR'])
        self.assertFalse(self.local_root.exists())
        self.assertFalse(self.global_root.exists())

    def test_default_location_occupied_by_a_file_uses_the_local_root(self):
        self.global_root.parent.mkdir(parents=True)
        self.global_root.write_text('existing content', encoding='utf-8')
        with self.default_home():
            self.assertEqual(self.prepare().parents[2], self.local_root)
        self.assertEqual(self.global_root.read_text(encoding='utf-8'), 'existing content')

    def test_tracked_local_path_is_preserved(self):
        path = self.local_root.parent / 'user-file.txt'
        path.parent.mkdir()
        path.write_text('user content', encoding='utf-8')
        self.git('add', str(path))
        with self.default_home(), self.deny_writes(self.global_root):
            code, result = self.invoke('prepare', self.read(self.scope))
        self.assertEqual(code, 1)
        self.assertIn('tracked files', result['archive_attempts'][-1]['error'])
        self.assertEqual(path.read_text(encoding='utf-8'), 'user content')
        self.assertFalse((path.parent / '.gitignore').exists())

    def test_lookup_paginates_across_roots_and_marks_unreadable_home(self):
        scope = self.read(self.scope)
        inputs = {'scope': scope, 'sources': {}, 'source_set_complete': True}
        with self.default_home():
            global_run = self.prepare()
            self.retain(global_run)
            self.close(global_run)
            with self.deny_writes(self.global_root):
                local_run = self.prepare()
                self.retain(local_run)
                self.close(local_run)
                another_local = self.prepare()

            pages = []
            cursor = None
            for _ in range(3):
                page = lookup.find_candidates(self.repo, scope, limit=1, cursor=cursor)
                self.assertTrue(page['search_complete'])
                pages.extend(Path(row['run_dir']) for row in page['candidates'])
                cursor = page['next_cursor']
            self.assertIsNone(cursor)
            self.assertEqual(pages[0], global_run)
            self.assertCountEqual(pages[1:], [local_run, another_local])

            result = lookup.select_latest(self.repo, scope, current_inputs=inputs)
            self.assertEqual(result['status'], 'selected', result)
            self.assertEqual(Path(result['selected']['run_dir']), local_run)
            original = Path.iterdir

            def deny_list(path):
                if self.global_root in path.parents:
                    raise PermissionError(errno.EACCES, 'harness denied reads', path)
                return original(path)

            with patch.object(Path, 'iterdir', deny_list):
                partial = lookup.find_candidates(self.repo, scope)
                self.assertFalse(partial['search_complete'])
                self.assertCountEqual([Path(row['run_dir']) for row in partial['candidates']],
                                      [local_run, another_local])
                self.assertEqual(lookup.select_latest(self.repo, scope, current_inputs=inputs)['status'],
                                 'incomplete_search')


    def test_unreadable_global_root_cannot_duplicate_pinned_or_legacy_reservations(self):
        original = Path.lstat

        def inaccessible(path):
            if path == self.global_root or self.global_root in path.parents:
                raise PermissionError(errno.EACCES, 'harness denied reservation reads', path)
            return original(path)

        with self.default_home():
            for operation, initial_root in (('pinned', None), ('legacy', self.global_root)):
                with self.subTest(operation=operation):
                    initial = self.reserve_compact(operation, initial_root, coordinated=operation != 'legacy')
                    self.assertEqual(Path(initial['run_dir']).parents[2], self.global_root)
                    with patch.object(Path, 'lstat', inaccessible):
                        error_type = roots.ArchiveLocationError if initial_root is None else PermissionError
                        with self.assertRaisesRegex(error_type, 'denied reservation reads'):
                            self.reserve_compact(operation)
                    self.assertEqual(list(self.local_root.rglob('prepared.json')), [])
                    self.assertEqual(self.reserve_compact(operation), initial)

    def test_compact_reports_unresolvable_home_while_full_can_use_the_local_root(self):
        scope = record13()['scope']
        selection = self.write('compact-selection.json', {'mode': 'compact', 'reason': 'Bounded review'})
        with self.default_home(), patch.object(Path, 'home', side_effect=RuntimeError('missing home')):
            code, failure = self.invoke('prepare-compact', scope, '--selection-input', selection,
                                        '--operation-id', 'unknown-home')
            self.assertEqual(code, 1)
            self.assertIn('home directory cannot be resolved', failure['error'])
            self.assertEqual(list(self.local_root.rglob('prepared.json')), [])
            self.assertEqual(self.prepare().parents[2], self.local_root)

    def test_competing_automatic_operations_cannot_choose_different_roots(self):
        probing = Event()
        proceed = Event()
        real = roots._probe_writes

        def hold_primary(directory):
            if self.global_root in directory.parents:
                if probing.is_set():
                    raise PermissionError(errno.EACCES, 'other harness cannot write to home', directory)
                probing.set()
                if not proceed.wait(20):
                    raise RuntimeError('competing test operation timed out')
            return real(directory)

        with self.default_home(), patch.object(roots, '_probe_writes', side_effect=hold_primary):
            with ThreadPoolExecutor(max_workers=1) as pool:
                first = pool.submit(self.reserve_compact, 'concurrent')
                try:
                    self.assertTrue(probing.wait(20))
                    with self.assertRaises(LockConflictError):
                        self.reserve_compact('concurrent')
                finally:
                    proceed.set()
                winner = first.result(timeout=20)
            self.assertEqual(self.reserve_compact('concurrent'), winner)
        self.assertEqual(Path(winner['run_dir']).parents[2], self.global_root)
        self.assertEqual(list(self.local_root.rglob('prepared.json')), [])

    def test_local_root_preserves_an_existing_effective_ignore_rule(self):
        ignore = self.local_root.parent / '.gitignore'
        ignore.parent.mkdir()
        original = b'# Keep internal reviews private\n*\n'
        ignore.write_bytes(original)
        with self.default_home(), self.deny_writes(self.global_root):
            self.assertEqual(self.prepare().parents[2], self.local_root)
        self.assertEqual(ignore.read_bytes(), original)
        self.assertEqual(git(self.repo, 'status', '--short', '--untracked-files=all'), '')

    def test_fsync_error_tries_local_only_for_an_automatic_root(self):
        real = roots._probe_writes

        def fail_fsync(directory):
            if self.global_root in directory.parents:
                with patch.object(roots.os, 'fsync', side_effect=OSError(errno.EIO, 'harness failed fsync')):
                    return real(directory)
            return real(directory)

        with self.default_home(), patch.object(roots, '_probe_writes', side_effect=fail_fsync):
            code, failure = self.invoke('prepare', self.read(self.scope), output_root=self.global_root)
            self.assertEqual(code, 1)
            self.assertEqual([attempt['source'] for attempt in failure['archive_attempts']], ['explicit'])
            self.assertFalse(self.local_root.exists())
            self.assertEqual(self.prepare().parents[2], self.local_root)

    def test_rejected_home_still_lists_the_local_archive(self):
        scope = self.read(self.scope)
        original = lookup.select_output_root

        def reject_home(repo, output_root=None):
            if output_root is None:
                raise ValueError('the global archive root traverses a reparse point')
            return original(repo, output_root)

        with self.default_home():
            with self.deny_writes(self.global_root):
                run = self.prepare()
            with patch.object(lookup, 'select_output_root', side_effect=reject_home):
                page = lookup.find_candidates(self.repo, scope)
                explicit = lookup.find_candidates(self.repo, scope, archive_root=self.local_root)
                inputs = {'scope': scope, 'sources': {}, 'source_set_complete': True}
                latest = lookup.select_latest(self.repo, scope, current_inputs=inputs)
        self.assertFalse(page['search_complete'])
        self.assertTrue(explicit['search_complete'])
        self.assertEqual(page['candidates'], explicit['candidates'])
        self.assertEqual(Path(page['candidates'][0]['run_dir']), run)
        self.assertEqual(latest['status'], 'incomplete_search')

    def test_history_consults_both_roots_with_one_page_limit(self):
        scope = self.read(self.scope)
        repo_group = _repository_group(repository_identity(self.repo))
        for root in (self.global_root, self.local_root):
            (root / '.historical' / repo_group / 'valid-port').mkdir(parents=True)
        package = {'port_id': 'HP-valid', 'consultation': {'scope': scope}}
        with self.default_home(), patch.object(history, 'verify_history', return_value=package):
            both = lookup.find_candidates(self.repo, scope, include_history=True)
            limited = lookup.find_candidates(self.repo, scope, include_history=True, limit=1)
            explicit = lookup.find_candidates(self.repo, scope, include_history=True, archive_root=self.local_root)
        self.assertEqual([row['kind'] for row in both['candidates']], ['historical_port', 'historical_port'])
        self.assertEqual(limited['candidates'], both['candidates'][:1])
        self.assertTrue(limited['truncated'])
        self.assertEqual(explicit['candidates'], both['candidates'][1:])
        self.assertTrue(both['search_complete'])
        self.assertFalse(both['truncated'])

    def test_published_reservations_keep_their_ids_while_either_archive_is_missing(self):
        with self.default_home():
            global_prepared = self.reserve_compact('missing-global')
            with self.deny_writes(self.global_root):
                local_prepared = self.reserve_compact('missing-local')
            for operation, root, prepared in (
                    ('missing-global', self.global_root, global_prepared),
                    ('missing-local', self.local_root, local_prepared)):
                with self.subTest(root=root):
                    parked = root.with_name('temporarily-moved')
                    root.rename(parked)
                    try:
                        with self.assertRaises(roots.ArchiveLocationError) as error:
                            self.reserve_compact(operation)
                        attempt, = error.exception.attempts
                        self.assertEqual(attempt['review_id'], prepared['review_id'])
                        self.assertEqual(attempt['status'], 'recoverable')
                        self.assertEqual(attempt['path'], prepared['staging_dir'])
                        self.assertFalse(root.exists())
                    finally:
                        parked.rename(root)
                    self.assertEqual(self.reserve_compact(operation), prepared)

    def test_interrupted_allocation_resumes_with_the_original_identity(self):
        with self.default_home():
            with patch.object(compact, '_publish_no_replace', side_effect=OSError('interrupted publication')):
                with self.assertRaisesRegex(roots.ArchiveLocationError, 'interrupted publication') as failure:
                    self.reserve_compact('interrupted')
            receipt, = (self.local_root.parent / '.compact-routes').rglob('root.json')
            initial = self.read(receipt)['allocation']
            self.assertEqual(initial['phase'], 'publishing')
            attempt, = failure.exception.attempts
            self.assertEqual(attempt['operation_id'], 'interrupted')
            self.assertEqual(attempt['review_id'], 'CR-' + initial['run_id'])
            self.assertEqual(attempt['source'], 'compact_publication')
            prepared = self.reserve_compact('interrupted')
            self.assertEqual(prepared['run_id'], initial['run_id'])
            self.assertEqual(prepared['created_at'], initial['created_at'])
            self.assertEqual(attempt['path'], prepared['staging_dir'])
            self.assertEqual(self.read(receipt)['allocation'], dict(initial, phase='published', build=None))

    def test_published_stage_recovers_after_coordination_confirmation_fails(self):
        real = roots.atomic_write

        def interrupt_confirmation(receipt, data):
            if json.loads(data)['allocation']['phase'] == 'published':
                raise OSError(errno.EIO, 'confirmation failed')
            return real(receipt, data)

        with self.default_home():
            with patch.object(roots, 'atomic_write', side_effect=interrupt_confirmation):
                with self.assertRaisesRegex(roots.ArchiveLocationError, 'confirmation failed') as failure:
                    self.reserve_compact('publication-confirmation')
            staged_file, = self.global_root.rglob('prepared.json')
            published = self.read(staged_file)
            attempt, = failure.exception.attempts
            self.assertEqual(attempt['source'], 'compact_coordination')
            self.assertEqual(Path(attempt['path']).name, 'root.json')
            self.assertEqual(attempt['operation_id'], 'publication-confirmation')
            self.assertEqual(attempt['review_id'], published['review_id'])
            self.assertEqual(self.reserve_compact('publication-confirmation'), published)
            self.assertEqual(list(self.global_root.rglob('prepared.json')), [staged_file])

    def test_existing_reviews_only_ignore_is_preserved_during_coordination(self):
        ignore = self.local_root.parent / '.gitignore'
        ignore.parent.mkdir()
        rules = b'/.gitignore\n/reviews/\n'
        ignore.write_bytes(rules)
        with self.default_home():
            self.reserve_compact('existing-rules')
        self.assertEqual(ignore.read_bytes(), rules)
        self.assertEqual(git(self.repo, 'status', '--porcelain', '--untracked-files=all'), '')

    def test_default_ignore_leaves_untracked_sibling_visible(self):
        note = self.local_root.parent / 'notes.txt'
        note.parent.mkdir()
        note.write_text('keep in working changes', encoding='utf-8')
        with self.default_home():
            result = self.reserve_compact('keeps-sibling')
        self.assertEqual(Path(result['run_dir']).parents[2], self.global_root)
        status = git(self.repo, 'status', '--porcelain', '--untracked-files=all')
        self.assertEqual(status, '?? .comprehensive-code-review/notes.txt')

    def test_compact_falls_back_when_global_prefix_is_a_regular_file(self):
        prefix = self.global_root.parent
        prefix.parent.mkdir(parents=True)
        prefix.write_text('occupied', encoding='utf-8')
        original = Path.lstat

        def emulate_strict_not_directory(path):
            if prefix in path.parents:
                raise NotADirectoryError(errno.ENOTDIR, 'regular prefix', path)
            return original(path)

        with self.default_home(), patch.object(Path, 'lstat', emulate_strict_not_directory):
            result = self.reserve_compact('occupied-prefix')
        self.assertEqual(Path(result['run_dir']).parents[2], self.local_root)
        self.assertEqual(prefix.read_text(encoding='utf-8'), 'occupied')

    def test_historical_read_denial_marks_result_incomplete_without_losing_available_packages(self):
        scope = self.read(self.scope)
        repo_group = _repository_group(repository_identity(self.repo))
        global_port = self.global_root / '.historical' / repo_group / 'visible'
        local_port = self.local_root / '.historical' / repo_group / 'denied'
        for path in (global_port, local_port):
            path.mkdir(parents=True)

        def verify(directory):
            if directory == local_port:
                try:
                    raise PermissionError(errno.EACCES, 'denied historical package')
                except PermissionError as exc:
                    raise history.HistoryError('historical package could not be read') from exc
            return {'port_id': 'HP-visible', 'consultation': {'scope': scope}}

        original = Path.iterdir
        def deny_group(path):
            if path == local_port.parent:
                raise PermissionError(errno.EACCES, 'denied historical group')
            return original(path)

        with self.default_home(), patch.object(history, 'verify_history', side_effect=verify):
            results = [lookup.find_candidates(self.repo, scope, include_history=True)]
            with patch.object(Path, 'iterdir', deny_group):
                results.append(lookup.find_candidates(self.repo, scope, include_history=True))
        for page in results:
            self.assertFalse(page['search_complete'])
            self.assertFalse(page['truncated'])
            self.assertEqual([row['history_dir'] for row in page['candidates']], [str(global_port)])

    def test_coordination_write_error_reports_operation_and_exact_path(self):
        scope = record13()['scope']
        selection = self.write('compact-selection.json', {'mode': 'compact', 'reason': 'Bounded review'})
        with self.default_home(), patch.object(roots, 'atomic_write', side_effect=OSError(errno.EIO, 'fsync')) as writer:
            code, failure = self.invoke('prepare-compact', scope, '--selection-input', selection,
                                        '--operation-id', 'route-error')
        self.assertEqual(code, 1)
        attempt, = failure['archive_attempts']
        self.assertEqual(attempt['source'], 'compact_coordination')
        self.assertEqual(attempt['operation_id'], 'route-error')
        self.assertEqual(attempt['path'], str(writer.call_args.args[0]))
        self.assertNotIn('review_id', attempt)
        self.assertFalse(list(self.global_root.rglob('prepared.json')))


    def test_explicit_and_configured_retries_reuse_the_automatic_allocation(self):
        with self.default_home():
            for selector in ('explicit', 'configuration'):
                with self.subTest(selector=selector):
                    operation = 'same-root-' + selector
                    with patch.object(compact, '_build_preparation', side_effect=OSError(errno.EIO, 'build failed')):
                        with self.assertRaises(roots.ArchiveLocationError) as failure:
                            self.reserve_compact(operation)
                    attempt, = failure.exception.attempts
                    alternate = self.root / 'alternate'
                    with self.assertRaisesRegex(roots.ArchiveLocationError, 'archive root changed'):
                        self.reserve_compact(operation, alternate)
                    self.assertFalse(alternate.exists())
                    if selector == 'explicit':
                        prepared = self.reserve_compact(operation, self.global_root)
                    else:
                        with patch.dict(os.environ, {'CCR_ARTIFACTS_DIR': str(self.global_root)}):
                            prepared = self.reserve_compact(operation)
                    self.assertEqual(prepared['review_id'], attempt['review_id'])
                    self.assertEqual(self.reserve_compact(operation), prepared)

    def test_first_explicit_allocation_is_also_visible_to_the_automatic_retry(self):
        with self.default_home():
            prepared = self.reserve_compact('explicit-first', self.local_root)
            self.assertIn('prepared.json', git(self.repo, 'status', '--porcelain', '--untracked-files=all'))
            self.assertEqual(self.reserve_compact('explicit-first'), prepared)
            self.assertEqual(git(self.repo, 'status', '--porcelain', '--untracked-files=all'), '')

    def test_ambiguous_publication_never_recreates_a_missing_root_or_group(self):
        real = roots.atomic_write

        def interrupt_confirmation(receipt, data):
            if json.loads(data)['allocation']['phase'] == 'published':
                raise OSError(errno.EIO, 'confirmation failed')
            return real(receipt, data)

        with self.default_home():
            for name, root, move_group in (('global-root', self.global_root, False),
                                           ('local-root', self.local_root, False),
                                           ('global-group', self.global_root, True)):
                with self.subTest(at=name):
                    # For local-root use an explicit selection so both destinations
                    # exercise the same coordination and publication protocol.
                    with patch.object(roots, 'atomic_write', side_effect=interrupt_confirmation):
                        with self.assertRaises(roots.ArchiveLocationError) as failure:
                            self.reserve_compact(name, root)
                    attempt, = failure.exception.attempts
                    allocation = self.read(Path(attempt['path']))['allocation']
                    self.assertEqual(allocation['phase'], 'publishing')
                    review_id = 'CR-' + allocation['run_id']
                    stage = next(path.parent for path in root.rglob('prepared.json')
                                 if self.read(path)['review_id'] == review_id)
                    move = stage.parent if move_group else root
                    parked = move.with_name('parked-' + name)
                    move.rename(parked)
                    try:
                        with self.assertRaises(roots.ArchiveLocationError) as blocked:
                            self.reserve_compact(name)
                        retry, = blocked.exception.attempts
                        self.assertEqual(retry['status'], 'recoverable')
                        self.assertEqual(retry['review_id'], review_id)
                        self.assertEqual(retry['path'], str(stage))
                        self.assertFalse(move.exists())
                    finally:
                        parked.rename(move)
                    self.assertEqual(self.reserve_compact(name)['review_id'], review_id)

    def test_legacy_pending_receipt_waits_for_stage_if_publication_is_unknown(self):
        with self.default_home():
            prepared = self.reserve_compact('legacy-pending')
            receipt, = (self.local_root.parent / '.compact-routes').rglob('root.json')
            previous = self.read(receipt)
            previous['schema_version'] = 2
            del previous['allocation']['phase'], previous['allocation']['build']
            previous['allocation']['published'] = False
            receipt.write_text(json.dumps(previous), encoding='utf-8')
            stage = Path(prepared['staging_dir'])
            parked = stage.with_name('parked-legacy')
            stage.rename(parked)
            try:
                with self.assertRaises(roots.ArchiveLocationError) as blocked:
                    self.reserve_compact('legacy-pending')
                self.assertEqual(blocked.exception.attempts[0]['review_id'], prepared['review_id'])
                self.assertFalse(stage.exists())
            finally:
                parked.rename(stage)
            self.assertEqual(self.reserve_compact('legacy-pending'), prepared)

    def test_overlapping_explicit_roots_are_rejected_without_creating_coordination(self):
        coordination = self.local_root.parent / '.compact-routes'
        with self.default_home():
            for root in (self.repo, self.local_root.parent, coordination, coordination / 'archive'):
                with self.subTest(root=root):
                    with self.assertRaisesRegex(roots.ArchiveLocationError, 'overlaps') as blocked:
                        self.reserve_compact('overlap', root)
                    attempt, = blocked.exception.attempts
                    self.assertEqual(attempt['path'], str(root))
                    self.assertEqual(attempt['operation_id'], 'overlap')
                    self.assertFalse(coordination.exists())

    def test_preexisting_overlapping_receipt_reports_the_original_reservation(self):
        root = self.local_root.parent
        coordination = root / '.compact-routes'
        with self.default_home():
            prepared = self.reserve_compact('legacy-overlap', root, coordinated=False)
            stage = Path(prepared['staging_dir'])
            receipt = coordination / stage.name / 'root.json'
            receipt.parent.mkdir(parents=True)
            receipt.write_text(json.dumps({'schema_version': 3, 'archive_root': str(root),
                'reservation': stage.name, 'allocation': {'run_id': prepared['run_id'],
                'created_at': prepared['created_at'], 'prepared_sha256': compact._digest(prepared),
                'phase': 'published', 'build': None}}), encoding='utf-8')
            before = receipt.read_bytes()
            with self.assertRaisesRegex(roots.ArchiveLocationError, 'overlaps') as blocked:
                self.reserve_compact('legacy-overlap', root)
            attempt, = blocked.exception.attempts
            self.assertEqual(attempt['status'], 'recoverable')
            self.assertEqual(attempt['path'], str(stage))
            self.assertEqual(attempt['review_id'], prepared['review_id'])
            self.assertEqual(receipt.read_bytes(), before)
            self.assertEqual(self.read(stage / 'prepared.json'), prepared)

    def test_transition_failure_reuses_one_build_until_publication(self):
        real = roots.atomic_write

        def interrupt_publishing(receipt, data):
            if json.loads(data)['allocation']['phase'] == 'publishing':
                raise OSError(errno.EIO, 'transition failed')
            return real(receipt, data)

        with self.default_home():
            receipt = None
            with patch.object(roots, 'atomic_write', side_effect=interrupt_publishing):
                for _ in range(3):
                    with self.assertRaisesRegex(roots.ArchiveLocationError, 'transition failed') as blocked:
                        self.reserve_compact('retry-record')
                    attempt, = blocked.exception.attempts
                    receipt = Path(attempt['path'])
                    allocation = self.read(receipt)['allocation']
                    self.assertEqual(allocation['phase'], 'allocated')
                    self.assertEqual(sorted(path.name for path in self.global_root.rglob('.compact-build-*')),
                                     [allocation['build']])
            prepared = self.reserve_compact('retry-record')
            self.assertEqual(prepared['run_id'], allocation['run_id'])
            self.assertEqual(self.read(receipt)['allocation']['phase'], 'published')
            self.assertEqual(list(self.global_root.rglob('.compact-build-*')), [])

    def test_retry_reconciles_a_build_when_receipt_write_had_already_taken_effect(self):
        real = roots.atomic_write

        def lose_acknowledgment(receipt, data):
            real(receipt, data)
            if json.loads(data)['allocation']['phase'] == 'publishing':
                raise OSError(errno.EIO, 'transition acknowledgment lost')

        with self.default_home():
            with patch.object(roots, 'atomic_write', side_effect=lose_acknowledgment):
                with self.assertRaisesRegex(roots.ArchiveLocationError, 'acknowledgment lost') as failure:
                    self.reserve_compact('transition-ack')
            attempt, = failure.exception.attempts
            self.assertEqual(self.read(Path(attempt['path']))['allocation']['phase'], 'publishing')
            prepared = self.reserve_compact('transition-ack')
            self.assertEqual(prepared['review_id'], attempt['review_id'])
            self.assertEqual(list(self.global_root.rglob('.compact-build-*')), [])

    def test_corrupt_stage_and_build_report_the_assigned_identity(self):
        with self.default_home():
            prepared = self.reserve_compact('invalid-stage')
            stage = Path(prepared['staging_dir'])
            marker = stage / '.reservation.json'
            marker.write_bytes(b'{broken')
            with self.assertRaises(roots.ArchiveLocationError) as invalid:
                self.reserve_compact('invalid-stage')
            attempt, = invalid.exception.attempts
            self.assertEqual(attempt['path'], str(stage))
            self.assertEqual(attempt['review_id'], prepared['review_id'])
            self.assertEqual(attempt['operation_id'], 'invalid-stage')
            self.assertEqual(marker.read_bytes(), b'{broken')

            with patch.object(compact, '_publish_no_replace', side_effect=OSError(errno.EIO, 'rename failed')):
                with self.assertRaises(roots.ArchiveLocationError) as interrupted:
                    self.reserve_compact('invalid-build')
            build, = self.global_root.rglob('.compact-build-*')
            manifest = build / 'prepared.json'
            manifest.write_bytes(b'{broken')
            with self.assertRaises(roots.ArchiveLocationError) as invalid:
                self.reserve_compact('invalid-build')
            attempt, = invalid.exception.attempts
            self.assertEqual(attempt['path'], str(build))
            self.assertEqual(attempt['review_id'], interrupted.exception.attempts[0]['review_id'])
            self.assertEqual(attempt['operation_id'], 'invalid-build')
            self.assertEqual(manifest.read_bytes(), b'{broken')


    def test_configured_local_root_can_resume_only_its_pinned_reservation(self):
        with self.default_home():
            with self.deny_writes(self.global_root):
                original = self.reserve_compact('configured-local')
            self.assertEqual(Path(original['run_dir']).parents[2], self.local_root)
            with patch.dict(os.environ, {'CCR_ARTIFACTS_DIR': str(self.local_root)}):
                self.assertEqual(self.reserve_compact('configured-local'), original)
                with self.assertRaisesRegex(ValueError, 'outside repository worktrees'):
                    self.reserve_compact('fresh-configured-local')
            alternate = self.root / 'alternate-archive'
            with patch.dict(os.environ, {'CCR_ARTIFACTS_DIR': str(alternate)}):
                with self.assertRaisesRegex(roots.ArchiveLocationError, 'archive root changed') as blocked:
                    self.reserve_compact('configured-local')
            self.assertEqual(blocked.exception.attempts[0]['review_id'], original['review_id'])
            self.assertFalse(alternate.exists())

    def test_retry_synchronizes_complete_build_files_before_publishing(self):
        real_write = compact._write_exact
        real_fsync = os.fsync
        active = None
        calls = []

        def write(path, data):
            nonlocal active
            active = path.name
            try:
                return real_write(path, data)
            finally:
                active = None

        def sync(descriptor):
            if active is not None:
                calls.append(active)
                if active == rejected:
                    raise OSError(errno.EIO, 'simulated fsync failure')
            return real_fsync(descriptor)

        with self.default_home(), patch.object(compact, '_write_exact', side_effect=write), \
                patch.object(compact.os, 'fsync', side_effect=sync):
            for target in ('prepared.json', '.reservation.json'):
                with self.subTest(file=target):
                    operation = 'resync-' + ('prepared' if target == 'prepared.json' else 'marker')
                    rejected = target
                    expected = None
                    for _ in range(2):
                        calls.clear()
                        with self.assertRaisesRegex(roots.ArchiveLocationError, 'simulated fsync failure') as blocked:
                            self.reserve_compact(operation)
                        attempt, = blocked.exception.attempts
                        self.assertIn(target, calls)
                        build = Path(attempt['path'])
                        current = (build, attempt['review_id'], (build / target).read_bytes())
                        if expected is not None:
                            self.assertEqual(current, expected)
                        expected = current
                        stage = Path(self.read(build / 'prepared.json')['staging_dir'])
                        receipt = self.local_root.parent / '.compact-routes' / stage.name / 'root.json'
                        self.assertEqual(self.read(receipt)['allocation']['phase'], 'allocated')
                        self.assertFalse(stage.exists())
                    calls.clear()
                    rejected = None
                    result = self.reserve_compact(operation)
                    self.assertEqual(calls, ['prepared.json', '.reservation.json'])
                    self.assertEqual(result['review_id'], expected[1])
                    self.assertFalse(expected[0].exists())

    def test_initial_receipt_acknowledgment_error_reports_durable_id(self):
        real = roots.atomic_write

        def lose_acknowledgment(receipt, data):
            real(receipt, data)
            raise OSError(errno.EIO, 'initial receipt acknowledgment lost')

        with self.default_home():
            with patch.object(roots, 'atomic_write', side_effect=lose_acknowledgment):
                with self.assertRaisesRegex(roots.ArchiveLocationError, 'acknowledgment lost') as blocked:
                    self.reserve_compact('allocated-ack')
            attempt, = blocked.exception.attempts
            self.assertEqual(attempt['operation_id'], 'allocated-ack')
            saved = self.read(Path(attempt['path']))['allocation']
            self.assertEqual(saved['phase'], 'allocated')
            self.assertEqual(attempt['review_id'], 'CR-' + saved['run_id'])
            self.assertEqual(list(self.global_root.rglob('prepared.json')), [])
            self.assertEqual(self.reserve_compact('allocated-ack')['review_id'], attempt['review_id'])

    def test_local_git_rejection_reports_pinned_stage_without_rewriting_rules(self):
        ignore = self.local_root.parent / '.gitignore'
        ignore.parent.mkdir()
        rules = b'# Existing repository preferences\n/.gitignore\n'
        ignore.write_bytes(rules)
        with self.default_home():
            prepared = self.reserve_compact('local-git-blocked', self.local_root)
            stage = Path(prepared['staging_dir'])
            cli_scope = record13()['scope']
            selection = self.write('compact-selection.json', {'mode': 'compact', 'reason': 'Bounded review'})
            args = ('--selection-input', selection, '--operation-id', 'local-git-blocked')
            for configured in (False, True):
                with self.subTest(configured=configured):
                    if configured:
                        with patch.dict(os.environ, {'CCR_ARTIFACTS_DIR': str(self.local_root)}):
                            code, error = self.invoke('prepare-compact', cli_scope, *args)
                    else:
                        code, error = self.invoke('prepare-compact', cli_scope, *args)
                    self.assertEqual(code, 1)
                    attempt, = error['archive_attempts']
                    self.assertIn('Git must ignore', attempt['error'])
                    self.assertEqual(attempt['operation_id'], 'local-git-blocked')
                    self.assertEqual(attempt['review_id'], prepared['review_id'])
                    self.assertEqual(attempt['path'], str(stage))
            self.assertEqual(ignore.read_bytes(), rules)
            self.assertEqual(self.read(stage / 'prepared.json'), prepared)
            self.assertEqual(self.reserve_compact('local-git-blocked', self.local_root), prepared)


    def test_invalid_receipt_reports_path_and_operation_without_unverified_id(self):
        operation = 'invalid-receipt'
        scope = record13()['scope']
        selection = self.write('compact-selection.json', {'mode': 'compact', 'reason': 'Bounded review'})
        args = ('--selection-input', selection, '--operation-id', operation)
        with self.default_home():
            prepared = self.reserve_compact(operation)
            stage = Path(prepared['staging_dir'])
            receipt = self.local_root.parent / '.compact-routes' / stage.name / 'root.json'
            original = receipt.read_bytes()
            for invalid in (b'{"allocation": {"run_id": "00000000000000000000"},',
                            b'[' * 2000 + b']' * 2000):
                with self.subTest(size=len(invalid)):
                    receipt.write_bytes(invalid)
                    code, error = self.invoke('prepare-compact', scope, *args)
                    self.assertEqual(code, 1)
                    attempt, = error['archive_attempts']
                    self.assertEqual(attempt['source'], 'compact_coordination')
                    self.assertEqual(attempt['path'], str(receipt))
                    self.assertEqual(attempt['operation_id'], operation)
                    self.assertNotIn('review_id', attempt)
                    self.assertEqual(receipt.read_bytes(), invalid)
                    self.assertEqual(self.read(stage / 'prepared.json'), prepared)
            receipt.write_bytes(original)
            self.assertEqual(self.reserve_compact(operation), prepared)

    def test_inaccessible_publishing_build_reports_original_error_and_build_path(self):
        operation = 'denied-build'
        scope = record13()['scope']
        selection = self.write('compact-selection.json', {'mode': 'compact', 'reason': 'Bounded review'})
        args = ('--selection-input', selection, '--operation-id', operation)
        original_lstat = Path.lstat

        def deny_build(path):
            if path == build:
                raise PermissionError(errno.EACCES, 'harness denied build inspection', str(path))
            return original_lstat(path)

        with self.default_home():
            with patch.object(compact, '_publish_no_replace', side_effect=OSError(errno.EIO, 'rename failed')):
                with self.assertRaises(roots.ArchiveLocationError):
                    self.reserve_compact(operation)
            receipt, = (self.local_root.parent / '.compact-routes').rglob('root.json')
            original = receipt.read_bytes()
            allocation = self.read(receipt)['allocation']
            self.assertEqual(allocation['phase'], 'publishing')
            build, = self.global_root.rglob(allocation['build'])
            saved = self.read(build / 'prepared.json')
            stage = Path(saved['staging_dir'])
            with patch.object(Path, 'lstat', deny_build):
                code, error = self.invoke('prepare-compact', scope, *args)
            self.assertEqual(code, 1)
            attempt, = error['archive_attempts']
            self.assertEqual(attempt['status'], 'recoverable')
            self.assertEqual(attempt['operation_id'], operation)
            self.assertEqual(attempt['review_id'], saved['review_id'])
            self.assertEqual(attempt['path'], str(build))
            self.assertIn('harness denied build inspection', attempt['error'])
            self.assertEqual(receipt.read_bytes(), original)
            self.assertFalse(stage.exists())
            self.assertEqual(self.read(build / 'prepared.json'), saved)
            self.assertEqual(self.reserve_compact(operation), saved)
            self.assertFalse(build.exists())
