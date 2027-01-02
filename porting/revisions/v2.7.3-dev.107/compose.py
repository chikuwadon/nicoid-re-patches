"""Full current source proofs; exact approved dev.106 raw plus version only."""
import argparse,copy,json,sys,tempfile,importlib.util
from pathlib import Path
from zipfile import ZipFile
HERE=Path(__file__).resolve().parent;REV=HERE.parent;ROOT=REV.parents[1]
sp=importlib.util.spec_from_file_location('phase4_prior106',REV/'v2.7.3-dev.106/compose.py')
prior106=importlib.util.module_from_spec(sp);sp.loader.exec_module(prior106)
sys.path.insert(0,str(HERE));sys.path.insert(0,str(ROOT/'porting/source-ownership'))
previous=prior106.previous;module=prior106.module;need=prior106.need;sha=prior106.sha;run=prior106.run
VERSION='2.7.3-dev.107';BASE=prior106.BASE;PARENT=prior106.PARENT
ACCEPTED='fcd2fcdffdc256ae8b80188fd93f2981717467c616d3ac2927b2e68b646b7ac0'
from surface_owner import SurfaceOwner
from catalog_owner import CatalogOwner
sys.path.insert(0,str(HERE/'tests'))
from verify_shorts_render_identity import ShortsRenderIdentity
from verify_shorts_attach_identity import ShortsAttachIdentity
from verify_shorts_order_identity import ShortsOrderIdentity
from shorts_complete_owner import ShortsComplete
def shorts_proofs():
    return tuple(cls(ROOT,HERE/('shorts-'+name+'-identity.json'),parent=PARENT,accepted=ACCEPTED)
                 for name,cls in (('render',ShortsRenderIdentity),('attach',ShortsAttachIdentity),('order',ShortsOrderIdentity)))

def owners():
    old=prior106.owners()
    ui,groups,*_=old[0]
    previous_group=[g for g in groups if g.names=={'SelectionSurface263'}]
    need(len(previous_group)==1,'prior composite unique owner')
    catalog_group=[g for g in groups if {"CatalogReorder98","PlaylistCatalogD2"}<=g.names]
    need(len(catalog_group)==1,"prior nested catalog group")
    return old,SurfaceOwner(PARENT,ACCEPTED,previous_group[0]),CatalogOwner(PARENT,ACCEPTED,catalog_group[0])
def compose_raw(parent,cache,area):
    old,surface,catalog=owners()
    lock=json.loads((REV/'v2.7.3-dev.106/candidate.json').read_text());need(lock['mpp']==ACCEPTED,'accepted dev106')
    raw106,pins=prior106.compose_raw(parent,cache,area)
    need(sha(raw106)==lock['raw'] and pins==lock['owners'],'approved dev106 raw/source checkpoint')
    print('DIRECT raw106',sha(raw106),'accepted exact source checkpoint',flush=True)
    root=area/'batch9/overlay/after';dex=area/'batch9/overlay/output.dex'
    stage=area/'batch10';stage.mkdir()
    abi=area/'batch6/mixed/compiler-only.jar';cp=previous.prior.ensure(cache);tool=area/'playback/tool'
    surface.verify(abi,cache,stage/'surface',root,run,cp,previous.prior)
    catalog.verify(abi,cache,stage/'catalog',root,area/'batch6/ui-5/decoded',run,cp,previous.prior)
    shorts=shorts_proofs()
    for i,proof in enumerate(shorts):proof.verify(abi,cache,stage/('shorts-source-'+str(i)),area/'batch6/before-helper',root,run,cp)
    run(sys.executable,'-B',HERE/'tests/test_shorts_identity_negative.py',*[stage/('shorts-source-'+str(i))/'decoded/e/e/a' for i in range(3)],root/'e/e/a',REV/'v2.7.3-dev.6/tests/verify_adapter_trace.py')
    run(sys.executable,'-B',HERE/'tests/verify_shorts_loop_induction.py',stage/'shorts-source-2/decoded/e/e/a/ShortsBrowser.smali',root/'e/e/a/ShortsBrowser.smali')
    complete=ShortsComplete(old,shorts)
    support=prior106.prior105.support_paths(area,old[0][2],old[2]);support['Le/e/a/ShortsMetadata281;']=area/'batch9/compile-1/program.jar'
    complete.verify(abi,cache,stage/'shorts-complete',root,area/'batch6/before-helper',run,cp,previous.prior,support)
    donor=stage/'donor';donor.mkdir();oldver=root/(previous.VER[1:-1]+'.smali');newver=donor/(previous.VER[1:-1]+'.smali')
    text=oldver.read_text();need(text.count('"2.7.3-dev.106"')==1,'version literal')
    newver.parent.mkdir(parents=True);newver.write_text(text.replace('"2.7.3-dev.106"','"'+VERSION+'"'))
    overlay=stage/'overlay';overlay.mkdir()
    helper=previous.prior.engine.dex_set(dex,root,overlay,donor,{previous.VER},set(),cp,tool)
    before,after=previous.census(root),previous.census(overlay/'after')
    need(set(before)==set(after) and {n for n in after if before[n]!=after[n]}=={previous.VER},'version only scope')
    surface.verify_final(overlay/'after');catalog.verify_final(overlay/'after');complete.verify_final(overlay/'after')
    # Source-only proofs do not add or replace any registered binary.
    old[8].verify_final(overlay/'after')
    pins={previous.VER:{'before':before[previous.VER],'after':after[previous.VER]}}
    raw=area/'candidate107.raw'
    with ZipFile(raw106) as z,ZipFile(raw,'x') as output:
        need(dex.read_bytes()==z.read('nicoid/helpers.mpe'),'approved helper')
        m=z.read('META-INF/MANIFEST.MF');needle=b'\r\nVersion: 2.7.3-dev.106\r\n'
        need(m.count(needle)==1,'manifest version')
        changes={'nicoid/helpers.mpe':helper,'META-INF/MANIFEST.MF':m.replace(needle,b'\r\nVersion: 2.7.3-dev.107\r\n')}
        output.comment=z.comment
        for info in z.infolist():output.writestr(copy.copy(info),changes.get(info.filename,z.read(info)),compresslevel=9)
    return raw,pins
def build(parent,cache,out,initialize=False):
    need(out.resolve()==out and not out.exists() and not out.is_relative_to(cache),'unsafe output')
    lock={} if initialize else json.loads((HERE/'candidate.json').read_text())
    with tempfile.TemporaryDirectory(dir=out.parent) as tmp:
        raw,pins=compose_raw(parent,cache,Path(tmp));digest=sha(raw)
        need(initialize or (pins==lock['owners'] and digest==lock['raw']),'unreviewed version raw')
        pack=module('pack_107',REV/'v2.6.4-dev.19/reproduce.py')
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
