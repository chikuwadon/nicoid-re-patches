from pathlib import Path
import sys,hashlib,importlib.util,re,json
import proof_engine as v,verify_install as vi,verify_media as vm,verify_ui_complete as vu
T={0:31,1:28,2:26,3:27,4:8,5:9,6:12,7:11,8:12,9:15,10:18,**dict(zip(range(11,22),[2,3,4,5,6,7,0,1,23,24,25])),**dict(zip(range(22,32),range(13,23))),32:29,33:30,34:10}
def verify(G,A):
 a=v.methods((A/'ModernShorts.smali').read_text());g=v.methods((G/'ModernShorts.smali').read_text());h=lambda s:hashlib.sha256(s.encode()).hexdigest()
 aliases,bindings=v.actual_aliases(G,A,T)
 v.need(len(set(T.values()))==32,'32 actual lambda targets')
 print('PASS natural generated adapter bindings',len(bindings),flush=True)
 u=vu.verify(G,A,Path(__file__).resolve().parents[2]/'v2.7.3-dev.108/tests/verify_modern_projection.py',{i:T[i] for i in range(11,22)})
 print('UI',type(u),flush=True)
 m,mb=vm.verify_media(G,A,{32:29,33:30});print('MEDIA',len(m),flush=True)
 rows={}; extras={'previousClick','nextClick','launchClick','progressHeight'}
 for k,o in g.items():
  name=k.split('(')[0]; old=k
  if name in extras:continue
  if name.startswith('lambda$'):old=k.replace(name,'lambda$'+str(T[int(name[7:])]))
  v.need(old in a,'actual method signature '+old)
  x=a[old];y=o.replace(k,old)
  for p,q in aliases.items():y=y.replace(p,q)
  if name=='install': p,e=vi.install_proof(x,y); kind='install-proof'
  elif old in m: p,e=m[old]['paths'],m[old]['exception_paths'];kind='media-proof'
  elif name in vu.NAMES or (name.startswith('lambda$') and int(name[7:]) in range(11,22)):p=e=0;kind='ui-proof'
  else:
   if name.startswith('access$'):
    v.need(' synthetic ' in x.splitlines()[0],'actual synthetic accessor');x=x.replace(' synthetic ', ' ',1)
   try:
    if v.canonical(x)==v.canonical(y): p=e=0;kind='exact-executable'
    else:
     ca=cg=None
     if name=='finishMenu':
      ca={':goto_19':('iterator',('p0','p1')),':goto_40':('scan',('p0','p1','v0','v1'))};cg={':goto_19':('iterator',('p0','p1')),':goto_3c':('scan',('p0','p1','v0','v1'))}
     if name=='watchRefresh':ca=cg={':goto_5e':('children',('p0','v1'))}
     r=[v.compare(x,y,cuts_a=ca,cuts_g=cg)]
     for start,*_ in (ca or {}).values():r.append(v.compare(x,y,cuts_a=ca,cuts_g=cg,start=start))
     p=sum(t[0] for t in r);e=sum(t[1] for t in r);kind='symbolic'
   except Exception as exc:
    print('FAIL',k,old,str(exc),flush=True);continue
  rows[k]={'actual':old,'kind':kind,'paths':p,'exception_paths':e,'actual_sha256':h(a[old]),'generated_sha256':h(o)}
  # Per-method results are in the pinned receipt.
 missing=set(a)-{r['actual'] for r in rows.values()};print('MISSING',len(missing),sorted(missing),flush=True)
 v.need(not missing and len(a)==108 and len(rows)==111,'complete current method coverage')
 return {'methods':rows,'bindings':bindings,'ui':u,'media':m,'media_bindings':mb,'proof_only':{k:h(o) for k,o in g.items() if k.split('(')[0] in extras}}
