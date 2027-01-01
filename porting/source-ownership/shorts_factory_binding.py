"""Small, fail-closed classfile adapter proof; never emits a runtime factory.

A Java-compiled lambda forwarding to one already existing runtime method
can bind that method directly in the LambdaMetafactory bootstrap handle.
This retains the compiler's typed captures/SAM descriptor and gives D8
the real runtime target to desugar; no instruction is synthesized.
"""
import re
import struct
from pathlib import Path
from owner import need

FACTORY='e/e/a/ShortsCallbackFactories'
OUTER='e/e/a/ShortsBrowser'
ALIASES={
    'cardClickTarget':(OUTER+'$Card','lambda$new$0$e-e-a-ShortsBrowser$Card'),
    'cardLongClickTarget':(OUTER+'$Card','lambda$new$1$e-e-a-ShortsBrowser$Card'),
    'cardMenuTarget':(OUTER+'$Card','lambda$new$2$e-e-a-ShortsBrowser$Card'),
    'orderRowTouchTarget':(OUTER+'$OrderRow','lambda$new$0$e-e-a-ShortsBrowser$OrderRow'),
}
# Reviewed source-level roles, not compiler-generated synthetic numbers.
ROLES={
    'attachButton':'lambda$attach$4','attachMenu':'lambda$attach$3','savedRank':'lambda$applyOrder$11',
    'viewsSortKey':'lambda$static$0','likesSortKey':'lambda$static$1','postedSortKey':'lambda$static$2',
    'randomSortKey':'lambda$sort$10','homeRank':'lambda$render$5',
    'reorderDrag':'lambda$showOrder$6','reorderOptions':'lambda$showOrder$8',
    'saveOrder':'lambda$showOrder$9','orderChoice':'lambda$showOrder$7',
    'clickCard':'cardClickTarget','longClickCard':'cardLongClickTarget','cardMenu':'cardMenuTarget',
    'touchOrderRow':'orderRowTouchTarget',
}

def u2(x):return struct.pack('>H',x)
def g2(b,o):return struct.unpack_from('>H',b,o)[0]
def g4(b,o):return struct.unpack_from('>I',b,o)[0]
def types(proto):
    need(proto.startswith('(') and ')' in proto,'invalid method prototype')
    param,result=proto[1:].split(')',1)
    token=r'\[*(?:[BCDFIJSZ]|L[^;]+;)'
    args=re.findall(token,param)
    need(''.join(args)==param and (result=='V' or re.fullmatch(token,result)),'invalid method descriptor')
    return args,result

def loads(args):
    # Verify straight-line loads in parameter (incl wide value) order.
    out=bytearray(); slot=0
    for kind in args:
        base,short=('aload' if kind[0] in 'L[' else ('lload' if kind=='J' else 'iload')),0
        need(kind[0] in 'L[' or kind in 'BCIJSZ','unsupported callback JVM parameter')
        op,short={'aload':(0x19,0x2a),'lload':(0x16,0x1e),'iload':(0x15,0x1a)}[base]
        out.extend([short+slot] if slot<4 else [op,slot])
        slot+=2 if kind=='J' else 1
    return bytes(out),slot

def ret(kind):
    need(kind[0] in 'L[' or kind in 'BCIJSZV','unsupported callback JVM return')
    return 0xb0 if kind[0] in 'L[' else 0xb1 if kind=='V' else 0xad if kind=='J' else 0xac

class ClassFile:
    def __init__(self,data,*,factory=FACTORY):
        self.b=data;need(data[:8]==bytes.fromhex('cafebabe00000034'),'not expected Java 8 classfile')
        self.cp=[None]; p=10
        for i in range(1,g2(data,8)):
            if i<len(self.cp):continue
            tag=data[p];start=p;p+=1
            size=2+g2(data,p) if tag==1 else {7:2,8:2,9:4,10:4,11:4,12:4,15:3,16:2,18:4,3:4,4:4,5:8,6:8}.get(tag)
            need(size is not None,'unsupported classfile constant')
            self.cp.append((tag,data[p:p+size],start));p+=size
            if tag in (5,6):self.cp.append(None)
        self.end=p;self.appended=[]
        self.tail=data[p:];need(self.cls(g2(data,p+2))==factory,'unexpected proof class')
        p+=6; n=g2(data,p);p+=2+2*n
        fields,p=self.members(p);need(not fields,'unexpected state in compiler-only factory')
        self.methods,p=self.members(p)
        self.attrs,p=self.attributes(p);need(p==len(data),'trailing classfile data')
    def item(self,i,tag=None):
        c=self.cp[i];need(c and (tag is None or c[0]==tag),'constant kind mismatch');return c[1]
    def utf(self,i):return self.item(i,1)[2:].decode('utf-8')
    def cls(self,i):return self.utf(g2(self.item(i,7),0))
    def nat(self,i):v=self.item(i,12);return (self.utf(g2(v,0)),self.utf(g2(v,2)))
    def method(self,i):v=self.item(i,10);return (self.cls(g2(v,0)),*self.nat(g2(v,2)))
    def attrsread(self,p,count):
        d={}
        for _ in range(count):
            name=self.utf(g2(self.b,p));n=g4(self.b,p+2);p+=6
            need(name not in d,'duplicate classfile attribute');d[name]=self.b[p:p+n];p+=n
        return d,p
    def attributes(self,p):return self.attrsread(p+2,g2(self.b,p))
    def members(self,p):
        n=g2(self.b,p);p+=2;d={}
        for _ in range(n):
            flags=g2(self.b,p);name=self.utf(g2(self.b,p+2));desc=self.utf(g2(self.b,p+4));attrs,p=self.attributes(p+6)
            need((name,desc) not in d,'duplicate member');d[name,desc]=(flags,attrs)
        return d,p
    def code(self,name,proto,*,flags):
        f,a=self.methods[name,proto];need(f==flags,'unexpected compiler method access '+name)
        raw=a['Code'];n=g4(raw,4);need(g2(raw,8+n)==0,'unexpected exception handler in '+name)
        return raw[8:8+n],g2(raw,2)
    def intern(self,tag,value):
        i=next((i for i,c in enumerate(self.cp) if c and c[:2]==(tag,value)),None)
        if i is not None:return i
        i=len(self.cp);self.cp.append((tag,value,None));self.appended.append(bytes([tag])+value);return i
    def intern_utf(self,s):
        v=s.encode('utf-8');return self.intern(1,u2(len(v))+v)
    def intern_method(self,owner,name,proto):
        cls=self.intern(7,u2(self.intern_utf(owner)))
        nat=self.intern(12,u2(self.intern_utf(name))+u2(self.intern_utf(proto)))
        return self.intern(10,u2(cls)+u2(nat))
    def bound(self,updates):
        cp=bytearray(self.b[10:self.end])
        for index,(kind,ref) in updates.items():
            tag,value,pos=self.cp[index];need(tag==15 and pos is not None,'invalid bootstrap update')
            cp[pos-10+1:pos-10+4]=bytes([kind])+u2(ref)
        return self.b[:8]+u2(len(self.cp))+cp+b''.join(self.appended)+self.tail

def bind(data,*,factory=FACTORY,roles=ROLES,aliases=ALIASES,static_owners=None):
    c=ClassFile(data,factory=factory)
    bs=c.attrs['BootstrapMethods'];n=g2(bs,0);need(n==len(roles),'bootstrap inventory mismatch')
    bindings=[];p=2
    for _ in range(n):
        ref=g2(bs,p);count=g2(bs,p+2);p+=4
        h=c.item(ref,15);need(h[0]==6 and c.method(g2(h,1))==(
            'java/lang/invoke/LambdaMetafactory','metafactory',
            '(Ljava/lang/invoke/MethodHandles$Lookup;Ljava/lang/String;Ljava/lang/invoke/MethodType;'
            'Ljava/lang/invoke/MethodType;Ljava/lang/invoke/MethodHandle;Ljava/lang/invoke/MethodType;)Ljava/lang/invoke/CallSite;'
        ) and count==3,'unexpected JVM lambda bootstrap')
        sam,impl,inst=(g2(bs,p+i*2) for i in range(count));p+=2*count
        h=c.item(impl,15);need(h[0]==6,'not a static lambda forwarding body')
        target=c.method(g2(h,1));need(target[0]==factory,'unexpected lambda body owner')
        bindings.append((impl,target,c.utf(g2(c.item(sam,16),0)),c.utf(g2(c.item(inst,16),0))))
    need(p==len(bs),'trailing bootstrap data')
    seen=set();updates={};evidence={}
    for role,alias in roles.items():
        choices=[(p,f) for (name,p),f in c.methods.items() if name==role];need(len(choices)==1,'missing source factory '+role)
        proto=choices[0][0];args,samtype=types(proto);prefix,slots=loads(args)
        code,locals=c.code(role,proto,flags=8)
        need(locals==slots and len(code)==len(prefix)+6 and code.startswith(prefix+b'\xba') and code[-3:]==b'\x00\x00\xb0',
             'factory is not a capture-only invokedynamic '+role)
        bi,nt=struct.unpack('>HH',c.item(g2(code,len(prefix)+1),18)); sam,samproto=c.nat(nt)
        need(samproto==proto and bi not in seen,'factory bootstrap collision/prototype mismatch '+role)
        seen.add(bi);handle,(_,wrapper,wrapped_proto),erased,inst=bindings[bi]
        samargs,retkind=types(inst);wargs,wret=types(wrapped_proto);need(wargs==args+samargs and wret==retkind,'typed lambda capture mismatch '+role)
        body,locals=c.code(wrapper,wrapped_proto,flags=0x100a)
        prefix,slots=loads(wargs)
        need(locals==slots and len(body)==len(prefix)+4 and body.startswith(prefix+b'\xb8') and body[-1]==ret(wret),
             'lambda body is not direct ordered forwarding '+role)
        ref=g2(body,len(prefix)+1);owner,name,target_proto=c.method(ref)
        need(name==alias and target_proto==wrapped_proto,'wrong source lambda delegation '+role)
        kind=6
        if alias in aliases:
            need(owner==factory,'virtual bridge owner mismatch')
            real_owner,real_name=aliases[alias]
            need(args[0]=='L'+real_owner+';','virtual bridge receiver mismatch '+role)
            target_proto='('+''.join(wargs[1:])+')'+wret;owner,name=real_owner,real_name
            ref=c.intern_method(owner,name,target_proto);kind=5
        else:need(owner==(OUTER if static_owners is None else static_owners[role]),'wrong static callback owner')
        need(handle not in updates,'duplicate lambda implementation handle')
        updates[handle]=(kind,ref)
        evidence[role]={'handle_kind':kind,'target':'L'+owner+';->'+name+target_proto,'sam':sam+erased,
                        'factory_proto':proto,'instantiated_sam':inst}
    need(seen==set(range(n)) and len(updates)==n,'incomplete lambda binding')
    return c.bound(updates),evidence
