"""Source-only current playback successor: strict predecessor D8 and 13 new actual method identities."""
import sys,json,hashlib,re,types
from pathlib import Path
from verify_state_next import load_context
from typed_effects_current import engine
from table_proof import compare as compare_table
PLAN={'state':{'PlaybackTransfer221':{'allowStart(Ljava/lang/Object;)Z':'effects'},'PopupReturn244':{'finishNativeCancel252(Le/e/a/PopupReturn244$Pending;)V':'effects'}},
'presentation':{'PlaybackPresentation':{'lambda$update$2(Landroid/app/Activity;Landroid/view/View;Landroid/view/View;)V':'exact','normalShort(Landroid/app/Activity;Le/e/a/ModernShorts$State;)V':'effects','normalPortraitMode(Landroid/view/View;)Le/e/a/PlaybackPresentation$PortraitMode;':'portrait-loop','toggleFullscreen(Landroid/app/Activity;Le/e/a/PlaybackPresentation$PortraitMode;Landroid/view/View;)V':'toggle'},
'PlaybackPresentation$$ExternalSyntheticLambda0':{'<init>(Landroid/app/Activity;Landroid/view/View;)V':'effects','onClick(Landroid/view/View;)V':'effects'}},
'icons':{'PlayerIcons':{'center(Landroid/view/View;)V':'exact','normalCenter(Landroid/view/View;)V':'exact'},'PlayerIcons$Icon':{'<clinit>()V':'table','coords(I)[F':'effects','line(Landroid/graphics/Canvas;[F)V':'line-loop'}}}
PA={'PlaybackPresentation$0':'PlaybackPresentation$$ExternalSyntheticLambda1','PlaybackPresentation$1':'PlaybackPresentation$$ExternalSyntheticLambda0','PlaybackPresentation$2':'PlaybackPresentation$$ExternalSyntheticLambda2'}
LA={'lambda$0':'lambda$shortsHeader$0','lambda$1':'lambda$shortsRanking$1','lambda$2':'lambda$update$2'}
OPA={'PlaybackPresentation$0':'PlaybackPresentation$$ExternalSyntheticLambda1','PlaybackPresentation$1':'PlaybackPresentation$$ExternalSyntheticLambda2'}
OLA={'lambda$0':'lambda$shortsHeader$0','lambda$1':'lambda$shortsRanking$1'}
IA={'PlayerIcons$3':'PlayerIcons$0','PlayerIcons$4':'PlayerIcons$1','PlayerIcons$5':'PlayerIcons$2'}
def need(x,m):
 if not x:raise ValueError(m)
def sha(x):
 if isinstance(x,Path):x=x.read_bytes()
 if isinstance(x,str):x=x.encode()
 return hashlib.sha256(x).hexdigest()
def toggle_engine(rev):
 # Generated branch checks a typed boolean rather than its XOR-one
 # complement. Integer bitwise OR with adjacent literal constants is
 # associative. Normalize only this exact local method proof.
 base=rev/'v2.7.3-dev.109/tests/verify_media.py'
 s=base.read_text()
 def one(a,b):
  nonlocal s;need(s.count(a)==1,'pinned engine anchor');s=s.replace(a,b,1)
 one("        if op in ('eq','ne'):","""        if op in ('eq','ne') and y==0 and isinstance(x,tuple) and len(x)==3 and x[0]=='xor-int' and x[2]==1 and isinstance(x[1],tuple) and len(x[1])==3 and x[1][0]=='event' and x[1][2]=='Z':
            x=x[1];op='ne' if op=='eq' else 'eq'
        if op in ('eq','ne'):""")
 one("            else:val=(kind,x,y)","            elif kind=='or-int' and isinstance(y,int) and isinstance(x,tuple) and len(x)==3 and x[0]=='or-int' and isinstance(x[2],int):val=(kind,x[1],x[2]|y)\n            else:val=(kind,x,y)")
 class Source:
  def read_text(self):return s
  def __str__(self):return str(base)
 return engine(Source())
def method_proof(rev,n,k,mode,a,g,ctx):
 mi,c,v,u,e=ctx
 if mode=='exact':need(v.nd(a)==v.nd(g),'exact nondebug body');return [1,0]
 if mode=='table':return compare_table(a,g)
 x,y=c.as_static(a,'Le/e/a/'+n+';'),c.as_static(g,'Le/e/a/'+n+';')
 if mode in ('portrait-loop','line-loop'):
  cut={':goto_4':('loop',['p0'])} if mode=='portrait-loop' else {':goto_e':('loop',['p0','p1','p2','v0','v1'])}
  # Whole prefix and all inductive paths; only live unchanged registers survive.
  a=e.compare(x,y,cuts_a=cut,cuts_g=cut,nested=True);b=e.compare(x,y,cuts_a=cut,cuts_g=cut,start='loop',nested=True)
  return [a[0]+b[0],a[1]+b[1]]
 return list((toggle_engine(rev) if mode=='toggle' else e).compare(x,y,max_branches=30,nested=True))
def normalize(txt,gr,u,old=False):
 if gr=='presentation':return u.alias(txt,OPA if old else PA,OLA if old else LA)
 if gr=='icons':return u.alias(txt,IA,{})
 return txt
def census(d):return {p.relative_to(d).as_posix():sha(p) for p in d.rglob('*.smali')}
def verify(rev,actual,roots,previous,lock=None):
 p,ctx=load_context(rev);mi,c,v,u,e=ctx;A=Path(actual)/'e/e/a'
 sc=json.loads((rev/'v2.7.3-dev.117/phase5-scope.json').read_text());prior=sc['phase5_partial_selected_methods']
 results={};total=0
 for gr,plan in PLAN.items():
  r=Path(roots[gr]);old=Path(previous[gr]);gn=census(r);op=census(old)
  def inventory(d,old=False):
   z={}
   for fp in (d/'e/e/a').glob('*.smali'):
    if gr=='icons' and not fp.stem.startswith('PlayerIcons'):continue
    t=normalize(fp.read_text(),gr,u,old);n=re.search(r'^\.class (?:.* )?Le/e/a/(.*);$',t,re.M)[1];need(n not in z,'duplicate normalized generated owner');z[n]=(fp,t)
   return z
  gg,oo=inventory(r),inventory(old,True)
  newset={'PlaybackPresentation$$ExternalSyntheticLambda0'} if gr=='presentation' else set()
  need(set(gg)==set(oo)|newset,'exact existing/new generated owner set '+gr)
  for n,(fp,a) in oo.items():
   b=gg[n][1];am,gm=v.methods(a),v.methods(b)
   # All previously proven (and any remaining old unproved source) bodies
   # remain literally identical after register-independent debug removal,
   # except for the newly reviewed method set and explicit new proof shell.
   extra=set(gm)-set(am);changed={k for k in am.keys()&gm.keys() if v.nd(am[k])!=v.nd(gm[k])}
   allowed=set(plan.get(n,{}))
   if n=='PlaybackPresentation':allowed|={'fullscreenClick(Landroid/app/Activity;Landroid/view/View;)Landroid/view/View$OnClickListener;','update(Ljava/lang/Object;Landroid/app/Activity;Landroid/view/View;)V'}
   need(set(am)<=set(gm) and changed|extra<=allowed,'predecessor source executable drift '+n+' '+str((changed|extra)-allowed))
  owners={}
  for n,methods in plan.items():
   a=(A/(n+'.smali')).read_text();fp,g=gg[n];am,gm=map(v.methods,(a,g));need(set(methods)<=set(am)&set(gm),'actual generated selector')
   before=set(prior.get('Le/e/a/'+n+';',[]));need(not before&set(methods),'prior method duplicate')
   other=set(am)-before-set(methods);rr={}
   for k,mode in methods.items():
    rr[k]={'actual_sha256':sha(am[k]),'generated_sha256':sha(gm[k]),'mode':mode,'proof':method_proof(rev,n,k,mode,am[k],gm[k],ctx)};total+=1
   if not other:
    # Full natural adapter metadata / captures / signature exact.
    need(set(am)==set(gm) and v.nd(a.split('.method ',1)[0])==v.nd(g.split('.method ',1)[0]),'complete actual class metadata/ABI '+n)
   owners[n]={'actual_sha256':sha(a),'generated_sha256':sha(fp),'generated':fp.stem,'actual_count':len(am),'complete':not other,'prior_methods':sorted(before),'methods':rr,'unproven':sorted(other)}
  results[gr]={'generated':gn,'owners':owners}
 need(total==13,'exact selected 13')
 if lock is not None:
  for gr,g in results.items():
   before=next(x for x in lock['groups'] if x['id']==gr);need(g['generated']==before['generated'] and g['owners']==before['owners'],'actual selected proof/pins drift')
 print('PASS current playback remaining 13 new methods, 1 full live adapter, 6 partial existing owners; all prior actual generated executable bodies preserved',flush=True)
 return results
