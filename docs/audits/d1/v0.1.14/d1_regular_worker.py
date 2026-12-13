"""Inactive dedicated worker for fixed regular host identity files only.
Not a procfs/cgroupfs reader. No operational authority. Do not execute/import.
"""
import base64
import hashlib
import json
import os
import stat
import sys
import time

ENABLED = False
MAX_FIELD = 65536
NAMES = ('subuid', 'subgid')


def require(ok):
    if not ok:
        raise ValueError('OWNED_SOURCE_BLOCKED')


def fingerprint(s):
    return (s.st_dev, s.st_ino, s.st_uid, s.st_gid, s.st_mode,
            s.st_size, s.st_mtime_ns, s.st_ctime_ns, s.st_nlink)


def trusted_dir(s):
    require(stat.S_ISDIR(s.st_mode) and s.st_uid == 0 and not s.st_mode & 0o022)


def read_file(directory, name):
    require(name in NAMES)
    started = time.monotonic_ns()
    fd = os.open(name, os.O_RDONLY | os.O_NOFOLLOW | os.O_CLOEXEC | os.O_NONBLOCK,
                 dir_fd=directory)
    try:
        before = os.fstat(fd)
        require(stat.S_ISREG(before.st_mode) and before.st_uid == 0 and
                not before.st_mode & 0o022 and before.st_nlink == 1 and
                0 <= before.st_size <= MAX_FIELD)
        require(fingerprint(os.stat(name, dir_fd=directory, follow_symlinks=False)) == fingerprint(before))
        data = bytearray()
        while len(data) <= MAX_FIELD:
            part = os.read(fd, min(8192, MAX_FIELD + 1 - len(data)))
            if not part:
                break
            data.extend(part)
        require(len(data) <= MAX_FIELD and len(data) == before.st_size)
        require(os.read(fd, 1) == b'')
        require(fingerprint(os.fstat(fd)) == fingerprint(before))
        require(fingerprint(os.stat(name, dir_fd=directory, follow_symlinks=False)) == fingerprint(before))
        return {'field': name, 'identity': [before.st_dev, before.st_ino, before.st_uid],
                'fingerprint': list(fingerprint(before)), 'start_ns': started,
                'end_ns': time.monotonic_ns(), 'sha256': hashlib.sha256(data).hexdigest(),
                'data': base64.b64encode(data).decode('ascii')}
    finally:
        os.close(fd)


def collect():
    require(ENABLED and sys.platform == 'linux' and os.getuid() == os.geteuid() != 0)
    flags = os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW | os.O_CLOEXEC
    root = os.open('/', flags)
    try:
        trusted_dir(os.fstat(root))
        directory = os.open('etc', flags, dir_fd=root)
        try:
            before = os.fstat(directory)
            trusted_dir(before)
            require(fingerprint(os.stat('etc', dir_fd=root, follow_symlinks=False)) == fingerprint(before))
            rows = [read_file(directory, name) for name in NAMES]
            require(fingerprint(os.fstat(directory)) == fingerprint(before))
            require(fingerprint(os.stat('etc', dir_fd=root, follow_symlinks=False)) == fingerprint(before))
            return rows
        finally:
            os.close(directory)
    finally:
        os.close(root)


def main():
    # Direct use is disabled; stdout is an internal bounded pipe, never a log.
    if not ENABLED or sys.argv != ['-c', '--internal-worker']:
        return 2
    try:
        require(stat.S_ISFIFO(os.fstat(1).st_mode))
        rows = collect()
        raw = json.dumps({'schema': 'D1_OWNED_REGULAR_1', 'rows': rows},
                         ensure_ascii=True, separators=(',', ':')).encode('ascii')
        require(len(raw) <= 180000)
        sys.stdout.buffer.write(raw)
        sys.stdout.buffer.flush()
        return 0
    except Exception:
        return 2


if __name__ == '__main__':
    sys.exit(main())
