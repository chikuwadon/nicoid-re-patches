"""AST and actual CodeQL trace source contract; no unowned method claim."""
import hashlib,json,re,subprocess
from pathlib import Path
def need(ok,err):
    if not ok:raise ValueError(err)
def digest(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def arity(sig):return len(re.findall(r'\[*(?:L[^;]+;|[ZBCSIJFD])',sig[sig.index('(')+1:sig.index(')')]))
def derive(root,manifest):
    root=Path(root);manifest=Path(manifest);d=json.loads(manifest.read_text());parser=manifest.with_name('Phase5B4UiAst.java')
    sources=d['sources'];names={Path(r['path']).name:r for r in sources}
    need(len(sources)==len(names)==5,'five reviewed Java views')
    selected={n:set() for n in names}
    for n,row in d['owners'].items():
        for k in row['methods']:
            name=k.split('(',1)[0]
            if name.startswith(('lambda$','access$')) or name=='<clinit>':continue
            selected[n.split('$',1)[0]+'.java'].add((name,arity(k)))
    rows=subprocess.check_output(['java',str(parser),*[str(root/r['path']) for r in sources]],text=True,encoding='utf-8').splitlines()
    got={};current=None
    for l in rows:
        kind,*r=l.split('\t')
        if kind=='file':
            current=r[0];need(current in names and current not in got,'actual AST path inventory');got[current]={'path':names[current]['path'],'sha256':names[current]['sha256'],'lambdas':[],'references':[],'bodies':[]}
        elif kind=='lambda':got[current]['lambdas'].append([int(x) for x in r[0].split(',')])
        elif kind=='reference':got[current]['references'].append({'name':r[0],'body':[int(x) for x in r[1].split(',')]})
        elif kind=='method':
            n,a,b=r
            if (n,int(a)) in selected[current]:got[current]['bodies'].append({'name':n,'arity':int(a),'body':[int(x) for x in b.split(',')]})
        else:raise ValueError('unexpected AST row')
    need(set(got)==set(names),'all actual source ASTs')
    for n,z in got.items():
        need(digest(root/z['path'])==z['sha256'],'reviewed source SHA')
        need(len(z['lambdas'])==len({tuple(a[:2]) for a in z['lambdas']}) and len(z['bodies'])==len({tuple(a['body']) for a in z['bodies']}),'distinct source positions')
    need(sum(len(z['lambdas']) for z in got.values())==10,'10 natural lambda ASTs')
    need([x['name'] for z in got.values() for x in z['references']]==['recreate'],'one retained method reference')
    return {'parser_sha256':digest(parser),'sources':got}
def verify(root,manifest):
    d=json.loads(Path(manifest).read_text());actual=derive(root,manifest);need(actual==d['trace'],'exact reviewed actual AST source positions')
    print('PASS Phase5 batch4 UI actual AST',sum(len(z['lambdas']) for z in actual['sources'].values()),'lambdas and',sum(len(z['bodies']) for z in actual['sources'].values()),'method body positions')
