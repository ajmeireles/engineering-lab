from acceptance_model import decide, EXPECTED
import json
u='d1-native-probe-123-1-Abc123.service'
t=f'Id={u}\nActiveState=inactive\nResult=success\nExecMainCode=1\nExecMainStatus=0\n'.encode()
b=dict(unit=u,terminal=t,launcher_rc=0,manager_rc=0,manager_stderr=b'',stdout=EXPECTED,stderr=b'',outer='net:[123]',inner='net:[456]',reference_held=True,identity_bound=True,cleanup_confirmed=True,operation_rc=0,signal=None)
cases=[('valid',{},True),('duplicate',{'terminal':t+b'Result=success\n'},False),('unknown_key',{'terminal':t+b'Other=x\n'},False),('missing_key',{'terminal':t.replace(b'Result=success\n',b'')},False),('wrong_unit',{'terminal':t.replace(u.encode(),b'other.service')},False),('timeout',{'terminal':t.replace(b'success',b'timeout')},False),('signal_code',{'terminal':t.replace(b'Code=1',b'Code=2')},False),('nonzero_status',{'terminal':t.replace(b'Status=0',b'Status=1')},False),('active',{'terminal':t.replace(b'inactive',b'active')},False),('empty',{'terminal':b''},False),('malformed',{'terminal':t[:-1]},False),('invalid_ascii',{'terminal':t+b'\xff\n'},False),('launcher_timeout',{'launcher_rc':124},False),('manager_failure',{'manager_rc':1},False),('manager_stderr',{'manager_stderr':b'error'},False),('payload_stderr',{'stderr':b'error'},False),('bad_output',{'stdout':EXPECTED+b'unknown\n'},False),('duplicate_output',{'stdout':EXPECTED+EXPECTED},False),('equal_netns',{'inner':'net:[123]'},False),('bad_netns',{'inner':'unknown'},False),('missing_reference',{'reference_held':False},False),('wrong_identity',{'identity_bound':False},False),('cleanup_failed',{'cleanup_confirmed':False},False),('operation_failed',{'operation_rc':17},False),('both_failed',{'operation_rc':17,'cleanup_confirmed':False},False),('interrupted',{'signal':'TERM'},False),('boolean_rc',{'operation_rc':False},False),('canary_failed',{'stdout':EXPECTED.replace(b'NNP=PASS',b'NNP=BLOCKED')},False)]
results=[]
for name,delta,ok in cases:
    r=decide(**(b|delta))
    assert (r['synthetic_contract']=='PASS')==ok,name
    assert r['B_N01_20']=='BLOCKED' and r['ISOLATION_QUALIFIED']==r['PROCESS_CLEANUP_QUALIFIED']=='NO'
    assert r['original_operation_rc']==(b|delta)['operation_rc']
    assert r['global_rc']==(0 if ok else 2)
    if name=='canary_failed': assert r['diagnostics']['NNP']=='BLOCKED'
    if name=='bad_output': assert 'unknown' not in str(r['diagnostics'])
    results.append({'case':name,'expected_acceptance':ok,'result':'PASS'})
print(json.dumps({'scope':'pure in-memory predicates only','total':len(results),'passed':len(results),'cases':results,'probe_executed':False},indent=2))
