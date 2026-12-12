"""Verify the writable archive destination before reserving a new review."""
import errno
import os
from pathlib import Path
import tempfile

from ccr.archive.reader import check_output_root, local_output_root, preferred_output_path, uses_default_root
from ccr.shared.git import git
from ccr.shared.json_io import read_bounded
from ccr.shared.paths import contains, safe_path


UNAVAILABLE = {errno.EACCES, errno.EPERM, errno.EROFS, errno.ENOSPC,
               errno.ENOENT, errno.ENOTDIR, errno.EEXIST, errno.ENAMETOOLONG}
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
    if git(container.parent, 'ls-files', '--cached', '--', container.name + '/'):
        raise ValueError('local archive directory contains tracked files: ' + str(container))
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
    if read_bounded(ignore, 3) not in (b'*\n', b'*\r\n'):
        raise ValueError('local archive requires an archive-wide ignore rule: ' + str(ignore))


def _has_reservation(root, group, name):
    try:
        safe_path(root / group / name).lstat()
    except FileNotFoundError:
        return False
    return True


def select_writable_root(repo, output_root, group, *, reservation=None, temporary_paths=()):
    """Pin a fresh writable root or replay an existing compact reservation in place."""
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

    # A visible compact reservation wins over a root that has become writable again.
    if reservation is not None:
        matches = []
        if primary is not None:
            try:
                if _has_reservation(primary, group, reservation):
                    matches.append(primary)
            except OSError as exc:
                if not automatic or exc.errno not in UNAVAILABLE:
                    raise
        if automatic:
            try:
                local = local_output_root(repo)
                if local is not None and _has_reservation(local, group, reservation):
                    matches.append(local)
            except (OSError, ValueError):
                pass  # Unavailable local lookup does not block the primary.
        if len(matches) > 1:
            raise ValueError('compact operation has reservations in both archive roots. Choose its exact root')
        if matches:
            check_resources(matches[0])
            return matches[0]

    if primary is not None:
        try:
            check_resources(primary)
            _probe_writes(safe_path(primary / group))
            return primary
        except OSError as exc:
            attempts.append({'source': source, 'path': str(primary), 'error': str(exc)})
            if not automatic or exc.errno not in UNAVAILABLE:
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
