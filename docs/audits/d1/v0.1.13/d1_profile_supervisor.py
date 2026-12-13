"""Inactive supervisor for fixed regular and procfs source profiles. No release path.
Future runtime must authenticate interpreter, worker, host and VM and enforce
an independent outer deadline (spawn, uninterruptible I/O and cleanup included).
No cross-profile or cgroupfs fallback. Do not execute/import until separately authorized.
"""
import base64
from dataclasses import dataclass
from hashlib import sha256
import json
import os
from pathlib import Path
import selectors
import subprocess
import time

ENABLED = False
WORKER_SHA256 = '23fd117c3662a88b279122717335d0fcf135b8f323e7699179aa6fcca57b9568'
MAX_OUTPUT = 180000
MAX_FIELD = 65536
MAX_WORKER = 32768
READ_BUDGET_NS = 2_000_000_000  # proposed, not qualified
CLEANUP_BUDGET_NS = 1_000_000_000


@dataclass(frozen=True)
class Result:
    state: str
    code: str
    worker_reaped: bool = False
    structural_rows: tuple = ()  # internal only; never publish raw bytes
    source_authenticated: bool = False
    runtime_authorized: bool = False
    release_authorized: bool = False
    retry_authorized: bool = False


def require(ok):
    if not ok:
        raise ValueError('INVALID_WORKER_EVIDENCE')


def remaining(deadline):
    ns = deadline - time.monotonic_ns()
    if ns <= 0:
        raise TimeoutError('WORKER_DEADLINE')
    return ns / 1e9


def unique_pairs(pairs):
    result = {}
    for key, value in pairs:
        require(key not in result)
        result[key] = value
    return result


def decode_rows(raw, started, deadline):
    require(type(raw) is bytes and 0 < len(raw) <= MAX_OUTPUT)
    obj = json.loads(raw.decode('ascii'), object_pairs_hook=unique_pairs)
    require(type(obj) is dict and set(obj) == {'schema', 'rows'} and
            obj['schema'] == 'D1_OWNED_REGULAR_1')
    rows = obj['rows']
    require(type(rows) is list and len(rows) == 2)
    output = []
    previous = started
    for name, row in zip(('subuid', 'subgid'), rows):
        require(type(row) is dict and set(row) == {'field','identity','fingerprint','start_ns','end_ns','sha256','data'})
        require(row['field'] == name and type(row['data']) is str and len(row['data']) <= 87384)
        data = base64.b64decode(row['data'], validate=True)
        require(len(data) <= MAX_FIELD and sha256(data).hexdigest() == row['sha256'])
        fp = row['fingerprint']
        require(type(fp) is list and len(fp) == 9 and all(type(x) is int and x >= 0 for x in fp))
        require(row['identity'] == fp[:3] and fp[1] > 0 and fp[2] == 0 and fp[5] == len(data))
        require(all(type(row[k]) is int for k in ('start_ns','end_ns')))
        require(previous <= row['start_ns'] <= row['end_ns'] <= deadline)
        previous = row['end_ns']
        output.append((name, tuple(fp), row['start_ns'], row['end_ns'], row['sha256'], data))
    return tuple(output)


def worker_source():
    # Fixed local candidate source, no caller-selected program or argument.
    with (Path(__file__).parent / 'd1_regular_worker.py').open('rb') as f:
        raw = f.read(MAX_WORKER + 1)
    require(0 < len(raw) <= MAX_WORKER and sha256(raw).hexdigest() == WORKER_SHA256)
    return raw.decode('utf-8')


def bounded_output(process, deadline, max_output=MAX_OUTPUT):
    require(max_output in (180000, 550000))
    raw = bytearray()
    require(process.stdout is not None)
    fd = process.stdout.fileno()
    os.set_blocking(fd, False)
    with selectors.DefaultSelector() as selector:
        selector.register(fd, selectors.EVENT_READ)
        while True:
            if not selector.select(remaining(deadline)):
                raise TimeoutError('WORKER_DEADLINE')
            try:
                chunk = os.read(fd, min(8192, max_output + 1 - len(raw)))
            except BlockingIOError:
                continue
            if not chunk:
                break
            raw.extend(chunk)
            require(len(raw) <= max_output)
    require(process.wait(timeout=remaining(deadline)) == 0)
    remaining(deadline)
    return bytes(raw)


def local_deadline(start, parent_deadline=None):
    # Preserve the individual read budget; reserve cleanup inside the shared cap.
    require(type(start) is int and start >= 0)
    require(parent_deadline is None or type(parent_deadline) is int)
    total = start + READ_BUDGET_NS + CLEANUP_BUDGET_NS
    if parent_deadline is not None:
        total = min(total, parent_deadline)
    read = min(start + READ_BUDGET_NS, total - CLEANUP_BUDGET_NS)
    remaining(read)
    return read, total


def stop_worker(process, deadline):
    # A kill request is not proof of termination. No retries or cleanup claims.
    try:
        if process.poll() is None:
            process.kill()
        if process.poll() is not None:
            return True
        # Even after expiry request termination, but do not grant new wait time.
        cap = min(deadline, time.monotonic_ns() + CLEANUP_BUDGET_NS)
        process.wait(timeout=remaining(cap))
        return True
    except (OSError, TimeoutError, subprocess.TimeoutExpired):
        return False


def collect_regular(parent_deadline=None):
    if not ENABLED:
        return Result('BLOCKED', 'INACTIVE')
    process = None
    rows = ()
    code = 'WORKER_INTERNAL_ERROR'
    reaped = False
    try:
        start = time.monotonic_ns()
        deadline, total_deadline = local_deadline(start, parent_deadline)
        source = worker_source()
        remaining(deadline)
        process = subprocess.Popen(['/usr/bin/python3', '-I', '-S', '-B', '-c', source, '--internal-worker'],
                                   cwd='/', env={'PATH':'/usr/bin:/bin','HOME':'/nonexistent','LANG':'C','LC_ALL':'C'},
                                   stdin=subprocess.DEVNULL, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL,
                                   close_fds=True, bufsize=0)
        raw = bounded_output(process, deadline)
        rows = decode_rows(raw, start, deadline)
        remaining(deadline)
        code = 'REGULAR_SUBSET_STRUCTURAL_ONLY'
    except (TimeoutError, subprocess.TimeoutExpired):
        code = 'WORKER_TIMEOUT'
    except OSError:
        code = 'WORKER_OS_ERROR'
    except (ValueError, TypeError, RecursionError, OverflowError):
        code = 'WORKER_INVALID_OR_INCOMPLETE'
    except Exception:
        code = 'WORKER_INTERNAL_ERROR'
    finally:
        if process is not None:
            reaped = stop_worker(process, total_deadline)
            if process.stdout is not None:
                try:
                    process.stdout.close()
                except OSError:
                    code = 'WORKER_PIPE_CLOSE_ERROR'
    if not reaped:
        return Result('BLOCKED', 'WORKER_REAP_UNCONFIRMED' if process is not None else code)
    if time.monotonic_ns() >= total_deadline:
        return Result('BLOCKED', 'WORKER_TIMEOUT', True)
    if code != 'REGULAR_SUBSET_STRUCTURAL_ONLY':
        return Result('BLOCKED', code, True)
    return Result('BLOCKED', code, True, rows)


PROC_WORKER_SHA256 = '2b521123680559db5b405e4f9ead732c552c03af432d4fdecdd1704453b79288'
PROC_MAX_OUTPUT = 550000
PROC_FIELDS = ('status', 'cgroup', 'uid_map', 'gid_map', 'mountinfo')

def proc_source():
    with (Path(__file__).parent / 'd1_proc_worker.py').open('rb') as f:
        raw = f.read(MAX_WORKER + 1)
    require(0 < len(raw) <= MAX_WORKER and sha256(raw).hexdigest() == PROC_WORKER_SHA256)
    return raw.decode('utf-8')

def proc_bytes(value):
    require(type(value) is str and len(value) <= 87384)
    raw = base64.b64decode(value, validate=True)
    require(len(raw) <= MAX_FIELD and base64.b64encode(raw).decode('ascii') == value)
    return raw

def proc_identity(value):
    require(type(value) is list and len(value) == 3 and
            all(type(x) is int and 0 <= x < 2**64 for x in value) and value[1] > 0)
    return tuple(value)

def decode_proc(raw, started, deadline, pid, expected_start):
    # Reuse the proc worker parser, not a second interpretation of /proc/PID/stat.
    from d1_proc_worker import process_identity
    require(type(raw) is bytes and 0 < len(raw) <= PROC_MAX_OUTPUT)
    obj = json.loads(raw.decode('ascii'), object_pairs_hook=unique_pairs)
    require(type(obj) is dict and set(obj) == {'schema','process','directory','stat_before',
            'stat_after','stat_identity','rows','start_ns','end_ns','source_authenticated','runtime_authorized'})
    require(obj['schema'] == 'D1_PROC_SNAPSHOT_1' and obj['source_authenticated'] is False
            and obj['runtime_authorized'] is False)
    require(all(type(obj[k]) is int for k in ('start_ns','end_ns')))
    require(started <= obj['start_ns'] <= obj['end_ns'] <= deadline)
    first, last = proc_bytes(obj['stat_before']), proc_bytes(obj['stat_after'])
    key = process_identity(first)
    require(key == process_identity(last) and key[0] == pid and key[2] == expected_start)
    require(type(obj['process']) is list and len(obj['process']) == 3 and
            all(type(x) is int for x in obj['process']) and tuple(obj['process']) == key)
    directory = proc_identity(obj['directory'])
    stat_id = proc_identity(obj['stat_identity'])
    rows = obj['rows']
    require(type(rows) is list and len(rows) == len(PROC_FIELDS))
    output = []
    identities = {stat_id}
    for name, row in zip(PROC_FIELDS, rows):
        require(type(row) is dict and set(row) == {'field','identity','sha256','data'} and row['field'] == name)
        identity = proc_identity(row['identity'])
        require(identity not in identities and identity[0] == directory[0])
        identities.add(identity)
        data = proc_bytes(row['data'])
        require(type(row['sha256']) is str and sha256(data).hexdigest() == row['sha256'])
        output.append((name, identity, row['sha256'], data))
    require(stat_id[0] == directory[0])
    return (key, directory, stat_id, first, last, tuple(output), obj['start_ns'], obj['end_ns'])

def collect_proc(pid, expected_start, parent_deadline=None):
    if not ENABLED:
        return Result('BLOCKED', 'INACTIVE')
    process = None
    rows = ()
    code = 'WORKER_INTERNAL_ERROR'
    reaped = False
    try:
        require(type(pid) is int and 0 < pid < 2**31 and type(expected_start) is int and 0 < expected_start < 2**64)
        start = time.monotonic_ns()
        deadline, total_deadline = local_deadline(start, parent_deadline)
        source = proc_source()
        remaining(deadline)
        process = subprocess.Popen(['/usr/bin/python3','-I','-S','-B','-c',source,
                                   '--internal-proc-worker',str(pid),str(expected_start)],
                                   cwd='/', env={'PATH':'/usr/bin:/bin','HOME':'/nonexistent','LANG':'C','LC_ALL':'C'},
                                   stdin=subprocess.DEVNULL, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL,
                                   close_fds=True, bufsize=0)
        raw = bounded_output(process, deadline, PROC_MAX_OUTPUT)
        rows = decode_proc(raw, start, deadline, pid, expected_start)
        remaining(deadline)
        code = 'PROC_SUBSET_STRUCTURAL_ONLY'
    except (TimeoutError, subprocess.TimeoutExpired):
        code = 'WORKER_TIMEOUT'
    except OSError:
        code = 'WORKER_OS_ERROR'
    except (ValueError, TypeError, RecursionError, OverflowError):
        code = 'WORKER_INVALID_OR_INCOMPLETE'
    except Exception:
        code = 'WORKER_INTERNAL_ERROR'
    finally:
        if process is not None:
            reaped = stop_worker(process, total_deadline)
            if process.stdout is not None:
                try:
                    process.stdout.close()
                except OSError:
                    code = 'WORKER_PIPE_CLOSE_ERROR'
    if not reaped:
        return Result('BLOCKED', 'WORKER_REAP_UNCONFIRMED' if process is not None else code)
    if time.monotonic_ns() >= total_deadline:
        return Result('BLOCKED', 'WORKER_TIMEOUT', True)
    if code != 'PROC_SUBSET_STRUCTURAL_ONLY':
        return Result('BLOCKED', code, True)
    return Result('BLOCKED', code, True, rows)
