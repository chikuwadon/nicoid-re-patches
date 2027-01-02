"""Exact six original stock interfaces as abstract JVM compile-only declarations.
No stock method body exists in these interfaces; never supply to D8 as program.
"""
from pathlib import Path
from zipfile import ZipFile,ZipInfo,ZIP_STORED
import json,struct,re,sys,hashlib
u2=lambda n:struct.pack('>H',n)
TYPES=('c','f','g','j','l','m')
def make(row):
 name=row['type'][1:-1];pool=[];cache={}
 def add(k,v):
  if k not in cache:cache[k]=len(pool)+1;pool.append(v)
  return cache[k]
 def utf(s):b=s.encode();return add(('u',s),b'\x01'+u2(len(b))+b)
 def cls(s):return add(('c',s),b'\x07'+u2(utf(s)))
 owner=cls(name);sup=cls('java/lang/Object');iface=cls('java/util/EventListener');ms=[]
 for decl in row['methods']:
  m=re.fullmatch(r'\.method public abstract ([^(]+)(\([^\s]+)',decl);assert m;ms.append(u2(0x401)+u2(utf(m[1]))+u2(utf(m[2]))+u2(0))
 return b'\xca\xfe\xba\xbe'+u2(0)+u2(52)+u2(len(pool)+1)+b''.join(pool)+u2(0x601)+u2(owner)+u2(sup)+u2(1)+u2(iface)+u2(0)+u2(len(ms))+b''.join(ms)+u2(0)
def build(manifest,out):
 d=json.loads(Path(manifest).read_text());assert {r['type'] for r in d['interfaces']}=={'Le/e/a/l3/'+t+';' for t in TYPES};out=Path(out)
 with ZipFile(out,'w') as z:
  for r in d['interfaces']:
   assert r['header']==['.class public interface abstract '+r['type'],'.super Ljava/lang/Object;','.implements Ljava/util/EventListener;'];b=make(r);assert hashlib.sha256(b).hexdigest()==r['compiler_class_sha256'];info=ZipInfo(r['type'][1:-1]+'.class');info.compress_type=ZIP_STORED;z.writestr(info,b)
 assert hashlib.sha256(out.read_bytes()).hexdigest()==d['compiler_jar_sha256']
if __name__=='__main__':build(*sys.argv[1:])
