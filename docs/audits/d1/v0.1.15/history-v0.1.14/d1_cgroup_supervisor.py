"""Inactive cgroup/manager acquisition adapter; reuse existing bounded supervisor.
No host mutation or automatic authority. Manager executable pin is deliberately
unset until a separately qualified target manifest exists. Do not execute/import.
"""
from hashlib import sha256
import json
import os
from pathlib import Path
import re
import stat
import subprocess
import time
from d1_profile_supervisor import (Result, bounded_output, stop_worker, remaining,
    unique_pairs, proc_bytes, proc_identity, READ_BUDGET_NS, MAX_WORKER, require, local_deadline, CLEANUP_BUDGET_NS)
from d1_native_evidence import own_path, mount_ok, parse_properties, PROPS, kernel_nnp, pid_set, limits_ok, controller_set, REQUIRED
from d1_proc_worker import process_identity
from d1_held_evidence import inspect_manager_absence
from d1_cgroup_profile import PARENT_FIELDS, CHILD_FIELDS
from dataclasses import dataclass

ENABLED = False
WORKER_SHA256 = 'ddad7b4515edc9270c295f0554eba4efba9c399f71062d3dea89f7dd6aa3a459'
SYSTEMCTL_SHA256 = None  # intentionally unqualified; no caller-provided override
MAX_EXECUTABLE = 16777216
MAX_OUTPUT = 550000
MAX_MANAGER = 8192
MAX_CGROUP_FIELD = 8192
UNIT_RE = r'mllm-delegation-[0-9a-f]{16}\.service'
PHASES = ('before','empty','held','after')
ABSENCE_PROPS = ('Id','LoadState','ActiveState','MainPID','ControlGroup')
ENV = {'PATH':'/usr/bin:/bin','HOME':'/nonexistent','LANG':'C','LC_ALL':'C'}


@dataclass(frozen=True)
class CgroupSnapshot:
    path: str
    process_key: tuple
    process_directory: tuple
    mount_namespace: tuple
    mount_identity: tuple
    parent_identity: tuple
    parent_path_identity: tuple
    supervisor_identity: tuple
    child_identity: tuple | None
    child_path_identity: tuple | None
    subdirs: tuple
    marker: str
    proc_before: tuple
    proc_after: tuple
    parent_rows: tuple
    supervisor_row: tuple
    child_rows: tuple
    start_ns: int
    end_ns: int
    phase: str
    unit: str


def worker_source():
    with (Path(__file__).parent/'d1_cgroup_worker.py').open('rb') as f:
        raw=f.read(MAX_WORKER+1)
    require(0<len(raw)<=MAX_WORKER and sha256(raw).hexdigest()==WORKER_SHA256)
    return raw.decode('utf-8')


def binary_fingerprint(s):
    return (s.st_dev,s.st_ino,s.st_uid,s.st_gid,s.st_mode,s.st_size,s.st_ctime_ns,s.st_mtime_ns)


def systemctl_pin():
    # This gate is blocked in this candidate. Pinning bytes is not execution
    # provenance: mount/loader/path replacement must still be qualified.
    require(type(SYSTEMCTL_SHA256) is str and re.fullmatch(r'[0-9a-f]{64}',SYSTEMCTL_SHA256))
    path='/usr/bin/systemctl'
    fd=os.open(path,os.O_RDONLY|os.O_NOFOLLOW|os.O_CLOEXEC|os.O_NONBLOCK)
    try:
        first=os.fstat(fd)
        require(stat.S_ISREG(first.st_mode) and first.st_uid==0 and not first.st_mode&0o022 and 0<first.st_size<=MAX_EXECUTABLE)
        with os.fdopen(os.dup(fd),'rb') as f:
            raw=f.read(MAX_EXECUTABLE+1)
        require(len(raw)==first.st_size and sha256(raw).hexdigest()==SYSTEMCTL_SHA256)
        require(binary_fingerprint(os.fstat(fd))==binary_fingerprint(first)==binary_fingerprint(os.lstat(path)))
        return binary_fingerprint(first)
    finally:
        os.close(fd)


def bus_identity():
    uid=os.geteuid(); require(uid!=0 and os.getuid()==uid)
    directory=Path('/run/user')/str(uid); bus=directory/'bus'
    parent=directory.lstat(); sock=bus.lstat()
    require(stat.S_ISDIR(parent.st_mode) and parent.st_uid==uid and not parent.st_mode&0o022)
    require(stat.S_ISSOCK(sock.st_mode) and sock.st_uid==uid)
    # Root and socket identity observations are not peer authentication.
    return str(directory),str(bus),(parent.st_dev,parent.st_ino,parent.st_uid,sock.st_dev,sock.st_ino,sock.st_uid)


def run_fixed(kind,unit,pid,phase,deadline,total_deadline):
    """Only the enumerated worker/query commands; no generic command input."""
    require(ENABLED and re.fullmatch(UNIT_RE,unit))
    require(type(deadline) is int and type(total_deadline) is int and deadline <= total_deadline - CLEANUP_BUDGET_NS)
    remaining(deadline)
    manager=kind in ('manager_active','manager_absence')
    if kind=='cgroup':
        require(type(pid) is int and 0<pid<2**31 and phase in PHASES)
        argv=['/usr/bin/python3','-I','-S','-B','-c',worker_source(),'--internal-cgroup-worker',str(pid),unit,phase]
        env=dict(ENV)
    elif manager:
        fp=systemctl_pin(); directory,bus,bus_id=bus_identity()
        props=PROPS if kind=='manager_active' else ABSENCE_PROPS
        argv=['/usr/bin/systemctl','--user','--no-pager','show',*[f'--property={x}' for x in props],'--',unit]
        env=dict(ENV,XDG_RUNTIME_DIR=directory,DBUS_SESSION_BUS_ADDRESS='unix:path='+bus)
    else:
        raise ValueError('UNKNOWN_FIXED_PROFILE')
    remaining(deadline)
    process=None
    try:
        process=subprocess.Popen(argv,cwd='/',env=env,stdin=subprocess.DEVNULL,stdout=subprocess.PIPE,
                                 stderr=subprocess.STDOUT,close_fds=True,bufsize=0)
        raw=bounded_output(process,deadline,MAX_OUTPUT if not manager else 180000)
        if manager:
            require(0<len(raw)<=MAX_MANAGER and bus_identity()==(directory,bus,bus_id))
            require(binary_fingerprint(os.lstat('/usr/bin/systemctl'))==fp)
        remaining(deadline)
        return raw
    finally:
        if process is not None:
            reaped=stop_worker(process,total_deadline)
            if process.stdout is not None:
                process.stdout.close()
            if not reaped:
                raise RuntimeError('WORKER_REAP_UNCONFIRMED')
            remaining(total_deadline)


def decode_rows(rows,names,maximum,device):
    require(type(rows) is list and len(rows)==len(names))
    output=[]; identities=set()
    for row,name in zip(rows,names):
        require(type(row) is dict and set(row)=={'field','identity','sha256','data'} and row['field']==name)
        ident=proc_identity(row['identity']); data=proc_bytes(row['data'])
        require(ident[0]==device and ident not in identities and len(data)<=(maximum if type(maximum) is int else maximum[name]))
        require(type(row['sha256']) is str and sha256(data).hexdigest()==row['sha256'])
        identities.add(ident); output.append((name,ident,row['sha256'],data))
    return tuple(output)


def decode_cgroup(data,pid,expected_start,unit,phase,started,deadline):
    require(type(data) is bytes and 0<len(data)<=MAX_OUTPUT)
    obj=json.loads(data.decode('ascii'),object_pairs_hook=unique_pairs)
    keys={'schema','pid','unit','phase','start_ns','end_ns','process_identity','mount_namespace','mount_identity',
          'parent_identity','parent_path_identity','supervisor_identity','child_identity','child_path_identity','subdirs','marker','access','proc_before','proc_after',
          'parent_rows','supervisor_row','child_rows','source_authenticated','runtime_authorized'}
    require(type(obj) is dict and set(obj)==keys and obj['schema']=='D1_CGROUP_SNAPSHOT_1')
    require(type(obj['pid']) is int and (obj['pid'],obj['unit'],obj['phase'])==(pid,unit,phase))
    require(obj['source_authenticated'] is False and obj['runtime_authorized'] is False)
    require(all(type(obj[k]) is int for k in ('start_ns','end_ns')) and started<=obj['start_ns']<=obj['end_ns']<=deadline)
    proc=proc_identity(obj['process_identity']); mount=proc_identity(obj['mount_identity'])
    parent=proc_identity(obj['parent_identity']); parent_path=proc_identity(obj['parent_path_identity']); sup=proc_identity(obj['supervisor_identity'])
    require(parent==parent_path)
    ns=obj['mount_namespace']; require(type(ns) is list and len(ns)==2 and all(type(x) is int and 0<=x<2**64 for x in ns) and ns[1]>0)
    require(parent[0]==sup[0]==mount[0] and parent!=sup and parent[2]==proc[2]!=0)
    proc_names=('stat','cgroup','mountinfo','status')
    caps={'stat':8192,'cgroup':8192,'mountinfo':65536,'status':16384}
    first=decode_rows(obj['proc_before'],proc_names,caps,proc[0])
    last=decode_rows(obj['proc_after'],proc_names,caps,proc[0])
    require(tuple(r[1] for r in first)==tuple(r[1] for r in last) and first[1:3]==last[1:3])
    require(kernel_nnp(first[3][3]) and kernel_nnp(last[3][3]))
    key=process_identity(first[0][3]); require(key==process_identity(last[0][3]) and key[0]==pid and key[2]==expected_start)
    path=own_path(first[1][3],unit); mount_row=mount_ok(first[2][3])
    require(mount_row[2]==f'{os.major(mount[0])}:{os.minor(mount[0])}')
    parent_rows=decode_rows(obj['parent_rows'],PARENT_FIELDS,MAX_CGROUP_FIELD,mount[0])
    supervisor_row=decode_rows([obj['supervisor_row']],('cgroup.procs',),MAX_CGROUP_FIELD,mount[0])
    if phase in ('empty','held'):
        child=proc_identity(obj['child_identity']); child_path=proc_identity(obj['child_path_identity'])
        require(child==child_path)
        require(child[0]==mount[0] and child[2]==parent[2] and child not in (parent,sup))
        require(obj['subdirs']==['mllm-empty-fixture','supervisor'])
        child_rows=decode_rows(obj['child_rows'],CHILD_FIELDS,MAX_CGROUP_FIELD,mount[0])
    else:
        require(obj['child_identity'] is None and obj['child_path_identity'] is None and obj['child_rows']==[] and obj['subdirs']==['supervisor'])
        child=None; child_path=None; child_rows=()
    all_cg=parent_rows+supervisor_row+child_rows
    require(len({r[1] for r in all_cg})==len(all_cg))
    require(obj['marker'] in ('PRESENT_ONE','ABSENT') and type(obj['access']) is list and len(obj['access'])==2 and all(x is True for x in obj['access']))
    # Reuse the native semantic predicates, never turn configured limits into enforcement.
    require(parent_rows[0][3].strip()==b'domain' and not pid_set(parent_rows[1][3]))
    require(REQUIRED<=controller_set(parent_rows[2][3]) and controller_set(parent_rows[3][3])<=controller_set(parent_rows[2][3]))
    limits_ok(tuple(r[3] for r in parent_rows[4:]))
    require(pid_set(supervisor_row[0][3])=={pid})
    if child_rows:
        require(child_rows[0][3].strip()==b'domain')
        limits_ok(tuple(r[3] for r in child_rows[2:]),exact=True)
        if phase=='empty': require(not pid_set(child_rows[1][3]))
        else: require(len(pid_set(child_rows[1][3]))==1 and pid not in pid_set(child_rows[1][3]))
    return CgroupSnapshot(str(path.parent),key,proc,tuple(ns),mount,parent,parent_path,sup,child,child_path,
                          tuple(obj['subdirs']),obj['marker'],first,last,parent_rows,supervisor_row,child_rows,
                          obj['start_ns'],obj['end_ns'],phase,unit)


def collect_cgroup_manager(pid,expected_start,unit,phase,parent_deadline=None):
    """One proposed manager-bracketed snapshot. No lifecycle or positive receipt."""
    if not ENABLED:
        return Result('BLOCKED','INACTIVE')
    try:
        require(type(pid) is int and 0<pid<2**31 and type(expected_start) is int and 0<expected_start<2**64)
        require(type(unit) is str and re.fullmatch(UNIT_RE,unit) and phase in PHASES)
        start=time.monotonic_ns(); deadline,total_deadline=local_deadline(start,parent_deadline)
        first=run_fixed('manager_active',unit,pid,phase,deadline,total_deadline)
        raw=run_fixed('cgroup',unit,pid,phase,deadline,total_deadline)
        rows=decode_cgroup(raw,pid,expected_start,unit,phase,start,deadline)
        last=run_fixed('manager_active',unit,pid,phase,deadline,total_deadline)
        require(parse_properties(first,unit,pid,rows.path)==parse_properties(last,unit,pid,rows.path))
        remaining(deadline)
        return Result('BLOCKED','CGROUP_MANAGER_STRUCTURAL_ONLY',True,(rows,first,last))
    except (TimeoutError,subprocess.TimeoutExpired):
        return Result('BLOCKED','WORKER_TIMEOUT')
    except RuntimeError:
        return Result('BLOCKED','WORKER_REAP_UNCONFIRMED')
    except OSError:
        return Result('BLOCKED','WORKER_OS_ERROR')
    except (ValueError,TypeError,OverflowError,RecursionError):
        return Result('BLOCKED','WORKER_INVALID_OR_INCOMPLETE')
    except Exception:
        return Result('BLOCKED','WORKER_INTERNAL_ERROR')


def collect_manager_absence(unit,parent_deadline=None):
    if not ENABLED:
        return Result('BLOCKED','INACTIVE')
    try:
        require(type(unit) is str and re.fullmatch(UNIT_RE,unit))
        deadline,total_deadline=local_deadline(time.monotonic_ns(),parent_deadline)
        raw=run_fixed('manager_absence',unit,None,None,deadline,total_deadline)
        inspect_manager_absence(raw,unit)
        remaining(deadline)
        return Result('BLOCKED','MANAGER_ABSENCE_STRUCTURAL_ONLY',True,(raw,))
    except (TimeoutError,subprocess.TimeoutExpired):
        return Result('BLOCKED','WORKER_TIMEOUT')
    except RuntimeError:
        return Result('BLOCKED','WORKER_REAP_UNCONFIRMED')
    except OSError:
        return Result('BLOCKED','WORKER_OS_ERROR')
    except (ValueError,TypeError,OverflowError,RecursionError):
        return Result('BLOCKED','WORKER_INVALID_OR_INCOMPLETE')
    except Exception:
        return Result('BLOCKED','WORKER_INTERNAL_ERROR')
