"""Scoped semantic mutation refusal on the actual generated sort proof DEX."""
from pathlib import Path
import sys
from sort_proof import engine,prove
def test(revs,actual,generated):
    prev,(m,p)=engine(revs)
    a,b=p.methods(actual.read_text()),p.methods(generated.read_text())
    probes={
        'glassSortPane38':('0x7e024865','0x7e024864'),
        'glassSortGeometry253':('0x7e024865','0x7e024864'),
        'glassBlend23':('0x32','0x31'),
        'glassBox22':('0x800000','0x800001'), # use actual mask below
        'glassCompose258':('0x43d00000','0x43c80000'),
        'glassSort33':('0x7e02485a','0x7e02485b'),
        'cropGeometry261':('0x18','0x17'),
        'glassSortCrop253':('0x2','0x3'),
    }
    probes['glassBox22']=('0xff','0xfe')
    for n,(old,new) in probes.items():
        k=next(x for x in a if x.startswith(n+'('))
        prev.need(old in b[k],'exact negative mutation anchor '+n)
        try:prove(revs,k,a[k],b[k].replace(old,new,1))
        except ValueError:print('PASS reject',n,flush=True)
        else:raise ValueError('semantic mutant accepted '+n)
if __name__=='__main__':test(*map(Path,sys.argv[1:]))
