"""dev118 current source proof; immutable public-parent canonical history."""
import argparse,copy,importlib.util,json,sys,tempfile,time
from pathlib import Path
from zipfile import ZipFile
HERE=Path(__file__).resolve().parent;REV=HERE.parent;ROOT=REV.parents[1]
spec=importlib.util.spec_from_file_location('accepted117',REV/'v2.7.3-dev.117/compose.py')
accepted=importlib.util.module_from_spec(spec);spec.loader.exec_module(accepted)
prior=accepted.prior;ENGINE=accepted.ENGINE;need=accepted.need;sha=accepted.sha;run=accepted.run;PARENT=accepted.PARENT;BASE=accepted.BASE;edit=accepted.edit;BR=accepted.BR;CARD=accepted.CARD;VER=accepted.VER;typ=accepted.typ
VERSION='2.7.3-dev.118';ACCEPTED='58f8532aa4e2494c5ea5b10486e7a0978cc9fc34da245ebfb648ce36ba7642ab'
sys.path.insert(0,str(HERE))
from playback_remaining_owner import PlaybackRemainingOwner
from inline_final_owner import InlineFinalOwner
from dialogs_final_owner import DialogsFinal
from ui_final_owner import UiFinalOwner
from playlist_final_owner import PlaylistFinal
def playback():return PlaybackRemainingOwner(ROOT,PARENT,ACCEPTED)
def inline():return InlineFinalOwner(ROOT,BASE,ACCEPTED)
def dialogs():return DialogsFinal(PARENT,ACCEPTED)
def ui():return UiFinalOwner()
def final(helper,material):
    accepted.final(helper,material)
    playback().final(helper);inline().verify_final(helper);dialogs().final(helper);ui().final(helper,material);PlaylistFinal().final(helper)
def reviewed_successor(parent,cache,area,raw117,history,old114,old115,old116,old117):
    lock=json.loads((REV/'v2.7.3-dev.117/candidate.json').read_text())
    need(lock['mpp']==ACCEPTED and sha(raw117)==lock['raw'],'exact dev117 canonical raw checkpoint; no private MPP input')
    stage=area/'phase5-batch8';stage.mkdir();base=old114/'fix113';prev=old117/'phase5-batch7/overlay'
    root=prev/'after';dex=prev/'output.dex';native=base/'overlay-native/after'
    material=history/'batch6/before-material';public=history/'batch6/before-helper';abi=history/'batch6/mixed/compiler-only.jar';current=base/'bridge/abi.jar';oldcurrent=history/'batch11/catalog/current-helper-abi.jar';cp=prior.previous.prior.ensure(cache);tool=base/'tool'
    for n,row in lock['scopes']['helper'].items():need(sha(root/(n[1:-1]+'.smali'))==row['after'],'exact 117 mounted helper')
    for n,row in lock['scopes']['native'].items():need(sha(native/(n[1:-1]+'.smali'))==row['after'],'exact integrated dev113 native partial')
    with ZipFile(raw117) as z:
        need(dex.read_bytes()==z.read('nicoid/helpers.mpe') and (base/'overlay-native/output.dex').read_bytes()==z.read('nicoid/method-delta.dex'),'actual approved runtime payload')
        need(z.read('nicoid/material-slider.mpe')==(history/'batch6/material.dex').read_bytes(),'unchanged material')
    t=time.monotonic()
    support={'state':[old115/'phase5-batch5/mini-next/stub',old117/'phase5-batch7/state-next/stub/support',history/'phase5-batch3/current/abi/program',oldcurrent,abi],
             'presentation':[history/'phase5-batch2/ui/stub',oldcurrent,abi],'icons':[history/'phase5-batch2/ui/stub',oldcurrent,abi]}
    previous={'state':old117/'phase5-batch7/state-next/decoded','presentation':old115/'phase5-batch5/mini-next/presentation/decoded','icons':old114/'phase5-batch4/residual/ui/decoded'}
    playback().verify(cache,stage/'playback-remaining',support,root,previous,run,cp)
    run(sys.executable,'-B',HERE/'tests/test_playback_remaining_negative.py',REV,root,stage/'playback-remaining')
    inline().verify(cache,stage/'inline-final',[base/'bridge/program',history/'phase5-batch3/current/abi/program',current,abi],root,public,old115/'phase5-batch5/inline/dialog/decoded/e/e/a',run,cp)
    dialogs().verify(cache,stage/'dialogs-final',abi,current,old115/'phase5-batch5/insets/stub',root,run,cp)
    ui().verify(cache,stage/'ui-final',abi,root,material,run,cp)
    PlaylistFinal().verify(cache,stage/'playlist-final',abi,root,run,cp)
    print('PROFILE complete Phase5 eighth current source proof',round(time.monotonic()-t,3),flush=True)
    return finish(parent,cache,area,raw117,history,old114,old117)
def finish(parent,cache,area,raw117,history,old114,old117):
    lock=json.loads((REV/'v2.7.3-dev.117/candidate.json').read_text());need(sha(raw117)==lock['raw'],'exact previous canonical')
    stage=area/'phase5-batch8';base=old114/'fix113';prev=old117/'phase5-batch7/overlay';root=prev/'after';dex=prev/'output.dex';material=history/'batch6/before-material';cp=prior.previous.prior.ensure(cache);tool=base/'tool'
    donor=stage/'donor';f=donor/(VER+'.smali');f.parent.mkdir(parents=True);f.write_text(edit.once((root/(VER+'.smali')).read_text(),'"2.7.3-dev.117"','"'+VERSION+'"'))
    dest=stage/'overlay';dest.mkdir();helper=ENGINE.dex_set(dex,root,dest,donor,{typ(VER)},set(),cp,tool)
    a,b=ENGINE.census(root),ENGINE.census(dest/'after');need(a.keys()==b.keys() and {k for k in a if a[k]!=b[k]}=={typ(VER)},'only version actual runtime difference')
    final(dest/'after',material);scopes=copy.deepcopy(lock['scopes']);scopes['helper'][typ(VER)]['after']=b[typ(VER)]
    raw=area/'candidate118.raw'
    with ZipFile(raw117) as z,ZipFile(raw,'x') as output:
        m=z.read('META-INF/MANIFEST.MF');needle=b'\r\nVersion: 2.7.3-dev.117\r\n';need(m.count(needle)==1,'exact predecessor manifest')
        changes={'nicoid/helpers.mpe':helper,'META-INF/MANIFEST.MF':m.replace(needle,b'\r\nVersion: 2.7.3-dev.118\r\n')};output.comment=z.comment
        for info in z.infolist():output.writestr(copy.copy(info),changes.get(info.filename,z.read(info)),compresslevel=9)
    return raw,scopes
def compose_raw(parent,cache,area):
    raw,scopes=accepted.compose_raw(parent,cache,area);lock=json.loads((REV/'v2.7.3-dev.117/candidate.json').read_text())
    need(sha(raw)==lock['raw'] and scopes==lock['scopes'],'exact canonical dev117 predecessor')
    return reviewed_successor(parent,cache,area,raw,area,area,area,area,area)
def pack(parent,cache,raw,scopes,out,initialize=False):
    lock={} if initialize else json.loads((HERE/'candidate.json').read_text())
    digest=sha(raw);need(initialize or (digest==lock['raw'] and scopes==lock['scopes']),'exact current candidate')
    packer=prior.module('pack118',REV/'v2.6.4-dev.19/reproduce.py')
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
