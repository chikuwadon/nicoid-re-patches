"""Current Nicolive UI proof. All selected actual DEX is retained."""
import importlib.util, hashlib, re, types
from pathlib import Path
def need(ok,msg):
 if not ok:raise ValueError(msg)
def sha(s):return hashlib.sha256(s.encode()).hexdigest()
def digest(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def engine(revs):
 p=revs/'v2.7.3-dev.112/tests/verify_playback_current.py'
 s=importlib.util.spec_from_file_location('current_nicolive_effects',p);m=importlib.util.module_from_spec(s);s.loader.exec_module(m)
 prior=revs/'v2.7.3-dev.110/tests/verify_comment_sources.py'
 # Extend just the existing typed conversion engine with the two exact JVM/DEX
 # floating-point conversions used by the fixed eight-spoke drawing loop.
 cc=types.ModuleType('nicolive_typed')
 src=prior.read_text()
 marker="    v=types.ModuleType('comment_current_proof_engine')"
 need(src.count(marker)==1,'prior interpreter extension')
 add='''    once("('int-to-float','float-to-int','long-to-float','int-to-long','float-to-double')", "('int-to-float','float-to-int','long-to-float','int-to-long','float-to-double','int-to-double','double-to-float')")
'''
 # Prior extension includes getwide on double input and '-double' on output.
 # It already validates all wide invoke-register pairs.
 src=src.replace(marker,add+marker)
 exec(compile(src,str(prior),'exec'),cc.__dict__)
 m.u.cc=cc;m.u.v=m.v=cc.engine(revs/'v2.7.3-dev.109/tests/proof_engine.py')
 return m
def proof(p,n,k,a,b,x,y):
 need(a.splitlines()[0]==b.splitlines()[0],'method ABI')
 norm=lambda s:p.u.cc.norm(p.v,s)
 if norm(a)==norm(b):return 'exact',0,0
 if n=='NicoliveUi' and k=='time(J)Ljava/lang/String;':
  # Two tails both return the result of the formatting call immediately.
  need(b.count('    goto :goto_3e')==1 and b.count('    :goto_3e\n    return-object p0')==1,'one shared formatting return')
  c=b.replace('    goto :goto_3e','    return-object p0').replace('    :goto_3e\n','')
  need(norm(a)==norm(c),'time formatting exact executable')
  return 'shared-return',0,0
 n1,n2=p.u.complete_effects(p.u.cc.as_static(a,'Le/e/a/'+n+';'),p.u.cc.as_static(b,'Le/e/a/'+n+';'))
 return 'effects',n1,n2
def verify(revs,actual,generated):
 p=engine(revs);out={}
 alias={f'NicolivePlayerFrame${i+11}':f'NicolivePlayerFrame${j}' for i,j in enumerate([0,4,5,6,7,8,9,10])}
 inv={v:k for k,v in alias.items()}
 for n in ('NicoliveUi','NicoliveUi$Glyph','NicoliveUi$1','NicoliveUi$TabLine','NicolivePlayerFrame',*[f'NicolivePlayerFrame${i}' for i in range(11)]):
  f,g=actual/(n+'.smali'),generated/(inv.get(n,n)+'.smali');x,y=f.read_text(),p.u.alias(g.read_text(),alias,{})
  need(p.classabi(x)==p.classabi(y),'full class ABI '+n)
  am,gm=p.methods(x),p.methods(y);need(am.keys()==gm.keys(),'all methods '+n)
  rows={}
  for k,a in am.items():
   if n=='NicolivePlayerFrame' and k.startswith('<init>'):continue # approved constructor retained, not proved
   b=gm[k];mode,np,ep=proof(p,n,k,a,b,x,y);rows[k]={'mode':mode,'paths':[np,ep],'actual_sha256':sha(a),'generated_sha256':sha(b)}
  out[n]={'actual_count':len(am),'complete':n!='NicolivePlayerFrame','methods':rows,'actual_sha256':digest(f),'generated_sha256':digest(g)}
  print('PASS selected',n,len(rows),sum(m['paths'][0] for m in rows.values()),flush=True)
 return out
if __name__=='__main__':
 import sys,json
 print(json.dumps(verify(*map(Path,sys.argv[1:4])),indent=2))
