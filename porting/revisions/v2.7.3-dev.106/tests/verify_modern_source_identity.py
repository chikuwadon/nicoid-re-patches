"""Reuse the existing genuine historical callback compile to prove retryHome."""
import hashlib,json,re
from pathlib import Path
METHOD=re.compile(r'(?ms)^\.method [^\n]+\n.*?^\.end method$')
SOURCE='extensions/extension/src/main/java/e/e/a/ModernShorts.java'
RETRY='retryHome(Landroid/app/Activity;Le/e/a/ModernShorts$State;Le/e/a/ModernShorts$Home;)V'

def need(ok,msg):
    if not ok:raise ValueError(msg)
def h(s):return hashlib.sha256(s.encode()).hexdigest()
def digest(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def methods(s):
    result={}
    for v in METHOD.findall(s):
        sig=v.splitlines()[0].rsplit(' ',1)[-1]
        need(sig not in result,'duplicate method signature');result[sig]=v
    return result
def normalized(s):
    # Strip only debug labels/tables, comments and layout whitespace.
    # All executable opcodes, registers, labels, annotations and signatures
    # remain exact, including nop and catch directives.
    return '\n'.join(l.strip() for l in s.splitlines() if l.strip() and
        not l.strip().startswith(('.line ','.param ','.local ','.end local','.restart local','#')))

def verify(root,manifest,generated,parent,final):
    d=json.loads(Path(manifest).read_text());root=Path(root).resolve()
    need(d['source']['path']==SOURCE and digest(root/SOURCE)==d['source']['sha256'],'historical exact Java source drift')
    need(digest(Path(generated))==d['generated_outer_sha256'] and digest(Path(final))==d['accepted_outer_sha256'],
         'historical/current complete outer raw provenance drift')
    old=methods(Path(parent).read_text());cur=methods(Path(final).read_text());g=methods(Path(generated).read_text())
    common=set(cur)&set(g);raw={k for k in common if cur[k]==g[k]};exact={k for k in common if normalized(cur[k])==normalized(g[k])}
    need((len(cur),len(g),len(common),len(raw),len(exact))==(
        d['counts']['current_methods'],d['counts']['historical_methods'],d['counts']['common'],
        d['counts']['raw_exact'],d['counts']['nondebug_exact']),'complete outer audit inventory drift')
    need(d['adopted']==[RETRY] and RETRY in exact,'unproved or expanded current source-identity method')
    row=d['method_evidence'][RETRY]
    need(h(old[RETRY])==h(cur[RETRY])==row['current_sha256'] and h(g[RETRY])==row['historical_sha256'] and
         h(normalized(g[RETRY]))==h(normalized(cur[RETRY]))==row['normalized_sha256'],'retryHome real parent/current/generated body drift')
    need(cur[RETRY].splitlines()[0]==g[RETRY].splitlines()[0],'retryHome ABI drift')
    print('PASS retryHome exact genuine historical source/real D8 nondebug executable method, public/current raw identity; no new compile or runtime definition',flush=True)
if __name__=='__main__':
    import sys
    verify(*map(Path,sys.argv[1:]))
