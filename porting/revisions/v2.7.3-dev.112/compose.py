"""Phase5 batch3: current playback state and VideoDetails proof, version only runtime."""
import argparse,copy,json,sys,tempfile,importlib.util,time
from pathlib import Path
from zipfile import ZipFile
HERE=Path(__file__).resolve().parent;REV=HERE.parent;ROOT=REV.parents[1]
sp=importlib.util.spec_from_file_location('phase5_prior111',REV/'v2.7.3-dev.111/compose.py')
prior111=importlib.util.module_from_spec(sp);sp.loader.exec_module(prior111)
sys.path.insert(0,str(HERE));sys.path.insert(0,str(ROOT/'porting/source-ownership'))
prior110=prior111.prior110;prior109=prior111.prior109;prior108=prior111.prior108;prior107=prior111.prior107;prior106=prior111.prior106;previous=prior111.previous;module=prior111.module;need=prior111.need;sha=prior111.sha;run=prior111.run
VERSION='2.7.3-dev.112';BASE=prior111.BASE;PARENT=prior111.PARENT
ACCEPTED='b069ec0f266ae469d778f9430143f0a21d496eed7804565bfefb2d96781881ff'
owners=prior111.owners;modern_proof=prior111.modern_proof;phase5_owners=prior111.phase5_owners
from playback_current_owner import PlaybackCurrentOwner
from mini_background_owner import MiniBackgroundOwner
from video_details_complete import VideoDetailsCompleteOwner
def new_owners():
    own=PlaybackCurrentOwner(ROOT,PARENT,ACCEPTED);mini=MiniBackgroundOwner(ROOT,PARENT,ACCEPTED)
    video=VideoDetailsCompleteOwner(ROOT,HERE/'video-details-complete.json',parent=PARENT['sha256'],accepted=ACCEPTED,competing=own.defs|mini.defs)
    need(not own.defs&mini.defs,'exact disjoint current playback scopes')
    return own,mini,video
def verify_phase5_final(root,material):
    prior111.verify_phase5_final(root,material)
    own,mini,video=new_owners();own.verify_final(root);mini.verify_final(root)
    prev=json.loads((REV/'v2.7.3-dev.110/video-details.json').read_text())
    need(all(sha(root/'e/e/a'/(n+'.smali'))==h for n,h in prev['actual'].items()),'complete current VideoDetails runtime scope')
def compose_raw(parent,cache,area):
    lock=json.loads((REV/'v2.7.3-dev.111/candidate.json').read_text());need(lock['mpp']==ACCEPTED,'reviewed dev111 candidate')
    t=time.monotonic();raw111,pins=prior111.compose_raw(parent,cache,area)
    print('PROFILE complete inherited canonical source/raw checkpoints seconds',round(time.monotonic()-t,3),flush=True)
    return reviewed_successor(parent,cache,area,raw111,pins)
def reviewed_successor(parent,cache,area,raw111,pins):
    old,surface,catalog=owners();lock=json.loads((REV/'v2.7.3-dev.111/candidate.json').read_text())
    need(lock['mpp']==ACCEPTED and sha(raw111)==lock['raw'] and pins==lock['owners'],'exact dev111 raw and source checkpoint')
    print('DIRECT raw111',sha(raw111),'exact prior continuation source checkpoint',flush=True)
    root=area/'phase5-batch2/overlay/after';dex=area/'phase5-batch2/overlay/output.dex';public=area/'batch6/before-helper';material=area/'batch6/before-material'
    stage=area/'phase5-batch3';stage.mkdir()
    abi=area/'batch6/mixed/compiler-only.jar';cp=previous.prior.ensure(cache);tool=area/'playback/tool';current_abi=area/'batch11/catalog/current-helper-abi.jar'
    own,mini,video=new_owners();t=time.monotonic()
    own.verify(parent,abi,current_abi,cache,stage/'current',public,root,run,cp)
    print('PROFILE new transfer/popup/tab proof seconds',round(time.monotonic()-t,3),flush=True)
    # Exact current native partial definition, not a complete stock class.
    with ZipFile(raw111) as z:native=z.read('nicoid/method-delta.dex')
    (stage/'native.dex').write_bytes(native)
    run('java','-Xmx200m','-cp',cp,'com.android.tools.smali.baksmali.Main','d','-a','26','-j','1','--classes','Lcom/devbrackets/android/exomedia/ui/widget/VideoView;,Lcom/sauzask/nicoid/NicoidVideoFragment;',stage/'native.dex','-o',stage/'native')
    frag=stage/'native/com/sauzask/nicoid/NicoidVideoFragment.smali';need(sha(frag)=='a3c5c20d125d7f265c6b4e36ec9ce82ce29c3371ecad4fa75e4b69ac043ce699' and '.field public a0:Lcom/devbrackets/android/exomedia/ui/widget/VideoView;' in frag.read_text(),'current actual native ABI pin')
    t=time.monotonic()
    mini.verify(abi,cache,stage/'mini',root,stage/'native',run,cp)
    run(sys.executable,'-B',HERE/'tests/test_mini_background_negative.py',root/'e/e/a',stage/'mini/decoded/e/e/a',REV,HERE/'mini-background-ownership.json')
    print('PROFILE new Mini/Direct proof seconds',round(time.monotonic()-t,3),flush=True)
    t=time.monotonic();video.verify(abi,cache,stage/'video-details',public,root,run,cp,public_mpp=parent)
    run(sys.executable,'-B',HERE/'test_video_details_complete.py',ROOT,stage/'video-details/line/decoded',stage/'video-details/debug/decoded',public,root,HERE/'video-details-complete.json')
    print('PROFILE complete VideoDetails proof seconds',round(time.monotonic()-t,3),flush=True)
    donor=stage/'donor';donor.mkdir();oldver=root/(previous.VER[1:-1]+'.smali');newver=donor/(previous.VER[1:-1]+'.smali')
    value=oldver.read_text();need(value.count('"2.7.3-dev.111"')==1,'previous exact version literal')
    newver.parent.mkdir(parents=True);newver.write_text(value.replace('"2.7.3-dev.111"','"'+VERSION+'"'))
    overlay=stage/'overlay';overlay.mkdir();helper=previous.prior.engine.dex_set(dex,root,overlay,donor,{previous.VER},set(),cp,tool)
    before,after=previous.census(root),previous.census(overlay/'after')
    need(set(before)==set(after) and {n for n in after if before[n]!=after[n]}=={previous.VER},'version only runtime scope')
    surface.verify_final(overlay/'after');catalog.verify_final(overlay/'after');prior107.ShortsComplete(old,prior107.shorts_proofs()).verify_final(overlay/'after')
    old[8].verify_final(overlay/'after');modern_proof().verify_final(overlay/'after');verify_phase5_final(overlay/'after',material)
    pins={previous.VER:{'before':before[previous.VER],'after':after[previous.VER]}}
    raw=area/'candidate112.raw'
    with ZipFile(raw111) as z,ZipFile(raw,'x') as output:
        need(dex.read_bytes()==z.read('nicoid/helpers.mpe'),'reviewed dev111 helper')
        need(z.read('nicoid/material-slider.mpe')==(area/'batch6/material.dex').read_bytes(),'unchanged actual material owner')
        m=z.read('META-INF/MANIFEST.MF');needle=b'\r\nVersion: 2.7.3-dev.111\r\n';need(m.count(needle)==1,'manifest version')
        changes={'nicoid/helpers.mpe':helper,'META-INF/MANIFEST.MF':m.replace(needle,b'\r\nVersion: 2.7.3-dev.112\r\n')};output.comment=z.comment
        for info in z.infolist():output.writestr(copy.copy(info),changes.get(info.filename,z.read(info)),compresslevel=9)
    return raw,pins
def build(parent,cache,out,initialize=False):
    need(out.resolve()==out and not out.exists() and not out.is_relative_to(cache),'unsafe output')
    lock={} if initialize else json.loads((HERE/'candidate.json').read_text())
    with tempfile.TemporaryDirectory(dir=out.parent) as tmp:
        raw,pins=compose_raw(parent,cache,Path(tmp));digest=sha(raw)
        need(initialize or (pins==lock['owners'] and digest==lock['raw']),'unreviewed version raw')
        pack=module('pack_112',REV/'v2.6.4-dev.19/reproduce.py')
        if initialize:pack.pack(REV/'v2.6.4-dev.19',cache,raw,digest,out)
        else:pack.pack(REV/'v2.6.4-dev.19',cache,raw,digest,out,parent=parent,parent_sha=BASE,output_sha=lock['mpp'])
        with ZipFile(raw) as a,ZipFile(out) as b:need(a.namelist()==b.namelist() and all(a.read(n)==b.read(n) for n in a.namelist()),'compression drift')
        result={'raw':digest,'mpp':sha(out),'bytes':out.stat().st_size,'owners':pins}
        need(initialize or result==lock,'candidate pin')
        if initialize:(HERE/'candidate.json').write_text(json.dumps(result,sort_keys=True,indent=2)+'\n')
        print('CANDIDATE',json.dumps(result,sort_keys=True),flush=True)
if __name__=='__main__':
    ap=argparse.ArgumentParser()
    for n in ('parent','cache','out'):ap.add_argument(n,type=Path)
    ap.add_argument('--initialize',action='store_true');a=ap.parse_args()
    build(a.parent.resolve(),a.cache.resolve(),a.out.resolve(),a.initialize)
