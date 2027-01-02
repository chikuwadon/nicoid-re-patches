"""Negative oracle probes; actual/generated inputs, no runtime changes."""
import sys
from pathlib import Path
from phase5_b6_ui_proof import setup,prove,need
def test(root,base,actual,material):
    u,p=setup(root);base=Path(base);actual=Path(actual);material=Path(material)
    probes=[
        ('hybrid','CompactFeed257','optionalTooltip284','Ljava/lang/LinkageError;','Ljava/lang/RuntimeException;'),
        ('hybrid','CompactFeed257','eventTime269','const-wide/32 v2, 0xea60','const-wide/32 v2, 0xea61'),
        ('playlist','PlaylistChromeD3$Bar','onMeasure','add-int/lit8 v11, v11, 0x1','add-int/lit8 v11, v11, 0x2'),
        ('playlist','PlaylistChromeD3','header','const-wide/16 v11, 0x0','const-wide/16 v11, 0x1'),
        ('layout','MyPageLayout298','role','const/16 v1, 0x2f','const/16 v1, 0x2e')]
    for g,n,key,old,new in probes:
        q=base/g/'decoded'/'e/e/a'/(n+'.smali');a=(material if g=='layout' else actual)/(n+'.smali')
        x,y=[next((k,v) for k,v in u.v.methods(f.read_text()).items() if k.startswith(key+'(')) for f in (a,q)]
        k,aa=x;j,bb=y;need(k==j and bb.count(old)==1,'negative mutation anchor')
        try:prove(u,p,n,k,aa,bb.replace(old,new,1))
        except ValueError:pass
        else:raise ValueError('semantic mutant accepted '+n+' '+k)
        print('PASS reject',n,k,flush=True)
if __name__=='__main__':test(*sys.argv[1:])
