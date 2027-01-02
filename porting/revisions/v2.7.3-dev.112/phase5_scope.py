"""Exact cumulative actual Phase5 source-proof union; preserve top/nested bounds."""
import hashlib,importlib.util,json,sys
from pathlib import Path
H=Path(__file__).resolve().parent;P=H.parent/'v2.7.3-dev.111'
sp=importlib.util.spec_from_file_location('p5_previous_scope111',P/'phase5_scope.py');old=importlib.util.module_from_spec(sp);sp.loader.exec_module(old)
need=old.need
def inventory(candidate):
    before=json.loads((P/'phase5-scope.json').read_text())
    actual,rows=old.inventory(candidate);need(actual==before,'exact previous cumulative actual inventory')
    full=set(before['phase5_complete_types']);part={k:set(v) for k,v in before['phase5_partial_selected_methods'].items()}
    focus=set(before['priority_types']);prior=set(before['prior_complete_source_types'])
    def add(n,count,complete,keys):
        t='Le/e/a/'+n+';';need(t in focus-prior and count==rows[t]['methods'] and len(keys)<=count,'actual selected method scope '+t)
        if complete:
            need(len(keys)==count,'all methods proven '+t);full.add(t)
        else:part.setdefault(t,set()).update(keys)
    own=json.loads((H/'playback-current.json').read_text())
    for n,r in own['owners'].items():add(n,r['actual_count'],r['complete'],r['methods'])
    for n,r in own['callbacks'].items():add(n,2,True,{'<init>','run'})
    mini=json.loads((H/'mini-background-ownership.json').read_text())
    for n,r in mini['named'].items():add(n,r['actual_count'],r['full'],r['methods'])
    for n in mini['adapter_rows']:add(n,2,True,{'<init>','sam'})
    vd=json.loads((H/'video-details-complete.json').read_text())
    for n,r in vd['methods'].items():add(n,len(r),True,r)
    for t in full:part.pop(t,None)
    remaining=focus-prior-full;new=full-set(before['phase5_complete_types']);cf=sum(rows[t]['methods'] for t in full);cp=sum(map(len,part.values()));selected=cf+cp
    need(all(t in remaining and 0<len(k)<rows[t]['methods'] for t,k in part.items()),'exact remaining partial ownership')
    need((len(full),len(new),len(part),len(remaining),selected)==(161,56,17,53,785),'reviewed cumulative method/type union')
    result={**before,'prior_batch_lock_sha256':old.old.sha(P/'phase5-scope.json'),'phase5_complete_types':sorted(full),'new_complete_types_this_batch':sorted(new),'phase5_partial_types':sorted(part),'phase5_partial_selected_methods':{t:sorted(x) for t,x in sorted(part.items())},'remaining_priority_types':sorted(remaining)}
    result['summary']={**before['summary'],'phase5_new_complete':len(full),'batch3_new_complete':len(new),'phase5_remaining':len(remaining),'remaining_partial':len(part),'remaining_unstarted':len(remaining-part.keys())}
    result['summary'].pop('batch2_new_complete',None)
    result['priority_method_counts']={'total':1560,'prior_complete':36,'new_complete_type_methods':cf,'new_partial_methods':cp,'new_selected':selected,'batch3_new_selected':selected-before['priority_method_counts']['new_selected'],'unproven_remaining':1560-36-selected}
    result['playback_prior_frozen_helper_source_complete']=sorted((focus&prior|full)&{t for t in rows if rows[t]['category']=='named-app-provisional' and old.key(t) in old.old.PLAYBACK})
    return result,rows
def verify(candidate):
    lock=json.loads((H/'phase5-scope.json').read_text());result,_=inventory(candidate);need(result==lock,'exact reviewed cumulative source proof scope')
    print('PASS 11,090 top-level DEX, 9,018 nested Cast, priority216 / 161 complete / 17 partial / 53 remain; 785 selected, 739 unproven',flush=True)
if __name__=='__main__':verify(Path(sys.argv[1]))
