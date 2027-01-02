"""Phase5 batch1, exactly reviewed current source ownership, version-only runtime."""
import argparse,copy,json,sys,tempfile,importlib.util
from pathlib import Path
from zipfile import ZipFile
HERE=Path(__file__).resolve().parent;REV=HERE.parent;ROOT=REV.parents[1]
sp=importlib.util.spec_from_file_location('phase5_prior109',REV/'v2.7.3-dev.109/compose.py')
prior109=importlib.util.module_from_spec(sp);sp.loader.exec_module(prior109)
sys.path.insert(0,str(HERE));sys.path.insert(0,str(ROOT/'porting/source-ownership'))
prior108=prior109.prior108;prior107=prior109.prior107;prior106=prior109.prior106;previous=prior109.previous;module=prior109.module;need=prior109.need;sha=prior109.sha;run=prior109.run
VERSION='2.7.3-dev.110';BASE=prior109.BASE;PARENT=prior109.PARENT
ACCEPTED='ea33cf226ac47f475a4215f10d4a438488437ea5ca884855aed6361767784cb2'
owners=prior109.owners;modern_proof=prior109.modern_proof
from playback_owner import PlaybackOwner
from video_details_owner import VideoDetailsOwner
def phase5_owners():
    from comment_owner import CommentOwner
    scope=json.loads((HERE/'phase5-scope.json').read_text())
    playback=PlaybackOwner(ROOT,PARENT,ACCEPTED)
    comment=CommentOwner(ROOT,HERE/'comment-ownership.json',parent=PARENT,accepted=ACCEPTED)
    video=VideoDetailsOwner(ROOT,HERE/'video-details.json',parent=PARENT['sha256'],accepted=ACCEPTED,competing=set(scope['prior_complete_source_types'])|playback.defs|comment.defs)
    need(not playback.defs&comment.defs and not (playback.defs|comment.defs)&set(scope['prior_complete_source_types']),'Phase5 competing owner')
    return playback,comment,video
def verify_phase5_final(root):
    playback,comment,video=phase5_owners();playback.verify_final(root);comment.verify_final(root)
    need(all(sha(root/'e/e/a'/(n+'.smali'))==h for n,h in video.data['actual'].items()),'exact VideoDetails scope retained')
def compose_raw(parent,cache,area):
    old,surface,catalog=owners()
    lock=json.loads((REV/'v2.7.3-dev.109/candidate.json').read_text());need(lock['mpp']==ACCEPTED,'approved dev109 candidate')
    raw109,pins=prior109.compose_raw(parent,cache,area)
    need(sha(raw109)==lock['raw'] and pins==lock['owners'],'approved exact dev109 raw/source checkpoint')
    print('DIRECT raw109',sha(raw109),'approved exact source checkpoint',flush=True)
    root=area/'batch12/overlay/after';dex=area/'batch12/overlay/output.dex';public=area/'batch6/before-helper'
    stage=area/'phase5-batch1';stage.mkdir()
    abi=area/'batch6/mixed/compiler-only.jar';cp=previous.prior.ensure(cache);tool=area/'playback/tool'
    current_abi=area/'batch11/catalog/current-helper-abi.jar'
    playback,comment,video=phase5_owners()
    playback.verify(abi,current_abi,cache,stage/'playback-data',public,root,run,cp)
    comment.verify(abi,current_abi,cache,stage/'comments',public,root,run,cp)
    video.verify(abi,cache,stage/'video-details',public,root,run,cp)
    run(sys.executable,'-B',HERE/'test_video_details_owner.py',ROOT,stage/'video-details/decoded',public,root,HERE/'video-details.json')
    # Current source proofs only: no definition donor or registry change.
    donor=stage/'donor';donor.mkdir();oldver=root/(previous.VER[1:-1]+'.smali');newver=donor/(previous.VER[1:-1]+'.smali')
    text=oldver.read_text();need(text.count('"2.7.3-dev.109"')==1,'version literal')
    newver.parent.mkdir(parents=True);newver.write_text(text.replace('"2.7.3-dev.109"','"'+VERSION+'"'))
    overlay=stage/'overlay';overlay.mkdir()
    helper=previous.prior.engine.dex_set(dex,root,overlay,donor,{previous.VER},set(),cp,tool)
    before,after=previous.census(root),previous.census(overlay/'after')
    need(set(before)==set(after) and {n for n in after if before[n]!=after[n]}=={previous.VER},'version only scope')
    surface.verify_final(overlay/'after');catalog.verify_final(overlay/'after')
    prior107.ShortsComplete(old,prior107.shorts_proofs()).verify_final(overlay/'after')
    old[8].verify_final(overlay/'after');modern_proof().verify_final(overlay/'after');verify_phase5_final(overlay/'after')
    pins={previous.VER:{'before':before[previous.VER],'after':after[previous.VER]}}
    raw=area/'candidate110.raw'
    with ZipFile(raw109) as z,ZipFile(raw,'x') as output:
        need(dex.read_bytes()==z.read('nicoid/helpers.mpe'),'approved helper')
        m=z.read('META-INF/MANIFEST.MF');needle=b'\r\nVersion: 2.7.3-dev.109\r\n'
        need(m.count(needle)==1,'manifest version')
        changes={'nicoid/helpers.mpe':helper,'META-INF/MANIFEST.MF':m.replace(needle,b'\r\nVersion: 2.7.3-dev.110\r\n')}
        output.comment=z.comment
        for info in z.infolist():output.writestr(copy.copy(info),changes.get(info.filename,z.read(info)),compresslevel=9)
    return raw,pins
def build(parent,cache,out,initialize=False):
    need(out.resolve()==out and not out.exists() and not out.is_relative_to(cache),'unsafe output')
    lock={} if initialize else json.loads((HERE/'candidate.json').read_text())
    with tempfile.TemporaryDirectory(dir=out.parent) as tmp:
        raw,pins=compose_raw(parent,cache,Path(tmp));digest=sha(raw)
        need(initialize or (pins==lock['owners'] and digest==lock['raw']),'unreviewed version raw')
        pack=module('pack_110',REV/'v2.6.4-dev.19/reproduce.py')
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
