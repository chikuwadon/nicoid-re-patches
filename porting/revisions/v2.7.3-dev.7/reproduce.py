"""Phase 4 batch 5 — current data/UI owners, exact typed callback generation and runtime leaves."""
import argparse,importlib.util,json,tempfile
from pathlib import Path
from zipfile import ZipFile
HERE=Path(__file__).resolve().parent;REV=HERE.parent;ROOT=REV.parents[1]
s=importlib.util.spec_from_file_location('previous_batch',REV/'v2.7.3-dev.6/reproduce.py')
prior=importlib.util.module_from_spec(s);s.loader.exec_module(prior)
previous=prior.previous
need,sha,run,module=prior.need,prior.sha,prior.run,prior.module
VERSION='2.7.3-dev.7';BASE=prior.BASE
from owner import read_json
from java_fragments import JavaFragments
from runtime_leaves import RuntimeLeaves,RuntimeLeafSequence
from java_families import JavaFamilies
from shorts_callback_owner import ShortsCallbackOwner

def owners():
    accepted=read_json(REV/'v2.7.3-dev.6/candidate.json')
    parent={'version':'2.7.2','bytes':previous.BYTES,'sha256':BASE}
    ui,groups,inherited,callback=prior.owners()
    browser,data,comment=groups.pop(),groups.pop(),groups.pop()
    need([len(x.defs) for x in (browser,data,comment)]==[3,9,7],'unexpected previous owner scope')
    competing=set(read_json(ROOT/'porting/canonical/2.7.1/ownership.json')['types'])|previous.PROGRAM|{previous.VER}|set(ui.defs)|set(callback.defs)
    for group in groups:competing|=group.defs.keys()
    for name,base,cls,count in [('comment-ui-ownership',comment,JavaFamilies,7),
                                ('data-fragments',data,JavaFragments,14),
                                ('shorts-adapters',browser,JavaFragments,4),
                                ('selection-surface-ownership',None,JavaFamilies,1)]:
        group=cls(ROOT,HERE/(name+'.json'),parent=parent,accepted=accepted['mpp'],competing=competing|inherited.additions|inherited.replacements)
        need(group.data['version']==VERSION and len(group.defs)==count,'unexpected successor owner scope '+name)
        if base:need(all(group.defs[n]['sha256']==row['sha256'] for n,row in base.defs.items()),'previous definition drift '+name)
        groups.append(group);competing|=group.defs.keys()
    factory=ShortsCallbackOwner(ROOT,HERE/'shorts-browser-callbacks.json',parent=parent,accepted=accepted['mpp'],competing=competing|inherited.additions|inherited.replacements)
    need(factory.data['version']==VERSION,'unexpected new factory version')
    competing|=factory.defs.keys()
    stage=RuntimeLeaves(ROOT,HERE/'shorts-view-logic.json',parent=parent,accepted=accepted['mpp'],competing=competing)
    need(stage.data['version']==VERSION and stage.owner=='Le/e/a/ShortsViewLogic277;' and sum(map(len,stage.data['methods'].values()))==5,'unexpected fifth-batch leaf scope')
    seq=RuntimeLeafSequence((*inherited.stages,stage),competing=competing)
    return ui,groups,seq,callback,factory

def build(parent,cache,out,initialize=False,identity=False,identity_cache=None):
    need(out.resolve()==out and not out.exists() and not out.is_relative_to(cache),'unsafe output')
    ui,groups,seq,callback,factory=owners()
    leaves=RuntimeLeafSequence(seq.stages[:-1]) if identity else seq
    version=prior.VERSION if identity else VERSION
    lock_path=(REV/'v2.7.3-dev.6' if identity else HERE)/'candidate.json'
    lock={} if initialize else read_json(lock_path)
    need(not (initialize and identity),'identity verification must use accepted lock')
    need(identity_cache is None or (identity and sha(identity_cache)==lock['mpp'] and identity_cache.stat().st_size==lock['bytes']),
         'identity compression cache must be exact accepted MPP')
    with tempfile.TemporaryDirectory(dir=out.parent) as t:
        area=Path(t);raw=area/'raw.mpp'
        pins=previous.raw(parent,cache,area,raw,ui=ui,extra_ui=groups,leaves=leaves,version=version,inherited_leaves=True,callbacks=(callback,factory))
        callback_test=module('callback_negatives',prior.HERE/'tests/test_callback_owner.py')
        callback_test.check(ROOT,prior.HERE/'shorts-callbacks.json',area/'before-helper',area/'callback-0/decoded')
        factory_test=module('callback_factory_negatives',HERE/'tests/test_shorts_callback_owner.py')
        factory_test.check(ROOT,HERE/'shorts-browser-callbacks.json',area/'before-helper',area/'callback-1')
        adapter_test=module('adapter_negatives',HERE/'tests/test_adapter_proofs.py')
        adapter_test.check(area,[ui,*groups])
        digest=sha(raw);accepted=read_json(REV/'v2.7.3-dev.6/candidate.json')['owners']
        extra=set() if identity else set().union(*(s.replacements|s.additions for s in seq.stages[-1:]))
        need(pins.keys()==accepted.keys()|extra,'unreviewed source output scope')
        for n,row in accepted.items():
            need(pins[n]['before']==row['before'],'public parent owner drift')
            if n==previous.VER:continue
            if identity or n not in extra:need(pins[n]==row,'accepted runtime definition drift '+n)
        for typ,h in leaves.final.items():need(pins[typ]['after']==h,'successor final owner pin')
        for stage in leaves.stages:need(pins[stage.owner]['before'] is None and pins[stage.owner]['after']==stage.data['generated_sha256'],'new helper pin')
        need(initialize or (pins==lock['owners'] and digest==lock['raw']),'unreviewed source output')
        pack=module('pack_leaf277',REV/'v2.6.4-dev.19/reproduce.py')
        if initialize:pack.pack(REV/'v2.6.4-dev.19',cache,raw,digest,out)
        else:pack.pack(REV/'v2.6.4-dev.19',cache,raw,digest,out,parent=identity_cache or parent,parent_sha=lock['mpp'] if identity_cache else BASE,output_sha=lock['mpp'])
        previous.verify_members(parent,out,version=version,extra_additions=leaves.additions)
        with ZipFile(raw) as a,ZipFile(out) as b:
            need(a.namelist()==b.namelist() and all(a.read(k)==b.read(k) for k in a.namelist()),'compression drift')
        result={'owners':pins,'raw':digest,'mpp':sha(out),'bytes':out.stat().st_size}
        need(initialize or result==lock,'candidate lock mismatch')
        print('CANDIDATE',json.dumps(result,sort_keys=True),flush=True)
        if initialize:lock_path.write_text(json.dumps(result,sort_keys=True,indent=2)+'\n')
        if identity:print('PASS same-version canonical byte identity for six new real Java nested owners, State source, historical surface chain and 16 typed generated callbacks',flush=True)
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('parent',type=Path);p.add_argument('cache',type=Path);p.add_argument('out',type=Path)
    p.add_argument('--initialize',action='store_true');p.add_argument('--identity',action='store_true');p.add_argument('--identity-cache',type=Path);a=p.parse_args()
    build(a.parent,a.cache,a.out,a.initialize,a.identity,a.identity_cache)
