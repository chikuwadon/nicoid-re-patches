"""dev114 selected Java provenance; regenerate accepted dev113 from public parent only."""
import argparse,copy,importlib.util,json,sys,tempfile,time
from pathlib import Path
from zipfile import ZipFile
HERE=Path(__file__).resolve().parent;REV=HERE.parent;ROOT=REV.parents[1]
spec=importlib.util.spec_from_file_location('approved113',REV/'v2.7.3-dev.113/compose.py')
approved=importlib.util.module_from_spec(spec);spec.loader.exec_module(approved)
prior=approved.prior;ENGINE=approved.ENGINE;need=approved.need;sha=approved.sha;run=approved.run;PARENT=approved.PARENT;BASE=approved.BASE;edit=approved.edit;BR=approved.BR;CARD=approved.CARD;VER=approved.VER;typ=approved.typ
VERSION='2.7.3-dev.114';ACCEPTED='f88f87bb5a22c0a19c1fc6147632741ca0624a3e7fc1cce1f78b3b844f416215'
sys.path.insert(0,str(HERE))
from playback_residual_owner import PlaybackResidualOwner
from current_ui_owner import CurrentUiOwner
def residual():return PlaybackResidualOwner(ROOT,PARENT,ACCEPTED)
def selected_ui():return CurrentUiOwner()
def reviewed_successor(parent,cache,area,raw113,history):
    lock=json.loads((REV/'v2.7.3-dev.113/candidate.json').read_text())
    need(lock['mpp']==ACCEPTED and sha(raw113)==lock['raw'],'exact approved dev113 raw checkpoint; no private MPP inputs')
    stage=area/'phase5-batch4';stage.mkdir();base=area/'fix113'
    root=base/'overlay-helper/after';dex=base/'overlay-helper/output.dex'
    material=history/'batch6/before-material';abi=history/'batch6/mixed/compiler-only.jar';current=base/'bridge/abi.jar';cp=prior.previous.prior.ensure(cache);tool=base/'tool'
    for n,row in lock['scopes']['helper'].items():need(sha(root/(n[1:-1]+'.smali'))==row['after'],'exact approved current helper')
    for n,row in lock['scopes']['native'].items():need(sha(base/'overlay-native/after'/(n[1:-1]+'.smali'))==row['after'],'exact approved native partial')
    with ZipFile(raw113) as z:
        need(dex.read_bytes()==z.read('nicoid/helpers.mpe') and (base/'overlay-native/output.dex').read_bytes()==z.read('nicoid/method-delta.dex'),'approved current helper and native payload')
        need(z.read('nicoid/material-slider.mpe')==(history/'batch6/material.dex').read_bytes(),'unchanged material payload')
    # Prior source proof programs are identical pinned compile-only inputs; no generated donor.
    oldcurrent=history/'batch11/catalog/current-helper-abi.jar'
    support={'mini':[history/'phase5-batch3/mini/support/video',history/'phase5-batch3/mini/support/state',abi],
       'state':[history/'phase5-batch3/current/abi/program',oldcurrent,abi],
       'ui':[history/'phase5-batch2/ui/stub',oldcurrent,abi]}
    t=time.monotonic();residual().verify(cache,stage/'residual',support,root,run,cp)
    run(sys.executable,'-B',HERE/'tests/test_residual_negative.py',root,REV,stage/'residual')
    print('PROFILE residual source proof seconds',round(time.monotonic()-t,3),flush=True)
    selected_ui().verify_nested(history/'phase5-batch3/current/abi/sdk.dex',stage/'floating-target',run,cp)
    t=time.monotonic();selected_ui().verify(cache,stage/'current-ui',abi,current,root,material,run,cp)
    print('PROFILE selected UI source proof seconds',round(time.monotonic()-t,3),flush=True)
    donor=stage/'donor';f=donor/(VER+'.smali');f.parent.mkdir(parents=True);old=root/(VER+'.smali');f.write_text(edit.once(old.read_text(),'"2.7.3-dev.113"','"'+VERSION+'"'))
    dest=stage/'overlay';dest.mkdir();helper=ENGINE.dex_set(dex,root,dest,donor,{typ(VER)},set(),cp,tool)
    a,b=ENGINE.census(root),ENGINE.census(dest/'after');need(a.keys()==b.keys() and {k for k in a if a[k]!=b[k]}=={typ(VER)},'version-only executed definition')
    prior.verify_phase5_final(dest/'after',material);residual().verify_final(dest/'after');selected_ui().final(dest/'after',material)
    # Keep cumulative 113 ABI and native changes for inherited regression from
    # the public parent, but advance only the version from exact approved 113.
    scopes=copy.deepcopy(lock['scopes']);scopes['helper'][typ(VER)]['after']=b[typ(VER)]
    raw=area/'candidate114.raw'
    with ZipFile(raw113) as z,ZipFile(raw,'x') as output:
        m=z.read('META-INF/MANIFEST.MF');needle=b'\r\nVersion: 2.7.3-dev.113\r\n';need(m.count(needle)==1,'exact approved manifest')
        changes={'nicoid/helpers.mpe':helper,'META-INF/MANIFEST.MF':m.replace(needle,b'\r\nVersion: 2.7.3-dev.114\r\n')};output.comment=z.comment
        for info in z.infolist():output.writestr(copy.copy(info),changes.get(info.filename,z.read(info)),compresslevel=9)
    return raw,scopes
def compose_raw(parent,cache,area):
    base,pins=prior.compose_raw(parent,cache,area);lock=json.loads((REV/'v2.7.3-dev.112/candidate.json').read_text())
    need(sha(base)==lock['raw'] and pins==lock['owners'],'exact canonical 112 predecessor')
    stage=area/'fix113';stage.mkdir();raw=area/'candidate113.raw';scopes=approved.overlay(base,cache,stage,raw)
    l=json.loads((REV/'v2.7.3-dev.113/candidate.json').read_text());need(sha(raw)==l['raw'] and scopes==l['scopes'],'exact current defect fix replay')
    return reviewed_successor(parent,cache,area,raw,area)
def pack(parent,cache,raw,scopes,out,initialize=False):
    lock={} if initialize else json.loads((HERE/'candidate.json').read_text())
    digest=sha(raw);need(initialize or (digest==lock['raw'] and scopes==lock['scopes']),'exact reviewed candidate')
    packer=prior.module('pack114',REV/'v2.6.4-dev.19/reproduce.py')
    if initialize:packer.pack(REV/'v2.6.4-dev.19',cache,raw,digest,out)
    else:packer.pack(REV/'v2.6.4-dev.19',cache,raw,digest,out,parent=parent,parent_sha=BASE,output_sha=lock['mpp'])
    with ZipFile(raw) as a,ZipFile(out) as b:need(a.namelist()==b.namelist() and all(a.read(n)==b.read(n) for n in a.namelist()),'compression drift')
    result={'mpp':sha(out),'bytes':out.stat().st_size,'raw':digest,'scopes':scopes,'owners':scopes['helper']}
    if initialize:(HERE/'candidate.json').write_text(json.dumps(result,sort_keys=True,indent=2)+'\n')
    else:need(result==lock,'exact reviewed candidate lock')
    print('CANDIDATE',json.dumps(result,sort_keys=True),flush=True)
def build(parent,cache,out,initialize=False):
    need(out.resolve()==out and not out.exists() and not out.is_relative_to(cache),'safe output')
    with tempfile.TemporaryDirectory(dir=out.parent) as t:
        raw,scopes=compose_raw(parent,cache,Path(t));pack(parent,cache,raw,scopes,out,initialize)
if __name__=='__main__':
    ap=argparse.ArgumentParser()
    for n in ('parent','cache','out'):ap.add_argument(n,type=Path)
    ap.add_argument('--initialize',action='store_true');a=ap.parse_args()
    build(a.parent.resolve(),a.cache.resolve(),a.out.resolve(),a.initialize)
