"""Complete MyPage source-only proof. Actual runtime types and callback stay unchanged."""
import importlib.util,inspect,json,re,sys
from pathlib import Path
def need(ok,msg):
    if not ok:raise ValueError(msg)
def load(p,n):
    s=importlib.util.spec_from_file_location(n,p);m=importlib.util.module_from_spec(s);s.loader.exec_module(m);return m
def setup(root):
    H=Path(root)/'porting/revisions'
    p7=load(H/'v2.7.3-dev.117/phase5_b7_ui_proof.py','p7')
    p6,u,b5=p7.setup(root)
    return p7,p6,u,b5
def typed_array_engine(u):
    # Exact pinned existing interpreter, extended only with generated int[2]
    # and int[4] literals for the three explicit MyPage section arrays.
    cc=u.cc;fn=inspect.getsource(cc.engine);anchor='    s=path.read_text()'
    need(fn.count(anchor)==1,'pinned typed extension')
    extensions=[
        (r'\[Ljava/lang/(?:Object|String|Class);',r'(?:\[Ljava/lang/(?:Object|String|Class);|\[I)'),
        ("('[Ljava/lang/Class;',1)}","('[Ljava/lang/Class;',1),('[I',2),('[I',4)}"),
        ("('array-write','aput-object',v,ix,item)","('array-write','aput' if typ=='[I' else 'aput-object',v,ix,item)"),
        ("dst,val=p;put(dst,json.loads(val))","dst,val=arg.split(', ',1);put(dst,json.loads(val))"),
    ]
    for old,new in extensions:fn=fn.replace(anchor,anchor+'\n    assert s.count('+repr(old)+')==1\n    s=s.replace('+repr(old)+','+repr(new)+')')
    env=dict(cc.__dict__);exec(fn,env);return env['engine'](Path(cc.__file__).resolve().parents[2]/'v2.7.3-dev.109/tests/proof_engine.py')
def paths(v,s,c,start,prefix=(),throw_at=None):
    out={}
    def walk(p):
        try:out[p]=v.trace(s,p,max_branches=25,cuts=c,start=start,throw_at=throw_at)
        except v.NeedChoice:need(len(p)<25,'all branch paths');walk(p+(False,));walk(p+(True,))
    walk(prefix);return out
def full_effects(v,a,b,ca,cb,start):
    x,y=paths(v,a,ca,start),paths(v,b,cb,start);need(x==y,'all normal/catch-class ordered effects')
    normal=len(x);caught=0
    # The preceding normal proof compares the full ordered exception table at
    # every protected operation; isolate each existing type before injection.
    for typ in ('Ljava/lang/RuntimeException;','Ljava/lang/LinkageError;'):
        sub=lambda s:'\n'.join(l for l in s.splitlines() if not l.strip().startswith('.catch ') or l.strip().startswith('.catch '+typ+' '))
        aa,bb=sub(a),sub(b);x,y=paths(v,aa,ca,start),paths(v,bb,cb,start);need(x==y,'one catch scope')
        seen=set()
        for k,es in x.items():
            for i,(ev,hs) in enumerate(es):
                if not hs:continue
                need(hs==(typ,),'typed handler')
                prefix=k[:sum(z[0][0]=='branch' for z in es[:i])]
                if (prefix,i) in seen:continue
                seen.add((prefix,i))
                z,w=paths(v,aa,ca,start,prefix,i),paths(v,bb,cb,start,prefix,i);need(z==w,'all caught continuations');caught+=len(z)
    return normal,caught
def compose(u,a,b):
    v=typed_array_engine(u)
    ca={':goto_2a':('scan',['v0','v6','v1','v8','v9','v10','v11','v3'],{'v7':0,'v2':10}),':goto_1d0':('restore',['v6','v8','v9','v10','v7'])}
    cb={':goto_2a':ca[':goto_2a'],':goto_1d5':ca[':goto_1d0']}
    totals=[0,0]
    for start in (None,'scan','restore'):
        n,e=full_effects(v,a,b,ca,cb,start);totals[0]+=n;totals[1]+=e
    return tuple(totals)
def graph_liveness(rows,initial,final):
    inputs={0:set(initial)};last=len(rows)
    def put(i,state):
        need(0<=i<=last,'CFG successor bounds')
        inputs[i]=inputs[i]&state if i in inputs else set(state)
    def rw(line):
        op,_,arg=line.partition(' ');p=arg.split(', ');reads=[];writes=[]
        if op.startswith('invoke-'):
            r=re.search(r'\{([^}]*)\}',arg);need(r,'exact invocation register set');s=r[1]
            if ' .. ' in s:
                lo,hi=s.split(' .. ');need(lo.startswith('v') and hi.startswith('v'),'only local range registers')
                reads=['v'+str(i) for i in range(int(lo[1:]),int(hi[1:])+1)]
            else:reads=s.split(', ') if s else []
        elif op.startswith(('move-result','const','new-instance','sget')):writes=p[:1]
        elif op.startswith('move'):writes=p[:1];reads=p[1:2]
        elif op.startswith('iget'):writes=p[:1];reads=p[1:2]
        elif op.startswith('iput'):reads=p[:2]
        elif op=='instance-of':writes=p[:1];reads=p[1:2]
        elif op=='check-cast':reads=p[:1];writes=p[:1]
        elif op.startswith(('cmp','add-','sub-','mul-','div-')):writes=p[:1];reads=[z for z in p[1:] if re.fullmatch(r'v\d+',z)]
        elif op.startswith('if-'):reads=[z for z in p[:-1] if re.fullmatch(r'v\d+',z)]
        elif op.startswith('goto'):pass
        else:raise ValueError('unreviewed graph liveness opcode '+op)
        need(all(re.fullmatch(r'v\d+',r) for r in reads+writes),'local register definitions');return reads,writes
    for i,(line,handlers) in enumerate(rows):
        need(i in inputs,'every prefix instruction reachable by CFG')
        state=set(inputs[i]);reads,writes=rw(line);need(set(reads)<=state,'every read has an established equal input/definition: '+line)
        state.update(writes)
        op=line.split()[0]
        if op.startswith(('if-','goto')):
            token=line.split()[-1];dest=last if token=='CUT' else int(token)
            need(dest>i,'acyclic exact profile prefix');put(dest,state)
            if op.startswith('goto'):continue
        put(i+1,state)
    need(last in inputs and set(final)<=inputs[last],'complete paired suffix live input state')
def exact_profile_prefix(v,s,gen):
    _,total,args,_,ls,labels,handlers=v.parse(s)
    start=labels[':cond_43'];cut=labels[':goto_2f7' if gen else ':cond_2f5']
    need(total==(21 if gen else 22) and len(args)==4,'physical parameter layout')
    text='\n'.join(ls[start:cut]);need(not re.search(r'\bp\d+\b',text) and max(map(int,re.findall(r'\bv(\d+)\b',text)))<=16,'prefix uses no aliased parameter registers')
    use=[i for i in range(start,cut) if not ls[i].startswith(':')]
    def ret_const(i):
        state={};seen=set()
        while i<len(ls):
            need(i not in seen,'finite catch tail');seen.add(i)
            line=ls[i];i+=1
            if line.startswith(':'):continue
            if line.startswith('goto'):i=labels[line.split()[-1]];continue
            m=re.fullmatch(r'const(?:/4|/16)? (v\d+), (0x[0-9a-f]+)',line)
            if m:state[m[1]]=int(m[2],0);continue
            m=re.fullmatch(r'return (v\d+)',line)
            need(m and m[1] in state,'catch has only literal return');return state[m[1]]
        raise ValueError('no catch return')
    if gen:
        # Existing actual skip-bio path leaves v4 dead. D8 shares the final
        # return via v4, initialized to 1 on both generated incoming paths.
        need([ls[i] for i in use[-2:]]==['goto :goto_2f7','const/4 v4, 0x1'],'exact generated tail normalization')
        need(ls[labels[':cond_2f6']+1]=='const/4 v4, 0x1','only skipped-bio path initializes return flag')
        j=next(i for i in reversed(use[:-2]) if ls[i]=='const/4 v4, 0x1')
        need(all(not re.match(r'(?:const|move|new|sget|iget|aget|check-cast|instance-of|add-|sub-)[^ ]* v4(?:,|$)',ls[z]) for z in use if j<z<use[-2]),'included-bio path retains return flag')
        targets=[l for l in ls[start:cut] if l.endswith(':goto_2f7') and not l.startswith(':')]
        need(targets==['goto :goto_2f7'],'no alternate branch skips generated return-flag initialization')
        use=use[:-2]
    indices={i:j for j,i in enumerate(use)}
    def target(label):
        pc=labels[label];need(start<=pc<=cut,'prefix branch scope')
        for i in use:
            if i>=pc:return indices[i]
        return 'CUT'
    out=[]
    for i in use:
        line=ls[i]
        if line.startswith(('goto','if-')):
            head,lab=line.rsplit(' ',1);line=head+' '+str(target(lab))
        hs=[(typ,ret_const(dest)) for typ,x,y,dest in handlers if x<=i<y]
        need(all(r==0 for _,r in hs),'prefix caught errors preserve false and no extra effects')
        out.append((line,hs))
    graph_liveness(out,['v0','v1','v2','v3','v9','v4'],['v1','v2','v5','v8','v9','v11','v13'])
    return out
def profile(u,a,b):
    v=u.v
    ca={':cond_43':('render',['v0','v1','v2','v3','v9'],{'v4':1})}
    n,e=full_effects(v,a,b,ca,ca,None)
    aa,bb=exact_profile_prefix(v,a,False),exact_profile_prefix(v,b,True)
    need(aa==bb and len(aa)==320,'complete exact profile CFG and per-operation catch effects')
    ca={':cond_2f5':('publish',['v1','v2','v5','v8','v9','v11','v13'])}
    cb={':goto_2f7':('publish',['v1','v2','v5','v8','v9','v11','v13'],{'v4':1})}
    n2,e2=full_effects(v,a,b,ca,cb,'publish')
    return n+n2,e+e2
def prove(root,p7,p6,u,b5,n,k,a,b):
    need(a.splitlines()[0]==b.splitlines()[0],'actual method ABI')
    if n=='MyPageLayout298' and k.startswith('compose('):
        p,e=compose(u,a,b);return 'compose-loops-rollback',p,e
    if n=='MyPageLayout298' and k.startswith('profile('):
        p,e=profile(u,a,b);return 'profile-cfg-publish',p,e
    return p7.prove(root,u,p6,b5,n,k,a,b)
def verify(root,generated,debug_generated,actual,manifest):
    p7,p6,u,b5=setup(root);d=json.loads(Path(manifest).read_text());G=Path(generated);D=Path(debug_generated);A=Path(actual)
    need({q.name:p6.digest(q) for q in G.glob('*.smali')}==d['generated'],'exact actual release generation')
    need({q.name:p6.digest(q) for q in D.glob('*.smali')}==d['debug_generated'],'exact actual debug generation')
    for n,row in d['owners'].items():
        x=A/(n+'.smali');y=G/(n+'.smali');raw=x.read_text();gen=y.read_text()
        need(p6.digest(x)==row['actual_sha256'] and p6.digest(y)==row['generated_sha256'],'actual/generated pins')
        a,b=map(u.v.methods,(raw,gen));h=lambda s:[l for l in u.v.nd(u.v.M.sub('',s)) if not l.startswith('.source ')]
        need(h(raw)==h(gen) and set(a)==set(b)==set(row['methods']),'complete class metadata and method inventory')
        for k,z in row['methods'].items():
            aa=a[k];bb=u.v.methods((D/(n+'.smali')).read_text())[k] if z.get('profile')=='debug' else b[k]
            need(u.sha(aa)==z['actual_sha256'] and u.sha(bb)==z['generated_sha256'],'method input pins')
            mode,np,ep=prove(root,p7,p6,u,b5,n,k,aa,bb);need(mode==z['mode'] and [np,ep]==z['paths'],'proof receipt')
    print('PASS all current MyPage types',flush=True)
if __name__=='__main__':verify(*sys.argv[1:])
