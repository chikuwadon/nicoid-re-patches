"""Phase 4 batch 2: exact current Bookmark/comment families and Java nested fragments."""
import argparse,importlib.util,json,sys,tempfile
from pathlib import Path
from zipfile import ZipFile
HERE=Path(__file__).resolve().parent;REV=HERE.parent;ROOT=REV.parents[1]
spec=importlib.util.spec_from_file_location('leaf2733',REV/'v2.7.3-dev.3/reproduce.py')
phase4=importlib.util.module_from_spec(spec);spec.loader.exec_module(phase4)
previous=phase4.previous
need,sha,run,module=phase4.need,phase4.sha,phase4.run,phase4.module
VERSION='2.7.3-dev.4';BASE=phase4.BASE
from owner import read_json
from java_families import JavaFamilies
from java_fragments import JavaFragments

def owners():
    accepted=read_json(REV/'v2.7.3-dev.3/candidate.json')
    parent={'version':'2.7.2','bytes':previous.BYTES,'sha256':BASE}
    ui,groups,leaves=phase4.owners()
    competing=set(read_json(ROOT/'porting/canonical/2.7.1/ownership.json')['types'])|previous.PROGRAM|{previous.VER}|set(ui.defs)|leaves.replacements|leaves.additions
    for group in groups:competing|=group.defs.keys()
    for name,count in [('bookmark',53),('comment-ui',7)]:
        owner=JavaFamilies(ROOT,HERE/(name+'-ownership.json'),parent=parent,accepted=accepted['mpp'],competing=competing)
        need(owner.data['schema']==3 and owner.data['version']==VERSION and len(owner.defs)==count,
             'unexpected current phase-4 composite family '+name)
        groups.append(owner);competing|=owner.defs.keys()
    fragments=JavaFragments(ROOT,HERE/'data-fragments.json',parent=parent,accepted=accepted['mpp'],competing=competing)
    need(fragments.data['version']==VERSION and len(fragments.defs)==4,'unexpected runtime fragment scope')
    groups.append(fragments)
    return ui,groups,leaves

def build(parent,cache,out,initialize=False,identity=False,identity_cache=None):
    need(out.resolve()==out and not out.exists() and not out.is_relative_to(cache),'unsafe output')
    ui,groups,leaves=owners()
    version=phase4.VERSION if identity else VERSION
    lock_path=(REV/'v2.7.3-dev.3' if identity else HERE)/'candidate.json'
    lock={} if initialize else read_json(lock_path)
    need(not (initialize and identity),'identity verification must use accepted lock')
    need(identity_cache is None or (identity and sha(identity_cache)==lock['mpp'] and identity_cache.stat().st_size==lock['bytes']),
         'identity cache must be the exact accepted final MPP, for local compression verification only')
    with tempfile.TemporaryDirectory(dir=out.parent) as t:
        area=Path(t);raw=area/'raw.mpp'
        pins=previous.raw(parent,cache,area,raw,ui=ui,extra_ui=groups,leaves=leaves,version=version,inherited_leaves=True)
        digest=sha(raw);accepted=read_json(REV/'v2.7.3-dev.3/candidate.json')['owners']
        need(pins.keys()==accepted.keys() and
             all(pins[n]==accepted[n] for n in accepted if n!=previous.VER),'accepted application owner drift')
        need(initialize or (pins==lock['owners'] and digest==lock['raw']),'unreviewed source output')
        pack=module('pack_composite273',REV/'v2.6.4-dev.19/reproduce.py')
        if initialize:pack.pack(REV/'v2.6.4-dev.19',cache,raw,digest,out)
        else:pack.pack(REV/'v2.6.4-dev.19',cache,raw,digest,out,parent=identity_cache or parent,
                       parent_sha=lock['mpp'] if identity_cache else BASE,output_sha=lock['mpp'])
        previous.verify_members(parent,out,version=version,extra_additions=leaves.additions)
        with ZipFile(raw) as a,ZipFile(out) as b:
            need(a.namelist()==b.namelist() and all(a.read(k)==b.read(k) for k in a.namelist()),'compression drift')
        result={'owners':pins,'raw':digest,'mpp':sha(out),'bytes':out.stat().st_size}
        need(initialize or result==lock,'candidate lock mismatch')
        print('CANDIDATE',json.dumps(result,sort_keys=True),flush=True)
        if initialize:lock_path.write_text(json.dumps(result,sort_keys=True,indent=2)+'\n')
        if identity:print('PASS same-version canonical byte identity with 64 verified additional Java or composite definitions',flush=True)
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('parent',type=Path);p.add_argument('cache',type=Path);p.add_argument('out',type=Path)
    p.add_argument('--initialize',action='store_true');p.add_argument('--identity',action='store_true');p.add_argument('--identity-cache',type=Path);a=p.parse_args()
    build(a.parent,a.cache,a.out,a.initialize,a.identity,a.identity_cache)
