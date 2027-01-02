"""Real current Mini/Direct complete Session+State source and actual D8 equivalence.
The predecessor proof is reused: all generated types and every previously
selected executable method/metadata must be identical to its pinned output.
"""
from pathlib import Path
import sys,json,importlib.util

def predecessor(rev):
    path=rev/'v2.7.3-dev.115/tests';sys.path.insert(0,str(path))
    spec=importlib.util.spec_from_file_location('mini_predecessor_proof',path/'verify_mini_next.py');m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m);return m
PLAN={'MiniSession225$Session':{'apply(F)V','attach(Landroid/app/Activity;)V'},'DirectBackground235$State':{'apply(F)V','attach(Landroid/app/Activity;)V'}}
def verify(rev,actual,generated,previous,d):
    p=predecessor(rev); need=p.need;sha=p.sha;ctx=p.context(rev);mini,c,v,u,e=ctx
    prev=json.loads((rev/'v2.7.3-dev.115/mini-next-ownership.json').read_text());old=next(x for x in prev['groups'] if x['id']=='mini');alias=json.loads((rev/'v2.7.3-dev.112/mini-background-ownership.json').read_text())['active_aliases']
    G=Path(generated);P=Path(previous);A=Path(actual)/'e/e/a';pin=lambda root:{x.relative_to(root).as_posix():sha(x) for x in root.rglob('*.smali')}
    oldpins=pin(P);newpins=pin(G);need(oldpins==old['generated'] and newpins==d['generated'],'exact predecessor and current generated D8 types')
    modified={'e/e/a/'+n+'.smali' for n in PLAN};need(set(oldpins)==set(newpins) and {n for n in oldpins if oldpins[n]!=newpins[n]}==modified,'only two proof definitions can differ from validated predecessor')
    hd=lambda s:s.split('.method ',1)[0];counts=[0,0,0];before=sum(len(x['prior_methods'])+len(x['methods']) for n,x in old['owners'].items() if n in PLAN)
    need(set(d['owners'])==set(PLAN) and len(oldpins)==39,'exact two completed types')
    for n,newkeys in PLAN.items():
        k='e/e/a/'+n+'.smali';prior=(P/k).read_text();curr=(G/k).read_text();act=(A/(n+'.smali')).read_text()
        need(hd(prior)==hd(curr) and sha(act)==d['owners'][n]['actual_sha256'],'all prior generated metadata and actual owner raw')
        pm,gm0,am=v.methods(prior),v.methods(curr),v.methods(act)
        need(pm.keys()==gm0.keys()==am.keys() and {k for k in pm if pm[k]!=gm0[k]}==newkeys,'all unchanged predecessor method bodies literally identical, same full actual ABI')
        row=d['owners'][n];need(set(row['prior_methods'])|newkeys==set(am) and set(row['methods'])==newkeys and row['complete'] and len(am)==row['actual_count'] and not row['unproven'],'no unproven Session/State method remains')
        gm=v.methods(mini.aliases(curr,alias));need([l for l in v.nd(hd(act)) if not l.startswith('.source ')]==[l for l in v.nd(hd(mini.aliases(curr,alias))) if not l.startswith('.source ')],'complete actual class metadata')
        for key in sorted(newkeys):
            z=row['methods'][key];need(sha(am[key])==z['actual_sha256'] and sha(gm[key])==z['generated_sha256'],'exact new actual/generated method pin');x=p.proof(n,key,am[key],gm[key],ctx);need(x==z['proof'],'new ordered proof exact')
            counts[0]+=1;counts[1]+=x[1];counts[2]+=x[2]
    need(counts==d['counts']==[4,725,1632] and before==41,'all four current methods plus earlier 41 proofs retained')
    print('PASS complete Mini/Direct State+Session 45/45 methods, 4 new [725 normal +1632 caught], predecessor generated variants/adapters raw exact',flush=True)
