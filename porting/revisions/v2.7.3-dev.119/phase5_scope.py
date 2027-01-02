"""Cumulative Phase5 exact current type/method scope, separately report historical orphan."""
import hashlib,importlib.util,json,sys
from pathlib import Path
H=Path(__file__).resolve().parent;P=H.parent/'v2.7.3-dev.118'
sp=importlib.util.spec_from_file_location('p5_prior_scope118',P/'phase5_scope.py');old=importlib.util.module_from_spec(sp);sp.loader.exec_module(old)
need=old.need;digest=old.digest

def inventory(candidate):
    before=json.loads((P/'phase5-scope.json').read_text());rows,members,categories=old.old.old.old.census(candidate)
    name='Le/e/a/PlaybackTabReturn;';need(rows[name]['methods']==18 and rows[name]['fields']==3,'approved new bridge ABI')
    normalized={**rows,name:{**rows[name],'methods':16,'fields':2}}
    need(digest(rows)==before['all_inventory_sha256'] and digest(normalized)==before['normalized_prior_inventory_sha256'] and members==before['members'] and categories==before['categories'],'exact previous inventory normalized only approved new bridge ABI')
    need(old.old.old.nested_cast(candidate,rows)==before['nested_cast_layer'],'exact nested Cast inventory')
    full=set(before['phase5_complete_types']);part={k:set(v) for k,v in before['phase5_partial_selected_methods'].items()}
    focus=set(before['priority_types']);prior=set(before['prior_complete_source_types']);remaining0=focus-prior-full
    from priority_final_owner import selected_methods
    for t,keys in selected_methods().items():
        need(t in remaining0 and keys and not set(keys)&part.get(t,set()),'only novel selected methods of approved remaining scope '+t)
        current=set(keys)|part.get(t,set());need(len(current)<=rows[t]['methods'],'actual declared method count '+t)
        if len(current)==rows[t]['methods']:full.add(t)
        else:part[t]=current
    for t in full:part.pop(t,None)
    remaining=focus-prior-full;new=full-set(before['phase5_complete_types']);cf=sum(rows[t]['methods'] for t in full);cp=sum(map(len,part.values()));selected=cf+cp
    need(all(t in remaining and 0<len(x)<rows[t]['methods'] for t,x in part.items()),'unproved partial methods remain distinct')
    orphan='Le/e/a/MiniSession225$SurfaceKeeper$$ExternalSyntheticLambda0;'
    need(orphan in remaining and orphan not in part and rows[orphan]['methods']==2,'historical retained unproved adapter is not a proven type')
    result={**before,'all_inventory_sha256':digest(rows),'normalized_prior_inventory_sha256':digest(normalized),'prior_batch_lock_sha256':hashlib.sha256((P/'phase5-scope.json').read_bytes()).hexdigest(),'phase5_complete_types':sorted(full),'new_complete_types_this_batch':sorted(new),'phase5_partial_types':sorted(part),'phase5_partial_selected_methods':{t:sorted(x) for t,x in sorted(part.items())},'remaining_priority_types':sorted(remaining),'historical_orphan_unproved_types':[orphan]}
    result['summary']={**before['summary'],'phase5_new_complete':len(full),'batch9_new_complete':len(new),'phase5_remaining':len(remaining),'remaining_partial':len(part),'remaining_unstarted':len(remaining-part.keys()),'live_remaining_types':len(remaining-{orphan})};result['summary'].pop('batch8_new_complete',None)
    result['priority_method_counts']={'total':1560,'prior_complete':36,'new_complete_type_methods':cf,'new_partial_methods':cp,'new_selected':selected,'batch9_new_selected':selected-before['priority_method_counts']['new_selected'],'unproven_remaining':1560-36-selected,'unproved_historical_orphan_methods':2,'live_unproven_remaining':1560-36-selected-2}
    result['playback_prior_frozen_helper_source_complete']=sorted((focus&prior|full)&{t for t in rows if rows[t]['category']=='named-app-provisional' and old.old.old.key(t) in old.old.old.old.PLAYBACK})
    return result,rows

def verify(candidate):
    lock=json.loads((H/'phase5-scope.json').read_text());result,_=inventory(candidate);need(result==lock,'reviewed cumulative source scope')
    print('PASS exact current 11,090 top-level /9,018 nested Cast and Phase5 scope',lock['summary'],lock['priority_method_counts'],flush=True)
if __name__=='__main__':verify(Path(sys.argv[1]))
