"""Pinned source-only continuation of approved playback owners. No Smali donor."""
from pathlib import Path
import sys,re,json,hashlib,importlib.util
def load(path,name):
    s=importlib.util.spec_from_file_location(name,path);m=importlib.util.module_from_spec(s);s.loader.exec_module(m);return m
def sha(x):
    if isinstance(x,Path):x=x.read_bytes()
    if isinstance(x,str):x=x.encode()
    return hashlib.sha256(x).hexdigest()
def need(x,msg):
    if not x:raise ValueError(msg)
def engines(rev):
    mini=load(rev/'v2.7.3-dev.112/tests/verify_mini_background.py','mini113')
    c,v,u=mini.engines(rev)
    state=load(rev/'v2.7.3-dev.112/tests/verify_playback_current.py','state113')
    return mini,c,v,u,state
def method_proof(n,k,a,g,group,eng):
    mini,c,v,u,state=eng
    if (n,k)==('PlayerIcons','fullscreenIcon(Landroid/view/View;)Z'):
        aa,gg=c.as_static(a,'Le/e/a/'+n+';'),c.as_static(g,'Le/e/a/'+n+';')
        return ['cut',*u.cuts(aa,gg,':goto_2e',':goto_2e',['p0'],['p0'],{'v0':0},{'v0':0})]
    if (n,k)==('PlayerIcons$Icon','iconOwner()Landroid/view/View;'):
        aa,gg=c.as_static(a,'Le/e/a/'+n+';'),c.as_static(g,'Le/e/a/'+n+';')
        return ['cut',*u.cuts(aa,gg,':goto_10',':goto_e',['p0','v0'],['p0','v0'])]
    return list(mini.mcomp(a,g,n,c,v,u))
def verify_pair(rev,actual,roots,d):
    eng=engines(rev);mini,c,v,u,state=eng
    A=Path(actual)/'e/e/a'
    oldmini=json.loads((rev/'v2.7.3-dev.112/mini-background-ownership.json').read_text())
    oldstate=json.loads((rev/'v2.7.3-dev.112/playback-current.json').read_text())
    oldui=json.loads((rev/'v2.7.3-dev.111/phase5-ui-ownership.json').read_text())
    prior=json.loads((rev/'v2.7.3-dev.112/phase5-scope.json').read_text())
    selected_prior=prior['phase5_partial_selected_methods']
    total=normal=caught=0
    for group in d['groups']:
        name=group['id'];root=Path(roots[name])/'e/e/a'
        need({p.relative_to(root.parent.parent).as_posix():sha(p) for p in root.parent.parent.rglob('*.smali')}==group['generated'],'exact generated DEX type pins '+name)
        for n,row in group['owners'].items():
            a=(A/(n+'.smali')).read_text();g=(root/(n+'.smali')).read_text()
            need(sha(a)==row['actual_sha256'] and sha(g)==row['generated_sha256'],'raw current/generated owner pins '+n)
            if name=='mini':g=mini.aliases(g,oldmini['active_aliases'])
            ma,mg=v.methods(a),v.methods(g)
            t='Le/e/a/'+n+';'
            need(len(ma)==row['actual_count'] and set(ma)==set(row['methods'])|set(row['prior_methods'])|set(row['unproven']) and not set(row['methods'])&set(row['prior_methods']) and not (set(row['methods'])|set(row['prior_methods']))&set(row['unproven']),'complete actual method partition '+t)
            need(set(row['prior_methods'])==set(selected_prior[t]),'previous selected owner set pin '+t)
            need(row['complete']==(not row['unproven']),'no blanket complete declaration')
            if row['complete']:
                hd=lambda s:[l for l in v.nd(s.split('.method ',1)[0]) if not l.startswith('.source ')]
                need(hd(a)==hd(g) and set(ma)==set(mg),'full fields/annotations/method inventory '+n)
            for k,m in row['methods'].items():
                need(sha(ma[k])==m['actual_sha256'] and sha(mg[k])==m['generated_sha256'],'real selected method pins')
                proof=method_proof(n,k,ma[k],mg[k],name,eng)
                need(proof==m['proof'],'ordered effects or exact code '+k);total+=1;normal+=proof[1];caught+=proof[2]
    # Independently preserve the previous methods on the actual new source
    # (Mini and UI use new proof output, state uses release output in addition to
    # reviewed debug output; reasons: shared-state repeated reads remain exact in debug).
    count=[0,0,0]
    for n,row in oldmini['named'].items():
        a=v.methods((A/(n+'.smali')).read_text());g=v.methods(mini.aliases((Path(roots['mini'])/'e/e/a'/(n+'.smali')).read_text(),oldmini['active_aliases']))
        for k,p in row['methods'].items():
            need(sha(a[k])==p['actual_sha256'],'prior actual method pin')
            need(sha(g[k])==p['generated_sha256'] or list(mini.mcomp(a[k],g[k],n,c,v,u))[0] in ('exact','effects','cut','caught-continuations'),'prior source proof');count[0]+=1
    for n,row in oldstate['owners'].items():
        a=(A/(n+'.smali')).read_text();g=(Path(roots['state-release'])/'e/e/a'/(n+'.smali')).read_text();am,gm=v.methods(a),v.methods(g)
        for k,p in row['methods'].items():
            need(sha(am[k])==p['actual_sha256'],'prior actual method pin')
            state.proof(n,k,am[k],gm[k],a,g,p['mode']);count[1]+=1
    for oldgroup in oldui['groups']:
        if oldgroup['id'] not in ('icons','presentation'):continue
        for n,row in oldgroup['owners'].items():
            a=(A/(n+'.smali')).read_text();g=u.alias((Path(roots['ui'])/'e/e/a'/(row['generated']+'.smali')).read_text(),oldgroup['aliases'],oldgroup.get('lambda_aliases',{}));ma,mg=v.methods(a),v.methods(g)
            for k,p in row['methods'].items():
                need(sha(ma[k])==p['actual_sha256'],'prior actual method pin')
                u.proof(n,k,ma[k],mg[k],p['mode'],a,g);count[2]+=1
    need(count==[125,55,39] and [total,normal,caught]==d['counts'],'all prior/new selected method witnesses')
    print(f'PASS playback residual 27 methods / 2 full new lifecycle types; {normal} normal/cut, {caught} caught; prior selected method proofs 125+55+39 unchanged, no runtime donor',flush=True)
