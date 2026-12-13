"""Inactive structural review of held-child and unit-collection evidence.

Adapted from #24 mapping predicates and #26 binding. Raw data is untrusted;
there is no acquisition, privilege transition, workload or release mechanism.
Do not execute/import without separate authorization.
"""
from dataclasses import dataclass
import re
from d1_native_evidence import (BindingSample, EmptyChildSample, LIMITS, decode,
    require, pid_set, limits_ok, own_path, inspect_empty_fixture)

MAPPING_SOURCE_COMMIT = '521b5995e0825c2db3ab012327c5cc9b0ff09881'
MAPPING_SOURCE_BLOB = '21c6782f87690366fc6120a0727933f8bc2a3a65'
SUBORDINATE = 65534
MAX_ID = 2**32 - 1
CHILD_NAME = 'mllm-empty-fixture'  # same #26 fixture name; held phase is new and untested


def ranges(raw, user, uid):
    # #24 ranges, now rejecting overlaps in relevant entries.
    require(type(user) is str and re.fullmatch(r'[A-Za-z0-9_.-]{1,128}', user))
    require(type(uid) is int and 0 < uid < MAX_ID)
    out = []
    for line in decode(raw).splitlines():
        f = line.split(':')
        if len(f) != 3 or f[0] not in (user, str(uid)):
            continue
        require(all(re.fullmatch(r'[0-9]{1,10}', x) for x in f[1:]))
        a, n = map(int, f[1:])
        require(a > 0 and n > 0 and a+n <= MAX_ID)
        out.append((a,n))
    require(bool(out))
    ordered = sorted(out)
    require(all(a+n <= b for (a,n),(b,m) in zip(ordered,ordered[1:])))
    return tuple(ordered)


def parse_map(raw):
    # #24 mapped, stricter syntax and non-overlap on both axes.
    lines = decode(raw).splitlines()
    require(0 < len(lines) <= 340)
    result = []
    for line in lines:
        fields = line.split()
        require(len(fields) == 3 and all(re.fullmatch(r'[0-9]{1,10}', f) for f in fields))
        a,b,n = map(int, fields)
        require(n > 0 and a+n <= MAX_ID and b+n <= MAX_ID)
        result.append((a,b,n))
    for axis in (0,1):
        ordered = sorted(result,key=lambda x:x[axis])
        require(all(x[axis]+x[2] <= y[axis] for x,y in zip(ordered,ordered[1:])))
    return tuple(result)


def mapped(mapping, inner):
    found = [b+inner-a for a,b,n in mapping if a <= inner < a+n]
    require(len(found) == 1)
    return found[0]


def subordinate_id(raw, ranges_raw, user, runner_uid, runner_id):
    mapping = parse_map(raw)
    require(mapped(mapping,0) == runner_id)
    value = mapped(mapping,SUBORDINATE)
    require(value not in (0,runner_id))
    authorized = ranges(ranges_raw,user,runner_uid)
    require(any(a <= value < a+n for a,n in authorized))
    # Every mapped outer identity, not just 65534, must be the one runner
    # identity or within a configured subordinate range. No arbitrary ranges.
    for a,b,n in mapping:
        require((a == 0 and b == runner_id and n == 1) or
                any(r <= b and b+n <= r+k for r,k in authorized))
    return value


def process_status(raw, expected_uid, expected_gid):
    keys = ('Uid','Gid','Groups','CapInh','CapPrm','CapEff','CapBnd','CapAmb',
            'NoNewPrivs','Seccomp','Seccomp_filters')
    values = {}
    for line in decode(raw).splitlines():
        k,sep,v = line.partition(':')
        if k not in keys:
            continue
        require(sep and k not in values)
        values[k] = v.strip()
    require(set(values)==set(keys))
    for name,value in [('Uid',expected_uid),('Gid',expected_gid)]:
        fields = values[name].split()
        require(len(fields)==4 and all(re.fullmatch(r'[0-9]{1,10}', f) for f in fields))
        require(all(int(f)==value for f in fields))
    require(values['Groups']=='')
    for name in ('CapInh','CapPrm','CapEff','CapBnd','CapAmb'):
        require(re.fullmatch(r'[0-9a-fA-F]{1,16}',values[name]) and int(values[name],16)==0)
    require(values['NoNewPrivs']=='1' and values['Seccomp']=='2')
    require(re.fullmatch(r'[0-9]{1,10}',values['Seccomp_filters']) and int(values['Seccomp_filters'])>0)
    # A filter is present; its policy is not established by this observation.
    return True


@dataclass(frozen=True)
class HeldChildSample:
    run_id: str
    vm_id: str
    unit: str
    pid: int
    parent_pid: int
    runner_gid: int
    runner_user: str
    uid_map: bytes
    gid_map: bytes
    subuid: bytes
    subgid: bytes
    outer_status: bytes
    inner_status: bytes
    outer_cgroup: bytes
    child_procs: bytes
    child_limits: tuple[bytes,bytes,bytes,bytes]
    child_identity: tuple[int,int,int]
    child_fd_identity: tuple[int,int,int]
    namespace_ref: tuple[int,int,int]   # observed dev/inode/type; not authenticated
    mapped_namespace_ref: tuple[int,int,int]
    known_control_fds_closed: bool     # assertion only; not proof of FD census
    barrier_held: bool                 # assertion only; not proof of process state


def inspect_held_child(before, empty, held, after):
    receipt = inspect_empty_fixture(before,empty,after)
    require(type(held) is HeldChildSample)
    require((held.run_id,held.vm_id,held.unit)==(before.run_id,before.vm_id,before.unit))
    require(type(held.pid) is int and held.pid>0 and held.pid!=before.pid)
    require(type(held.parent_pid) is int and held.parent_pid==before.pid)
    require(type(held.runner_gid) is int and 0<held.runner_gid<MAX_ID)
    external_uid = subordinate_id(held.uid_map,held.subuid,held.runner_user,before.uid,before.uid)
    external_gid = subordinate_id(held.gid_map,held.subgid,held.runner_user,before.uid,held.runner_gid)
    require(process_status(held.outer_status,external_uid,external_gid))
    require(process_status(held.inner_status,SUBORDINATE,SUBORDINATE))
    for ref in (held.namespace_ref,held.mapped_namespace_ref):
        require(type(ref) is tuple and len(ref)==3 and all(type(x) is int and x>=0 for x in ref))
        require(ref[1]>0 and ref[2]==0x10000000)  # CLONE_NEWUSER, observed type only
    require(held.namespace_ref==held.mapped_namespace_ref)
    require(held.child_identity==held.child_fd_identity==empty.child_identity)
    expected = str(own_path(before.proc_cgroup,before.unit).parent / CHILD_NAME)
    require(decode(held.outer_cgroup).splitlines()==['0::'+expected])
    require(pid_set(held.child_procs)=={held.pid})
    require(limits_ok(held.child_limits,exact=True)==LIMITS)
    require(held.known_control_fds_closed is True and held.barrier_held is True)
    # No raw host identity, map or PID emitted in receipt.
    return {'state':'BLOCKED','structural_held_child_match':True,
            'authenticated_membership':False,'fd_closure_verified':False,
            'syscall_policy_verified':False,'enforcement_verified':False,
            'runtime_authorized':False,'release_authorized':False}


def inspect_manager_absence(raw, expected_unit):
    # Separate proposed observation; #26 --collect alone did not attest removal.
    require(type(expected_unit) is str and re.fullmatch(r'mllm-delegation-[0-9a-f]{16}\.service',expected_unit))
    values={}
    for line in decode(raw).splitlines():
        k,sep,v=line.partition('=')
        require(sep and k in ('Id','LoadState','ActiveState','MainPID','ControlGroup') and k not in values)
        values[k]=v
    require(values=={'Id':expected_unit,'LoadState':'not-found','ActiveState':'inactive','MainPID':'0','ControlGroup':''})
    return {'state':'BLOCKED','structural_manager_absence_match':True,
            'descendants_termination_verified':False,'unit_cleanup_verified':False,
            'runtime_authorized':False,'release_authorized':False}
