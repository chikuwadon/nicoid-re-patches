"""dev116 selected current source provenance; canonical private public-parent build."""
import argparse,copy,importlib.util,json,sys,tempfile,time
from pathlib import Path
from zipfile import ZipFile
HERE=Path(__file__).resolve().parent;REV=HERE.parent;ROOT=REV.parents[1]
spec=importlib.util.spec_from_file_location('accepted115',REV/'v2.7.3-dev.115/compose.py')
accepted=importlib.util.module_from_spec(spec);spec.loader.exec_module(accepted)
prior=accepted.prior;ENGINE=accepted.ENGINE;need=accepted.need;sha=accepted.sha;run=accepted.run;PARENT=accepted.PARENT;BASE=accepted.BASE;edit=accepted.edit;BR=accepted.BR;CARD=accepted.CARD;VER=accepted.VER;typ=accepted.typ
VERSION='2.7.3-dev.116';ACCEPTED='704e81389685b6351b957094625f21b4de102f144200a99d44f3b383bc0ef252'
sys.path.insert(0,str(HERE))
from mini_complete_owner import MiniCompleteOwner
from inline_next_owner import InlineNextOwner
from dialogs_next_owner import DialogsNext
from selected_ui_next_owner import SelectedUiNext
def mini_complete():return MiniCompleteOwner(ROOT,PARENT,ACCEPTED)
def inline():return InlineNextOwner(ROOT,BASE,ACCEPTED)
def dialogs():return DialogsNext(PARENT,ACCEPTED)
def selected_ui():return SelectedUiNext()
def final(helper,material):
    accepted.final(helper,material)
    mini_complete().final(helper);inline().verify_final(helper);dialogs().final(helper);selected_ui().final(helper,material)
def reviewed_successor(parent,cache,area,raw115,history,old114,old115):
    lock=json.loads((REV/'v2.7.3-dev.115/candidate.json').read_text())
    need(lock['mpp']==ACCEPTED and sha(raw115)==lock['raw'],'exact dev115 canonical raw checkpoint; not private MPP build input')
    stage=area/'phase5-batch6';stage.mkdir();base=old114/'fix113';prev=old115/'phase5-batch5/overlay'
    root=prev/'after';dex=prev/'output.dex';native=base/'overlay-native/after'
    material=history/'batch6/before-material';public=history/'batch6/before-helper';abi=history/'batch6/mixed/compiler-only.jar';current=base/'bridge/abi.jar';cp=prior.previous.prior.ensure(cache);tool=base/'tool'
    for n,row in lock['scopes']['helper'].items():need(sha(root/(n[1:-1]+'.smali'))==row['after'],'exact 115 mounted helper')
    for n,row in lock['scopes']['native'].items():need(sha(native/(n[1:-1]+'.smali'))==row['after'],'exact integrated dev113 native partial')
    with ZipFile(raw115) as z:
        need(dex.read_bytes()==z.read('nicoid/helpers.mpe') and (base/'overlay-native/output.dex').read_bytes()==z.read('nicoid/method-delta.dex'),'actual frozen runtime payloads')
        need(z.read('nicoid/material-slider.mpe')==(history/'batch6/material.dex').read_bytes(),'unchanged material payload')
    t=time.monotonic()
    previous_stage=old115/'phase5-batch5'
    dec=mini_complete().verify(cache,stage/'mini-complete',abi,previous_stage/'mini-next/stub',history/'phase5-batch3/mini/support/state',root,previous_stage/'mini-next/mini/decoded',run,cp)
    from test_mini_complete_negative import run as negative_mini
    negative_mini(REV,root,dec)
    roots=inline().verify(cache,stage/'inline-next',[base/'bridge/program',history/'phase5-batch3/current/abi/program',current,abi],root,public,previous_stage/'inline/dialog/decoded/e/e/a',run,cp)
    run(sys.executable,'-B',HERE/'tests/test_inline_next_negative.py',REV,root/'e/e/a',roots['release'],roots['debug'],HERE/'inline-next-ownership.json',public/'e/e/a')
    dialogs().verify(cache,stage/'dialogs-next',abi,current,previous_stage/'insets/stub',root,public,run,cp)
    selected_ui().verify(cache,stage/'ui-next',abi,root,material,run,cp)
    print('PROFILE complete Phase5 sixth current source proof',round(time.monotonic()-t,3),flush=True)
    return finish(parent,cache,area,raw115,history,old114,old115)
def finish(parent,cache,area,raw115,history,old114,old115):
    lock=json.loads((REV/'v2.7.3-dev.115/candidate.json').read_text());need(sha(raw115)==lock['raw'],'exact predecessor raw for version-only pack')
    stage=area/'phase5-batch6';base=old114/'fix113';prev=old115/'phase5-batch5/overlay'
    root=prev/'after';dex=prev/'output.dex';material=history/'batch6/before-material';cp=prior.previous.prior.ensure(cache);tool=base/'tool'
    donor=stage/'donor';f=donor/(VER+'.smali');f.parent.mkdir(parents=True);f.write_text(edit.once((root/(VER+'.smali')).read_text(),'"2.7.3-dev.115"','"'+VERSION+'"'))
    dest=stage/'overlay';dest.mkdir();helper=ENGINE.dex_set(dex,root,dest,donor,{typ(VER)},set(),cp,tool)
    a,b=ENGINE.census(root),ENGINE.census(dest/'after');need(a.keys()==b.keys() and {k for k in a if a[k]!=b[k]}=={typ(VER)},'version only actual runtime definition')
    final(dest/'after',material)
    scopes=copy.deepcopy(lock['scopes']);scopes['helper'][typ(VER)]['after']=b[typ(VER)]
    raw=area/'candidate116.raw'
    with ZipFile(raw115) as z,ZipFile(raw,'x') as output:
        m=z.read('META-INF/MANIFEST.MF');needle=b'\r\nVersion: 2.7.3-dev.115\r\n';need(m.count(needle)==1,'exact predecessor manifest')
        changes={'nicoid/helpers.mpe':helper,'META-INF/MANIFEST.MF':m.replace(needle,b'\r\nVersion: 2.7.3-dev.116\r\n')};output.comment=z.comment
        for info in z.infolist():output.writestr(copy.copy(info),changes.get(info.filename,z.read(info)),compresslevel=9)
    return raw,scopes
def compose_raw(parent,cache,area):
    raw,scopes=accepted.compose_raw(parent,cache,area);lock=json.loads((REV/'v2.7.3-dev.115/candidate.json').read_text())
    need(sha(raw)==lock['raw'] and scopes==lock['scopes'],'exact canonical dev115 predecessor')
    return reviewed_successor(parent,cache,area,raw,area,area,area)
def pack(parent,cache,raw,scopes,out,initialize=False):
    lock={} if initialize else json.loads((HERE/'candidate.json').read_text())
    digest=sha(raw);need(initialize or (digest==lock['raw'] and scopes==lock['scopes']),'exact current candidate')
    packer=prior.module('pack116',REV/'v2.6.4-dev.19/reproduce.py')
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
