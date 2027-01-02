"""Cumulative actual top-level and nested Cast DEX layer source ownership."""
import hashlib,importlib.util,io,json,sys
from pathlib import Path
from zipfile import ZipFile
H=Path(__file__).resolve().parent;P=H.parent/'v2.7.3-dev.110'
s=importlib.util.spec_from_file_location('previous_phase5_scope',P/'phase5_scope.py');old=importlib.util.module_from_spec(s);s.loader.exec_module(old)
need=old.need;key=old.key;census=old.census

def nested_cast(candidate,top):
    receipt=json.loads((H/'nested-cast-baseline.json').read_text())
    with ZipFile(candidate) as z:raw=z.read('nicoid/cast-sdk.zip')
    need(hashlib.sha256(raw).hexdigest()==receipt['cast_zip_sha256'] and len(raw)==receipt['cast_zip_bytes'],'exact nested Cast SDK payload')
    rows={};members={}
    with ZipFile(io.BytesIO(raw)) as z:
        need(z.testzip() is None,'nested Cast SDK CRC')
        for member in z.namelist():
            b=z.read(member)
            if not b.startswith(b'dex\n'):continue
            c=old.classes(b);members[member]={'bytes':len(b),'sha256':hashlib.sha256(b).hexdigest(),'definitions':len(c),'methods':sum(v['methods'] for v in c.values()),'fields':sum(v['fields'] for v in c.values())}
            for t,v in c.items():need(t not in rows,'duplicate nested definition');rows[t]={'member':member,**v}
    need(members==receipt['members'],'exact nested Cast DEX member inventories')
    need(hashlib.sha256(json.dumps(rows,sort_keys=True,separators=(',',':')).encode()).hexdigest()==receipt['full_nested_census_sha256'],'exact independently recorded full nested Cast class inventory')
    overlap=sorted(set(rows)&set(top));need(overlap==sorted(receipt['cross_layer_overlap']) and len(set(rows)|set(top))==receipt['distinct_combined_descriptors'],'separate nested/top-level overlay scope')
    need({t:r for t,r in rows.items() if t.startswith('Le/e/a/') }==receipt['nested_named_app_e_e_a'],'nested app-specific definitions')
    need({t:r for t,r in rows.items() if t.startswith('Lapp/nicoid/castmigration/')}==receipt['nested_castmigration'],'nested cast migration owner definitions')
    return {**{k:v for k,v in receipt.items() if k!='mpp_sha256'},'total_definitions':len(rows),'total_methods':sum(v['methods'] for v in rows.values()),'total_fields':sum(v['fields'] for v in rows.values())}

def inventory(candidate):
    before=json.loads((P/'phase5-scope.json').read_text())
    observed,rows=old.inventory(candidate,set(before['prior_complete_source_types']),set(before['phase5_complete_types']),set(before['phase5_partial_types']))
    need(observed==before,'all prior top-level inventory and scope unchanged')
    full=set(before['phase5_complete_types']);part={};focus=set(before['priority_types']);prior=set(before['prior_complete_source_types'])
    def add(t,k):part.setdefault(t,set()).add(k)
    def name(n):return 'Le/e/a/'+n+';'
    pp=json.loads((P/'playback-proof.json').read_text());vv=json.loads((P/'video-details.json').read_text());cm=json.loads((P/'comment-ownership.json').read_text())
    for proof in (pp['data'],pp['icons']['methods'],pp['insets']):
        for k in proof:
            n,sig=k.split('->',1);add(name(n),sig)
    for t,r in cm['proof']['methods'].items():
        for k in r['methods']:add(t,k)
    for n,r in vv['partial'].items():
        for k in r['methods']:add(name(n),k)
    for t in full:part.pop(t,None)
    old_part={t:set(x) for t,x in part.items()}
    prev_count=sum(rows[t]['methods'] for t in full)+sum(map(len,old_part.values()));need(prev_count==268,'prior proof method union')
    ui=json.loads((H/'phase5-ui-ownership.json').read_text());comment=json.loads((H/'comment-current.json').read_text());video=json.loads((H/'video-details-next.json').read_text())
    for group in ui['groups']:
        for n,r in group['owners'].items():
            t=name(n);need(r['actual_count']==rows[t]['methods'] and t in focus,'actual UI source proof descriptor and method count')
            if r['complete']:full.add(t)
            else:
                for k in r['methods']:add(t,k)
    for n,r in comment['proof']['methods'].items():
        t=name(n);need(r['actual_count']==rows[t]['methods'] and r['full'],'actual full comment method scope');full.add(t)
    for n,r in video['partial'].items():
        for k in r['methods']:add(name(n),k)
    for t in full:part.pop(t,None)
    need(all(t in focus-prior-full and 0<len(k)<rows[t]['methods'] for t,k in part.items()),'no overstated selected partial owner')
    remaining=focus-prior-full;new_complete=full-set(before['phase5_complete_types']);cf=sum(rows[t]['methods'] for t in full);cp=sum(map(len,part.values()));selected=cf+cp
    need((len(full),len(new_complete),len(part),len(remaining),cf,cp,selected)==(105,38,11,109,364,163,527),'exact cumulative method and type union')
    result={**before,'prior_batch_lock_sha256':old.sha(P/'phase5-scope.json'),'phase5_complete_types':sorted(full),'new_complete_types_this_batch':sorted(new_complete),'phase5_partial_types':sorted(part),'phase5_partial_selected_methods':{t:sorted(x) for t,x in sorted(part.items())},'remaining_priority_types':sorted(remaining)}
    result['summary']={**before['summary'],'phase5_new_complete':len(full),'batch2_new_complete':len(new_complete),'phase5_remaining':len(remaining),'remaining_partial':len(part),'remaining_unstarted':len(remaining-part.keys())}
    result['priority_method_counts']={'total':1560,'prior_complete':36,'new_complete_type_methods':cf,'new_partial_methods':cp,'new_selected':selected,'batch2_new_selected':selected-prev_count,'unproven_remaining':1560-36-selected}
    result['playback_prior_frozen_helper_source_complete']=sorted((focus&prior|full)&{t for t in rows if rows[t]['category']=='named-app-provisional' and key(t) in old.PLAYBACK})
    result['nested_cast_layer']=nested_cast(candidate,rows)
    need(len(result['playback_prior_frozen_helper_source_complete'])==11,'per-type playback source proof progression')
    return result,rows

def verify(candidate):
    lock=json.loads((H/'phase5-scope.json').read_text());result,_=inventory(candidate);need(result==lock,'exact current cumulative ownership census and nested layer')
    print('PASS exact actual top-level 11,090 definitions, nested Cast 9,018, source priority 216 / remaining109; 527 selected methods (+259), 997 unproven',flush=True)
if __name__=='__main__':verify(Path(sys.argv[1]))
