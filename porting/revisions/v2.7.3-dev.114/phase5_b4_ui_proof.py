"""Phase5 batch4 byte-retained UI source ownership. No runtime donor."""
import hashlib,importlib.util,json,re,sys
from pathlib import Path
from phase5_b4_ui_extra import proof_extra
def load_prior(root):
    p=Path(root)/'porting/revisions/v2.7.3-dev.111/tests/verify_phase5_ui.py'
    spec=importlib.util.spec_from_file_location('prior_ui111',p);u=importlib.util.module_from_spec(spec);spec.loader.exec_module(u);return u
def need(ok,err):
    if not ok:raise ValueError(err)
def digest(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def verify_group(root,generated,helper,material,manifest):
    u=load_prior(root);v=u.v;cc=u.cc;G=Path(generated);A=Path(helper);M=Path(material)
    d=json.loads(Path(manifest).read_text())
    need(d['no_runtime_donor'] is True and d['accepted_candidate']=='f88f87bb5a22c0a19c1fc6147632741ca0624a3e7fc1cce1f78b3b844f416215','exact approved scope')
    need({p.name:digest(p) for p in G.glob('*.smali')}==d['generated'],'actual D8 generated definition inventory and SHA')
    count=full=paths=caught=0
    for n,row in sorted(d['owners'].items()):
        parent=M if row['member']=='nicoid/material-slider.mpe' else A
        p=parent/(n+'.smali');q=G/(row['generated']+'.smali');x=p.read_text();raw=q.read_text();y=u.alias(raw,d['aliases'],{})
        need(digest(p)==row['actual_sha256'] and digest(q)==row['generated_sha256'],'exact actual/generated definition '+n)
        a,b=v.methods(x),v.methods(y)
        need(len(a)==row['actual_count'] and set(row['methods'])<=set(a)&set(b),'method scope '+n)
        if row['complete']:
            header=lambda s:[l for l in v.nd(v.M.sub('',s)) if not l.startswith('.source ')]
            need(header(x)==header(y) and set(row['methods'])==set(a)==set(b),'complete header/member ABI '+n)
            full+=1
        for k,z in row['methods'].items():
            aa,bb=a[k],b[k]
            need(aa.splitlines()[0]==bb.splitlines()[0] and u.sha(aa)==z['actual_sha256'] and u.sha(bb)==z['generated_sha256'],'method ABI and hash '+n+' '+k)
            mode=z['mode']
            if mode=='exact':
                need(cc.norm(v,aa)==cc.norm(v,bb),'exact retained method '+n+' '+k);p1=e1=0
            elif mode=='effects':
                p1,e1=u.complete_effects(cc.as_static(aa,'Le/e/a/'+n+';'),cc.as_static(bb,'Le/e/a/'+n+';'))
            else:
                kind,p1,e1=proof_extra(u,n,k,aa,bb);need(kind==mode,'exact reviewed optimizer mode')
            need([p1,e1]==z['paths'],'proof result '+n+' '+k)
            paths+=p1;caught+=e1;count+=1
    need((full,count,paths,caught)==(14,102,92,27),'exact complete/partial/method/path scope')
    for n,row in d['unproved'].items():
        parent=M if row['member']=='nicoid/material-slider.mpe' else A
        p=parent/(n+'.smali');need(digest(p)==row['actual_sha256'] and len(v.methods(p.read_text()))==row['actual_count'],'retained unowned definition '+n)
    print('PASS Phase5 batch4 UI 14 full +6 partial, 102 methods, 92 ordered/cutpoint paths, 27 caught paths, two unowned types retained',flush=True)
    return {'complete':full,'partial':len(d['owners'])-full,'methods':count,'paths':paths,'caught':caught}
if __name__=='__main__':verify_group(*sys.argv[1:])
