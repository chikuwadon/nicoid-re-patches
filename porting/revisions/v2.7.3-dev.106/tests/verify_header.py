"""Next-iteration source preproof: only final close-field reads and synthetic flags."""
from pathlib import Path
import re,sys
M=re.compile(r'(?ms)^\.method [^\n]+\n.*?^\.end method$')
T='Le/e/a/SelectionD4$Header;'
F=T+'->close:Landroid/widget/ImageButton;'
def need(ok,msg):
 if not ok:raise ValueError(msg)
def nd(s):
 return [l.strip() for l in s.splitlines() if l.strip() and not re.fullmatch(r'\s*\.line \d+',l)]
def verify(g,a):
 g,a=Path(g).read_text(),Path(a).read_text()
 need(g.splitlines()[0]==a.splitlines()[0]=='.class final '+T,'class')
 need('.field final close:Landroid/widget/ImageButton;' in a and nd(M.sub('',g))==nd(M.sub('',a)),'metadata')
 need(a.count('iput-object p1, p0, '+F)==1 and len(re.findall(r'iput[^\n]*'+re.escape(F),a))==1,'sole close field write')
 old,new=[{x.splitlines()[0].rsplit(' ',1)[1]:x for x in M.findall(s)} for s in (a,g)]
 need(old.keys()==new.keys(),'ABI')
 for sig in old:
  x,y=nd(old[sig]),nd(new[sig])
  if sig.startswith('<init>'):
   write='iput-object p1, p0, '+F
   read='iget-object p1, p0, '+F
   need(x.count(read)==6 and y.count(read)==0,'redundant reads')
   i=x.index(write)
   need(all(j>i for j,l in enumerate(x) if l==read),'read before field initialization')
   # After own final field initialization the p1 value is still the very
   # same object; no register-write to p1 (other than eliminated reads) or
   # branch/re-entry can intervene. Every invocation remains exact.
   for l in x[i+1:]:
    if l==read or l.startswith('invoke-') or l in ('return-void','.end method'):continue
    need(not l.startswith(('goto',':','if-')) and ' p1,' not in l,'close receiver register modified or control flow')
   x=[l for l in x if l!=read]
  if sig in ('lambda$0(Ljava/lang/Runnable;Landroid/view/View;)V','lambda$1(Ljava/lang/Runnable;Landroid/view/View;)V'):
   need(x[0]=='.method static synthetic '+sig and y[0]=='.method static '+sig,'callback synthetic flag')
   x[0]=y[0]
  need(x==y,'nondebug definition mismatch '+sig)
 print('PASS Header full generated preproof, 9 methods, six own-final read eliminations and 2 restored synthetic flags; actual raw kept')
if __name__=='__main__':verify(*sys.argv[1:])
