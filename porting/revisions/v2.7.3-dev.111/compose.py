"""Phase5 batch2: independently verified current source closure, version-only runtime."""
import argparse,copy,json,sys,tempfile,importlib.util
from pathlib import Path
from zipfile import ZipFile
HERE=Path(__file__).resolve().parent;REV=HERE.parent;ROOT=REV.parents[1]
sp=importlib.util.spec_from_file_location('phase5_prior110',REV/'v2.7.3-dev.110/compose.py')
prior110=importlib.util.module_from_spec(sp);sp.loader.exec_module(prior110)
sys.path.insert(0,str(HERE));sys.path.insert(0,str(ROOT/'porting/source-ownership'))
prior109=prior110.prior109;prior108=prior110.prior108;prior107=prior110.prior107;prior106=prior110.prior106;previous=prior110.previous;module=prior110.module;need=prior110.need;sha=prior110.sha;run=prior110.run
VERSION='2.7.3-dev.111';BASE=prior110.BASE;PARENT=prior110.PARENT
ACCEPTED='d315d8823e5781c65ef8578aba22ccf37d0595fd0b8186509093803b8c7b2dec'
owners=prior110.owners;modern_proof=prior110.modern_proof
from phase5_ui_owner import Phase5UiOwner
from comment_current_owner import CommentCurrentOwner
from video_details_next import VideoDetailsNextOwner

def phase5_owners():
    scope=json.loads((HERE/'phase5-scope.json').read_text()) if (HERE/'phase5-scope.json').exists() else json.loads((REV/'v2.7.3-dev.110/phase5-scope.json').read_text())
    ui=Phase5UiOwner(ROOT,PARENT,ACCEPTED)
    comment=CommentCurrentOwner(ROOT,HERE/'comment-current.json',parent=PARENT,accepted=ACCEPTED)
    video=VideoDetailsNextOwner(ROOT,HERE/'video-details-next.json',parent=PARENT['sha256'],accepted=ACCEPTED,competing=set(scope['prior_complete_source_types'])|ui.defs|comment.defs)
    need(not ui.defs&comment.defs and not (ui.defs|comment.defs)&set(scope['prior_complete_source_types']),'Phase5 independent owner scopes')
    return ui,comment,video

def verify_phase5_final(root,material):
    prior110.verify_phase5_final(root)
    ui,comment,video=phase5_owners();ui.verify_final(root,material);comment.verify_final(root)
    prev=json.loads((REV/'v2.7.3-dev.110/video-details.json').read_text())
    need(all(sha(root/'e/e/a'/(n+'.smali'))==h for n,h in prev['actual'].items()),'exact current VideoDetails runtime scope')

def compose_raw(parent,cache,area):
    old,surface,catalog=owners()
    lock=json.loads((REV/'v2.7.3-dev.110/candidate.json').read_text());need(lock['mpp']==ACCEPTED,'reviewed dev110 candidate')
    raw110,pins=prior110.compose_raw(parent,cache,area)
    return reviewed_successor(parent,cache,area,raw110,pins)

def reviewed_successor(parent,cache,area,raw110,pins):
    old,surface,catalog=owners()
    lock=json.loads((REV/'v2.7.3-dev.110/candidate.json').read_text());need(lock['mpp']==ACCEPTED,'reviewed dev110 candidate')
    need(sha(raw110)==lock['raw'] and pins==lock['owners'],'exact dev110 raw and source checkpoint')
    print('DIRECT raw110',sha(raw110),'approved continuation source checkpoint',flush=True)
    root=area/'phase5-batch1/overlay/after';dex=area/'phase5-batch1/overlay/output.dex';public=area/'batch6/before-helper';material=area/'batch6/before-material'
    stage=area/'phase5-batch2';stage.mkdir()
    abi=area/'batch6/mixed/compiler-only.jar';cp=previous.prior.ensure(cache);tool=area/'playback/tool';current_abi=area/'batch11/catalog/current-helper-abi.jar'
    ui,comment,video=phase5_owners()
    ui.verify(abi,current_abi,cache,stage/'ui',public,root,material,run,cp)
    comment.verify(abi,current_abi,cache,stage/'comments',public,root,run,cp)
    video.verify(abi,cache,stage/'video-details',public,root,run,cp)
    run(sys.executable,'-B',HERE/'test_video_details_next.py',ROOT,stage/'video-details/decoded',public,root,HERE/'video-details-next.json')
    donor=stage/'donor';donor.mkdir();oldver=root/(previous.VER[1:-1]+'.smali');newver=donor/(previous.VER[1:-1]+'.smali')
    value=oldver.read_text();need(value.count('"2.7.3-dev.110"')==1,'previous exact version literal')
    newver.parent.mkdir(parents=True);newver.write_text(value.replace('"2.7.3-dev.110"','"'+VERSION+'"'))
    overlay=stage/'overlay';overlay.mkdir();helper=previous.prior.engine.dex_set(dex,root,overlay,donor,{previous.VER},set(),cp,tool)
    before,after=previous.census(root),previous.census(overlay/'after')
    need(set(before)==set(after) and {n for n in after if before[n]!=after[n]}=={previous.VER},'version only runtime scope')
    surface.verify_final(overlay/'after');catalog.verify_final(overlay/'after');prior107.ShortsComplete(old,prior107.shorts_proofs()).verify_final(overlay/'after')
    old[8].verify_final(overlay/'after');modern_proof().verify_final(overlay/'after');verify_phase5_final(overlay/'after',material)
    pins={previous.VER:{'before':before[previous.VER],'after':after[previous.VER]}}
    raw=area/'candidate111.raw'
    with ZipFile(raw110) as z,ZipFile(raw,'x') as output:
        need(dex.read_bytes()==z.read('nicoid/helpers.mpe'),'reviewed dev110 helper')
        need(z.read('nicoid/material-slider.mpe')==(area/'batch6/material.dex').read_bytes(),'unchanged actual material owner')
        m=z.read('META-INF/MANIFEST.MF');needle=b'\r\nVersion: 2.7.3-dev.110\r\n';need(m.count(needle)==1,'manifest version')
        changes={'nicoid/helpers.mpe':helper,'META-INF/MANIFEST.MF':m.replace(needle,b'\r\nVersion: 2.7.3-dev.111\r\n')};output.comment=z.comment
        for info in z.infolist():output.writestr(copy.copy(info),changes.get(info.filename,z.read(info)),compresslevel=9)
    return raw,pins
def build(parent,cache,out,initialize=False):
    need(out.resolve()==out and not out.exists() and not out.is_relative_to(cache),'unsafe output')
    lock={} if initialize else json.loads((HERE/'candidate.json').read_text())
    with tempfile.TemporaryDirectory(dir=out.parent) as tmp:
        raw,pins=compose_raw(parent,cache,Path(tmp));digest=sha(raw)
        need(initialize or (pins==lock['owners'] and digest==lock['raw']),'unreviewed version raw')
        pack=module('pack_111',REV/'v2.6.4-dev.19/reproduce.py')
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
