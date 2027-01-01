"""Independent proof of the narrowly reviewed BookmarkUi268 bindRow register rewrite.

Inputs: the D8-generated Cell definition AFTER reviewed synthetic owner alias
normalization (but BEFORE register normalization), and the exact accepted
Cell definition.  No device/framework simulation; compare every local
conditional path and conservative live-in of the unchanged suffix.  The
fixed generated and accepted pins prevent this from authorizing a new rewrite.
"""
from pathlib import Path
from hashlib import sha256
from itertools import product
import argparse
import re

OWNER='Le/e/a/BookmarkUi268$Pane$Cell;'
GEN='3fb4e9cc34d940a040ea0a01f836f914cab326c78f811a4bba711117a897c822'
PARENT='f897418efb8abc571030f7e7935a9005edca6241b471d548acce70498d44d203'
BEFORE='0e09cfe806710e5ee37b04c60baf2875bd09866bf22775719ba591b4d0ba27f1'
AFTER='9708647f254bdea6afb1aa7e31229cd51af0be15436be265e2a8b09a0c52dad5'
METHOD=re.compile(r'(?ms)^\.method [^\n]+\n.*?^\.end method')
START='    if-eqz v3, :cond_1ad\n'
END='    iget-object v1, p0, '+OWNER+'->overflow:Landroid/widget/Button;'
REG=r'(?:v|p)\d+'
LABEL=r':\w+'

def need(ok, message):
    if not ok: raise AssertionError(message)

def digest(s):return sha256(s.encode()).hexdigest()
def region(s):
    methods=[m for m in METHOD.findall(s) if ' bindRow(' in m.splitlines()[0]]
    need(len(methods)==1,'unexpected bindRow inventory')
    m=methods[0];need(m.count(START)==1,'start anchor drift')
    i=m.index(START);j=m.index(END,i)
    return m[i:j],m[j:]

def parse(raw, suffix=False):
    out=[]
    for line in raw.splitlines():
        line=line.strip()
        if not line or line.startswith('#'):continue
        if suffix and line=='.end method':continue
        if re.fullmatch(LABEL,line):
            out.append(('label',line));continue
        def match(pattern):return re.fullmatch(pattern,line)
        if (m:=match(fr'(if-eqz|if-nez) ({REG}), ({LABEL})')):
            out.append(m.groups());continue
        if (m:=match(fr'(goto(?:/16|/32)?) ({LABEL})')):
            out.append(m.groups());continue
        if (m:=match(fr'iget-object ({REG}), ({REG}), (L[^;]+;->.+)')):
            out.append(('iget',*m.groups()));continue
        if (m:=match(fr'sget ({REG}), (L[^;]+;->.+)')):
            out.append(('sget',*m.groups()));continue
        if (m:=match(fr'const-string ({REG}), (".*")')):
            out.append(('const',*m.groups()));continue
        if (m:=match(r'(invoke-static|invoke-virtual|invoke-direct) \{(.*)\}, (L[^;]+;->.+)')):
            registers=tuple(r.strip() for r in m[2].split(',') if r.strip())
            need(all(re.fullmatch(REG,r) for r in registers),'unexpected invoke register')
            out.append(('invoke',m[1],registers,m[3]));continue
        if (m:=match(fr'move-result-object ({REG})')):
            out.append(('result',m[1]));continue
        if suffix and (m:=match(fr'new-instance ({REG}), (L[^;]+;)')):
            out.append(('new',*m.groups()));continue
        if suffix and line=='return-void':
            out.append(('return',));continue
        # The suffix includes the distinct, unreachable non-group row arm.
        # Preserve it as a marker; reaching any unsupported opcode is fatal.
        if suffix:
            out.append(('unreviewed',line));continue
        raise AssertionError('unexpected scoped opcode: '+line)
    return out

def labels(code):
    d={i[1]:n for n,i in enumerate(code) if i[0]=='label'}
    need(len(d)==sum(i[0]=='label' for i in code),'duplicate label')
    return d

def trace(raw, bits):
    code=parse(raw);where=labels(code);v1,v3,v5=bits
    vals={**{f'v{i}':f'INPUT_v{i}' for i in range(10)},
          'p0':'P0','p1':'P1','v1':v1,'v3':v3,'v5':v5}
    pc=0;calls=[];last=None;steps=0
    while pc<len(code):
        ins=code[pc];pc+=1;steps+=1;need(steps<200,'unexpected local loop');op=ins[0]
        if op=='label':continue
        if op in {'if-eqz','if-nez'}:
            _,r,dst=ins;need(vals[r] in (0,1),'nonboolean branch drift')
            if (vals[r]==0)==(op=='if-eqz'):pc=where[dst]
        elif op.startswith('goto'):pc=where[ins[1]]
        elif op=='iget':
            _,dst,src,field=ins;vals[dst]=('field',vals[src],field)
        elif op=='sget':_,dst,field=ins;vals[dst]=('staticfield',field)
        elif op=='const':_,dst,literal=ins;vals[dst]=('str',literal)
        elif op=='invoke':
            _,kind,regs,target=ins;last=(kind,target,tuple(vals[r] for r in regs));calls.append(last)
        elif op=='result':
            need(last is not None,'orphan invoke result');vals[ins[1]]=('return',last)
        else:raise AssertionError(ins)
    return calls,{r:vals[r] for r in ('v0','p0','p1')}

def live_in(raw):
    code=parse(raw,True);where=labels(code);todo=[(0,frozenset())];seen=set();live=set()
    while todo:
        pc,defined=todo.pop()
        if (pc,defined) in seen or pc>=len(code):continue
        seen.add((pc,defined));need(len(seen)<1000,'suffix CFG drift')
        ins=code[pc];op=ins[0];read=set();write=set()
        if op=='label':pass
        elif op=='iget':write={ins[1]};read={ins[2]}
        elif op in {'sget','const','new','result'}:write={ins[1]}
        elif op=='invoke':read=set(ins[2])
        elif op in {'if-eqz','if-nez'}:read={ins[1]}
        elif op.startswith('goto') or op=='return':pass
        else:raise AssertionError(ins)
        live.update(read-defined);defs=defined|write
        if op=='return':continue
        if op.startswith('goto'):
            todo.append((where[ins[1]],defs));continue
        if op in {'if-eqz','if-nez'}:todo.append((where[ins[2]],defs))
        todo.append((pc+1,defs))
    return live,len(seen)

def verify(generated, accepted):
    g=Path(generated).read_text();a=Path(accepted).read_text()
    need(digest(g)==GEN and digest(a)==PARENT,'unreviewed Cell definition')
    old,suffix=region(g);new,new_suffix=region(a)
    need(digest(old)==BEFORE and digest(new)==AFTER,'scoped normalization pin drift')
    need(g.count(old)==1 and g.replace(old,new,1)==a,'outside reviewed register region changed')
    need(suffix==new_suffix,'suffix drift')
    lv,n=live_in(suffix)
    need(lv=={'v0','p0','p1'},'register live-in drift '+str(lv))
    for bits in product((0,1),repeat=3):
        need(trace(old,bits)==trace(new,bits),'local branch semantics drift '+str(bits))
    print('PASS Bookmark Cell: 8 symbolic conditional paths, identical ordered calls/args, suffix CFG',n,
          'states, preserved live-in v0/p0/p1; full exact pins')

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('generated',type=Path);p.add_argument('accepted',type=Path)
    a=p.parse_args();verify(a.generated,a.accepted)
