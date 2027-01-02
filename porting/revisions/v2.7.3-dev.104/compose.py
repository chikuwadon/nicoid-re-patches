"""Apply the related-list glass correction to the exact current source checkpoint."""
import argparse,copy,json,sys,tempfile
from pathlib import Path
from zipfile import ZipFile
HERE=Path(__file__).resolve().parent;REV=HERE.parent;ROOT=REV.parents[1]
sys.path.insert(0,str(REV/'v2.7.3-dev.103'))
# Direct module name remains distinct from the current recipe.
import importlib.util
spec=importlib.util.spec_from_file_location('glass_prior103',REV/'v2.7.3-dev.103/compose.py')
prior103=importlib.util.module_from_spec(spec);spec.loader.exec_module(prior103)
sys.path.insert(0,str(HERE))
from glass_fix import load,apply,verify_final,OWNER,HELPER,REL,NEW
need,sha,run,module=prior103.need,prior103.sha,prior103.run,prior103.module
previous=prior103.previous;VERSION='2.7.3-dev.104';BASE=prior103.BASE
def compose_raw(parent,cache,area,initialize=False,source_owners=None):
    d=load()
    lock={} if initialize else json.loads((HERE/'candidate.json').read_text())
    raw103,pins103=prior103.compose_raw(parent,cache,area,source_owners=source_owners)
    need(sha(raw103)==d['accepted_raw'],'current source checkpoint changed')
    print('DIRECT raw103',sha(raw103),'accepted exact source checkpoint',flush=True)
    root=area/'successor/overlay/after';dex=area/'successor/overlay/output.dex'
    cp=previous.prior.ensure(cache);tool=area/'playback/tool'
    stage=area/'glass';stage.mkdir();donor=stage/'donor';donor.mkdir()
    with ZipFile(raw103) as z:need(dex.read_bytes()==z.read('nicoid/helpers.mpe'),'unexpected checkpoint helper')
    apply(root,donor,cache,stage,cp,previous.prior,run)
    oldver=root/(previous.VER[1:-1]+'.smali');newver=donor/(previous.VER[1:-1]+'.smali')
    text=oldver.read_text();need(text.count('"2.7.3-dev.103"')==1,'version literal');newver.write_text(text.replace('"2.7.3-dev.103"','"'+VERSION+'"'))
    replacements={OWNER,previous.VER};additions={HELPER}
    overlay=stage/'overlay';overlay.mkdir()
    helper=previous.prior.engine.dex_set(dex,root,overlay,donor,replacements,additions,cp,tool)
    need(all(int.from_bytes(helper[i:i+4],'little')<=65536-8192 for i in (64,80,88)),'DEX capacity')
    before,after=previous.census(root),previous.census(overlay/'after')
    need(not set(before)-set(after) and {n for n in after if before.get(n)!=after[n]}==replacements|additions,'glass owner scope')
    pins={n:{'before':before.get(n),'after':after[n]} for n in sorted(replacements|additions)}
    verify_final(overlay/'after',d)
    raw=area/'candidate104.raw'
    with ZipFile(raw103) as z,ZipFile(raw,'x') as output:
        changes=previous.reg.edit_registry(z,additions,cache,stage,cp,tool,run,parent_pin=d['registry_parent'])
        m=z.read('META-INF/MANIFEST.MF');needle=b'\r\nVersion: 2.7.3-dev.103\r\n'
        need(m.count(needle)==1,'manifest version')
        changes.update({'nicoid/helpers.mpe':helper,'META-INF/MANIFEST.MF':m.replace(needle,b'\r\nVersion: 2.7.3-dev.104\r\n')})
        output.comment=z.comment
        for info in z.infolist():output.writestr(copy.copy(info),changes.get(info.filename,z.read(info)),compresslevel=9)
    digest=sha(raw)
    need(initialize or (pins==lock['owners'] and digest==lock['raw']),'unreviewed glass raw')
    return raw,pins

def build(parent,cache,out,initialize=False):
    need(out.resolve()==out and not out.exists() and not out.is_relative_to(cache),'unsafe output')
    lock={} if initialize else json.loads((HERE/'candidate.json').read_text())
    with tempfile.TemporaryDirectory(dir=out.parent) as tmp:
        raw,pins=compose_raw(parent,cache,Path(tmp),initialize=initialize)
        digest=sha(raw)
        pack=module('pack_104',REV/'v2.6.4-dev.19/reproduce.py')
        if initialize:pack.pack(REV/'v2.6.4-dev.19',cache,raw,digest,out)
        else:pack.pack(REV/'v2.6.4-dev.19',cache,raw,digest,out,parent=parent,parent_sha=BASE,output_sha=lock['mpp'])
        with ZipFile(raw) as a,ZipFile(out) as b:need(a.namelist()==b.namelist() and all(a.read(n)==b.read(n) for n in a.namelist()),'compression drift')
        result={'raw':digest,'mpp':sha(out),'bytes':out.stat().st_size,'owners':pins}
        need(initialize or result==lock,'candidate MPP pin')
        if initialize:(HERE/'candidate.json').write_text(json.dumps(result,sort_keys=True,indent=2)+'\n')
        print('CANDIDATE',json.dumps(result,sort_keys=True),flush=True)
if __name__=='__main__':
    ap=argparse.ArgumentParser()
    for name in ('parent','cache','out'):ap.add_argument(name,type=Path)
    ap.add_argument('--initialize',action='store_true');a=ap.parse_args()
    build(a.parent.resolve(),a.cache.resolve(),a.out.resolve(),a.initialize)
