"""dev119 current source proof; immutable public-parent canonical history."""
import argparse,copy,importlib.util,json,sys,tempfile,time
from pathlib import Path
from zipfile import ZipFile
HERE=Path(__file__).resolve().parent;REV=HERE.parent;ROOT=REV.parents[1]
spec=importlib.util.spec_from_file_location('accepted118',REV/'v2.7.3-dev.118/compose.py')
accepted=importlib.util.module_from_spec(spec);spec.loader.exec_module(accepted)
prior=accepted.prior;ENGINE=accepted.ENGINE;need=accepted.need;sha=accepted.sha;run=accepted.run;PARENT=accepted.PARENT;BASE=accepted.BASE;edit=accepted.edit;BR=accepted.BR;CARD=accepted.CARD;VER=accepted.VER;typ=accepted.typ
VERSION='2.7.3-dev.119';ACCEPTED='da22e7446c9694da2a2c1c94c346a0c43aa5f2f023bc14248b12708118624290'
sys.path.insert(0,str(HERE))
def final(helper,material):
    accepted.final(helper,material)
    from priority_final_owner import final as final_current
    final_current(helper,material)
def reviewed_successor(parent,cache,area,raw118,history,old114,old115,old116,old117,old118):
    lock=json.loads((REV/'v2.7.3-dev.118/candidate.json').read_text())
    need(lock['mpp']==ACCEPTED and sha(raw118)==lock['raw'],'exact dev118 canonical raw checkpoint; no private MPP input')
    stage=area/'phase5-batch9';stage.mkdir();base=old114/'fix113';prev=old118/'phase5-batch8/overlay'
    root=prev/'after';dex=prev/'output.dex';native=base/'overlay-native/after'
    material=history/'batch6/before-material';public=history/'batch6/before-helper';abi=history/'batch6/mixed/compiler-only.jar';current=base/'bridge/abi.jar';oldcurrent=history/'batch11/catalog/current-helper-abi.jar';cp=prior.previous.prior.ensure(cache);tool=base/'tool'
    for n,row in lock['scopes']['helper'].items():need(sha(root/(n[1:-1]+'.smali'))==row['after'],'exact 118 mounted helper')
    for n,row in lock['scopes']['native'].items():need(sha(native/(n[1:-1]+'.smali'))==row['after'],'exact integrated dev113 native partial')
    with ZipFile(raw118) as z:
        need(dex.read_bytes()==z.read('nicoid/helpers.mpe') and (base/'overlay-native/output.dex').read_bytes()==z.read('nicoid/method-delta.dex'),'actual approved runtime payload')
        need(z.read('nicoid/material-slider.mpe')==(history/'batch6/material.dex').read_bytes(),'unchanged material')
    t=time.monotonic()
    from priority_final_owner import verify_current
    verify_current(parent,cache,stage,history,old114,old115,old116,old117,old118,root,material,native,abi,current,oldcurrent,public,run,cp)
    print('PROFILE complete Phase5 ninth current source proof',round(time.monotonic()-t,3),flush=True)
    return finish(parent,cache,area,raw118,history,old114,old118)
def finish(parent,cache,area,raw118,history,old114,old118):
    lock=json.loads((REV/'v2.7.3-dev.118/candidate.json').read_text());need(sha(raw118)==lock['raw'],'exact previous canonical')
    stage=area/'phase5-batch9';base=old114/'fix113';prev=old118/'phase5-batch8/overlay';root=prev/'after';dex=prev/'output.dex';material=history/'batch6/before-material';cp=prior.previous.prior.ensure(cache);tool=base/'tool'
    donor=stage/'donor';f=donor/(VER+'.smali');f.parent.mkdir(parents=True);f.write_text(edit.once((root/(VER+'.smali')).read_text(),'"2.7.3-dev.118"','"'+VERSION+'"'))
    dest=stage/'overlay';dest.mkdir();helper=ENGINE.dex_set(dex,root,dest,donor,{typ(VER)},set(),cp,tool)
    a,b=ENGINE.census(root),ENGINE.census(dest/'after');need(a.keys()==b.keys() and {k for k in a if a[k]!=b[k]}=={typ(VER)},'only version actual runtime difference')
    final(dest/'after',material);scopes=copy.deepcopy(lock['scopes']);scopes['helper'][typ(VER)]['after']=b[typ(VER)]
    raw=area/'candidate119.raw'
    with ZipFile(raw118) as z,ZipFile(raw,'x') as output:
        m=z.read('META-INF/MANIFEST.MF');needle=b'\r\nVersion: 2.7.3-dev.118\r\n';need(m.count(needle)==1,'exact predecessor manifest')
        changes={'nicoid/helpers.mpe':helper,'META-INF/MANIFEST.MF':m.replace(needle,b'\r\nVersion: 2.7.3-dev.119\r\n')};output.comment=z.comment
        for info in z.infolist():output.writestr(copy.copy(info),changes.get(info.filename,z.read(info)),compresslevel=9)
    return raw,scopes
def compose_raw(parent,cache,area):
    raw,scopes=accepted.compose_raw(parent,cache,area);lock=json.loads((REV/'v2.7.3-dev.118/candidate.json').read_text())
    need(sha(raw)==lock['raw'] and scopes==lock['scopes'],'exact canonical dev118 predecessor')
    return reviewed_successor(parent,cache,area,raw,area,area,area,area,area,area)
def pack(parent,cache,raw,scopes,out,initialize=False):
    lock={} if initialize else json.loads((HERE/'candidate.json').read_text())
    digest=sha(raw);need(initialize or (digest==lock['raw'] and scopes==lock['scopes']),'exact current candidate')
    packer=prior.module('pack119',REV/'v2.6.4-dev.19/reproduce.py')
    if initialize:packer.pack(REV/'v2.6.4-dev.19',cache,raw,digest,out)
    else:packer.pack(REV/'v2.6.4-dev.19',cache,raw,digest,out,parent=parent,parent_sha=BASE,output_sha=lock['mpp'])
    with ZipFile(raw) as a,ZipFile(out) as b:need(a.namelist()==b.namelist() and all(a.read(n)==b.read(n) for n in a.namelist()),'compression preserves payload')
    result={'mpp':sha(out),'bytes':out.stat().st_size,'raw':digest,'scopes':scopes,'owners':scopes['helper']}
    if initialize:(HERE/'candidate.json').write_text(json.dumps(result,sort_keys=True,indent=2)+'\n')
    else:need(result==lock,'exact current candidate lock')
    print('CANDIDATE',json.dumps(result,sort_keys=True),flush=True)
def build(parent,cache,out,initialize=False):
    need(out.resolve()==out and not out.exists() and not out.is_relative_to(cache),'safe output')
    with tempfile.TemporaryDirectory(dir=out.parent) as t:
        raw,scopes=compose_raw(parent,cache,Path(t));pack(parent,cache,raw,scopes,out,initialize)
if __name__=='__main__':
    ap=argparse.ArgumentParser()
    for n in ('parent','cache','out'):ap.add_argument(n,type=Path)
    ap.add_argument('--initialize',action='store_true');a=ap.parse_args();build(a.parent.resolve(),a.cache.resolve(),a.out.resolve(),a.initialize)
