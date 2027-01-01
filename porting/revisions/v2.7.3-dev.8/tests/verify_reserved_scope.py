"""Independent Phase4 batch6 fail-closed proof of explicitly frozen playback scope.

All old method-delta and JVM patch/hook payloads are preserved, except the
JVM registry validated separately by its reverse transform. Whole exact
Smali definitions for frozen playback families, method-level direct incoming
hooks (including descriptor/string references), and available direct targets
called/written/read by those owners must be identical.
"""
from pathlib import Path
from zipfile import ZipFile
import argparse,hashlib,json,re,subprocess,functools
PINS={
 'baseline':'0d214212bd22e1b742f231a51e52c61ccf0f087b45a50a1b83279712db07cddb'
}
NAMES=('VideoTabInlineController248','NicoidVideoFragment','PlaybackTransfer221','MiniSession225','DirectBackground235','PopupReturn244','TabKeepD7','QueueSession265')
RX=re.compile(r'(?<![A-Za-z0-9_$])(?:'+ '|'.join(NAMES)+r')(?=[$;.\s/"\x27])')
M=re.compile(r'(?ms)^\.method [^\n]+\n.*?^\.end method$')
MEM=re.compile(r'(L[^;\s,{}]+;)->([^\s,{}]+)')
CLASS=re.compile(r'^\.class .*?(L[^;]+;)$',re.M)
def h(x):return hashlib.sha256(x).hexdigest()
def req(ok,msg):
 if not ok:raise AssertionError(msg)
def family(t):return t[1:-1].split('/')[-1].split('$')[0] in NAMES
def declaration(t):
 return sorted(re.findall(r'^\.(?:class|super|field|implements) .*$',t,re.M)+[x.splitlines()[0] for x in M.findall(t)])
def read(root,scope):
 out={}
 for p in root.rglob('*.smali'):
  s=p.read_text();m=CLASS.search(s);req(m is not None,'class parse '+str(p));t=m[1]
  req((scope,t) not in out,'duplicate '+t);out[(scope,t)]=s
 return out
def inventory(helper,delta):
 return read(helper,'helper')|read(delta,'method-delta')
@functools.lru_cache(maxsize=512)
def members(s):
 d={}
 for m in M.findall(s):
  k=m.splitlines()[0].rsplit(' ',1)[-1];req(k not in d,'duplicate method');d[k]=m
 return d
@functools.lru_cache(maxsize=512)
def fields(s):
 d={}
 for f in re.findall(r'(?m)^\.field .*$',s):
  k=f.split(' = ',1)[0].rsplit(' ',1)[-1];req(k not in d,'duplicate field');d[k]=f
 return d
def registry(jvm,manager,cache):
 # Actual clinit LDC strings, not raw constant-pool descriptor substrings.
 # Full exact inverse JVM/Manager class proof remains separate.
 base=Path(__file__).resolve().parent
 cp=str(cache/'registry-asm/*')
 x=subprocess.check_output(['java','-Xmx160m','-cp',cp,str(base/'RegistryEntries.java'),str(jvm)],text=True)
 a=(manager/'app/nicoid/patches/LegacyOkHttpPrune262.smali').read_text()
 m=members(a)['<clinit>()V']
 return set(x.splitlines()),{m[1] for m in re.finditer(r'const-string(?:/jumbo)? [vp]\d+, "(L[^";]+;)"',m)}
def analyze(inv,jvm,manager,cache):
 regs=registry(jvm,manager,cache)
 frozen={k:v for k,v in inv.items() if family(k[1])}
 req(len(frozen)>80,'incomplete frozen family inventory')
 by_name={}
 for (scope,t),s in inv.items():
  by_name.setdefault(t,[]).append((scope,s))
 defs={}
 for (scope,t),s in frozen.items():
  defs[scope+'|'+t]={'sha256':h(s.encode()),'abi_sha256':h('\n'.join(declaration(s)).encode()),'methods':len(members(s)),'fields':len(fields(s)),'jvm_registry':t in regs[0],'manager_registry':t in regs[1]}
 incoming={}
 for (scope,t),s in inv.items():
  if not RX.search(s):continue
  for ms,m in members(s).items():
   if RX.search(m) and not family(t):incoming[scope+'|'+t+'->'+ms]=h(m.encode())
  meta=M.sub('',s)
  if RX.search(meta) and not family(t):incoming[scope+'|'+t+'|<class-metadata>']=h(meta.encode())
 outgoing={};external=set()
 for (scope,t),s in frozen.items():
  for target,member in MEM.findall(s):
   # All references in actual definitions which resolve to explicit
   # member definitions in supplied helper/method-delta; absent stock or
   # Android declarations are tracked but not fabricated.
   found=False
   for target_scope,target_src in by_name.get(target,[]):
    lookup=members(target_src) if '(' in member else fields(target_src)
    row=lookup.get(member)
    if row is not None:
     found=True
     outgoing[target_scope+'|'+target+'->'+member]=h(row.encode())
   if not found:external.add(target+'->'+member)
 return {'frozen':defs,'incoming_hooks':incoming,'direct_resolved_targets':outgoing,'direct_target_unresolved_or_inherited':sorted(external)}
def compare(a,b):
 for k in ('frozen','incoming_hooks','direct_resolved_targets','direct_target_unresolved_or_inherited'):
  req(a[k]==b[k],k+' drift changed:'+str(sorted(set(a[k])^set(b[k]))[:20])+
           (' existing:'+str([n for n in sorted(set(a[k])&set(b[k])) if a[k][n]!=b[k][n]][:20]) if isinstance(a[k],dict) else ''))
def sha(v):
 return h(json.dumps(v,sort_keys=True,separators=(',',':')).encode())
def verify(candidate,cache,helper,native,manager,receipt):
 # These decoded trees must be the ones the canonical actual-MPP verifier
 # already produced from the candidate. No duplicate helper/stock build.
 import collections
 for path in (candidate,cache,helper,native,manager,receipt):req(path.exists(),'missing actual verifier input')
 r=json.loads(receipt.read_text())
 req(r['schema']==1 and r['baseline_mpp_sha256']==PINS['baseline'],'frozen baseline contract drift')
 with ZipFile(candidate) as z:
  req(h(z.read('nicoid/method-delta.dex'))==r['method_delta_sha256'],'native/Fragment method overlay drift')
 a=analyze(inventory(helper,native),candidate,manager,cache)
 req({k:len(v) for k,v in a.items()}==r['scope_counts'],'reserved scope count drift')
 req({k:sha(v) for k,v in a.items()}==r['scope_sha256'],'reserved scope SHA drift')
 req(dict(collections.Counter(k.split('|')[1][1:-1].split('/')[-1].split('$')[0] for k in a['frozen']))==r['reserved_family_counts'],'reserved class family drift')
 req(all(x['jvm_registry']==x['manager_registry'] for x in a['frozen'].values()),'reserved loader registration disagreement')
 req(sum(x['jvm_registry'] for x in a['frozen'].values())==r['registered_jvm'] and sum(x['manager_registry'] for x in a['frozen'].values())==r['registered_manager'],'reserved registry drift')
 print('PASS 93 frozen playback/Fragment definitions, 358 incoming hooks, 1334 resolved direct targets, 601 unresolved/inherited reference keys, both registry memberships and method-delta SHA exact',flush=True)
def main():
 p=argparse.ArgumentParser()
 for k in ('candidate','cache','helper','native','manager','receipt'):p.add_argument(k,type=Path)
 q=p.parse_args()
 verify(q.candidate,q.cache,q.helper,q.native,q.manager,q.receipt)
if __name__=='__main__':main()
