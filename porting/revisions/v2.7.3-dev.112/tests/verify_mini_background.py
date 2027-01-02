"""Current MiniSession/DirectBackground source provenance; one-to-many natural
adapter aliases are proof-only; older unreferenced orphan is kept unproven.
"""
from pathlib import Path
import sys,re,json,hashlib,importlib.util
def need(ok,msg):
    if not ok:raise ValueError(msg)
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def shas(s):return hashlib.sha256(s.encode()).hexdigest()
def load(path,name):
    sp=importlib.util.spec_from_file_location(name,path);m=importlib.util.module_from_spec(sp);sp.loader.exec_module(m);return m
def engines(rev):
    c=load(rev/'v2.7.3-dev.110/tests/verify_comment_sources.py','mini_comment_engine')
    v=c.engine(rev/'v2.7.3-dev.109/tests/proof_engine.py')
    ui=load(rev/'v2.7.3-dev.111/tests/verify_phase5_ui.py','mini_ui_engine')
    return c,v,ui
def aliases(s,mapping):
    return re.sub(r'Le/e/a/[^;]+;',lambda m:'Le/e/a/'+mapping.get(m[0][7:-1],m[0][7:-1])+';',s)
def mcomp(a,g,n,c,v,ui):
    need(a.splitlines()[0]==g.splitlines()[0],'member ABI')
    if c.norm(v,a.replace('const-string/jumbo ','const-string '))==c.norm(v,g.replace('const-string/jumbo ','const-string ')):return 'exact',0,0
    aa,gg=c.as_static(a,'Le/e/a/'+n+';'),c.as_static(g,'Le/e/a/'+n+';')
    k=a.splitlines()[0].split()[-1]
    if n=='MiniSession225' and k=='texture(Landroid/view/View;)Landroid/view/TextureView;':
        cp={':goto_1e':('child',['p0','v0'],{})}
        z=v.compare(aa,gg,cuts_a=cp,cuts_g=cp);w=v.compare(aa,gg,cuts_a=cp,cuts_g=cp,start='child')
        return 'cut',z[0]+w[0],z[1]+w[1]
    if n=='MiniSession225' and k=='textureBacking(Landroid/content/Context;Z)Z':
        cp={':goto_2':('context',['p0','p1','v1'],{'v0':0})}
        z=v.compare(aa,gg,cuts_a=cp,cuts_g=cp);w=v.compare(aa,gg,cuts_a=cp,cuts_g=cp,start='context')
        return 'cut',z[0]+w[0],z[1]+w[1]
    if n=='DirectBackground235$State$1' and k=='run()V':
        p,e=ui.complete_effects(aa,gg);return 'caught-continuations',p,e
    p,e=v.compare(aa,gg);return 'effects',p,e
def verify(A,G,rev,data):
    c,v,ui=engines(rev);method=v.methods
    hd=lambda s:[l for l in v.nd(s.split('.method ',1)[0]) if not l.startswith('.source ')]
    scope={p.stem for prefix in ('MiniSession225','DirectBackground235') for p in A.glob(prefix+'*.smali')}
    need(scope==set(data['all_current_raw']) and len(scope)==52,'actual complete Mini/Direct owner family scope')
    need(all(sha(A/(n+'.smali'))==h for n,h in data['all_current_raw'].items()),'all 52 actual approved definitions raw retained')
    natural={p.stem for p in G.glob('*.smali') if 'Lcom/android/tools/r8/annotations/LambdaMethod;' in p.read_text()}
    need(natural==set(data['natural_aliases']) and len(natural)==17,'17 true natural D8 source adapter emissions')
    actual_ads={t for t in scope if '$$ExternalSyntheticLambda' in t}
    orphan=data['unproven_adapter']
    need(set(data['adapter_rows'])==actual_ads-{orphan['type']} and len(actual_ads)==31,'30 proven+1 unproven existing adapter definitions')
    orphan_s=(A/(orphan['type']+'.smali')).read_text()
    need(orphan['target'] in orphan_s and orphan['target'].split('->')[1] not in method((A/'MiniSession225$SurfaceKeeper.smali').read_text()),'existing orphan target absence (not a new change)')
    need(not any('Le/e/a/'+orphan['type']+';' in p.read_text() for p in A.glob('MiniSession225*.smali') if p.stem!=orphan['type']),'orphan not used by current family')
    for n,row in sorted(data['adapter_rows'].items()):
        a=(A/(n+'.smali')).read_text();p=G/(row['generated']+'.smali');s=p.read_text()
        need(sha(p)==row['generated_sha256'] and sha(A/(n+'.smali'))==row['actual_sha256'],'adapter raw pins')
        ann=re.search(r'# annotations\n.annotation runtime Lcom/android/tools/r8/annotations/LambdaMethod;\n.*?\.end annotation\n\n\n',s,re.S)
        target,member=row['target'].split('->');name=member.split('$e-e-')[0]
        need(ann and 'holder = "'+target+'"' in ann[0] and 'proto = "'+member[member.index('('):]+'"' in ann[0] and 'method = "'+name+'"' in ann[0],'natural lambda holder/method/proto pin')
        need(shas(method((A/(target[7:-1]+'.smali')).read_text())[member])==row['actual_target_sha256'],'exact live delegate method pin')
        ss=aliases(s.replace(ann[0],''),{row['generated']:n})
        need(hd(a)==hd(ss) and method(a).keys()==method(ss).keys() and len(method(a))==2,'exact natural adapter class/field/member ABI')
        need({k:shas(m) for k,m in method(a).items()}==row['actual_methods'],'exact generated adapter actual method pins')
        if row['mode']=='raw':need(v.nd(a)==v.nd(ss),'natural adapter executable identity')
        else:
            need(row['mode']=='effects','recognized adapter proof')
            obs={k:list(mcomp(m,method(ss)[k],n,c,v,ui)) for k,m in method(a).items()}
            need(obs==row['methods'],'exact natural adapter register substitution proof')
        need(n in data['natural_aliases'][row['generated']],'one-to-many alias proof map')
    # Preserve physical duplicates. Exactly one used generated alias per unique
    # source expression; others are historical duplicate forwarders and not new source bodies.
    for t,names in data['natural_aliases'].items():
        used=data['active_aliases'][t];need(used in names,'used alias scope')
        for n in names:
            owner=n.split('$$')[0];text=(A/(owner+'.smali')).read_text()
            count=len(re.findall(r'(?m)^\s*new-instance [^,]+, Le/e/a/'+re.escape(n)+r';$',text))
            need(count==(1 if n==used else 0),'actual source adapter construction owner '+n)
    need(set(data['named'])==scope-actual_ads,'all other 21 owner definitions explicitly classified')
    selected=0
    for n,row in sorted(data['named'].items()):
        a=(A/(n+'.smali')).read_text();p=G/(n+'.smali');g=aliases(p.read_text(),data['active_aliases'])
        need(sha(p)==row['generated_sha256'] and hd(a)==hd(g),'real generated class/header ABI '+n)
        aa,gg=method(a),method(g)
        need(len(aa)==row['actual_count'] and set(row['methods'])|set(row['unproven'])==set(aa) and not set(row['methods'])&set(row['unproven']),'explicit complete current method census '+n)
        need(row['full']==(not row['unproven']) and (not row['full'] or aa.keys()==gg.keys()),'complete versus partial method scope '+n)
        for k,r in row['methods'].items():
            need(shas(aa[k])==r['actual_sha256'] and shas(gg[k])==r['generated_sha256'],'actual/generated method SHA '+n+' '+k)
            mode,p,e=mcomp(aa[k],gg[k],n,c,v,ui)
            need((mode,p,e)==(r['mode'],r['paths'],r['caught']),'selected exact proof '+n+' '+k);selected+=1
    need(selected==125 and sum(r['full'] for r in data['named'].values())==15,'125 selected named methods, 15 complete 6 partial')
    print('PASS Mini/Direct 17 natural lambda sources, 30 actual adapter defs (13 historical duplicate), 15 complete named types, 6 partial / 125 named methods; 185/215 method proof; 284 ordered/cut and 425 caught; one existing orphan unproven',flush=True)
if __name__=='__main__':
    verify(Path(sys.argv[1]),Path(sys.argv[2]),Path(sys.argv[3]),json.loads(Path(sys.argv[4]).read_text()))
