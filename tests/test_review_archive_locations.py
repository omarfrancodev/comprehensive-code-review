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

    def reserve_compact(self, operation, output_root=None):
        scope = record13()['scope']
        inputs = {'scope': scope, 'sources': {}, 'source_set_complete': True}
        return compact.prepare_compact(output_root, repository_identity(self.repo), scope, None,
            inputs, {'mode': 'compact', 'reason': 'Bounded review'}, operation,
            profile_input=selection_input('focused', 'explicit'), skill_version='3.10.0', harness='codex',
            repo=self.repo)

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
                    initial = self.reserve_compact(operation, initial_root)
                    self.assertEqual(Path(initial['run_dir']).parents[2], self.global_root)
                    with patch.object(Path, 'lstat', inaccessible):
                        with self.assertRaisesRegex(PermissionError, 'denied reservation reads'):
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
