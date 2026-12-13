import copy,json
from lifecycle_contract import PHASES,FIELDS,validate
base=[dict(phase=p,binding='a'*32,rc=0,stderr=b'',**FIELDS[p]) for p in PHASES]
results=[]
def check(name, data, expected):
    actual=validate(data)['status']; results.append({'case':name,'expected':expected,'actual':actual,'pass':actual==expected})
check('complete',base,'SYNTHETIC_LIFECYCLE_PASS')
for i,p in enumerate(PHASES):
    for key in FIELDS[p]:
        b=copy.deepcopy(base);b[i][key]=False;check(p+'_'+key,b,'BLOCKED')
    for key,value in [('rc',2),('stderr',b'error'),('binding','b'*32),('rc',False)]:
        b=copy.deepcopy(base);b[i][key]=value;check(p+'_'+key+'_'+str(value),b,'BLOCKED')
    b=copy.deepcopy(base);del b[i];check('missing_'+p,b,'BLOCKED')
    b=copy.deepcopy(base);b[i]['unexpected']=True;check('extra_'+p,b,'BLOCKED')
b=copy.deepcopy(base);b[3],b[5]=b[5],b[3];check('release_before_terminal',b,'BLOCKED')
b=copy.deepcopy(base);b.insert(2,copy.deepcopy(b[1]));check('duplicate_create',b,'BLOCKED')
assert all(r['pass'] for r in results)
print(json.dumps({'scope':'pure synthetic lifecycle only','total':len(results),'passed':sum(r['pass'] for r in results),'results':results},indent=2))
