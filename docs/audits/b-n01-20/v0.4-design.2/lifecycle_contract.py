"""Pure evidence transcript validator, no I/O or systemd client."""
import re

PHASES=('PREFLIGHT','CREATE','START','TERMINAL','STOP','RELEASE','ABSENCE','TEMP_CLEANUP')
FIELDS={
 'PREFLIGHT':{'absent':True,'pins':True,'no_interactive_auth':True},
 'CREATE':{'addref':True,'broker':True,'unique':True,'single_attempt':True},
 'START':{'job_done':True,'invocation_bound':True,'stream_binding':True},
 'TERMINAL':{'reference_live':True,'terminal_contract':True,'same_invocation':True,'streams_final':True},
 'STOP':{'owned':True,'stop_confirmed':True},
 'RELEASE':{'reference_released':True},
 'ABSENCE':{'unit_absent':True},
 'TEMP_CLEANUP':{'canaries_unchanged':True,'temp_removed':True},
}

def validate(events):
    # Model successful lifecycle only. Any malformed/partial/failure transcript blocks.
    # No remediation or operational actions are issued by this function.
    result={'status':'BLOCKED','phase':'INPUT','B_N01_20':'BLOCKED','ISOLATION_QUALIFIED':'NO','PROCESS_CLEANUP_QUALIFIED':'NO'}
    if type(events) is not list or len(events)!=len(PHASES): return result
    identity=None
    for phase,event in zip(PHASES,events):
        result['phase']=phase
        keys={'phase','binding','rc','stderr'}|set(FIELDS[phase])
        if type(event) is not dict or set(event)!=keys or event['phase']!=phase: return result
        binding=event['binding']
        # Synthetic binding token: in production requires authenticated local bus peer,
        # manager generation, unit object and invocation; equality alone is not proof.
        if type(binding) is not str or not re.fullmatch(r'[a-z0-9]{16,64}',binding): return result
        if identity is None: identity=binding
        if identity!=binding or type(event['rc']) is not int or event['rc']!=0 or event['stderr']!=b'': return result
        if any(event[k] is not v for k,v in FIELDS[phase].items()): return result
    result.update(status='SYNTHETIC_LIFECYCLE_PASS',phase='COMPLETE')
    return result
