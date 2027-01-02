"""Pinned real AST body spans and two typed continuation factory lambdas."""
import hashlib,json,re,subprocess
from pathlib import Path
def need(ok,msg):
    if not ok:raise ValueError(msg)
def digest(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def derive(root,manifest):
    root=Path(root);manifest=Path(manifest);d=json.loads(manifest.read_text())
    parser=manifest.parent.parent/'v2.7.3-dev.111/Phase5UiAst.java';sources={Path(r['path']).name:r for r in d['sources']}
    selected={n:set() for n in sources}
    for n,row in d['owners'].items():
        for k in row['methods']:
            name=k.split('(')[0]
            if name.startswith(('access$','lambda$')) or name=='<clinit>':continue
            args=k[k.index('(')+1:k.index(')')]
            arity=len(re.findall(r'\[*(?:L[^;]+;|[ZBCSIJFD])',args))
            selected[n.split('$',1)[0]+'.java'].add((name,arity))
    raw=subprocess.check_output(['java',str(parser),*[str(root/r['path']) for r in d['sources']]],text=True).splitlines()
    got={};current=None
    for line in raw:
        kind,*r=line.split('\t')
        if kind=='file':
            current=r[0];need(current in sources and current not in got,'actual file identity');got[current]={**sources[current],'lambdas':[],'bodies':[]}
        elif kind=='lambda':got[current]['lambdas'].append([int(x) for x in r[0].split(',')])
        elif kind=='method':
            n,a,b=r
            if (n,int(a)) in selected[current] or current=='PopupReturnFactories.java' and n in ('timeout','complete'):
                got[current]['bodies'].append({'name':n,'arity':int(a),'body':[int(x) for x in b.split(',')]})
        else:raise ValueError('unexpected AST row')
    need(set(got)==set(sources) and all(digest(root/r['path'])==r['sha256'] for r in got.values()),'exact actual source inputs')
    for n,r in got.items():
        need(len(r['bodies'])==len({tuple(x['body']) for x in r['bodies']}) and len(r['lambdas'])==len({tuple(x[:2]) for x in r['lambdas']}),'unique real body/λ locations')
    need(d.get('natural_popup_bindings_moved') and set(got)=={'PlaybackTransfer221.java','PopupReturn244.java','TabKeepD7.java'} and len(got['PopupReturn244.java']['lambdas'])==2 and sum(len(r['lambdas']) for r in got.values())==2,'two actual natural popup callsite bindings')
    previous=json.loads((manifest.parent.parent/'v2.7.3-dev.118/state-trace-successor.json').read_text())['trace']['sources']
    from collections import Counter
    for name,r in previous.items():
        if name=='PopupReturnFactories.java':continue
        need(not Counter((x['name'],x['arity']) for x in r['bodies'])-Counter((x['name'],x['arity']) for x in got[name]['bodies']),'retained previous actual named bodies '+name)
    return {'parser_sha256':digest(parser),'sources':got}
def verify(root,manifest):
    d=json.loads(Path(manifest).read_text());need(derive(root,manifest)==d['trace'],'pinned actual AST proof')

if __name__=='__main__':
    import sys
    h=Path(__file__).resolve().parent;p=h/'state-trace-successor.json';root=h.parents[2];d=json.loads(p.read_text())
    if '--initialize' in sys.argv:d['trace']=derive(root,p);p.write_text(json.dumps(d,sort_keys=True,indent=2)+'\n')
    else:verify(root,p)
    print('PASS exact current natural state source AST contract',flush=True)
