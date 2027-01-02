from pathlib import Path
import sys,json,re,hashlib,importlib.util
from typed_effects import engine
def need(x,m):
    if not x:raise ValueError(m)
def sha(x):
    if isinstance(x,Path):x=x.read_bytes()
    if isinstance(x,str):x=x.encode()
    return hashlib.sha256(x).hexdigest()
def load(p,name):
    s=importlib.util.spec_from_file_location(name,p);m=importlib.util.module_from_spec(s);s.loader.exec_module(m);return m
def context(rev):
    mini=load(rev/'v2.7.3-dev.112/tests/verify_mini_background.py','mini_prior')
    c,v,u=mini.engines(rev)
    e=engine(rev/'v2.7.3-dev.109/tests/verify_media.py')
    return mini,c,v,u,e
THROWS='    .annotation system Ldalvik/annotation/Throws;\n        value = {\n            Ljava/lang/Exception;\n        }\n    .end annotation\n'
def proof(n,k,a,g,ctx):
    mini,c,v,u,e=ctx
    if n=='DirectBackground235' and k=='adoptWithoutHost236(Landroid/app/Service;Landroid/view/View;)V':
        # The old private DEX method has no checked-Throws metadata; Java
        # declaration requires it to express the exact rethrow. Retain old
        # approved reflection metadata; only proof projection removes annotation.
        need(THROWS not in a and g.count(THROWS)==1,'exact private source-only Throws metadata scope')
        g=g.replace(THROWS,'',1);mode='private-throws-metadata'
    else:mode='nested-effects'
    aa,gg=c.as_static(a,'Le/e/a/'+n+';'),c.as_static(g,'Le/e/a/'+n+';')
    return [mode,*e.compare(aa,gg,max_branches=30,nested=True)]
def verify(rev,actual,generated,presentation,d):
    ctx=context(rev);mini,c,v,u,e=ctx
    A=Path(actual)/'e/e/a';G=Path(generated)/'e/e/a';P=Path(presentation)/'e/e/a'
    prior=json.loads((rev/'v2.7.3-dev.112/mini-background-ownership.json').read_text())
    residual=json.loads((rev/'v2.7.3-dev.114/playback-residual.json').read_text())
    lastmini=next(x for x in residual['groups'] if x['id']=='mini')
    lastui=next(x for x in residual['groups'] if x['id']=='ui')
    hd=lambda s:[l for l in v.nd(s.split('.method ',1)[0]) if not l.startswith('.source ')]
    counts=[0,0,0];prior_named=0;prior_ui=0
    for n,row in prior['named'].items():
        a=(A/(n+'.smali')).read_text();g=mini.aliases((G/(n+'.smali')).read_text(),prior['active_aliases']);am,gm=v.methods(a),v.methods(g)
        methods={**row['methods'],**lastmini['owners'].get(n,{}).get('methods',{})}
        for k,x in methods.items():
            need(sha(am[k])==x['actual_sha256'],'exact old actual method pin')
            mini.mcomp(am[k],gm[k],n,c,v,u);prior_named+=1
        if row['full'] or n in ('MiniSession225','DirectBackground235'):need(hd(a)==hd(g) and am.keys()==gm.keys(),'complete class metadata/members '+n)
    for n,row in prior['adapter_rows'].items():
        need(sha(G/(row['generated']+'.smali'))==row['generated_sha256'] and sha(A/(n+'.smali'))==row['actual_sha256'],'all 30 prior natural adapter raw pins unchanged')
    ui=json.loads((rev/'v2.7.3-dev.111/phase5-ui-ownership.json').read_text());prior_group=next(x for x in ui['groups'] if x['id']=='presentation')
    for n,row in prior_group['owners'].items():
        a=(A/(n+'.smali')).read_text();g=u.alias((P/(row['generated']+'.smali')).read_text(),prior_group['aliases'],prior_group.get('lambda_aliases',{}));am,gm=v.methods(a),v.methods(g)
        for k,z in row['methods'].items():
            need(sha(am[k])==z['actual_sha256'],'exact precursor UI actual')
            u.proof(n,k,am[k],gm[k],z['mode'],a,g);prior_ui+=1
    n='PlaybackPresentation';a=v.methods((A/(n+'.smali')).read_text());g=v.methods((P/(n+'.smali')).read_text())
    for k,z in lastui['owners'][n]['methods'].items():
        need(sha(a[k])==z['actual_sha256'],'exact predecessor geometry')
        mini.mcomp(a[k],g[k],n,c,v,u);prior_ui+=1
    for group in d['groups']:
        root=G if group['id']=='mini' else P
        need({p.relative_to(root.parents[2]).as_posix():sha(p) for p in root.parents[2].rglob('*.smali')}==group['generated'],'all actual proof D8 definitions exact')
        for n,row in group['owners'].items():
            a=(A/(n+'.smali')).read_text();g=(root/(n+'.smali')).read_text()
            need(sha(a)==row['actual_sha256'] and sha(g)==row['generated_sha256'],'exact actual/generated definition pin')
            if group['id']=='mini':g=mini.aliases(g,prior['active_aliases'])
            am,gm=v.methods(a),v.methods(g)
            need(len(am)==row['actual_count'] and set(am)==set(row['prior_methods'])|set(row['methods'])|set(row['unproven']) and not set(row['methods'])&set(row['prior_methods']) and not (set(row['prior_methods'])|set(row['methods']))&set(row['unproven']),'complete actual partition '+n)
            need(row['complete']==(not row['unproven']),'explicit partial/complete')
            if row['complete']:need(hd(a)==hd(g) and am.keys()==gm.keys(),'full type ABI and declaration metadata')
            for k,z in row['methods'].items():
                need(sha(am[k])==z['actual_sha256'] and sha(gm[k])==z['generated_sha256'],'selected generated method pin '+k)
                p=proof(n,k,am[k],gm[k],ctx);need(p==z['proof'],'complete ordered nested + caught effects '+k)
                counts[0]+=1;counts[1]+=p[1];counts[2]+=p[2]
    need(prior_named==135 and prior_ui==d['previous_ui_method_count'] and counts==d['counts'],'all prior and new selected evidence exact')
    print('PASS later Mini/Direct + pictureBounds',counts,'new methods, two complete source owners; prior 135 named + 30 adapters +',prior_ui,'presentation preserved; no runtime donor',flush=True)
