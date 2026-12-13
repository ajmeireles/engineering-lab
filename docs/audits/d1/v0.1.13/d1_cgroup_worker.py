"""Inactive read-only cgroup-v2 snapshot worker, derived from #26 and proc worker.
No create/write/migration/control operation; origin and atomicity unqualified.
Do not execute or import without separate authorization.
"""
import base64
from contextlib import ExitStack
import errno
from hashlib import sha256
import json
import os
import re
import select
import stat
import sys
import time

ENABLED = False
MAX_FIELD = 65536
MAX_OUTPUT = 550000
MAX_CGROUP_FIELD = 8192
DIR_FLAGS = os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW | os.O_CLOEXEC
PARENT = ('cgroup.type','cgroup.procs','cgroup.controllers','cgroup.subtree_control',
          'cpu.max','memory.max','pids.max','memory.swap.max')
CHILD = ('cgroup.type','cgroup.procs','cpu.max','memory.max','pids.max','memory.swap.max')
PROC = ('stat','cgroup','mountinfo','status')
PROC_CAPS = {'stat':8192,'cgroup':8192,'mountinfo':65536,'status':16384}
PHASES = ('before','empty','held','after')
UNIT_RE = r'mllm-delegation-[0-9a-f]{16}\.service'
CHILD_NAME = 'mllm-empty-fixture'


def require(ok):
    if not ok:
        raise ValueError('CGROUP_CAPTURE_BLOCKED')


def identity(st):
    return (st.st_dev,st.st_ino,st.st_uid)


def open_dir(stack, parent, name):
    # All callers use fixed names, canonical PID or strictly checked components.
    fd = os.open(name, DIR_FLAGS, dir_fd=parent)
    stack.callback(os.close, fd)
    s = os.fstat(fd)
    require(stat.S_ISDIR(s.st_mode))
    require(identity(os.stat(name,dir_fd=parent,follow_symlinks=False))==identity(s))
    return fd, identity(s)


def read_field(directory, name, inventory, maximum):
    require(name in inventory and maximum in (8192,16384,65536))
    fd=os.open(name, os.O_RDONLY | os.O_NOFOLLOW | os.O_CLOEXEC | os.O_NONBLOCK,dir_fd=directory)
    try:
        first=os.fstat(fd)
        require(stat.S_ISREG(first.st_mode) and first.st_dev==os.fstat(directory).st_dev)
        ident=identity(first)
        require(identity(os.stat(name,dir_fd=directory,follow_symlinks=False))==ident)
        data=bytearray()
        while len(data)<=maximum:
            part=os.read(fd,min(8192,maximum+1-len(data)))
            if not part:
                break
            data.extend(part)
        require(len(data)<=maximum)
        require(identity(os.fstat(fd))==ident and identity(os.stat(name,dir_fd=directory,follow_symlinks=False))==ident)
        return {'field':name,'identity':list(ident),'sha256':sha256(data).hexdigest(),
                'data':base64.b64encode(data).decode('ascii')}
    finally:
        os.close(fd)


def raw(row):
    return base64.b64decode(row['data'],validate=True)


def path_parts(data, unit):
    # Path safety checks precede directory opening. Reuse semantic own_path
    # in the parent supervisor; this minimal gate protects this standalone worker.
    text=data.decode('ascii','strict')
    require(text.endswith('\n') and text.count('\n')==1 and text.startswith('0::/'))
    path=text[3:-1]
    parts=path[1:].split('/')
    require(2<=len(parts)<=32 and all(re.fullmatch(r'[A-Za-z0-9_.@:-]{1,255}',p) and p not in ('.','..') for p in parts))
    require(parts[-2:]==[unit,'supervisor'])
    return parts


def mount_record(data):
    rows=[]
    for line in data.decode('ascii','strict').splitlines():
        left,sep,right=line.partition(' - ')
        fields=left.split(); after=right.split()
        require(sep and len(fields)>=6 and len(after)>=3)
        target=fields[4]
        if target.startswith('/sys/fs/cgroup/'):
            raise ValueError('NESTED_CGROUP_MOUNT')
        if target=='/sys/fs/cgroup':
            require(fields[3]=='/' and after[0]=='cgroup2' and re.fullmatch(r'[0-9]+:[0-9]+',fields[2]))
            rows.append(tuple(fields[:5]))
    require(len(rows)==1)
    return rows[0]


def subdirs(fd):
    names=[]
    with os.scandir(fd) as entries:
        for count,entry in enumerate(entries,1):
            require(count<=256)
            if stat.S_ISDIR(os.stat(entry.name,dir_fd=fd,follow_symlinks=False).st_mode):
                names.append(entry.name)
    return sorted(names)


def capture(pid,unit,phase):
    require(ENABLED and sys.platform=='linux' and os.getuid()==os.geteuid()!=0)
    require(type(pid) is int and 0<pid<2**31 and re.fullmatch(UNIT_RE,unit) and phase in PHASES)
    start=time.monotonic_ns()
    with ExitStack() as stack:
        pfd=os.pidfd_open(pid,0); stack.callback(os.close,pfd)
        poll=select.poll(); poll.register(pfd,select.POLLIN|select.POLLHUP|select.POLLERR)
        require(not poll.poll(0))
        root=os.open('/',DIR_FLAGS); stack.callback(os.close,root)
        proc,proc_id=open_dir(stack,root,'proc')
        process,process_id=open_dir(stack,proc,str(pid))
        require(process_id[2]==os.geteuid())
        # ns/mnt is a known procfs magic link; stat follows it only for comparison.
        ns=os.stat('ns/mnt',dir_fd=process)
        own_ns=os.stat('/proc/self/ns/mnt')
        require((ns.st_dev,ns.st_ino)==(own_ns.st_dev,own_ns.st_ino))
        first=[read_field(process,n,PROC,PROC_CAPS[n]) for n in PROC]
        parts=path_parts(raw(first[1]),unit)
        mount=mount_record(raw(first[2]))
        sysdir,_=open_dir(stack,root,'sys')
        fsdir,_=open_dir(stack,sysdir,'fs')
        cg,cg_id=open_dir(stack,fsdir,'cgroup')
        require(mount[2]==f'{os.major(cg_id[0])}:{os.minor(cg_id[0])}')
        # Recheck each parent/name link after the capture; no symlink traversal.
        chain=[(root,'sys',sysdir,identity(os.fstat(sysdir))),
               (sysdir,'fs',fsdir,identity(os.fstat(fsdir))),
               (fsdir,'cgroup',cg,cg_id)]
        parent=cg
        for name in parts[:-1]:
            current,obj=open_dir(stack,parent,name)
            require(obj[0]==cg_id[0])
            chain.append((parent,name,current,obj)); parent=current
        parent_id=identity(os.fstat(parent))
        parent_parent, parent_name, _, _ = chain[-1]
        parent_path_id=identity(os.stat(parent_name,dir_fd=parent_parent,follow_symlinks=False))
        require(parent_path_id==parent_id)
        require(parent_id[2]==os.geteuid())
        supervisor,sup_id=open_dir(stack,parent,'supervisor')
        require(sup_id[0]==cg_id[0])
        chain.append((parent,'supervisor',supervisor,sup_id))
        names=subdirs(parent)
        child_id=None; child_path_id=None; child_rows=[]
        expected=['supervisor']
        if phase in ('empty','held'):
            expected=sorted(['supervisor',CHILD_NAME])
            child,child_id=open_dir(stack,parent,CHILD_NAME)
            require(child_id[0]==cg_id[0] and child_id[2]==os.geteuid() and child_id!=parent_id and child_id!=sup_id)
            child_path_id=identity(os.stat(CHILD_NAME,dir_fd=parent,follow_symlinks=False))
            require(child_path_id==child_id)
            chain.append((parent,CHILD_NAME,child,child_id))
            child_rows=[read_field(child,n,CHILD,MAX_CGROUP_FIELD) for n in CHILD]
        require(names==expected)
        parent_rows=[read_field(parent,n,PARENT,MAX_CGROUP_FIELD) for n in PARENT]
        supervisor_row=read_field(supervisor,'cgroup.procs',('cgroup.procs',),MAX_CGROUP_FIELD)
        try:
            require(os.getxattr(parent,'user.delegate')==b'1'); marker='PRESENT_ONE'
        except OSError as exc:
            require(exc.errno==errno.ENODATA); marker='ABSENT'
        access=(os.access('.',os.W_OK|os.X_OK,dir_fd=parent,effective_ids=True),
                os.access('cgroup.subtree_control',os.W_OK,dir_fd=parent,effective_ids=True,follow_symlinks=False))
        require(all(access))
        last=[read_field(process,n,PROC,PROC_CAPS[n]) for n in PROC]
        require(raw(first[1])==raw(last[1]) and raw(first[2])==raw(last[2]))
        require(all(a['identity']==b['identity'] for a,b in zip(first,last)))
        for p,name,fd,obj in chain:
            require(identity(os.fstat(fd))==obj and identity(os.stat(name,dir_fd=p,follow_symlinks=False))==obj)
        require(identity(os.stat(str(pid),dir_fd=proc,follow_symlinks=False))==process_id)
        require(subdirs(parent)==names and not poll.poll(0))
        ns_after=os.stat('ns/mnt',dir_fd=process)
        require((ns_after.st_dev,ns_after.st_ino)==(ns.st_dev,ns.st_ino))
        return {'schema':'D1_CGROUP_SNAPSHOT_1','pid':pid,'unit':unit,'phase':phase,
                'start_ns':start,'end_ns':time.monotonic_ns(), 'process_identity':list(process_id),
                'mount_namespace':[ns.st_dev,ns.st_ino], 'mount_identity':list(cg_id),
                'parent_identity':list(parent_id),'parent_path_identity':list(parent_path_id),'supervisor_identity':list(sup_id),
                'child_identity':list(child_id) if child_id is not None else None,
                'child_path_identity':list(child_path_id) if child_path_id is not None else None,
                'subdirs':names,'marker':marker,'access':list(access),
                'proc_before':first,'proc_after':last,'parent_rows':parent_rows,
                'supervisor_row':supervisor_row,'child_rows':child_rows,
                'source_authenticated':False,'runtime_authorized':False}


def main():
    if not ENABLED or len(sys.argv)!=5 or sys.argv[:2]!=['-c','--internal-cgroup-worker']:
        return 2
    try:
        require(stat.S_ISFIFO(os.fstat(1).st_mode))
        require(re.fullmatch(r'[1-9][0-9]{0,9}',sys.argv[2]))
        payload=capture(int(sys.argv[2]),sys.argv[3],sys.argv[4])
        data=json.dumps(payload,ensure_ascii=True,separators=(',',':')).encode('ascii')
        require(len(data)<=MAX_OUTPUT)
        sys.stdout.buffer.write(data); sys.stdout.buffer.flush()
        return 0
    except Exception:
        return 2


if __name__=='__main__':
    sys.exit(main())
