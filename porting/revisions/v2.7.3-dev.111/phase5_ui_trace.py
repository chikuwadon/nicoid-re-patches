"""Actual AST/source-archive input contract with no duplicate old data trace."""
import hashlib,json,re,subprocess
from pathlib import Path

def need(ok,err):
    if not ok:raise ValueError(err)
def digest(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def arity(sig):
    p=sig[sig.index('(')+1:sig.index(')')]
    return len(re.findall(r'\[*(?:L[^;]+;|[ZBCSIJFD])',p))
def derive(root,manifest):
    root=Path(root);manifest=Path(manifest);s=json.loads(manifest.read_text());parser=manifest.with_name('Phase5UiAst.java')
    sources=[r for g in s['groups'] for r in g['sources']];names={Path(r['path']).name:r for r in sources};need(len(sources)==len(names)==7,'exact current Java sources')
    selected={n:set() for n in names}
    for g in s['groups']:
        for n,row in g['owners'].items():
            filename=n.split('$',1)[0]+'.java'
            for k in row['methods']:
                name=k.split('(',1)[0]
                if name.startswith(('lambda$','access$')) or name=='<clinit>':continue
                selected[filename].add((name,arity(k)))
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
    need(set(got)==set(names),'complete current source AST inventory')
    for n,z in got.items():
        need(digest(root/z['path'])==z['sha256'],'exact reviewed source hash');need(len(z['lambdas'])==len({tuple(a[:2]) for a in z['lambdas']}) and len(z['bodies'])==len({tuple(a['body']) for a in z['bodies']}),'distinct actual AST positions')
    need([x['name'] for z in got.values() for x in z['references']]==['recreate'],'exact natural bound method reference')
    return {'parser_sha256':digest(parser),'sources':got}
def verify(root,manifest):
    s=json.loads(Path(manifest).read_text());actual=derive(root,manifest);need(actual==s['trace'],'exact reviewed actual AST source positions')
    print('PASS Phase5 current 7 source ASTs',sum(len(x['lambdas']) for x in actual['sources'].values()),'natural lambdas and',sum(len(x['bodies']) for x in actual['sources'].values()),'selected method body positions',flush=True)
