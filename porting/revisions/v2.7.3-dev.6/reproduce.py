"""Phase 4 batch 4 — generated callback provenance and real Java fragments/leaves."""
import argparse,importlib.util,json,tempfile
from pathlib import Path
from zipfile import ZipFile
HERE=Path(__file__).resolve().parent;REV=HERE.parent;ROOT=REV.parents[1]
s=importlib.util.spec_from_file_location('previous_batch',REV/'v2.7.3-dev.5/reproduce.py')
prior=importlib.util.module_from_spec(s);s.loader.exec_module(prior)
previous=prior.previous
need,sha,run,module=prior.need,prior.sha,prior.run,prior.module
VERSION='2.7.3-dev.6';BASE=prior.BASE
from owner import read_json
from java_fragments import JavaFragments
from runtime_leaves import RuntimeLeaves,RuntimeLeafSequence
from callback_owner import CallbackOwner

def owners():
    accepted=read_json(REV/'v2.7.3-dev.5/candidate.json')
    parent={'version':'2.7.2','bytes':previous.BYTES,'sha256':BASE}
    ui,groups,inherited=prior.owners();old=groups.pop()
    competing=set(read_json(ROOT/'porting/canonical/2.7.1/ownership.json')['types'])|previous.PROGRAM|{previous.VER}|set(ui.defs)
    for group in groups:competing|=group.defs.keys()
    for file,count in [('data-fragments',9),('shorts-adapters',3)]:
        fragment=JavaFragments(ROOT,HERE/(file+'.json'),parent=parent,accepted=accepted['mpp'],competing=competing|inherited.additions|inherited.replacements)
        need(fragment.data['version']==VERSION and len(fragment.defs)==count,'unexpected successor fragment scope')
        if file=='data-fragments':
            need(all(fragment.defs[n]['sha256']==row['sha256'] for n,row in old.defs.items()),'previous nested definition drift')
        groups.append(fragment);competing|=fragment.defs.keys()
    callback=CallbackOwner(ROOT,HERE/'shorts-callbacks.json',parent=parent,accepted=accepted['mpp'],competing=competing|inherited.additions|inherited.replacements)
    need(callback.data['version']==VERSION,'unexpected callback version')
    competing|=callback.defs.keys()
    stages=list(inherited.stages)
    for file,owner,count in [('catalog-order','CatalogOrder276',2),('shorts-flow','ShortsFlow276',5)]:
        stage=RuntimeLeaves(ROOT,HERE/(file+'.json'),parent=parent,accepted=accepted['mpp'],competing=competing)
        need(stage.data['version']==VERSION and stage.owner=='Le/e/a/'+owner+';' and sum(map(len,stage.data['methods'].values()))==count,'unreviewed successor leaf scope')
        stages.append(stage)
    seq=RuntimeLeafSequence(stages,competing=competing)
    return ui,groups,seq,callback

def build(parent,cache,out,initialize=False,identity=False,identity_cache=None):
    need(out.resolve()==out and not out.exists() and not out.is_relative_to(cache),'unsafe output')
    ui,groups,seq,callback=owners()
    leaves=RuntimeLeafSequence(seq.stages[:3]) if identity else seq
    version=prior.VERSION if identity else VERSION
    lock_path=(REV/'v2.7.3-dev.5' if identity else HERE)/'candidate.json'
    lock={} if initialize else read_json(lock_path)
    need(not (initialize and identity),'identity verification must use accepted lock')
    need(identity_cache is None or (identity and sha(identity_cache)==lock['mpp'] and identity_cache.stat().st_size==lock['bytes']),
         'identity compression cache must be exact accepted MPP')
    with tempfile.TemporaryDirectory(dir=out.parent) as t:
        area=Path(t);raw=area/'raw.mpp'
        pins=previous.raw(parent,cache,area,raw,ui=ui,extra_ui=groups,leaves=leaves,version=version,inherited_leaves=True,callbacks=(callback,))
        callback_test=module('callback_negatives',HERE/'tests/test_callback_owner.py')
        callback_test.check(ROOT,HERE/'shorts-callbacks.json',area/'before-helper',area/'callback-0/decoded')
        adapter_test=module('adapter_negatives',HERE/'tests/test_adapter_proofs.py')
        adapter_test.check(area,[ui,*groups])
        digest=sha(raw);accepted=read_json(REV/'v2.7.3-dev.5/candidate.json')['owners']
        extra=set() if identity else set().union(*(s.replacements|s.additions for s in seq.stages[3:]))
        need(pins.keys()==accepted.keys()|extra,'unreviewed source output scope')
        for n,row in accepted.items():
            need(pins[n]['before']==row['before'],'public parent owner drift')
            if n==previous.VER:continue
            if identity or n not in extra:need(pins[n]==row,'accepted runtime definition drift '+n)
        for typ,h in leaves.final.items():need(pins[typ]['after']==h,'successor final owner pin')
        for stage in leaves.stages:need(pins[stage.owner]['before'] is None and pins[stage.owner]['after']==stage.data['generated_sha256'],'new helper pin')
        need(initialize or (pins==lock['owners'] and digest==lock['raw']),'unreviewed source output')
        pack=module('pack_leaf276',REV/'v2.6.4-dev.19/reproduce.py')
        if initialize:pack.pack(REV/'v2.6.4-dev.19',cache,raw,digest,out)
        else:pack.pack(REV/'v2.6.4-dev.19',cache,raw,digest,out,parent=identity_cache or parent,parent_sha=lock['mpp'] if identity_cache else BASE,output_sha=lock['mpp'])
        previous.verify_members(parent,out,version=version,extra_additions=leaves.additions)
        with ZipFile(raw) as a,ZipFile(out) as b:
            need(a.namelist()==b.namelist() and all(a.read(k)==b.read(k) for k in a.namelist()),'compression drift')
        result={'owners':pins,'raw':digest,'mpp':sha(out),'bytes':out.stat().st_size}
        need(initialize or result==lock,'candidate lock mismatch')
        print('CANDIDATE',json.dumps(result,sort_keys=True),flush=True)
        if initialize:lock_path.write_text(json.dumps(result,sort_keys=True,indent=2)+'\n')
        if identity:print('PASS same-version canonical byte identity for five new real Java nested owners and 32 generated callbacks',flush=True)
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('parent',type=Path);p.add_argument('cache',type=Path);p.add_argument('out',type=Path)
    p.add_argument('--initialize',action='store_true');p.add_argument('--identity',action='store_true');p.add_argument('--identity-cache',type=Path);a=p.parse_args()
    build(a.parent,a.cache,a.out,a.initialize,a.identity,a.identity_cache)
