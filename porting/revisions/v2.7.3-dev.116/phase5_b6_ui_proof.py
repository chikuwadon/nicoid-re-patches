"""Source-only successor. Original runtime definitions remain byte-for-byte."""
import hashlib,importlib.util,inspect,json,re,sys
from pathlib import Path
def need(ok,msg):
    if not ok:raise ValueError(msg)
def digest(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def load(p,n):
    s=importlib.util.spec_from_file_location(n,p);m=importlib.util.module_from_spec(s);s.loader.exec_module(m);return m
def setup(root):
    H=Path(root)/'porting/revisions'
    u=load(H/'v2.7.3-dev.111/tests/verify_phase5_ui.py','u111')
    sys.path.insert(0,str(H/'v2.7.3-dev.115'))
    try:b=load(H/'v2.7.3-dev.115/phase5_b5_ui_proof.py','u115')
    except FileNotFoundError:raise ValueError('prior reviewed UI engine absent')
    u.extra_b4=load(H/'v2.7.3-dev.114/phase5_b4_ui_extra.py','u114extra')
    return u,b
def multi_catch(u,a,b):
    x,y=u.exhaustive(a),u.exhaustive(b);need(x==y,'complete normal effects/ordered catches')
    catches=u.v.parse(a)[-1];need([x[0] for x in catches]==[x[0] for x in u.v.parse(b)[-1]],'catch order')
    need(set(z[0] for z in catches)=={'Ljava/lang/Exception;','Ljava/lang/LinkageError;'},'exact reviewed catch classes')
    count=0
    for typ in dict.fromkeys(z[0] for z in catches):
        sub=lambda s:'\n'.join(l for l in s.splitlines() if not l.strip().startswith('.catch ') or l.strip().startswith('.catch '+typ+' '))
        aa,bb=sub(a),sub(b);ar,br=u.exhaustive(aa),u.exhaustive(bb);need(ar==br,'isolated catch scope');seen=set()
        for p,e in ar.items():
            for i,(ev,hs) in enumerate(e):
                if not hs:continue
                need(hs==(typ,),'exact handler')
                pre=p[:sum(x[0][0]=='branch' for x in e[:i])]
                if (i,pre) in seen:continue
                seen.add((i,pre));x,y=u.exhaustive(aa,pre,i),u.exhaustive(bb,pre,i);need(x==y,'caught continuation');count+=len(x)
    return len(ar),count
def wide(u):
    cc=u.cc;fn=inspect.getsource(cc.engine);anchor='    s=path.read_text()';need(fn.count(anchor)==1,'engine anchor')
    s1="for i,r in enumerate(regs):put(r,('live',start,i))";s2="if isinstance(x,int) and isinstance(y,int) and kind in ('add-int','sub-int','mul-int'):val="
    fn=fn.replace(anchor,anchor+'\n    assert s.count('+repr(s1)+')==1\n    s=s.replace('+repr(s1)+','+repr("for i,r in enumerate(regs):put(r,('live',start,i),len(entry)>4 and r in entry[4])")+')\n    assert s.count('+repr(s2)+')==1\n    s=s.replace('+repr(s2)+','+repr("if isinstance(x,int) and isinstance(y,int) and kind=='ushr-int':val=(x & 0xffffffff) >> (y & 31)\n            elif isinstance(x,int) and isinstance(y,int) and kind in ('add-int','sub-int','mul-int'):val=")+')')
    cut="events.append((('cutpoint',name,tuple(get(r) for r in regs)),()))"
    replacement="need(all(getwide(r)==get(r) for r in (entry[4] if len(entry)>4 else [])), 'wide cutpoint pair retained')\n            "+cut
    fn=fn.replace(anchor,anchor+'\n    assert s.count('+repr(cut)+')==1\n    s=s.replace('+repr(cut)+','+repr(replacement)+')')
    env=dict(cc.__dict__);exec(fn,env);return env['engine'](Path(cc.__file__).resolve().parents[2]/'v2.7.3-dev.109/tests/proof_engine.py')
def role(u,a,b):
    def split(s):
        m=re.search(r'(?ms)^    (:sswitch_data_\w+)\n    \.sparse-switch\n(.*?)^    \.end sparse-switch\n',s)
        need(m,'exact sparse hash partition');table={int(x,0):y for x,y in re.findall(r'(?m)^        (-?0x[0-9a-f]+) -> (:\w+)$',m[2])}
        switch='    sparse-switch v3, '+m[1];need(s.count(switch)==1 and re.search(r'Ljava/lang/String;->hashCode\(\)I\s+move-result v3',s),'partition uses actual String.hashCode')
        raw=s.replace(m[0],'');return {k:raw.replace(switch,'    goto '+l) for k,l in table.items()}|{None:raw.replace(switch,'    nop')}
    x,y=split(a),split(b);need(set(x)==set(y) and len(x)==7,'all sparse hash buckets and default')
    n=c=0
    for k in x:
        p,e=u.complete_effects(x[k],y[k]);n+=p;c+=e
    return n,c
def prove(u,b5,n,k,a,b):
    cc=u.cc;v=u.v;need(a.splitlines()[0]==b.splitlines()[0],'ABI')
    if cc.norm(v,a)==cc.norm(v,b):return 'exact',0,0
    aa,bb=[cc.as_static(z,'Le/e/a/'+n+';') for z in (a,b)]
    if n=='CompactFeed257' and k.startswith('optionalTooltip284('):
        p,e=multi_catch(u,aa,bb);return 'tooltip-catches',p,e
    if n=='PlaylistChromeD3' and k.startswith('header('):
        ca={':goto_2b':('summary',['v0','v1','v2','v3','v4','v5','v8','v9','v13','v15'],{'v11':0,'v12':('high',0)},{},['v13']),':goto_4c':('filter',['v0','v1','v2','v3','v4','v5','v8','v9','v10','v11','v12','v13','v15'],{}, {},['v13'])};cb={':goto_2c':ca[':goto_2b'],':goto_4d':ca[':goto_4c']}
        q=wide(u);p,e=b5.cut_effects(q,aa,bb,ca,cb,(None,'summary','filter'));return 'wide-header-loop',p,e
    if n=='PlaylistChromeD3$Bar' and k=='onMeasure(II)V':
        base={'v2':0,'v5':1073741824}
        rows=[(':goto_32',':goto_32','measure',['p0','p1','p2','v0','v1','v3','v4'],{'v2':0}),(':goto_41',':goto_40','sum',['p0','p1','p2','v0','v1','v3','v4','v6'],base),(':goto_7c',':goto_7c','layout',['p0','p1','p2','v0','v1','v4','v3','v6','v8','v9','v10'],{**base,'v7':1}),(':goto_7f',':goto_7f','rows',['p0','p1','p2','v0','v1','v6','v9','v2'],{'v5':1073741824}),(':goto_aa',':goto_aa','height',['p0','p1','p2','v0','v1','v6','v9','v2','v11','v12'],{'v5':1073741824}),(':goto_c2',':goto_c2','final',['p0','p1','p2','v0','v1','v6','v9','v2','v11','v12'],{'v5':1073741824})]
        ca={x:(z,r,f) for x,y,z,r,f in rows};cb={y:(z,r,f) for x,y,z,r,f in rows}
        p,e=b5.cut_effects(v,aa,bb,ca,cb,(None,*(z for x,y,z,r,f in rows)));return 'bar-loop',p,e
    if n=='PlaylistChromeD3' and k.startswith('icon('):
        def norm(x):
            if isinstance(x,tuple):
                y=tuple(norm(z) for z in x)
                return (y[0],*sorted(y[1:],key=repr)) if len(y)==3 and y[0]=='and-int' else y
            if isinstance(x,list):return [norm(z) for z in x]
            if isinstance(x,dict):return {k:norm(z) for k,z in x.items()}
            return x
        x,y=u.exhaustive(aa),u.exhaustive(bb);need(norm(x)==norm(y) and not v.parse(aa)[-1] and not v.parse(bb)[-1],'commutative integer AND only');return 'and-commutative',len(x),0
    if n=='MyPageLayout298' and k.startswith('role('):
        p,e=role(u,aa,bb);return 'hash-partition',p,e
    if n=='MyPageLayout298' and k.startswith('select('):
        cs={':goto_8':('loop',['p0','p1','p2','v0','v1','v3'],{'v2':0})};p,e=b5.cut_effects(v,aa,bb,cs,cs,(None,'loop'));return 'selected-loop',p,e
    try:return b5.prove(u,n,k,a,b)
    except Exception:
        try:p,e=u.complete_effects(aa,bb);return 'effects',p,e
        except Exception:return u.extra_b4.proof_extra(u,n,k,a,b)
def verify(root,generated,actual,manifest,group_id):
    u,b5=setup(root);v=u.v;G=Path(generated);A=Path(actual);d=json.loads(Path(manifest).read_text());group=next(g for g in d['groups'] if g['id']==group_id)
    need({p.name:digest(p) for p in G.glob('*.smali')}==group['generated'],'exact generated inventory')
    for n,row in group['owners'].items():
        p=A/(n+'.smali');q=G/(row['generated']+'.smali');x=p.read_text();y=u.alias(q.read_text(),group['aliases'],{})
        need(digest(p)==row['actual_sha256'] and digest(q)==row['generated_sha256'],'definition pins')
        a,b=v.methods(x),v.methods(y);need(len(a)==row['actual_count'] and set(row['methods'])<=set(a)&set(b),'member inventory')
        if row['complete']:
            h=lambda s:[l for l in v.nd(v.M.sub('',s)) if not l.startswith('.source ')]
            need(h(x)==h(y) and set(a)==set(row['methods']) and set(a)<=set(b),'complete field/method ABI')
        for k,z in row['methods'].items():
            aa,bb=a[k],b[k];need(u.sha(aa)==z['actual_sha256'] and u.sha(bb)==z['generated_sha256'],'method pins')
            mode,n1,e=prove(u,b5,n,k,aa,bb);need(mode==z['mode'] and [n1,e]==z['paths'],'method proof')
    print('PASS current UI successor '+group_id,flush=True)
if __name__=='__main__':verify(*sys.argv[1:])
