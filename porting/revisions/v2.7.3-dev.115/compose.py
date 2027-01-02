"""dev115 selected current source provenance; canonical private public-parent build."""
import argparse,copy,importlib.util,json,sys,tempfile,time
from pathlib import Path
from zipfile import ZipFile
HERE=Path(__file__).resolve().parent;REV=HERE.parent;ROOT=REV.parents[1]
spec=importlib.util.spec_from_file_location('accepted114',REV/'v2.7.3-dev.114/compose.py')
accepted=importlib.util.module_from_spec(spec);spec.loader.exec_module(accepted)
prior=accepted.prior;ENGINE=accepted.ENGINE;need=accepted.need;sha=accepted.sha;run=accepted.run;PARENT=accepted.PARENT;BASE=accepted.BASE;edit=accepted.edit;BR=accepted.BR;CARD=accepted.CARD;VER=accepted.VER;typ=accepted.typ
VERSION='2.7.3-dev.115';ACCEPTED='ef96d00e60f4644082ebe304317533584e06bcfc2bea6cd1077fb0b3d749780c'
sys.path.insert(0,str(HERE))
from mini_next_owner import MiniNextOwner
from mypage_owner import MyPageOwner
from inline_owner import InlineOwner
from insets_dialogs_owner import InsetsDialogs
def mini_next():return MiniNextOwner(ROOT,PARENT,ACCEPTED)
def inline():return InlineOwner(ROOT,BASE,ACCEPTED)
def mypage():return MyPageOwner()
def insets():return InsetsDialogs()
def final(helper,material):
    prior.verify_phase5_final(helper,material);accepted.residual().verify_final(helper);accepted.selected_ui().final(helper,material)
    mini_next().final(helper);inline().verify_final(helper);mypage().final(material);insets().final(helper)
def reviewed_successor(parent,cache,area,raw114,history,old):
    lock=json.loads((REV/'v2.7.3-dev.114/candidate.json').read_text())
    need(lock['mpp']==ACCEPTED and sha(raw114)==lock['raw'],'exact dev114 canonical raw checkpoint; not private MPP build input')
    stage=area/'phase5-batch5';stage.mkdir();base=old/'fix113';prev=old/'phase5-batch4/overlay'
    root=prev/'after';dex=prev/'output.dex';native=base/'overlay-native/after'
    material=history/'batch6/before-material';abi=history/'batch6/mixed/compiler-only.jar';current=base/'bridge/abi.jar';oldcurrent=history/'batch11/catalog/current-helper-abi.jar';cp=prior.previous.prior.ensure(cache);tool=base/'tool'
    for n,row in lock['scopes']['helper'].items():need(sha(root/(n[1:-1]+'.smali'))==row['after'],'exact 114 mounted helper')
    for n,row in lock['scopes']['native'].items():need(sha(native/(n[1:-1]+'.smali'))==row['after'],'exact integrated dev113 native partial')
    with ZipFile(raw114) as z:
        need(dex.read_bytes()==z.read('nicoid/helpers.mpe') and (base/'overlay-native/output.dex').read_bytes()==z.read('nicoid/method-delta.dex'),'actual frozen runtime payloads')
        need(z.read('nicoid/material-slider.mpe')==(history/'batch6/material.dex').read_bytes(),'unchanged material payload')
    playback=prior.prior110.phase5_owners()[0];sdk=playback.sdk_abi(cache,stage/'sdk',run)
    t=time.monotonic();roots=mini_next().verify(cache,stage/'mini-next',abi,oldcurrent,history/'phase5-batch3/mini/support/state',history/'phase5-batch2/ui/stub',root,native,run,cp)
    run(sys.executable,'-B',HERE/'tests/test_mini_next_negative.py',REV,root,roots['mini'],roots['presentation'])
    print('PROFILE next playback proof',round(time.monotonic()-t,3),flush=True)
    mypage().verify(cache,stage/'mypage',abi,material,run,cp)
    roots=inline().verify(abi,current,cache,stage/'inline',root,history/'batch6/before-helper',run,cp)
    run(sys.executable,'-B',HERE/'tests/test_inline_negative.py',REV,root/'e/e/a',roots['inline'],roots['dialog'],history/'batch6/before-helper/e/e/a',HERE/'inline-ownership.json')
    insets().verify(cache,stage/'insets',abi,current,sdk,history/'phase5-batch3/current/abi/sdk.dex',root,run,cp)
    donor=stage/'donor';f=donor/(VER+'.smali');f.parent.mkdir(parents=True);f.write_text(edit.once((root/(VER+'.smali')).read_text(),'"2.7.3-dev.114"','"'+VERSION+'"'))
    dest=stage/'overlay';dest.mkdir();helper=ENGINE.dex_set(dex,root,dest,donor,{typ(VER)},set(),cp,tool)
    a,b=ENGINE.census(root),ENGINE.census(dest/'after');need(a.keys()==b.keys() and {k for k in a if a[k]!=b[k]}=={typ(VER)},'version only actual runtime definition')
    final(dest/'after',material)
    scopes=copy.deepcopy(lock['scopes']);scopes['helper'][typ(VER)]['after']=b[typ(VER)]
    raw=area/'candidate115.raw'
    with ZipFile(raw114) as z,ZipFile(raw,'x') as output:
        m=z.read('META-INF/MANIFEST.MF');needle=b'\r\nVersion: 2.7.3-dev.114\r\n';need(m.count(needle)==1,'exact predecessor manifest')
        changes={'nicoid/helpers.mpe':helper,'META-INF/MANIFEST.MF':m.replace(needle,b'\r\nVersion: 2.7.3-dev.115\r\n')};output.comment=z.comment
        for info in z.infolist():output.writestr(copy.copy(info),changes.get(info.filename,z.read(info)),compresslevel=9)
    return raw,scopes
def compose_raw(parent,cache,area):
    raw,scopes=accepted.compose_raw(parent,cache,area);lock=json.loads((REV/'v2.7.3-dev.114/candidate.json').read_text())
    need(sha(raw)==lock['raw'] and scopes==lock['scopes'],'exact canonical dev114 predecessor')
    return reviewed_successor(parent,cache,area,raw,area,area)
def pack(parent,cache,raw,scopes,out,initialize=False):
    lock={} if initialize else json.loads((HERE/'candidate.json').read_text())
    digest=sha(raw);need(initialize or (digest==lock['raw'] and scopes==lock['scopes']),'exact current candidate')
    packer=prior.module('pack115',REV/'v2.6.4-dev.19/reproduce.py')
    if initialize:packer.pack(REV/'v2.6.4-dev.19',cache,raw,digest,out)
    else:packer.pack(REV/'v2.6.4-dev.19',cache,raw,digest,out,parent=parent,parent_sha=BASE,output_sha=lock['mpp'])
    with ZipFile(raw) as a,ZipFile(out) as b:need(a.namelist()==b.namelist() and all(a.read(n)==b.read(n) for n in a.namelist()),'compression payload drift')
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
    ap.add_argument('--initialize',action='store_true');a=ap.parse_args()
    build(a.parent.resolve(),a.cache.resolve(),a.out.resolve(),a.initialize)
