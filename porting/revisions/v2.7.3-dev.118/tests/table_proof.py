"""Closed, constant-only static coordinate initializer verifier. No runtime donor."""
import re
def need(x,m):
 if not x:raise ValueError(m)
def table(body):
 # Entire code and payload coverage. Arrays are fresh and never observable
 # before a single successful publication to the same static field.
 lines=[l.strip().split('    #',1)[0] for l in body.splitlines() if l.strip() and not l.strip().startswith(('.line','#'))]
 need(lines[0]=='.method static constructor <clinit>()V','clinit declaration')
 payloads={};pos=2
 while pos<len(lines) and lines[pos]!='return-void':pos+=1
 need(pos<len(lines),'return')
 end=pos;pos+=1
 while lines[pos]!='.end method':
  label=lines[pos];need(label.startswith(':array_') and lines[pos+1]=='.array-data 4' and label not in payloads,'payload')
  pos+=2;bits=[]
  while lines[pos]!='.end array-data':bits.append(int(lines[pos],0)&0xffffffff);pos+=1
  payloads[label]=tuple(bits);pos+=1
 need(pos==len(lines)-1,'payload trailing')
 env={};alloc=[];pending=None;published=None;used=set()
 for l in lines[2:end]:
  op,_,arg=l.partition(' ');p=arg.split(', ')
  if op.startswith('const'):d,x=p;env[d]=int(x,0)
  elif op.startswith('move-object') and op!='move-result-object':d,s=p;env[d]=env[s]
  elif op=='new-array':
   d,n,t=p;size=env[n];need(t in ('[F','[[F') and type(size)==int and 0<size<256,'array size/type')
   obj=(t,[None]*size);alloc.append(obj);env[d]=obj
  elif op=='fill-array-data':
   d,label=p;obj=env[d];a=payloads[label];need(obj[0]=='[F' and len(a)==len(obj[1]) and all(x is None for x in obj[1]) and label not in used,'exact fresh fill');used.add(label);obj[1][:]=a
  elif op=='aput-object':
   d,a,i=p;obj=env[a];idx=env[i];row=env[d];need(obj[0]=='[[F' and row[0]=='[F' and 0<=idx<len(obj[1]) and obj[1][idx] is None,'safe outer array write');obj[1][idx]=row
  elif op=='filled-new-array/range':
   m=re.fullmatch(r'\{v(\d+) \.\. v(\d+)\}, (\[\[F)',arg);need(m,'outer filled range')
   rows=[env['v'+str(i)] for i in range(int(m[1]),int(m[2])+1)];need(all(r[0]=='[F' for r in rows),'outer row type');pending=('[[F',rows);alloc.append(pending)
  elif op=='move-result-object':need(pending is not None,'pending outer array');env[arg]=pending;pending=None
  elif op=='sput-object':
   d,f=p;need(f=='Le/e/a/PlayerIcons$Icon;->COORDS:[[F' and published is None,'single exact publication');published=env[d]
  else:raise ValueError('unproved opcode '+op)
 need(pending is None and published is not None and used==set(payloads) and len(alloc)==24,'all payloads/allocations/publish')
 data=published[1];need(published[0]=='[[F' and len(data)==23 and len({id(x) for x in data})==23 and {id(x) for x in data}=={id(x) for x in alloc if x[0]=='[F'},'all 23 independently allocated rows')
 need(all(row[0]=='[F' and row[1] and all(type(x)==int for x in row[1]) for row in data),'all float bit patterns initialised')
 return [tuple(r[1]) for r in data]
def compare(a,g):
 aa,gg=table(a),table(g);need(aa==gg,'exact row/value/order');return [len(aa),sum(map(len,aa))]
if __name__=='__main__':
 import sys
 from pathlib import Path
 for pair in [sys.argv[1:3]]:
  a,g=[Path(x).read_text().split('.method static constructor <clinit>()V',1)[1].split('.end method',1)[0] for x in pair]
  print('PASS exact constant coordinate table 24 fresh arrays, one publication',compare('.method static constructor <clinit>()V'+a+'.end method','.method static constructor <clinit>()V'+g+'.end method'))
