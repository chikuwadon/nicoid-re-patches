"""Final exact controller proof. No DEX donor."""
import re
D='VideoTabInlineController248'
def proof(p,prev,k,a,b):
 n=k.split('(')[0]
 if n=='park248':
  # Checked exception declaration required by javac for exact parkD7 call;
  # actual private method has no Throws metadata. Runtime untouched.
  pat=r'(?ms)^    \.annotation system Ldalvik/annotation/Throws;\n        value = \{\n            Ljava/lang/Exception;\n        \}\n    \.end annotation\n'
  c,count=re.subn(pat,'',b);prev.need(count==1 and '.annotation system Ldalvik/annotation/Throws;' not in a,'exact checked exception declaration projection')
  mode,x,y=prev.proof(p,k,a,c);return 'throws-abi-projection-'+mode,x,y
 if n=='quietD7':return prev.proof(p,k,a,b)
 if n=='leaveD7':
  sa,sb=[p.u.cc.as_static(t,'Le/e/a/'+D+';') for t in (a,b)]
  ac=p.v.parse(sa)[-1];bc=p.v.parse(sb)[-1]
  expected=['Ljava/lang/Exception;','Ljava/lang/LinkageError;','Ljava/lang/Throwable;','Ljava/lang/Throwable;','Ljava/lang/Throwable;']
  prev.need([x[0] for x in ac]==[x[0] for x in bc]==expected,'exact typed plus finally catch table')
  # All events compare handler sets, including catch handlers reached after a thrown effect.
  aa,bb=p.u.exhaustive(sa),p.u.exhaustive(sb);prev.need(aa==bb,'complete ordinary effects + handler sets')
  # Cleanup handler is linear and exactly restores false then rethrows,
  # including any failure from a typed handler. It contains no protected site.
  for t in (sa,sb):
   prev.need(re.search(r'(?m)^    :catchall_[\da-f]+\n\s*move-exception (p1)\n\s*iput-boolean v0, p0, Le/e/a/VideoTabInlineController248;->switching:Z\n\s*throw \1\n',t),'exact finally cleanup rethrow')
   prev.need(len(re.findall(r'(?m)^    const/4 v0, 0x0$',t))==1,'finally false initialized')
   # v0 remains false (only reads and no later explicit definitions)
   tail=t[t.index('const/4 v0, 0x0')+len('const/4 v0, 0x0'):]
   prev.need(all(l.strip() in ('invoke-direct {p0, v0}, Le/e/a/VideoTabInlineController248;->snapshot(Z)V','move p1, v0','iput-boolean v0, p0, Le/e/a/VideoTabInlineController248;->switching:Z','return v0') for l in tail.splitlines() if re.search(r'\bv0\b',l)),'finally false register invariant, complete occurrence inventory')
  count=0
  for typ in expected[:3]:
   def sub(t):
    lines=t.splitlines();out=[]
    for l in lines:
     z=l.strip()
     if z.startswith('.catch '):
      if not z.startswith('.catch '+typ+' '):continue
     elif z.startswith('.catchall ') and typ!='Ljava/lang/Throwable;':
      # Remove only competing primary catchall; nested cleanup scopes remain
      if ':try_start_11 .. :try_end_4a' in z:continue
     out.append(l)
    return '\n'.join(out)
   x,y=sub(sa),sub(sb);xx,yy=p.u.exhaustive(x),p.u.exhaustive(y);prev.need(xx==yy,'selected catch primary effects')
   seen=set()
   for path,events in xx.items():
    for j,(ev,hs) in enumerate(events):
     if not hs:continue
     prev.need(hs==(typ,),'unique selected catch on ordinary event')
     pre=path[:sum(z[0][0]=='branch' for z in events[:j])]
     if (j,pre) in seen:continue
     seen.add((j,pre));rx,ry=p.u.exhaustive(x,pre,j),p.u.exhaustive(y,pre,j)
     prev.need(rx==ry,'all caught continuation effects incl remaining cleanup range')
     count+=len(rx)
   # An arbitrary secondary throw in a typed handler necessarily enters
   # the independently pinned linear catchall above; exact nested handler
   # membership compared in each typed continuation, false register invariant.
  return 'typed-finally-effects',len(aa),count
 raise ValueError('no source proof selected '+k)
