"""Direct semantic mutation rejection, without altering actual runtime."""
import json,sys
from pathlib import Path
from phase5_b7_ui_proof import *
def test(root,review,layout,layoutdebug,nico,helper,material,manifest):
    p,u,b=setup(root);A=Path(helper);M=Path(material)
    groups={g['id']:g for g in json.loads(Path(manifest).read_text())['groups']}
    dirs=dict(zip(('review','layout-existing','layout-debug','nico'),map(Path,(review,layout,layoutdebug,nico))))
    probes=[
        ('review','Review181','settings','"Unlimited"','"Limited"'),
        ('review','Review181','control','add-int/lit8 v0, v0, -0x1','add-int/lit8 v0, v0, -0x2'),
        ('review','Review181','seekSummary','Right to skip forward, left to rewind','Right to skip backward, left to rewind'),
        ('layout-existing','MyPageLayout298','addService','const/16 p3, 0x79','const/16 p3, 0x78'),
        ('layout-debug','MyPageLayout298','watchFit','0x7e029812','0x7e029813'),
        ('nico','NicolivePlayerFrame','<init>','add-int/lit8 v0, v0, 0x1','add-int/lit8 v0, v0, 0x2'),
    ]
    for g,n,name,old,new in probes:
        group=groups[g];a=(M if g.startswith('layout') else A)/(n+'.smali')
        q=dirs[g]/(group['owners'][n]['generated']+'.smali')
        am,bm=[u.v.methods(s) for s in [a.read_text(),u.alias(q.read_text(),group['aliases'],{})]]
        k=next(k for k in group['owners'][n]['methods'] if k.startswith(name+'('))
        x,y=am[k],bm[k];need(y.count(old)==1,'negative mutation anchor')
        try:prove(root,u,p,b,n,k,x,y.replace(old,new,1))
        except ValueError:pass
        else:raise ValueError('accepted semantic mutation '+n+' '+k)
        print('PASS reject',n,k,flush=True)
    n='Review181$$ExternalSyntheticLambda0';r=groups['review'];x=(A/(n+'.smali')).read_text();y=u.alias((dirs['review']/(r['owners'][n]['generated']+'.smali')).read_text(),r['aliases'],{})
    # Only compiler metadata may be normalized, and only if it points to
    # the actual exact invoked member. A misleading metadata target must fail.
    need(y.count('method = "lambda$0"')==1,'compiler metadata mutation anchor')
    try:adapter_header(u,n,x,y.replace('method = "lambda$0"','method = "lambda$1"',1))
    except ValueError:pass
    else:raise ValueError('accepted false compiler target metadata')
    print('PASS reject false adapter metadata',flush=True)
if __name__=='__main__':test(*sys.argv[1:])
