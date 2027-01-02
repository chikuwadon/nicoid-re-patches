"""Exact current/predecessor Java spans for all inherited nested catalog types."""
from pathlib import Path
import hashlib,json,re,sys

def need(ok,msg):
    if not ok:raise ValueError(msg)

def span(source,anchor,index):
    # Anchor occurrences are required to match actual syntax, not occurrences
    # merely in comments or quoted literals. All anchors are manifest-pinned.
    tok=re.compile(r'/\*.*?\*/|//[^\n]*|"(?:\\.|[^"\\])*"|\'(?:\\.|[^\'\\])*\'|[{}]',re.S)
    tokens=list(tok.finditer(source))
    inert=[(t.start(),t.end()) for t in tokens if t.group() not in ('{','}')]
    starts=[m.start() for m in re.finditer(re.escape(anchor),source)
            if not any(a<=m.start()<b for a,b in inert)]
    need(isinstance(index,int) and 0<=index<len(starts),'missing nested source anchor')
    start=starts[index]
    depth=0;found=False
    for token in tokens:
        if token.start()<start:continue
        s=token.group()
        if s=='{':depth+=1;found=True
        elif s=='}':
            need(found and depth>0,'malformed nested span')
            depth-=1
            if depth==0:return source[start:token.end()]
    raise ValueError('unterminated nested source span')

def verify(repo,manifest):
    root=Path(repo);d=json.loads(Path(manifest).read_text());sources={}
    for owner,row in d['sources'].items():
        paths=(root/row['prior_source']['path'],root/row['path'])
        values=[]
        for p,pin in zip(paths,(row['prior_source']['sha256'],row['sha256'])):
            raw=p.read_bytes();need(hashlib.sha256(raw).hexdigest()==pin,'source pin drift '+owner);values.append(raw.decode())
        sources[owner]=values
    nested=d['nested'];need(set(nested)=={'CatalogReorder98$1','CatalogReorder98$Item'}|{'PlaylistCatalogD2$'+n for n in ('1','2','3','4','Cover','Entry','Labels','Tail','Tools')},'nested source scope drift')
    for name,row in nested.items():
        source_pair=sources[name.split('$')[0]]
        prev,current=[span(t,row['source_body_anchor'],row['source_body_index']) for t in source_pair]
        need(prev==current and hashlib.sha256(prev.encode()).hexdigest()==row['source_body_sha256'],'nested source body drift '+name)
    print('PASS 11 exact predecessor/current nested catalog source spans')
    return len(nested)

if __name__=='__main__':verify(*sys.argv[1:])
