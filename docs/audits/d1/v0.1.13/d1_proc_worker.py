"""Inactive, read-only procfs snapshot candidate. Never establishes authority.
Only fixed process files, no caller-selected path or namespace entry.
Do not execute/import without separate authorization.
"""
import base64
import hashlib
import json
import os
import select
import stat
import sys
import time

ENABLED = False
MAX_FIELD = 65536
MAX_OUTPUT = 550000
FIELDS = ('stat', 'status', 'cgroup', 'uid_map', 'gid_map', 'mountinfo')


def require(ok):
    if not ok:
        raise ValueError('PROC_CAPTURE_BLOCKED')


def identity(s):
    return (s.st_dev, s.st_ino, s.st_uid)


def read_virtual(directory, field):
    # Sequential bounded read on a new owned descriptor; no pread fallback.
    # EOF is a candidate per-source criterion, not proof of an atomic snapshot.
    require(field in FIELDS)
    fd = os.open(field, os.O_RDONLY | os.O_NOFOLLOW | os.O_CLOEXEC | os.O_NONBLOCK,
                 dir_fd=directory)
    try:
        before = os.fstat(fd)
        require(stat.S_ISREG(before.st_mode))
        require(identity(os.stat(field, dir_fd=directory, follow_symlinks=False)) == identity(before))
        raw = bytearray()
        while len(raw) <= MAX_FIELD:
            part = os.read(fd, min(8192, MAX_FIELD + 1 - len(raw)))
            if not part:
                break
            raw.extend(part)
        require(len(raw) <= MAX_FIELD)
        require(identity(os.fstat(fd)) == identity(before))
        require(identity(os.stat(field, dir_fd=directory, follow_symlinks=False)) == identity(before))
        return bytes(raw), identity(before)
    finally:
        os.close(fd)


def process_identity(raw):
    # /proc/PID/stat: comm can contain spaces and parentheses.
    text = raw.decode('ascii', 'strict').rstrip('\n')
    prefix, sep, suffix = text.rpartition(') ')
    require(sep and ' (' in prefix)
    pid_text, _, _comm = prefix.partition(' (')
    fields = suffix.split()
    require(pid_text.isdecimal() and len(fields) >= 20)
    require(fields[1].isdecimal() and fields[19].isdecimal())
    return int(pid_text), int(fields[1]), int(fields[19])


def capture(pid, expected_start):
    require(ENABLED and sys.platform == 'linux' and os.getuid() == os.geteuid() != 0)
    require(type(pid) is int and 0 < pid < 2**31 and type(expected_start) is int and expected_start > 0)
    started = time.monotonic_ns()
    # pidfd is a lifetime observation only; it does not prove a held barrier.
    # No signal, namespace entry, migration or process creation here.
    pfd = os.pidfd_open(pid, 0)
    try:
        poll = select.poll()
        poll.register(pfd, select.POLLIN | select.POLLHUP | select.POLLERR)
        require(not poll.poll(0))
        flags = os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW | os.O_CLOEXEC
        proc = os.open('/proc', flags)
        try:
            directory = os.open(str(pid), flags, dir_fd=proc)
            try:
                before = identity(os.fstat(directory))
                require(identity(os.stat(str(pid), dir_fd=proc, follow_symlinks=False)) == before)
                first, first_id = read_virtual(directory, 'stat')
                key = process_identity(first)
                require(key[0] == pid and key[2] == expected_start)
                rows = []
                for name in FIELDS[1:]:
                    raw, obj = read_virtual(directory, name)
                    rows.append({'field': name, 'identity': list(obj), 'sha256': hashlib.sha256(raw).hexdigest(),
                                 'data': base64.b64encode(raw).decode('ascii')})
                last, last_id = read_virtual(directory, 'stat')
                require(process_identity(last) == key and first_id == last_id)
                require(identity(os.fstat(directory)) == before and not poll.poll(0))
                require(identity(os.stat(str(pid), dir_fd=proc, follow_symlinks=False)) == before)
                return {'schema':'D1_PROC_SNAPSHOT_1', 'process':list(key), 'directory':list(before),
                        'stat_before':base64.b64encode(first).decode('ascii'),
                        'stat_after':base64.b64encode(last).decode('ascii'),
                        'stat_identity':list(first_id), 'rows':rows,
                        'start_ns':started, 'end_ns':time.monotonic_ns(),
                        'source_authenticated':False, 'runtime_authorized':False}
            finally:
                os.close(directory)
        finally:
            os.close(proc)
    finally:
        os.close(pfd)


def main():
    if not ENABLED or len(sys.argv) != 4 or sys.argv[:2] != ['-c', '--internal-proc-worker']:
        return 2
    try:
        require(stat.S_ISFIFO(os.fstat(1).st_mode))
        require(all(s.isascii() and s.isdecimal() and len(s)<=20 for s in sys.argv[2:]))
        payload = capture(int(sys.argv[2]), int(sys.argv[3]))
        raw = json.dumps(payload, ensure_ascii=True, separators=(',', ':')).encode('ascii')
        require(len(raw)<=MAX_OUTPUT)
        sys.stdout.buffer.write(raw)
        sys.stdout.buffer.flush()
        return 0
    except Exception:
        return 2


if __name__ == '__main__':
    sys.exit(main())
