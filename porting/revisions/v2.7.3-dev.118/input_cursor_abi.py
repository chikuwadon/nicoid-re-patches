"""Exact API28 TextView classfile plus two public API29 cursor signatures, compile-only."""
from pathlib import Path
import hashlib,struct,sys,zipfile,importlib.util
def need(x,m):
 if not x:raise ValueError(m)
def create(api28,out,parser,official=None):
 sp=importlib.util.spec_from_file_location('prior_sdk',parser);p=importlib.util.module_from_spec(sp);sp.loader.exec_module(p)
 name='android/widget/TextView.class';want=[(b'getTextCursorDrawable',b'()Landroid/graphics/drawable/Drawable;'),(b'setTextCursorDrawable',b'(Landroid/graphics/drawable/Drawable;)V')]
 with zipfile.ZipFile(api28) as z:raw=z.read(name)
 count,cp,start,end,rows=p.parse(raw)
 need(not any((n,d) in want for _,n,d,_ in rows),'original API28 signatures absent')
 if official:
  with zipfile.ZipFile(official) as z:o=z.read(name)
  o_rows=p.parse(o)[-1]
  need(all((1,n,d) in [(a,n0,d0) for a,n0,d0,_ in o_rows] for n,d in want),'official API29 cursor signature')
 def utf(s):return b'\x01'+struct.pack('>H',len(s))+s
 extra=b''.join(utf(n)+utf(d) for n,d in want)
 methods=b''.join(struct.pack('>HHHH',0x0101,count+2*i,count+2*i+1,0) for i in range(2))
 new=raw[:8]+struct.pack('>H',count+4)+raw[10:cp]+extra+raw[cp:start]+struct.pack('>H',len(rows)+2)+raw[start+2:end]+methods+raw[end:]
 nr=p.parse(new)[-1];need(nr[:-2]==rows and [x[:3] for x in nr[-2:]]==[(0x0101,n,d) for n,d in want],'exact unchanged original members plus two compile-only signatures')
 dest=Path(out)/name;dest.parent.mkdir(parents=True,exist_ok=True);dest.write_bytes(new)
 print('sdk',hashlib.sha256(raw).hexdigest(),hashlib.sha256(new).hexdigest())
 return dest
if __name__=='__main__':create(*sys.argv[1:])
