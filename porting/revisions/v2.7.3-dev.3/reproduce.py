"""Phase 4, batch 1: complete identity families and five exact Java leaves."""
import argparse,importlib.util,json,sys,tempfile
from pathlib import Path
from zipfile import ZipFile
HERE=Path(__file__).resolve().parent;REV=HERE.parent;ROOT=REV.parents[1]
spec=importlib.util.spec_from_file_location('ui2732',REV/'v2.7.3-dev.2/reproduce.py')
phase3=importlib.util.module_from_spec(spec);spec.loader.exec_module(phase3)
previous=phase3.previous
need,sha,run,module=previous.need,previous.sha,previous.run,previous.module
VERSION='2.7.3-dev.3';BASE=previous.BASE
from owner import read_json
from java_families import JavaFamilies
from runtime_leaves import RuntimeLeaves

def owners():
    accepted=read_json(REV/'v2.7.3-dev.2/candidate.json')
    parent={'version':'2.7.2','bytes':previous.BYTES,'sha256':BASE}
    ui=phase3.ui_owner()
    inherited=set(read_json(ROOT/'porting/canonical/2.7.1/ownership.json')['types'])|previous.PROGRAM|{previous.VER}|set(ui.defs)
    extra=[]
    for name,count in [('ng',26),('series',35)]:
        owner=JavaFamilies(ROOT,HERE/(name+'-ownership.json'),parent=parent,accepted=accepted['mpp'],competing=inherited)
        need(owner.data['schema']==2 and owner.data['version']==VERSION and len(owner.defs)==count,
             'unexpected current identity family '+name)
        inherited|=owner.defs.keys();extra.append(owner)
    leaves=RuntimeLeaves(ROOT,HERE/'runtime-logic.json',parent=parent,accepted=accepted['mpp'],competing=inherited)
    need(leaves.data['version']==VERSION and leaves.owner=='Le/e/a/RuntimeLogic274;' and
         leaves.replacements=={'Le/e/a/ShortsBrowser;','Le/e/a/CatalogReorder98;','Le/e/a/PlaylistCatalogD2;'} and
         sum(map(len,leaves.data['methods'].values()))==5,'unreviewed leaf migration scope')
    return ui,extra,leaves

def build(parent,cache,out,initialize=False,identity=False):
    need(out.resolve()==out and not out.exists() and not out.is_relative_to(cache),'unsafe output')
    ui,extra,leaves=owners()
    version=phase3.VERSION if identity else VERSION
    lock_path=(REV/'v2.7.3-dev.2' if identity else HERE)/'candidate.json'
    lock={} if initialize else read_json(lock_path)
    need(not (initialize and identity),'identity verification must use accepted lock')
    with tempfile.TemporaryDirectory(dir=out.parent) as t:
        area=Path(t);raw=area/'raw.mpp'
        pins=previous.raw(parent,cache,area,raw,ui=ui,extra_ui=extra,
                          leaves=None if identity else leaves,version=version)
        digest=sha(raw);accepted=read_json(REV/'v2.7.3-dev.2/candidate.json')['owners']
        extra_types=set() if identity else leaves.replacements|leaves.additions
        need(pins.keys()==accepted.keys()|extra_types and
             all(pins[n]==accepted[n] for n in accepted if n!=previous.VER),'accepted application owner drift')
        need(initialize or (pins==lock['owners'] and digest==lock['raw']),'unreviewed source output')
        pack=module('pack_leaf273',REV/'v2.6.4-dev.19/reproduce.py')
        if initialize:pack.pack(REV/'v2.6.4-dev.19',cache,raw,digest,out)
        else:pack.pack(REV/'v2.6.4-dev.19',cache,raw,digest,out,parent=parent,parent_sha=BASE,output_sha=lock['mpp'])
        previous.verify_members(parent,out,version=version,extra_additions=() if identity else leaves.additions)
        with ZipFile(raw) as a,ZipFile(out) as b:
            need(a.namelist()==b.namelist() and all(a.read(k)==b.read(k) for k in a.namelist()),'compression drift')
        result={'owners':pins,'raw':digest,'mpp':sha(out),'bytes':out.stat().st_size}
        need(initialize or result==lock,'candidate lock mismatch')
        print('CANDIDATE',json.dumps(result,sort_keys=True),flush=True)
        if initialize:lock_path.write_text(json.dumps(result,sort_keys=True,indent=2)+'\n')
        if identity:print('PASS same-version canonical byte identity with 61 additional Java source owners',flush=True)
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('parent',type=Path);p.add_argument('cache',type=Path);p.add_argument('out',type=Path)
    p.add_argument('--initialize',action='store_true');p.add_argument('--identity',action='store_true');a=p.parse_args()
    build(a.parent,a.cache,a.out,a.initialize,a.identity)
