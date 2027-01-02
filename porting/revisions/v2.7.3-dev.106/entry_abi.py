"""Restore the one omitted package-private Entry compile-time member.
No runtime code or extra dependency is packaged. Copy all other ABI bytes.
"""
from pathlib import Path
from zipfile import ZipFile
import hashlib,struct
OUTER='e/e/a/PlaylistCatalogD2'
ENTRY=OUTER+'$Entry'
def req(ok,msg):
 if not ok:raise ValueError(msg)
def h(x):return hashlib.sha256(x).hexdigest()
def u2(v):return struct.pack('>H',v)
def u4(v):return struct.pack('>I',v)
def g2(b,i):return struct.unpack_from('>H',b,i)[0]
def g4(b,i):return struct.unpack_from('>I',b,i)[0]
class ClassView:
 def __init__(self,b):
  self.b=b;req(b[:4]==b'\xca\xfe\xba\xbe','class file magic');self.count=g2(b,8);self.entries={};i=10;k=1
  for _ in range(self.count-1):
   if k>=self.count:break
   tag=b[i];i+=1
   if tag==1:n=g2(b,i);i+=2;value=b[i:i+n];i+=n
   elif tag in (7,8,16,19,20):value=g2(b,i);i+=2
   elif tag in (3,4,9,10,11,12,17,18):value=b[i:i+4];i+=4
   elif tag in (5,6):value=b[i:i+8];i+=8;self.entries[k]=(tag,value);k+=2;continue
   elif tag==15:value=b[i:i+3];i+=3
   else:raise ValueError('unrecognized classfile CP tag '+str(tag))
   self.entries[k]=(tag,value);k+=1
  req(k==self.count,'class constant pool length');self.end=i
  self.flags=g2(b,i);self.name=self.classname(g2(b,i+2));self.super=self.classname(g2(b,i+4));i+=6
  n=g2(b,i);i+=2+2*n
  self.fields,self.methods=[],[]
  for dest in (self.fields,self.methods):
   n=g2(b,i);i+=2
   for _ in range(n):
    f=g2(b,i);name=self.utf(g2(b,i+2));desc=self.utf(g2(b,i+4));a=g2(b,i+6);i+=8
    dest.append((f,name,desc))
    for _ in range(a):i+=6+g4(b,i+2)
  self.attrstart=i;self.attrs={}
  n=g2(b,i);i+=2
  for _ in range(n):
   ni=g2(b,i);name=self.utf(ni);size=g4(b,i+2);start=i+6;i=start+size
   req(name not in self.attrs,'duplicate class attribute');self.attrs[name]=(ni,start,i)
  req(i==len(b),'class trailing bytes')
 def utf(self,n):
  tag,v=self.entries[n];req(tag==1,'CP UTF8');return v.decode('utf-8')
 def classname(self,n):
  tag,v=self.entries[n];req(tag==7,'class CP type');return self.utf(v)
 def inner(self):
  _,start,end=self.attrs['InnerClasses'];b=self.b;count=g2(b,start)
  req(end-start==2+8*count,'inner attributes')
  return [(self.classname(g2(b,i)),self.classname(g2(b,i+2)),self.utf(g2(b,i+4)),g2(b,i+6)) for i in range(start+2,end,8)]
def build(abi,entry,out,accepted):
 abi,entry,out,accepted=map(Path,(abi,entry,out,accepted))
 raw=entry.read_bytes();v=ClassView(raw)
 req(v.name==ENTRY and v.super=='java/lang/Object' and v.flags&7==0 and v.inner()==[(ENTRY,OUTER,'Entry',8)],'actual Entry class metadata')
 req(v.fields==[(0,'count','I'),(0,'cover','Ljava/lang/String;'),(0,'playable','Z')] and v.methods==[(0,'<init>','()V')],'Entry ABI drift')
 # Existing parent-approved class definition is pinned independently.
 req(h(accepted.read_bytes())==EXPECTED,'actual approved Entry drift')
 with ZipFile(abi) as z:
  req(ENTRY+'.class' not in z.namelist(),'Entry already projected unexpectedly')
  b=z.read(OUTER+'.class');outer=ClassView(b);req(outer.name==OUTER and not any(x[0]==ENTRY for x in outer.inner()),'outer existing inner scope')
  req((8,'normalize','(Ljava/lang/String;)Ljava/lang/String;') in outer.methods,'existing normalize ABI')
  # Add only the missing constants and one exact InnerClasses row.
  c=outer.count
  cp=u2(len(ENTRY))+ENTRY.encode()
  extra=b'\x01'+cp+b'\x07'+u2(c)+b'\x01'+u2(5)+b'Entry'
  outer_idx=next(k for k,(tag,value) in outer.entries.items() if tag==7 and outer.utf(value)==OUTER)
  _,start,end=outer.attrs['InnerClasses']
  new=b[:8]+u2(c+3)+b[10:outer.end]+extra+b[outer.end:start-4]+u4(end-start+8)+u2(g2(b,start)+1)+b[start+2:end]+u2(c+1)+u2(outer_idx)+u2(c+2)+u2(8)+b[end:]
  q=ClassView(new)
  req(q.name==outer.name and q.super==outer.super and q.fields==outer.fields and q.methods==outer.methods and q.inner()==outer.inner()+[(ENTRY,OUTER,'Entry',8)],'outer ABI metadata delta')
  with ZipFile(out,'x') as o:
   for zipinfo in z.infolist():
    o.writestr(zipinfo,new if zipinfo.filename==OUTER+'.class' else z.read(zipinfo.filename))
   o.writestr(ENTRY+'.class',raw)
 with ZipFile(abi) as a,ZipFile(out) as b:
  req(set(b.namelist())-set(a.namelist())=={ENTRY+'.class'} and {n for n in a.namelist() if a.read(n)!=b.read(n)}=={OUTER+'.class'},'unexpected ABI supplement scope')
 print('PASS compiler-only actual Entry class and one exact outer InnerClasses metadata row; no program dependency',flush=True)
EXPECTED='e49f379b6cbe4570f49c6383e33db7efc49d850455c2d9d7fbc39245d73413c6'
if __name__=='__main__':
 import sys
 build(*sys.argv[1:])
