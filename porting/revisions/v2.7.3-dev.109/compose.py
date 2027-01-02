"""Full current ModernShorts proof, then version-only successor."""
import argparse,copy,json,sys,tempfile,importlib.util
from pathlib import Path
from zipfile import ZipFile
HERE=Path(__file__).resolve().parent;REV=HERE.parent;ROOT=REV.parents[1]
sp=importlib.util.spec_from_file_location('phase4_prior108',REV/'v2.7.3-dev.108/compose.py')
prior108=importlib.util.module_from_spec(sp);sp.loader.exec_module(prior108)
sys.path.insert(0,str(HERE));sys.path.insert(0,str(ROOT/'porting/source-ownership'))
prior107=prior108.prior107;prior106=prior108.prior106;previous=prior108.previous;module=prior108.module;need=prior108.need;sha=prior108.sha;run=prior108.run
VERSION='2.7.3-dev.109';BASE=prior108.BASE;PARENT=prior108.PARENT
ACCEPTED='195cd6faf6193a6de7630565454dd2bf65aa0e46df1bdc23322fe134442cafe7'
from modern_complete_owner import ModernCompleteOwner
owners=prior108.owners
def modern_proof():return ModernCompleteOwner(ROOT,PARENT,ACCEPTED)
def compose_raw(parent,cache,area):
    old,surface,catalog=owners()
    lock=json.loads((REV/'v2.7.3-dev.108/candidate.json').read_text());need(lock['mpp']==ACCEPTED,'approved dev108 candidate')
    raw108,pins=prior108.compose_raw(parent,cache,area)
    need(sha(raw108)==lock['raw'] and pins==lock['owners'],'exact dev108 raw/source checkpoint')
    print('DIRECT raw108',sha(raw108),'exact source checkpoint',flush=True)
    root=area/'batch11/overlay/after';dex=area/'batch11/overlay/output.dex'
    stage=area/'batch12';stage.mkdir()
    abi=area/'batch6/mixed/compiler-only.jar';cp=previous.prior.ensure(cache);tool=area/'playback/tool'
    modern=modern_proof()
    modern.verify(parent,abi,area/'batch11/catalog/current-helper-abi.jar',area/'batch8/lifecycle/program',cache,stage/'modern',root,run,cp)
    # Current source proofs only: no definition donor or registry change.
    donor=stage/'donor';donor.mkdir();oldver=root/(previous.VER[1:-1]+'.smali');newver=donor/(previous.VER[1:-1]+'.smali')
    text=oldver.read_text();need(text.count('"2.7.3-dev.108"')==1,'version literal')
    newver.parent.mkdir(parents=True);newver.write_text(text.replace('"2.7.3-dev.108"','"'+VERSION+'"'))
    overlay=stage/'overlay';overlay.mkdir()
    helper=previous.prior.engine.dex_set(dex,root,overlay,donor,{previous.VER},set(),cp,tool)
    before,after=previous.census(root),previous.census(overlay/'after')
    need(set(before)==set(after) and {n for n in after if before[n]!=after[n]}=={previous.VER},'version only scope')
    surface.verify_final(overlay/'after');catalog.verify_final(overlay/'after')
    prior107.ShortsComplete(old,prior107.shorts_proofs()).verify_final(overlay/'after')
    old[8].verify_final(overlay/'after');modern.verify_final(overlay/'after')
    pins={previous.VER:{'before':before[previous.VER],'after':after[previous.VER]}}
    raw=area/'candidate109.raw'
    with ZipFile(raw108) as z,ZipFile(raw,'x') as output:
        need(dex.read_bytes()==z.read('nicoid/helpers.mpe'),'approved helper')
        m=z.read('META-INF/MANIFEST.MF');needle=b'\r\nVersion: 2.7.3-dev.108\r\n'
        need(m.count(needle)==1,'manifest version')
        changes={'nicoid/helpers.mpe':helper,'META-INF/MANIFEST.MF':m.replace(needle,b'\r\nVersion: 2.7.3-dev.109\r\n')}
        output.comment=z.comment
        for info in z.infolist():output.writestr(copy.copy(info),changes.get(info.filename,z.read(info)),compresslevel=9)
    return raw,pins
def build(parent,cache,out,initialize=False):
    need(out.resolve()==out and not out.exists() and not out.is_relative_to(cache),'unsafe output')
    lock={} if initialize else json.loads((HERE/'candidate.json').read_text())
    with tempfile.TemporaryDirectory(dir=out.parent) as tmp:
        raw,pins=compose_raw(parent,cache,Path(tmp));digest=sha(raw)
        need(initialize or (pins==lock['owners'] and digest==lock['raw']),'unreviewed version raw')
        pack=module('pack_109',REV/'v2.6.4-dev.19/reproduce.py')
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
