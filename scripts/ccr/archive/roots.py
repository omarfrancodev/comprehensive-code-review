"""Verify the writable archive destination before reserving a new review."""
import errno
import os
from pathlib import Path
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


def _ignore_local_archive(root):
    container = safe_path(root.parent)
    checkout = container.parent
    if git(checkout, 'ls-files', '--cached', '--', container.name + '/'):
        raise ValueError('local archive directory contains tracked files: ' + str(container))
    archive_path = root.relative_to(checkout).as_posix() + '/'
    check_ignore = ('check-ignore', '-q', '--', archive_path)
    if git(checkout, *check_ignore, optional=True) is not None:
        return
    ignore = safe_path(container / '.gitignore')
    if not ignore.exists():
        container.mkdir(parents=True, exist_ok=True)
        pending = None
        try:
            with tempfile.NamedTemporaryFile(dir=container, prefix='.ignore-', delete=False) as stream:
                pending = Path(stream.name)
                stream.write(b'*\n')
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
    if git(checkout, *check_ignore, optional=True) is None:
        raise ValueError('Git must ignore the local archive directory: ' + str(root))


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


def compact_output_root(repo, output_root, group, reservation):
    """Arbitrate the root of one automatic compact operation before it reserves a run."""
    local = local_output_root(repo) if uses_default_root(output_root) else None
    if local is None:
        primary = select_output_root(repo, output_root)
        if _has_reservation(primary, group, reservation):
            return primary
        return select_writable_root(repo, output_root, group)

    local = safe_path(local)
    _ignore_local_archive(local)
    operation_dir = safe_path(local / '.compact-routes' / reservation)
    operation_dir.mkdir(parents=True, exist_ok=True)
    receipt = operation_dir / 'root.json'
    with run_locks([operation_dir]):
        try:
            if not stat.S_ISREG(receipt.lstat().st_mode):
                raise ValueError('compact archive routing receipt must be a regular file: ' + str(receipt))
            pin = read_json(receipt, max_bytes=64 * 1024)
        except FileNotFoundError:
            # A legacy reservation can precede the routing receipt. Both roots
            # must be inspectable before treating the reservation as absent.
            return _pin_compact_root(repo, group, reservation, local, receipt)
        fields = {'schema_version', 'reservation', 'archive_root'}
        if (not isinstance(pin, dict) or set(pin) != fields or pin['schema_version'] != 1
                or pin['reservation'] != reservation or not isinstance(pin['archive_root'], str)):
            raise ValueError('compact archive routing receipt is invalid: ' + str(receipt))
        pinned = Path(pin['archive_root'])
        if pinned == local:
            return local
        primary = select_output_root(repo)
        if pinned != primary:
            raise ValueError('compact operation belongs to a different archive root: ' + str(pinned))
        return primary


def _pin_compact_root(repo, group, reservation, local, receipt):
    primary = select_output_root(repo)
    matches = [root for root in (primary, local) if _has_reservation(root, group, reservation)]
    if len(matches) > 1:
        raise ValueError('compact operation has existing reservations in both archive roots')
    root = matches[0] if matches else select_writable_root(repo, None, group)
    atomic_write(receipt, archive_bytes({'schema_version': 1, 'reservation': reservation,
                                         'archive_root': str(root)}))
    return root
