"""Narrow existing ABI projections for native Review branch; never a donor."""
import hashlib,json,struct,zipfile,sys
from pathlib import Path
def need(ok,msg):
    if not ok:raise ValueError(msg)
def sha(f):return hashlib.sha256(Path(f).read_bytes()).hexdigest()
def klass(data):
    need(data[:4]==b'\xca\xfe\xba\xbe','class file')
    cp={};offset=10;n=struct.unpack_from('>H',data,8)[0];i=1
    while i<n:
        t=data[offset];offset+=1
        if t==1:
            length=struct.unpack_from('>H',data,offset)[0];offset+=2;cp[i]=data[offset:offset+length];offset+=length
        elif t in (7,8,16,19,20):cp[i]=struct.unpack_from('>H',data,offset)[0];offset+=2
        elif t in (3,4):offset+=4
        elif t in (5,6):offset+=8;i+=1
        elif t in (9,10,11,12,17,18):offset+=4
        elif t==15:offset+=3
        else:raise ValueError('unreviewed class tag')
        i+=1
    ac,cl,sp,num=struct.unpack_from('>HHHH',data,offset);offset+=8+2*num
    field_count=struct.unpack_from('>H',data,offset)[0];offset+=2;fields=[]
    for _ in range(field_count):
        acf,name,typ,attrs=struct.unpack_from('>HHHH',data,offset);offset+=8
        fields.append((acf,cp[name],cp[typ]))
        for _ in range(attrs):
            length=struct.unpack_from('>I',data,offset+2)[0];offset+=6+length
    return cp[cp[cl]].decode(),cp[cp[sp]].decode(),fields
def abi_projection(data):
    # Compiler-only classes can differ in classfile version, constant pool
    # order, code stubs and debug attributes across compiler hosts. Compare
    # every declaration/flag/type and ABI-bearing metadata semantically.
    need(data[:4]==b"\xca\xfe\xba\xbe","classfile")
    cp={};i=10;j=1;count=struct.unpack_from(">H",data,8)[0]
    while j<count:
        tag=data[i];i+=1
        if tag==1:
            n=struct.unpack_from(">H",data,i)[0];i+=2;cp[j]=(tag,data[i:i+n].hex());i+=n
        elif tag in (7,8,16,19,20):cp[j]=(tag,struct.unpack_from(">H",data,i)[0]);i+=2
        elif tag in (3,4,9,10,11,12,17,18):cp[j]=(tag,data[i:i+4].hex());i+=4
        elif tag in (5,6):cp[j]=(tag,data[i:i+8].hex());i+=8;j+=1
        elif tag==15:cp[j]=(tag,data[i:i+3].hex());i+=3
        else:raise ValueError("unsupported classfile CP entry")
        j+=1
    def utf(n):
        need(cp[n][0]==1,"Utf8")
        return bytes.fromhex(cp[n][1]).decode('utf-8',errors='surrogateescape')
    def cname(n):
        if n==0:return None
        need(cp[n][0]==7,"Class")
        return utf(cp[n][1])
    def const(n):
        tag,v=cp[n]
        return (tag,utf(v)) if tag==8 else (tag,v)
    ac,cl,sp,k=struct.unpack_from(">HHHH",data,i);i+=8
    interfaces=sorted(cname(struct.unpack_from(">H",data,i+2*j)[0]) for j in range(k));i+=2*k
    def attrs(n,i):
        out=[]
        for _ in range(n):
            kind=struct.unpack_from(">H",data,i)[0];ln=struct.unpack_from(">I",data,i+2)[0];i+=6
            name=utf(kind);raw=data[i:i+ln];i+=ln
            if name in ("Signature","ConstantValue"):
                need(ln==2,"ABI attribute length");idx=struct.unpack(">H",raw)[0];out.append((name,utf(idx) if name=="Signature" else const(idx)))
            elif name=="Exceptions":
                k=struct.unpack_from(">H",raw,0)[0];need(ln==2+2*k,"exception attribute length");out.append((name,sorted(cname(struct.unpack_from(">H",raw,2+2*j)[0]) for j in range(k))))
            elif name=="InnerClasses":
                k=struct.unpack_from(">H",raw,0)[0];need(ln==2+8*k,"inner class attribute length");items=[]
                for j in range(k):
                    inner,outer,nm,flags=struct.unpack_from(">HHHH",raw,2+8*j)
                    items.append((cname(inner),cname(outer),utf(nm) if nm else None,flags))
                out.append((name,sorted(items,key=repr)))
            elif name=="EnclosingMethod":
                need(ln==4,"enclosing method length");owner,method=struct.unpack(">HH",raw)
                if method:
                    need(cp[method][0]==12,"name and type");n,d=struct.unpack(">HH",bytes.fromhex(cp[method][1]));method=(utf(n),utf(d))
                out.append((name,cname(owner),method or None))
        return sorted(out,key=repr),i
    def members(i):
        n=struct.unpack_from(">H",data,i)[0];i+=2;out=[]
        for _ in range(n):
            flags,nm,desc,num=struct.unpack_from(">HHHH",data,i);i+=8;meta,i=attrs(num,i)
            out.append((flags,utf(nm),utf(desc),meta))
        return sorted(out,key=repr),i
    fields,i=members(i);methods,i=members(i);n=struct.unpack_from(">H",data,i)[0];meta,i=attrs(n,i+2);need(i==len(data),"complete parsed classfile")
    return [ac,cname(cl),cname(sp),interfaces,fields,methods,meta]
def abi_hash(data):
    return hashlib.sha256(json.dumps(abi_projection(data),sort_keys=True,separators=(",",":")).encode()).hexdigest()
def verify(root,stub,helper,base,receipt,stock=None,stock_dex=None,stock_apk=None):
    d=json.loads(Path(receipt).read_text());root=Path(root);stub=Path(stub);helper=Path(helper)
    need(d['no_runtime_donor'] and len(d['canonical_base_abi_projection_sha256'])==3,'pinned existing canonical ABI members')
    for row in d['compile_only_sources']:need(sha(root/row['path'])==row['sha256'],'existing source-only ABI input')
    need({q.relative_to(stub).as_posix():sha(q) for q in stub.rglob('*.class')}==d['compile_only_classes'],'exact three compile-only classes')
    for n,h in d['existing_helper_abi'].items():need(sha(helper/(n+'.smali'))==h,'exact approved native helper '+n)
    expected={
      'androidx/appcompat/app/AppCompatActivity':'android/app/Activity',
      'androidx/fragment/app/Fragment':'java/lang/Object',
      'com/devbrackets/android/exomedia/ui/widget/VideoView':'android/widget/RelativeLayout'}
    for n,sup in expected.items():
        c,s,f=klass((stub/(n+'.class')).read_bytes());need(c==n and s==sup,'exact existing projection ancestry')
    with zipfile.ZipFile(base) as z:
        for n in ('com/sauzask/nicoid/NicoidVideoListActivity','com/sauzask/nicoid/NicoidActivity','com/sauzask/nicoid/NicoidVideoFragment'):
            key=n+'.class';need(z.namelist().count(key)==1,'unique canonical class');raw=z.read(key);actual=abi_hash(raw);need(actual==d['canonical_base_abi_projection_sha256'][key],'exact full normalized canonical class ABI '+key+' '+actual);c,sup,fields=klass(raw);row=d['stock_native'][n+'.smali']
            need(c==n and row['super']=='.super L'+sup+';','actual stock ABI superclass alignment')
            if n.endswith('NicoidVideoFragment'):
                need(any(ac&1 and name==b'a0' and typ==b'Lcom/devbrackets/android/exomedia/ui/widget/VideoView;' for ac,name,typ in fields),'existing public exact player field')
    if stock:
        stock=Path(stock)
        need({q.relative_to(stock).as_posix():sha(q) for q in stock.rglob('*.smali')}=={n:r['sha256'] for n,r in d['stock_native'].items()},'exact targeted stock DEX definitions')
        for n,r in d['stock_native'].items():need((stock/n).read_text().splitlines()[:2]==[r['class'],r['super']],'actual stock class hierarchy')
        need(d['fragment_field'] in (stock/'com/sauzask/nicoid/NicoidVideoFragment.smali').read_text().splitlines(),'exact actual native player field')
        need(stock_dex and sha(stock_dex)==d['stock_dex_sha256'] and stock_apk and sha(stock_apk)==d['stock_apk_sha256'],'exact user stock APK/DEX')
    print('PASS existing native compiler-only ABI',flush=True)
if __name__=='__main__':verify(*sys.argv[1:])
