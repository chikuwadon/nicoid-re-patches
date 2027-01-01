"""Product-neutral ownership migration from the public stable and accepted recipe."""
import argparse,json,sys,tempfile
from pathlib import Path
from zipfile import ZipFile
HERE=Path(__file__).resolve().parent;REV=HERE.parent;ROOT=REV.parents[1]
sys.path.insert(0,str(REV/'v2.7.3-dev.1'))
import importlib.util
spec=importlib.util.spec_from_file_location('mixed2731',REV/'v2.7.3-dev.1/reproduce.py')
previous=importlib.util.module_from_spec(spec);spec.loader.exec_module(previous)
need,sha,run,module=previous.need,previous.sha,previous.run,previous.module
VERSION='2.7.3-dev.2';BASE=previous.BASE
sys.path.insert(0,str(ROOT/'porting/source-ownership'))
from java_families import JavaFamilies
from owner import read_json

def ui_owner():
    old=read_json(REV/'v2.7.3-dev.1/candidate.json')
    parent={'version':'2.7.2','bytes':previous.BYTES,'sha256':BASE}
    comment=read_json(ROOT/'porting/canonical/2.7.1/ownership.json')
    owner=JavaFamilies(ROOT,HERE/'ui-ownership.json',parent=parent,accepted=old['mpp'],
                       competing=set(comment['types'])|previous.PROGRAM|{previous.VER})
    need(owner.data['version']==VERSION,'wrong current Java owner version')
    owner.verify_historical_batches({'CommentSearch268.java','ShortsCard274.java'})
    return owner

def build(parent,cache,out,initialize=False,identity=False):
    need(out.resolve()==out and not out.exists() and not out.is_relative_to(cache),'unsafe output')
    owner=ui_owner()
    version=previous.VERSION if identity else VERSION
    lock_path=(REV/'v2.7.3-dev.1' if identity else HERE)/'candidate.json'
    lock={} if initialize else read_json(lock_path)
    need(not (initialize and identity),'identity verification must use accepted lock')
    with tempfile.TemporaryDirectory(dir=out.parent) as t:
        work=Path(t);raw=work/'raw.mpp'
        pins=previous.raw(parent,cache,work,raw,ui=owner,version=version);digest=sha(raw)
        accepted=read_json(REV/'v2.7.3-dev.1/candidate.json')['owners']
        need(pins.keys()==accepted.keys() and all(pins[n]==accepted[n] for n in pins if n!=previous.VER),
             'accepted application owner drift')
        need(initialize or (pins==lock['owners'] and digest==lock['raw']),'unreviewed source output')
        pack=module('pack_ui273',REV/'v2.6.4-dev.19/reproduce.py')
        if initialize:pack.pack(REV/'v2.6.4-dev.19',cache,raw,digest,out)
        else:pack.pack(REV/'v2.6.4-dev.19',cache,raw,digest,out,parent=parent,parent_sha=BASE,output_sha=lock['mpp'])
        previous.verify_members(parent,out,version=version)
        with ZipFile(raw) as a,ZipFile(out) as b:
            need(a.namelist()==b.namelist() and all(a.read(k)==b.read(k) for k in a.namelist()),'compression drift')
        result={'owners':pins,'raw':digest,'mpp':sha(out),'bytes':out.stat().st_size}
        need(initialize or result==lock,'candidate lock mismatch')
        print('CANDIDATE',json.dumps(result,sort_keys=True),flush=True)
        if initialize:lock_path.write_text(json.dumps(result,sort_keys=True,indent=2)+'\n')
        if identity:print('PASS same-version canonical byte identity with all new authoritative sources',flush=True)
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('parent',type=Path);p.add_argument('cache',type=Path);p.add_argument('out',type=Path)
    p.add_argument('--initialize',action='store_true');p.add_argument('--identity',action='store_true');a=p.parse_args()
    build(a.parent,a.cache,a.out,a.initialize,a.identity)
