"""The newly proven mode must remain exact, including allocation order."""
import sys
from pathlib import Path
from phase5_b8_mypage_proof import setup,need
def test(root,actual,generated):
    p7,p6,u,b5=setup(root);k='mode(Landroid/widget/CheckBox;ILjava/lang/String;)V'
    a,b=[u.v.methods((Path(p)/'PlaylistChromeD3.smali').read_text())[k] for p in (actual,generated)]
    x,y=[u.cc.norm(u.v,s) for s in (a,b)];need(x==y,'exact baseline')
    i=y.index('new-instance p2, Landroid/content/res/ColorStateList;')
    need(y[i+1]=='new-array v1, v2, [I','actual allocation anchor')
    mutant=y[:];mutant[i],mutant[i+1]=mutant[i+1],mutant[i]
    need(x!=mutant,'must reject allocation order mutation')
    need(y.count('const v6, 0x10100a0')==1,'actual selected-state anchor')
    mutant=[l.replace('const v6, 0x10100a0','const v6, 0x10100a1') for l in y]
    need(x!=mutant,'must reject state mutation')
    print('PASS reject allocation order and checked-state semantic changes')
if __name__=='__main__':test(*sys.argv[1:])
