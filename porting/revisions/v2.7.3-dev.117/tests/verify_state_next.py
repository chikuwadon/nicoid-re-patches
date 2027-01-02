"""Strict source-only transfer/popup/tab successor proof. No generated runtime donor."""
from pathlib import Path
import sys,importlib.util,json,re,hashlib
from typed_effects_current import engine
PLAN={
'TabKeepD7':{'stopped(Landroid/app/Activity;)V','release(Z)V','park(Le/e/a/VideoTabInlineController248;Landroid/app/Activity;Le/e/a/VideoTabInlineController248$Parked;Ljava/lang/Object;Z)Z','error(Lcom/sauzask/nicoid/NicoidVideoFragment;Ljava/lang/Object;)Z','ready(Lcom/sauzask/nicoid/NicoidVideoFragment;Ljava/lang/Object;)I','abort(Ljava/lang/Object;Ljava/lang/Object;)V','rebind(Ljava/lang/Object;Ljava/lang/Object;Ljava/lang/Object;)Z'},
'PlaybackTransfer221':{'cancel(Le/e/a/PlaybackTransfer221$Transfer;)V','complete(Le/e/a/PlaybackTransfer221$Transfer;)V','policy(Ljava/lang/Object;Z)I'},
'PopupReturn244':{'created(Ljava/lang/Object;)V','deliverMetadata(Le/e/a/PopupReturn244$Pending;Ljava/lang/Object;)V'}}
SHELLS={'PopupReturn244':{'cancel(Le/e/a/PopupReturn244$Pending;)V'},'PlaybackTransfer221':{'popup(Ljava/lang/Object;Z)Z'},'TabKeepD7':set()}
def load_context(rev):
 path=rev/'v2.7.3-dev.115/tests';sys.path.insert(0,str(path));spec=importlib.util.spec_from_file_location('earlier_mini_effects',path/'verify_mini_next.py');m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m);ctx=m.context(rev);return m,(*ctx[:-1],engine(rev/'v2.7.3-dev.109/tests/verify_media.py'))
def verify(rev,actual,generated,previous,d):
 p,ctx=load_context(rev);mi,c,v,u,e=ctx;need=p.need;sha=p.sha
 A=Path(actual)/'e/e/a';G=Path(generated);P=Path(previous);pin=lambda q:{x.relative_to(q/'e').as_posix():sha(x) for x in (q/'e').rglob('*.smali')}
 prev=json.loads((rev/'v2.7.3-dev.114/playback-residual.json').read_text());old=next(g for g in prev['groups'] if g['id']=='state');oldpins=pin(P);newpins=pin(G)
 need(oldpins==old['generated'] and newpins==d['generated'],'exact actual old/current debug D8 pins')
 need(set(oldpins)==set(newpins) and len(oldpins)==9 and {x for x in oldpins if oldpins[x]!=newpins[x]}=={'e/a/'+n+'.smali' for n in PLAN},'only three projected owner definitions differ')
 count=[0,0,0];hd=lambda x:x.split('.method ',1)[0]
 for n,keys in PLAN.items():
  oldtext=(P/'e/e/a'/(n+'.smali')).read_text();g=(G/'e/e/a'/(n+'.smali')).read_text();a=(A/(n+'.smali')).read_text();row=d['owners'][n];am,gm,om=map(v.methods,(a,g,oldtext));need(sha(a)==row['actual_sha256'] and sha(g)==row['generated_sha256'] and hd(g)==hd(oldtext),'exact approved raw and predecessor generated metadata')
  need(set(om)<=set(gm) and {k for k in om if om[k]!=gm[k]}|(set(gm)-set(om))==keys|SHELLS[n],'old proofs literal raw exact; only selected and explicit unproven ABI declarations differ')
  need(set(row['methods'])==keys and set(am)==set(row['prior_methods'])|keys|set(row['unproven']) and row['complete']==(not row['unproven']),'exact complete/partial partition')
  for k in SHELLS[n]:need('Ljava/lang/AssertionError;-><init>()V' in gm[k] and k in row['unproven'],'compile-only shell explicitly not proven or shipped')
  if row['complete']:
   h=lambda x:[l for l in v.nd(hd(x)) if not l.startswith('.source ')]
   need(set(am)==set(gm) and h(a)==h(g),'complete actual type member/header ABI')
  for k in sorted(keys):
   z=row['methods'][k];need(sha(am[k])==z['actual_sha256'] and sha(gm[k])==z['generated_sha256'],'exact selected method pin');r=p.proof(n,k,am[k],gm[k],ctx);need(r==z['proof'],'exact ordered nested effects');count[0]+=1;count[1]+=r[1];count[2]+=r[2]
 need(count==d['counts']==[12,194,892],'all new ordered and exceptional paths');print('PASS 12 current transfer/popup/tab methods 194 normal +892 caught; TabKeepD7 all33 complete; prior 9 generated classes, previous selected raw unchanged',flush=True)
