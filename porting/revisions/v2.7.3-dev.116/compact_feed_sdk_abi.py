"""Compile-only API30 View signature extension of pinned API28 class.
Original exact View bytes/ABI retained other than two UTF8 constants and one
public native declaration. Not a runtime SDK or DEX donor.
"""
import hashlib,struct,sys,zipfile
from pathlib import Path
def need(ok,msg):
    if not ok:raise ValueError(msg)
def u2(data,p):return struct.unpack_from('>H',data,p)[0]
def u4(data,p):return struct.unpack_from('>I',data,p)[0]
def parse(data):
    need(data[:4]==b'\xca\xfe\xba\xbe','classfile')
    count=u2(data,8);i=10;cp={};j=1
    while j<count:
        tag=data[i];i+=1
        if tag==1:n=u2(data,i);i+=2;cp[j]=data[i:i+n];i+=n
        elif tag in (3,4):i+=4
        elif tag in (5,6):i+=8;j+=1
        elif tag in (7,8,16,19,20):i+=2
        elif tag in (9,10,11,12,17,18):i+=4
        elif tag==15:i+=3
        else:raise ValueError('classfile tag')
        j+=1
    endcp=i
    i+=6;interfaces=u2(data,i);i+=2+interfaces*2
    def members(i):
        n=u2(data,i);start=i;i+=2;rows=[]
        for _ in range(n):
            at=i;access,name,desc,attrs=struct.unpack_from('>HHHH',data,i);i+=8
            for a in range(attrs):i+=6+u4(data,i+2)
            rows.append((access,cp[name],cp[desc],data[at:i]))
        return start,i,rows
    _,i,_=members(i);start,end,rows=members(i)
    return count,endcp,start,end,rows
def signature(jar):
    with zipfile.ZipFile(jar) as z:raw=z.read('android/view/View.class')
    _,_,_,_,methods=parse(raw)
    return raw,[(a,n,s) for a,n,s,_ in methods if n==b'setStateDescription']
def create(api28,out,official=None):
    raw,old=signature(api28);need(not old and hashlib.sha256(raw).hexdigest()=='dcde508c801f1b1644d7f402bc1ba9fca25c13b0dcb82e34d36d25f0bb885822','exact API28 View')
    # Optional locally available official API36 SDK jar verified against exact
    # published class signature. Canonical uses pinned, existing API28 jar only.
    if official:
        r,m=signature(official)
        need(m==[(1,b'setStateDescription',b'(Ljava/lang/CharSequence;)V')],'official API30 signature')
    count,endcp,start,end,rows=parse(raw)
    def utf(v):return b'\x01'+struct.pack('>H',len(v))+v
    cp_extra=utf(b'setStateDescription')+utf(b'(Ljava/lang/CharSequence;)V')
    method=struct.pack('>HHHH',0x0101,count,count+1,0)
    class_bytes=raw[:8]+struct.pack('>H',count+2)+raw[10:endcp]+cp_extra+raw[endcp:start]+struct.pack('>H',len(rows)+1)+raw[start+2:end]+method+raw[end:]
    need(hashlib.sha256(class_bytes).hexdigest()=='30ee458600aa8a6e3750c84b5917bb433a26e7c9f292fbe053528701e44eca94','exact compile-only View projection')
    _,_,_,_,new=parse(class_bytes)
    need(new[:-1]==rows and new[-1][:3]==(0x0101,b'setStateDescription',b'(Ljava/lang/CharSequence;)V'),'exact prior SDK members plus one compile-only signature')
    output=Path(out);p=output/'android/view/View.class';p.parent.mkdir(parents=True,exist_ok=True);p.write_bytes(class_bytes)
    need({x.relative_to(output).as_posix() for x in output.rglob('*.class')}=={'android/view/View.class'},'single compile-only SDK projection')
    print('API28 View SHA',hashlib.sha256(raw).hexdigest(),'projected SHA',hashlib.sha256(class_bytes).hexdigest(),flush=True)
    # Write the verified classfile, not its method-table fragment.
    # Keep the directory exact because stub files must never be packaged.
    return output
if __name__=='__main__':create(*sys.argv[1:])
