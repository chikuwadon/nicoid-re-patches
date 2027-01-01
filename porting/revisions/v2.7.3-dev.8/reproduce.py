"""Phase 4 batch 6 — selected catalog/selection owners, typed callbacks and list presentation leaves."""
import argparse,importlib.util,json,tempfile
from pathlib import Path
from zipfile import ZipFile
HERE=Path(__file__).resolve().parent;REV=HERE.parent;ROOT=REV.parents[1]
s=importlib.util.spec_from_file_location('previous_batch',REV/'v2.7.3-dev.7/reproduce.py')
prior=importlib.util.module_from_spec(s);s.loader.exec_module(prior)
previous=prior.previous
need,sha,run,module=prior.need,prior.sha,prior.run,prior.module
VERSION='2.7.3-dev.8';BASE=prior.BASE
from owner import read_json
from java_fragments import JavaFragments
from runtime_leaves import RuntimeLeaves,RuntimeLeafSequence
from java_families import JavaFamilies
from list_callback_owner import ListCallbackOwner

def owners():
    accepted=read_json(REV/'v2.7.3-dev.7/candidate.json')
    parent={'version':'2.7.2','bytes':previous.BYTES,'sha256':BASE}
    ui,groups,inherited,callback,factory=prior.owners()
    need([len(g.defs) for g in groups]==[26,35,53,7,14,4,1],'unexpected previous owner scope')
    old=groups.pop(4)
    competing=set(read_json(ROOT/'porting/canonical/2.7.1/ownership.json')['types'])|previous.PROGRAM|{previous.VER}|set(ui.defs)|set(callback.defs)|set(factory.defs)
    for group in groups:competing|=group.defs.keys()
    data=JavaFragments(ROOT,HERE/'data-fragments.json',parent=parent,accepted=accepted['mpp'],competing=competing|inherited.additions|inherited.replacements)
    need(data.data['version']==VERSION and len(data.defs)==16 and
         all(data.defs[n]['sha256']==row['sha256'] for n,row in old.defs.items()),'unexpected data fragment scope/drift')
    groups.insert(4,data);competing|=data.defs.keys()
    lists=ListCallbackOwner(ROOT,HERE/'list-callbacks.json',parent=parent,accepted=accepted['mpp'],competing=competing|inherited.additions|inherited.replacements)
    need(lists.data['version']==VERSION and len(lists.defs)==25,'unexpected new list factory version')
    competing|=lists.defs.keys()
    stage=RuntimeLeaves(ROOT,HERE/'shorts-list.json',parent=parent,accepted=accepted['mpp'],competing=competing)
    need(stage.data['version']==VERSION and stage.owner=='Le/e/a/ShortsList278;' and sum(map(len,stage.data['methods'].values()))==9,'unexpected sixth-batch leaf scope')
    seq=RuntimeLeafSequence((*inherited.stages,stage),competing=competing)
    return ui,groups,seq,callback,factory,lists

def build(parent,cache,out,initialize=False,identity=False,identity_cache=None):
    need(out.resolve()==out and not out.exists() and not out.is_relative_to(cache),'unsafe output')
    ui,groups,seq,callback,factory,lists=owners()
    leaves=RuntimeLeafSequence(seq.stages[:-1]) if identity else seq
    version=prior.VERSION if identity else VERSION
    lock_path=(REV/'v2.7.3-dev.7' if identity else HERE)/'candidate.json'
    lock={} if initialize else read_json(lock_path)
    need(not (initialize and identity),'identity verification must use accepted lock')
    need(identity_cache is None or (identity and sha(identity_cache)==lock['mpp'] and identity_cache.stat().st_size==lock['bytes']),
         'identity compression cache must be exact accepted MPP')
    with tempfile.TemporaryDirectory(dir=out.parent) as t:
        area=Path(t);raw=area/'raw.mpp'
        pins=previous.raw(parent,cache,area,raw,ui=ui,extra_ui=groups,leaves=leaves,version=version,inherited_leaves=True,callbacks=(callback,factory,lists))
        callback_test=module('callback_negatives',prior.prior.HERE/'tests/test_callback_owner.py')
        callback_test.check(ROOT,prior.prior.HERE/'shorts-callbacks.json',area/'before-helper',area/'callback-0/decoded')
        factory_test=module('callback_factory_negatives',prior.HERE/'tests/test_shorts_callback_owner.py')
        factory_test.check(ROOT,prior.HERE/'shorts-browser-callbacks.json',area/'before-helper',area/'callback-1')
        lists_test=module('list_factory_negatives',HERE/'tests/test_list_callback_owner.py')
        lists_test.check(ROOT,HERE/'list-callbacks.json',area/'before-helper',area/'callback-2',area/'mixed/compiler-only.jar')
        adapter_test=module('adapter_negatives',HERE/'tests/test_adapter_proofs.py')
        adapter_test.check(area,[ui,*groups])
        digest=sha(raw);accepted=read_json(REV/'v2.7.3-dev.7/candidate.json')['owners']
        extra=set() if identity else set().union(*(s.replacements|s.additions for s in seq.stages[-1:]))
        need(pins.keys()==accepted.keys()|extra,'unreviewed source output scope')
        for n,row in accepted.items():
            need(pins[n]['before']==row['before'],'public parent owner drift')
            if n==previous.VER:continue
            if identity or n not in extra:need(pins[n]==row,'accepted runtime definition drift '+n)
        for typ,h in leaves.final.items():need(pins[typ]['after']==h,'successor final owner pin')
        for stage in leaves.stages:need(pins[stage.owner]['before'] is None and pins[stage.owner]['after']==stage.data['generated_sha256'],'new helper pin')
        need(initialize or (pins==lock['owners'] and digest==lock['raw']),'unreviewed source output')
        pack=module('pack_leaf278',REV/'v2.6.4-dev.19/reproduce.py')
        if initialize:pack.pack(REV/'v2.6.4-dev.19',cache,raw,digest,out)
        else:pack.pack(REV/'v2.6.4-dev.19',cache,raw,digest,out,parent=identity_cache or parent,parent_sha=lock['mpp'] if identity_cache else BASE,output_sha=lock['mpp'])
        previous.verify_members(parent,out,version=version,extra_additions=leaves.additions)
        with ZipFile(raw) as a,ZipFile(out) as b:
            need(a.namelist()==b.namelist() and all(a.read(k)==b.read(k) for k in a.namelist()),'compression drift')
        result={'owners':pins,'raw':digest,'mpp':sha(out),'bytes':out.stat().st_size}
        need(initialize or result==lock,'candidate lock mismatch')
        print('CANDIDATE',json.dumps(result,sort_keys=True),flush=True)
        if initialize:lock_path.write_text(json.dumps(result,sort_keys=True,indent=2)+'\n')
        if identity:print('PASS same-version canonical byte identity for Mark/Tail real Java owners and 25 typed generated callbacks',flush=True)
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('parent',type=Path);p.add_argument('cache',type=Path);p.add_argument('out',type=Path)
    p.add_argument('--initialize',action='store_true');p.add_argument('--identity',action='store_true');p.add_argument('--identity-cache',type=Path);a=p.parse_args()
    build(a.parent,a.cache,a.out,a.initialize,a.identity,a.identity_cache)
