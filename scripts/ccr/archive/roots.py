"""Verify the writable archive destination before reserving a new review."""
from contextlib import contextmanager
import errno
import os
from pathlib import Path
import re
import stat
import tempfile

from ccr.archive.reader import (
    check_output_root, local_output_root, preferred_output_path, select_output_root, uses_default_root,
)
from ccr.execution.locks import run_locks
from ccr.shared.encoding import archive_bytes
from ccr.shared.git import git
from ccr.shared.json_io import atomic_write, read_json
from ccr.shared.paths import contains, safe_path


UNAVAILABLE = {errno.EACCES, errno.EPERM, errno.EROFS, errno.ENOSPC,
               errno.ENOENT, errno.ENOTDIR, errno.EEXIST, errno.ENAMETOOLONG, errno.EIO}
if hasattr(errno, 'EDQUOT'):
    UNAVAILABLE.add(errno.EDQUOT)


class ArchiveLocationError(OSError):
    def __init__(self, attempts):
        self.attempts = attempts
        super().__init__('Cannot prepare the archive. ' + ' | '.join(
            f"{item['source']} ({item['path']}): {item['error']}" for item in attempts))


def _probe_writes(directory):
    directory.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(dir=safe_path(directory), prefix='.write-probe-') as scratch:
        with tempfile.NamedTemporaryFile(dir=scratch, prefix='.write-probe-') as probe:
            probe.write(b'ccr archive write check\n')
            probe.flush()
            os.fsync(probe.fileno())


def _git_ignores_directory(checkout, directory):
    pattern = directory.relative_to(checkout).as_posix() + '/'
    return git(checkout, 'check-ignore', '-q', '--', pattern, optional=True) is not None


def _install_ignore(ignore, contents):
    ignore = safe_path(ignore)
    if ignore.exists():
        return
    ignore.parent.mkdir(parents=True, exist_ok=True)
    pending = None
    try:
        with tempfile.NamedTemporaryFile(dir=ignore.parent, prefix='.ignore-', delete=False) as stream:
            pending = Path(stream.name)
            stream.write(contents)
        try:
            if os.name == 'nt':
                pending.rename(ignore)  # Windows refuses an existing target.
            else:
                os.link(pending, ignore)
        except FileExistsError:
            pass  # A concurrent preparation may have installed the same rule.
    finally:
        if pending is not None:
            pending.unlink(missing_ok=True)


def _ignore_local_archive(root):
    container = safe_path(root.parent)
    checkout = container.parent
    if git(checkout, 'ls-files', '--cached', '--', container.name + '/'):
        raise ValueError('local archive directory contains tracked files: ' + str(container))
    if not _git_ignores_directory(checkout, root):
        _install_ignore(container / '.gitignore', b'/.gitignore\n/reviews/\n/.compact-routes/\n')
        if not _git_ignores_directory(checkout, root):
            raise ValueError('Git must ignore the local archive directory: ' + str(root))


def _ignore_coordination_directory(checkout, operation_dir):
    if not _git_ignores_directory(checkout, operation_dir.parent):
        # An existing rule may cover reviews only. Keep it and ignore the
        # contents of the helper-owned coordination directory independently.
        _install_ignore(operation_dir.parent / '.gitignore', b'*\n')
        lock_dir = operation_dir.parent / '.review-locks'
        if not all(_git_ignores_directory(checkout, path) for path in (operation_dir, lock_dir)):
            raise ValueError('Git must ignore compact coordination files: ' + str(operation_dir.parent))


def _has_reservation(root, group, name):
    try:
        safe_path(root / group / name).lstat()
    except (FileNotFoundError, NotADirectoryError):
        return False
    return True


def select_writable_root(repo, output_root, group, *, temporary_paths=()):
    """Probe the preferred root and, for automatic writes, the local fallback."""
    automatic = uses_default_root(output_root)
    source = 'default' if automatic else 'explicit' if output_root is not None else 'CCR_ARTIFACTS_DIR'
    attempts = []
    preferred = '~/.comprehensive-code-review/reviews'
    primary = None
    try:
        preferred = preferred_output_path(output_root)
        primary = check_output_root(repo, preferred, explicit=output_root is not None)
    except RuntimeError as exc:
        if not automatic:
            raise
        attempts.append({'source': source, 'path': str(preferred), 'error': str(exc)})
    except OSError as exc:
        attempts.append({'source': source, 'path': str(preferred), 'error': str(exc)})
        if not automatic or exc.errno not in UNAVAILABLE:
            raise ArchiveLocationError(attempts) from exc

    def check_resources(root):
        for raw in temporary_paths:
            path = safe_path(raw)
            if contains(root, path) or contains(path, root):
                raise ValueError('user checkout and retained archive cannot be temporary resources')

    if primary is not None:
        check_resources(primary)
        try:
            _probe_writes(safe_path(primary / group))
            return primary
        except OSError as exc:
            attempts.append({'source': source, 'path': str(primary), 'error': str(exc)})
            if not automatic:
                raise ArchiveLocationError(attempts) from exc

    path = None
    try:
        path = local_output_root(repo)
        if path is None:
            raise ValueError('a persistent main checkout is required for a local archive')
        root = safe_path(path)
        check_resources(root)
        _ignore_local_archive(root)
        _probe_writes(safe_path(root / group))
        return root
    except (OSError, ValueError) as exc:
        attempts.append({'source': 'local', 'path': str(path or repo), 'error': str(exc)})
        raise ArchiveLocationError(attempts) from exc


def _compact_location_error(source, path, operation_id, error, allocation=None):
    attempt = {'source': source, 'path': str(path), 'operation_id': operation_id, 'error': str(error)}
    if allocation is not None:
        attempt['review_id'] = 'CR-' + allocation['run_id']
    return ArchiveLocationError([attempt])


def compact_reservation_unavailable(stage, operation_id, allocation, error):
    unavailable = _compact_location_error('pinned_reservation', stage, operation_id, error, allocation)
    unavailable.attempts[0]['status'] = 'recoverable'
    return unavailable


def compact_publication_error(stage, operation_id, allocation, error):
    return _compact_location_error('compact_publication', stage, operation_id, error, allocation)


def save_compact_route(receipt, operation_id, stage, root, allocation, *, existing_allocation):
    if receipt is None:
        return
    snapshot = {'schema_version': 4, 'reservation': stage,
                'archive_root': str(root), 'allocation': allocation}
    try:
        atomic_write(receipt, archive_bytes(snapshot))
    except OSError as exc:
        if existing_allocation is None:
            # Replacement may have succeeded before staging cleanup failed.
            try:
                recorded = _read_compact_route(receipt, stage)
            except (OSError, ValueError):
                recorded = None
            if recorded == snapshot:
                existing_allocation = allocation
        raise _compact_location_error('compact_coordination', receipt, operation_id, exc,
                                      existing_allocation) from exc


def _read_compact_route(receipt, reservation):
    try:
        receipt = safe_path(receipt)
        if not stat.S_ISREG(receipt.lstat().st_mode):
            raise ValueError('compact archive routing receipt must be a regular file: ' + str(receipt))
        pin = read_json(receipt, max_bytes=64 * 1024)
    except (FileNotFoundError, NotADirectoryError):
        return None
    except RecursionError as exc:
        raise ValueError('compact archive routing receipt exceeds the JSON nesting limit') from exc
    if (not isinstance(pin, dict) or pin.get('reservation') != reservation
            or not isinstance(pin.get('archive_root'), str)):
        raise ValueError('compact archive routing receipt is invalid: ' + str(receipt))
    fields = {'schema_version', 'reservation', 'archive_root'}
    version = pin.get('schema_version')
    if version == 1 and set(pin) == fields:
        return pin
    if version in (2, 3, 4) and set(pin) == fields | {'allocation'}:
        allocation = pin['allocation']
        identity_fields = {'run_id', 'created_at', 'prepared_sha256'}
        state_fields = {'published'} if version == 2 else {'phase', 'build'}
        if (isinstance(allocation, dict) and set(allocation) == identity_fields | state_fields
                and isinstance(allocation['created_at'], str)
                and re.fullmatch(r'[0-9a-f]{20}', str(allocation['run_id']))
                and re.fullmatch(r'[0-9a-f]{64}', str(allocation['prepared_sha256']))):
            if version == 2 and type(allocation['published']) is bool:
                # The old pending bit never proved whether rename had started.
                pin['allocation'] = {key: allocation[key] for key in identity_fields}
                pin['allocation'].update(
                    phase='published' if allocation['published'] else 'unknown', build=None)
                return pin
            if version in (3, 4) and _valid_compact_phase(allocation, version):
                return pin
    raise ValueError('compact archive routing receipt is invalid: ' + str(receipt))


def _valid_compact_phase(allocation, version):
    phase, build = allocation['phase'], allocation['build']
    if phase == 'publishing' or (phase == 'allocated' and version == 4):
        return isinstance(build, str) and bool(re.fullmatch(r'[.]compact-build-[0-9a-f]{16}-[0-9a-f]{16}', build))
    return phase in ('allocated', 'published') and build is None


def _compact_route_pin(receipt, previous_receipt, reservation, operation_id):
    for path in (receipt, previous_receipt):
        try:
            pin = _read_compact_route(path, reservation)
        except (OSError, ValueError) as exc:
            raise _compact_location_error('compact_coordination', path, operation_id, exc) from exc
        if pin is not None:
            return pin
    return None


def _overlaps_coordination(root, coordination):
    return contains(root, coordination) or contains(coordination, root)


def _reject_overlapping_archive(root, group, reservation, operation_id, pin):
    reason = 'the archive root overlaps the checkout coordination directory'
    if pin:
        original_stage = Path(pin['archive_root']) / group / reservation
        raise compact_reservation_unavailable(original_stage, operation_id, pin.get('allocation'), reason)
    raise _compact_location_error('archive_root', root, operation_id, reason)


@contextmanager
def compact_output_route(repo, output_root, group, reservation, operation_id):
    """Use the same checkout-local receipt for every selector of a compact operation."""
    if repo is None:
        yield safe_path(output_root), None, None
        return

    automatic = uses_default_root(output_root)
    local = local_output_root(repo)
    if local is None:
        yield _explicit_compact_root(repo, output_root, group, reservation), None, None
        return

    # The receipt must outlive loss of either archive root, including local reviews/.
    receipt = local.parent / '.compact-routes' / reservation / 'root.json'
    previous_receipt = local / '.compact-routes' / reservation / 'root.json'
    try:
        coordination = safe_path(receipt.parent.parent)
    except OSError as exc:
        raise _compact_location_error('compact_coordination', receipt, operation_id, exc) from exc
    if not automatic:
        try:
            selected = safe_path(preferred_output_path(output_root))
        except (OSError, ValueError):
            selected = None  # Report selection failures with the receipt context below.
        if selected is not None and _overlaps_coordination(selected, coordination):
            pin = _compact_route_pin(receipt, previous_receipt, reservation, operation_id)
            _reject_overlapping_archive(selected, group, reservation, operation_id, pin)
    try:
        operation_dir = safe_path(receipt.parent)
        checkout = local.parent.parent
        if git(checkout, 'ls-files', '--cached', '--',
               operation_dir.parent.relative_to(checkout).as_posix() + '/'):
            raise ValueError('compact coordination directory contains tracked files: ' + str(operation_dir.parent))
        _ignore_coordination_directory(checkout, operation_dir)
        operation_dir.mkdir(parents=True, exist_ok=True)
    except OSError as exc:
        raise _compact_location_error('compact_coordination', receipt, operation_id, exc) from exc

    with run_locks([operation_dir]):
        pin = _compact_route_pin(receipt, previous_receipt, reservation, operation_id)
        configured_local_retry = False
        if pin is None:
            root = (_unreserved_compact_root(repo, group, reservation, local) if automatic
                    else _explicit_compact_root(repo, output_root, group, reservation))
        else:
            root = Path(pin['archive_root'])
            if not automatic or root != local:
                try:
                    if root == local and output_root is None:
                        configured_local_retry = safe_path(preferred_output_path(output_root)) == root
                    selected = root if configured_local_retry else select_output_root(repo, output_root)
                except (OSError, ValueError) as exc:
                    raise compact_reservation_unavailable(root / group / reservation, operation_id,
                                                          pin.get('allocation'), exc) from exc
                if root != selected:
                    raise compact_reservation_unavailable(root / group / reservation, operation_id,
                                                          pin.get('allocation'), 'archive root changed')
        if _overlaps_coordination(root, coordination):
            _reject_overlapping_archive(root, group, reservation, operation_id, pin)
        if root == local and (automatic or configured_local_retry):
            try:
                _ignore_local_archive(safe_path(local))
            except (OSError, ValueError) as exc:
                if pin:
                    raise compact_reservation_unavailable(root / group / reservation, operation_id,
                                                          pin.get('allocation'), exc) from exc
                raise
        yield root, receipt, pin


def _explicit_compact_root(repo, output_root, group, reservation):
    primary = select_output_root(repo, output_root)
    return (primary if _has_reservation(primary, group, reservation)
            else select_writable_root(repo, output_root, group))


def _unreserved_compact_root(repo, group, reservation, local):
    # A legacy reservation can predate the receipt. A non-directory prefix
    # cannot hold a reservation. Other read failures leave its state unknown.
    try:
        primary = select_output_root(repo)
    except NotADirectoryError:
        primary = None
    matches = [root for root in (primary, local) if root is not None and _has_reservation(root, group, reservation)]
    if len(matches) > 1:
        raise ValueError('compact operation has existing reservations in both archive roots')
    return matches[0] if matches else select_writable_root(repo, None, group)
