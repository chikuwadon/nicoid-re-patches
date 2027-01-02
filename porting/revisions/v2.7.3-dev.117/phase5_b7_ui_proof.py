"""Retained current UI source provenance. No runtime donor."""
import importlib.util,json,re,sys
from pathlib import Path
def need(ok,msg):
    if not ok:raise ValueError(msg)
def load(p,n):
    s=importlib.util.spec_from_file_location(n,p);m=importlib.util.module_from_spec(s);s.loader.exec_module(m);return m
def setup(root):
    R=Path(root)/'porting/revisions'
    p=load(R/'v2.7.3-dev.116/phase5_b6_ui_proof.py','ui116')
    u,b=p.setup(root)
    return p,u,b
def compare_route(u,a,b):
    # The 32-bit route is never changed. The only route-dependent branches
    # compare against these literal thresholds. Every other use passes
    # the original route unchanged to exactly two call arguments.
    bounds=[('ne',100),('lt',120),('gt',123),('ne',120),('ne',121),('ne',122),('ne',123)]
    for body in (a,b):
        _,total,args,_,ls,labels,handlers=u.v.parse(body)
        need(total==13 and len(args)==6 and args[2]=='I' and args[-1]=='Z' and not handlers,'exact static route/signature scope')
        need(all(int(x)<7 for x in re.findall(r'(?<!\w)v(\d+)\b','\n'.join(ls))),'no overlapping parameter-register aliases')
        uses=[l for l in ls if re.search(r'\bp2\b',l)]
        need(len(uses)==9 and all(re.fullmatch(r'(?:if-(?:ne|lt|gt) p2, p[345], :\w+|invoke-static \{p2, v0\}, Le/e/a/MyPageRoutes298;->available\(ILjava/lang/String;\)Z|invoke-direct \{p3, p0, p2\}, Le/e/a/MyPageLayout298\$Service;-><init>\(Landroid/app/Activity;I\)V)',l) for l in uses),'all route uses; no rewrite')
        # Forward must-constant propagation. The method is acyclic; at
        # every join retain only constants common to all predecessors.
        incoming={0:{}};seen=[]
        def put(i,state):
            need(i<len(ls),'valid forward CFG')
            if i in incoming:incoming[i]={r:v for r,v in incoming[i].items() if state.get(r)==v}
            else:incoming[i]=dict(state)
        for i,l in enumerate(ls):
            if i not in incoming:continue
            state=dict(incoming[i]);op,_,tail=l.partition(' ');parts=tail.split(', ')
            if op.startswith('if-'):
                if re.match(r'if-(ne|lt|gt) p2,',l):
                    need(parts[1] in state,'route RHS constant on every CFG predecessor')
                    seen.append((op[3:],state[parts[1]]))
                target=labels[parts[-1]];need(target>i,'acyclic conditional');put(target,state);put(i+1,state);continue
            if op.startswith('goto'):
                target=labels[tail];need(target>i,'acyclic goto');put(target,state);continue
            if op.startswith('return'):continue
            if op.startswith(':'):put(i+1,state);continue
            dest=parts[0] if parts else ''
            if re.fullmatch(r'[vp]\d+',dest) and not op.startswith(('invoke','iput','sput','aput','filled-new-array')):
                state.pop(dest,None)
                if op in ('const','const/4','const/16','const/high16'):state[dest]=int(parts[1],0)
                elif op in ('move','move-object','move/from16','move-object/from16') and parts[1] in state:state[dest]=state[parts[1]]
                if '-wide' in op:state.pop(dest[0]+str(int(dest[1:])+1),None)
            put(i+1,state)
        need(seen==bounds,'complete exact threshold sequence')
    def spec(s,rt,large):return re.sub(r'(?m)^(    \.registers \d+)$',r'\1\n    const p2, '+str(rt)+'\n    const/4 p5, '+str(large),s,count=1)
    normal=caught=0
    for route in [-2147483648,99,100,101,119,120,121,122,123,124,2147483647]:
        for large in (0,1):
            p,e=u.complete_effects(spec(a,route,large),spec(b,route,large));normal+=p;caught+=e
    return normal,caught
def prove(root,u,p,b5,owner,k,a,b):
    need(a.splitlines()[0]==b.splitlines()[0],'method ABI')
    cc=u.cc;v=u.v
    if cc.norm(v,a)==cc.norm(v,b):return 'exact',0,0
    aa,bb=[cc.as_static(s,'Le/e/a/'+owner+';') for s in (a,b)]
    if owner=='MyPageLayout298' and k.startswith('addService('):
        p1,e=compare_route(u,aa,bb);return 'route-partition',p1,e
    if owner=='Review181' and k.startswith('seekSummary('):
        norm=lambda s:[l.replace('const-string/jumbo ','const-string ',1) if l.startswith('const-string/jumbo ') else l for l in cc.norm(v,s)]
        need(norm(a)==norm(b),'exact source string index width only');return 'string-index-width',0,0
    if owner=='Review181' and k.startswith('control('):
        ca={':goto_45':('scan',['p0','p1','p2','p3','v0'],{'v1':0,'v2':1})};cb={':goto_42':ca[':goto_45']}
        p1,e=b5.cut_effects(v,aa,bb,ca,cb,(None,'scan'));return 'control-loop',p1,e
    if owner=='NicolivePlayerFrame' and k.startswith('<init>('):
        ca={':goto_18e':('children',['p0','p1','p2','v0'],{'v4':0x42100000,'v7':0})};cb={':goto_184':ca[':goto_18e']}
        p1,e=b5.cut_effects(v,aa,bb,ca,cb,(None,'children'));return 'nico-controls-loop',p1,e
    return p.prove(u,b5,owner,k,a,b)
def adapter_header(u,n,a,b):
    # D8 debug emits a non-runtime-donor LambdaMethod annotation; the old
    # runtime intentionally has no such annotation. Validate the compiler
    # metadata exactly against the sole actual forwarded static method.
    if not n.startswith('Review181$$ExternalSyntheticLambda'):return b
    pattern=r'(?ms)^\.annotation runtime Lcom/android/tools/r8/annotations/LambdaMethod;\n    holder = "([^"]+)"\n    method = "([^"]+)"\n    proto = "([^"]+)"\n\.end annotation\n'
    m=list(re.finditer(pattern,b));need(len(m)==1 and not re.search(pattern,a),'only compiler annotation exception')
    holder,method,proto=m[0].groups()
    method_ref=(holder,method,proto)==('Landroid/app/Activity;','recreate','()V')
    need(method_ref or (holder=='Le/e/a/Review181;' and re.fullmatch(r'lambda\$[0-7]',method)),'exact compiler holder and method')
    target=holder+'->'+method+proto
    invoke='invoke-virtual' if method_ref else 'invoke-static'
    for q in (a,b):
        calls=re.findall(r'(?m)^    '+invoke+r'(?:/range)? \{[^}]+\}, ('+re.escape(target)+r')$',q)
        need(calls==[target],'metadata corresponds to actual exact ordered forwarding call')
    return b[:m[0].start()]+b[m[0].end():]
def verify(root,generated,actual,manifest,group_id):
    p,u,b5=setup(root);G=Path(generated);A=Path(actual);d=json.loads(Path(manifest).read_text())
    g=next(g for g in d['groups'] if g['id']==group_id)
    need({q.name:p.digest(q) for q in G.glob('*.smali')}==g['generated'],'actual exact generation scope')
    for n,row in g['owners'].items():
        x=A/(n+'.smali');y=G/(row['generated']+'.smali')
        need(p.digest(x)==row['actual_sha256'] and p.digest(y)==row['generated_sha256'],'actual/generated input pins')
        raw=x.read_text();derived=u.alias(y.read_text(),g['aliases'],{});am,bm=map(u.v.methods,(raw,derived))
        need(len(am)==row['actual_count'] and set(row['methods'])<=set(am)&set(bm),'method inventory')
        if row['complete']:
            h=lambda text:[l for l in u.v.nd(u.v.M.sub('',text)) if not l.startswith('.source ')]
            need(h(raw)==h(adapter_header(u,n,raw,derived)) and set(am)==set(bm)==set(row['methods']),'complete actual source owner')
        for k,z in row['methods'].items():
            a,b=am[k],bm[k];need(u.sha(a)==z['actual_sha256'] and u.sha(b)==z['generated_sha256'],'method pins')
            mode,np,ep=prove(root,u,p,b5,n,k,a,b);need(mode==z['mode'] and [np,ep]==z['paths'],'ordered effects result')
    print('PASS current UI7',group_id,flush=True)
if __name__=='__main__':verify(*sys.argv[1:])
