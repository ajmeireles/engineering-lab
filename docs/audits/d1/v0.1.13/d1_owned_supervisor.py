"""Inactive supervisor of one fixed regular-source worker. No release path.
Future runtime must authenticate interpreter, worker, host and VM and enforce
an independent outer deadline (spawn, uninterruptible I/O and cleanup included).
No procfs/cgroupfs fallback. Do not execute/import until separately authorized.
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


def bounded_output(process, deadline):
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
                chunk = os.read(fd, min(8192, MAX_OUTPUT + 1 - len(raw)))
            except BlockingIOError:
                continue
            if not chunk:
                break
            raw.extend(chunk)
            require(len(raw) <= MAX_OUTPUT)
    require(process.wait(timeout=remaining(deadline)) == 0)
    remaining(deadline)
    return bytes(raw)


def stop_worker(process):
    # A kill request is not proof of termination. No retries or cleanup claims.
    try:
        if process.poll() is None:
            process.kill()
        process.wait(timeout=CLEANUP_BUDGET_NS / 1e9)
        return True
    except (OSError, subprocess.TimeoutExpired):
        return False


def collect_regular():
    if not ENABLED:
        return Result('BLOCKED', 'INACTIVE')
    process = None
    rows = ()
    code = 'WORKER_INTERNAL_ERROR'
    reaped = False
    try:
        start = time.monotonic_ns()
        deadline = start + READ_BUDGET_NS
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
            reaped = stop_worker(process)
            if process.stdout is not None:
                try:
                    process.stdout.close()
                except OSError:
                    code = 'WORKER_PIPE_CLOSE_ERROR'
    if not reaped:
        return Result('BLOCKED', 'WORKER_REAP_UNCONFIRMED' if process is not None else code)
    if code != 'REGULAR_SUBSET_STRUCTURAL_ONLY':
        return Result('BLOCKED', code, True)
    return Result('BLOCKED', code, True, rows)
