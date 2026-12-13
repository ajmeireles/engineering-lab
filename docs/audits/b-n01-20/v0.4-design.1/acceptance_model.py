"""Pure synthetic evidence model. No host, unit, network, files or subprocess access."""
import re

CANARIES = ('NNP','SECCOMP','CAP_EFF_ZERO','ENV_ALLOWLIST','VISIBLE_CONTROL',
            'HIDDEN_CANARY_READ','VISIBLE_CANARY_WRITE_OPEN','INET_SOCKET_CREATE',
            'INET6_SOCKET_CREATE','UNIX_SOCKET_CREATE','SOCKETPAIR_CREATE',
            'FORK_ONE_CHILD','NETNS_DISTINCT','PROBE_CANARIES')
EXPECTED = b''.join(k.encode('ascii')+b'=PASS\n' for k in CANARIES)

def terminal_ok(raw, unit):
    if not isinstance(raw, bytes) or len(raw)>1024 or not raw.endswith(b'\n'):
        return False
    if not isinstance(unit,str) or not re.fullmatch(r'd1-native-probe-[0-9]+-1-[A-Za-z0-9]+\.service',unit):
        return False
    try: lines=raw.decode('ascii').split('\n')[:-1]
    except UnicodeDecodeError: return False
    expected={'Id':unit,'ActiveState':'inactive','Result':'success','ExecMainCode':'1','ExecMainStatus':'0'}
    fields={}
    for line in lines:
        key,sep,value=line.partition('=')
        if not sep or key not in expected or key in fields: return False
        fields[key]=value
    return fields==expected

def namespace_distinct(outer,inner):
    return (isinstance(outer,str) and isinstance(inner,str)
            and re.fullmatch(r'net:\[[1-9][0-9]*\]',outer) is not None
            and re.fullmatch(r'net:\[[1-9][0-9]*\]',inner) is not None
            and outer != inner)

def diagnostics(stdout):
    # Never echo any received bytes. Only predetermined keys and statuses.
    lines=stdout.split(b'\n')
    return {k: ('BLOCKED' if k.encode()+b'=BLOCKED' in lines else
                'REPORTED_PASS_NOT_ACCEPTED' if k.encode()+b'=PASS' in lines else 'NOT_OBSERVED')
            for k in CANARIES}

def decide(*,unit,terminal,launcher_rc,manager_rc,manager_stderr,stdout,stderr,
           outer,inner,reference_held,identity_bound,cleanup_confirmed,operation_rc,signal):
    # These booleans are inputs from a future collector, not claims about the host.
    checks={'launcher':type(launcher_rc) is int and launcher_rc==0,
            'manager':type(manager_rc) is int and manager_rc==0 and manager_stderr==b'',
            'terminal':terminal_ok(terminal,unit),
            'stdout':stdout==EXPECTED,'stderr':stderr==b'',
            'namespace':namespace_distinct(outer,inner),
            'reference':reference_held is True,'identity':identity_bound is True,
            'cleanup':cleanup_confirmed is True,
            'operation':type(operation_rc) is int and operation_rc==0,
            'signal':signal is None}
    accepted=all(checks.values())
    return {'checks':checks,'synthetic_contract':'PASS' if accepted else 'BLOCKED',
            'original_operation_rc':operation_rc,'launcher_rc':launcher_rc,
            'manager_rc':manager_rc,'signal':signal,
            'cleanup_observation':'CONFIRMED' if cleanup_confirmed is True else 'NOT_CONFIRMED',
            'diagnostics':{k:'PASS' for k in CANARIES} if accepted else diagnostics(stdout),
            'global_rc':0 if accepted else 2,'PROCESS_CLEANUP_QUALIFIED':'NO',
            'ISOLATION_QUALIFIED':'NO','B_N01_20':'BLOCKED'}
