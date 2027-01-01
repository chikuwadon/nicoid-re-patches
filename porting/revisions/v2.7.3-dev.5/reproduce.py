"""Phase 4 batch 3: current Shorts data fragments and disjoint Java leaf succession."""
import argparse,importlib.util,json,tempfile
from pathlib import Path
from zipfile import ZipFile
HERE=Path(__file__).resolve().parent;REV=HERE.parent;ROOT=REV.parents[1]
spec=importlib.util.spec_from_file_location('composite2734',REV/'v2.7.3-dev.4/reproduce.py')
phase4=importlib.util.module_from_spec(spec);spec.loader.exec_module(phase4)
previous=phase4.previous
need,sha,run,module=phase4.need,phase4.sha,phase4.run,phase4.module
VERSION='2.7.3-dev.5';BASE=phase4.BASE
from owner import read_json
from java_fragments import JavaFragments
from java_families import JavaFamilies
from runtime_leaves import RuntimeLeaves,RuntimeLeafSequence

def owners():
    accepted=read_json(REV/'v2.7.3-dev.4/candidate.json')
    parent={'version':'2.7.2','bytes':previous.BYTES,'sha256':BASE}
    ui,groups,old=phase4.owners()
    prior=groups.pop();need(len(prior.defs)==4,'unexpected prior fragment scope')
    old_comment=groups.pop();need(len(old_comment.defs)==7,'unexpected prior comment scope')
    competing=set(read_json(ROOT/'porting/canonical/2.7.1/ownership.json')['types'])|previous.PROGRAM|{previous.VER}|set(ui.defs)
    for group in groups:competing|=group.defs.keys()
    comment=JavaFamilies(ROOT,HERE/'comment-ui-ownership.json',parent=parent,accepted=accepted['mpp'],competing=competing|old.additions|old.replacements)
    need(comment.data['schema']==3 and comment.data['version']==VERSION and comment.defs==old_comment.defs and
         set(comment.patches)=={'Le/e/a/CommentSearchUi268$State;'},'unexpected CommentSearchUI successor scope')
    groups.append(comment);competing|=comment.defs.keys()
    fragments=JavaFragments(ROOT,HERE/'data-fragments.json',parent=parent,accepted=accepted['mpp'],
                            competing=competing|old.additions|old.replacements)
    need(fragments.data['version']==VERSION and len(fragments.defs)==7 and
         all(fragments.defs[n]['sha256']==row['sha256'] for n,row in prior.defs.items()),
         'unexpected successor fragment scope')
    groups.append(fragments);competing|=fragments.defs.keys()
    stages=[old]
    for name,owner,count in [('catalog','CatalogLogic275',7),('shorts','ShortsLogic275',2)]:
        stage=RuntimeLeaves(ROOT,HERE/(name+'-logic.json'),parent=parent,accepted=accepted['mpp'],competing=competing)
        need(stage.data['version']==VERSION and stage.owner=='Le/e/a/'+owner+';' and
             sum(map(len,stage.data['methods'].values()))==count,'unreviewed successor leaf scope')
        stages.append(stage)
    leaves=RuntimeLeafSequence(stages,competing=competing)
    return ui,groups,leaves

def build(parent,cache,out,initialize=False,identity=False,identity_cache=None):
    need(out.resolve()==out and not out.exists() and not out.is_relative_to(cache),'unsafe output')
    ui,groups,sequence=owners()
    leaves=sequence.stages[0] if identity else sequence
    version=phase4.VERSION if identity else VERSION
    lock_path=(REV/'v2.7.3-dev.4' if identity else HERE)/'candidate.json'
    lock={} if initialize else read_json(lock_path)
    need(not (initialize and identity),'identity verification must use accepted lock')
    need(identity_cache is None or (identity and sha(identity_cache)==lock['mpp'] and identity_cache.stat().st_size==lock['bytes']),
         'identity compression cache must be exact accepted MPP')
    with tempfile.TemporaryDirectory(dir=out.parent) as t:
        area=Path(t);raw=area/'raw.mpp'
        pins=previous.raw(parent,cache,area,raw,ui=ui,extra_ui=groups,leaves=leaves,version=version,inherited_leaves=True)
        digest=sha(raw);accepted=read_json(REV/'v2.7.3-dev.4/candidate.json')['owners']
        extra=set() if identity else sequence.additions|sequence.replacements
        need(pins.keys()==accepted.keys()|extra,'unreviewed source output scope')
        for n,row in accepted.items():
            need(pins[n]['before']==row['before'],'public parent owner drift')
            if n==previous.VER:continue
            if identity or n not in extra:need(pins[n]==row,'accepted runtime definition drift '+n)
        if not identity:
            for typ,h in sequence.final.items():need(pins[typ]['after']==h,'successor final owner pin')
            for stage in sequence.stages:need(pins[stage.owner]['before'] is None and pins[stage.owner]['after']==stage.data['generated_sha256'],'new helper pin')
        need(initialize or (pins==lock['owners'] and digest==lock['raw']),'unreviewed source output')
        pack=module('pack_leaf275',REV/'v2.6.4-dev.19/reproduce.py')
        if initialize:pack.pack(REV/'v2.6.4-dev.19',cache,raw,digest,out)
        else:pack.pack(REV/'v2.6.4-dev.19',cache,raw,digest,out,parent=identity_cache or parent,parent_sha=lock['mpp'] if identity_cache else BASE,output_sha=lock['mpp'])
        previous.verify_members(parent,out,version=version,extra_additions=leaves.additions)
        with ZipFile(raw) as a,ZipFile(out) as b:
            need(a.namelist()==b.namelist() and all(a.read(k)==b.read(k) for k in a.namelist()),'compression drift')
        result={'owners':pins,'raw':digest,'mpp':sha(out),'bytes':out.stat().st_size}
        need(initialize or result==lock,'candidate lock mismatch')
        print('CANDIDATE',json.dumps(result,sort_keys=True),flush=True)
        if initialize:lock_path.write_text(json.dumps(result,sort_keys=True,indent=2)+'\n')
        if identity:print('PASS same-version canonical byte identity with three additional Java nested data owners',flush=True)
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('parent',type=Path);p.add_argument('cache',type=Path);p.add_argument('out',type=Path)
    p.add_argument('--initialize',action='store_true');p.add_argument('--identity',action='store_true');p.add_argument('--identity-cache',type=Path);a=p.parse_args()
    build(a.parent,a.cache,a.out,a.initialize,a.identity,a.identity_cache)
