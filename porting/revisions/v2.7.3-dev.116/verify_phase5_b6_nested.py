"""Reprove all predecessor complete nested ownership with successor source."""
import json,sys
from pathlib import Path
from phase5_b6_ui_proof import setup,prove,digest,need
def verify(root,generated,actual,manifest,group_id):
    R=Path(root);u,p=setup(R);A=Path(actual);G=Path(generated)
    H=R/'porting/revisions'
    prior=json.loads((H/'v2.7.3-dev.114/phase5-b4-ui-ownership.json').read_text())['owners']
    for z in json.loads((H/'v2.7.3-dev.115/phase5-b5-ui-ownership.json').read_text())['groups']:prior.update(z['owners'])
    g=next(z for z in json.loads(Path(manifest).read_text())['groups'] if z['id']==group_id)
    expected={'hybrid':{'CompactFeed257$1','CompactFeed257$2','CompactFeed257$3','CompactFeed257$Glyph'},'playlist':{'PlaylistChromeD3$0','PlaylistChromeD3$1','PlaylistChromeD3$2','PlaylistChromeD3$Center','PlaylistChromeD3$ModeGlyph','PlaylistChromeD3$Shelf'},'layout':{'MyPageLayout298$Bio','MyPageLayout298$Glyph','MyPageLayout298$Row','MyPageLayout298$Service'}}[group_id]
    need({q.name:digest(q) for q in G.glob('*.smali')}==g['generated'],'pinned successor source generation')
    observed=set();methods=paths=caught=0
    for q in sorted(G.glob('*$*.smali')):
        n=g['aliases'].get(q.stem,q.stem)
        if n in g['owners']:continue
        need(n in expected and n not in observed,'exact predecessor nested scope')
        a=A/(n+'.smali');row=prior[n];need(row['complete'] and digest(a)==row['actual_sha256'],'unchanged prior actual owner')
        x,y=a.read_text(),u.alias(q.read_text(),g['aliases'],{})
        am,bm=[u.v.methods(s) for s in (x,y)];need(set(am)==set(bm)==set(row['methods']),'whole nested method inventory')
        h=lambda s:[l for l in u.v.nd(u.v.M.sub('',s)) if not l.startswith('.source ')]
        need(h(x)==h(y),'nested metadata')
        for k in am:
            need(u.sha(am[k])==row['methods'][k]['actual_sha256'],'immutable nested body')
            mode,z,e=prove(u,p,n,k,am[k],bm[k]);methods+=1;paths+=z;caught+=e
        observed.add(n)
    need(observed==expected,'complete predecessor nested types re-proven')
    print('PASS',group_id,len(observed),'existing nested owners',methods,'methods',paths,'normal/loop',caught,'caught',flush=True)
    return len(observed),methods,paths,caught
if __name__=='__main__':verify(*sys.argv[1:])
