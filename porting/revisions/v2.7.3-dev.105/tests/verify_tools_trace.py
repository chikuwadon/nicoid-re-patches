"""Fail-closed symbolic equivalence for PlaylistCatalogD2.Tools.

Only register allocation/debug and redundant own plain field reads are
permitted. Invoke order, receiver/argument expressions, writes, returns and
branch constraints must agree. A field is cacheable only when read from the
nonnull 'this' object and listed in the identical, nonvolatile class ABI.
Every call invalidates all mutable field values (even Math/View helpers).
Known repeated conditions are evaluated, not branched again. The constructor
contains a fixed array loop and must be exactly identical except source lines.
No unknown instruction or control flow is accepted.
"""
import re
from pathlib import Path

TYPE='Le/e/a/PlaylistCatalogD2$Tools;'
SIGS={'button(Landroid/view/View;I)V','cell(Landroid/view/View;III)V',
      'fit(Landroid/view/View;I)V','ht(Landroid/view/View;)I',
      'loose(Landroid/view/View;I)I','onLayout(ZIIII)V','onMeasure(II)V'}
CTOR='<init>(Landroid/content/Context;Landroid/view/View;Landroid/view/View;Landroid/view/View;Landroid/view/View;Landroid/view/View;)V'
METHOD=re.compile(r'(?ms)^\.method [^\n]+\n.*?^\.end method$')
REG=r'[vp]\d+'
def need(x,m):
    if not x: raise ValueError(m)
def nd(s):
    return [l.strip() for l in s.splitlines() if l.strip() and not re.fullmatch(r'\s*\.line \d+',l)]
def methods(s):
    out={}
    for m in METHOD.findall(s):
        sig=m.splitlines()[0].rsplit(' ',1)[1]
        need(sig not in out,'duplicate method');out[sig]=m
    return out

def symbolic(body, fields):
    code=[];labels={}
    head,*lines,end=nd(body)
    need(head.startswith('.method ') and end=='.end method','method body format')
    need(lines[0].startswith('.registers '),'register format')
    for line in lines[1:]:
        if line.startswith(':'):
            need(line not in labels,'duplicate label');labels[line]=len(code)
        else:
            need(not line.startswith(('.', '#')),'unexpected metadata '+line)
            code.append(line.split('    #',1)[0])
    args=head.split('(',1)[1].split(')',1)[0]
    desc=re.findall(r'\[*L[^;]+;|\[+[ZBSCIJFD]|[ZBSCIJFD]',args)
    need(''.join(desc)==args and all(x not in ('J','D') for x in desc),'argument descriptor')
    this=('param',0);state={f'p{i}':('param',i) for i in range(len(desc)+1)}
    stack=[(0,state,{}, {}, (), frozenset(),None)]
    out=set()
    while stack:
        pc,reg,mem,conditions,events,visited,pending=stack.pop()
        need(pc<len(code) and pc not in visited and len(visited)<256,'cycle/fallthrough')
        reg=dict(reg);mem=dict(mem);conditions=dict(conditions);events=list(events)
        visited=visited|{pc}
        line=code[pc]; op,_,arg=line.partition(' '); p=arg.split(', ');nxt=pc+1
        def get(r):need(r in reg,'uninitialized register '+line);return reg[r]
        def put(r,v):reg[r]=v
        def ev(*xs):events.append(tuple(xs))
        def push(q,conds,pending_=None):
            stack.append((q,dict(reg),dict(mem),conds,tuple(events),visited,pending_))
        def condition(k,t,a,b):
            # Canonical condition and path constraints; repeat reads share a value
            # only until a call or write. Contradictory paths are unreachable.
            if k in conditions:
                push(a if conditions[k]==t else b,dict(conditions));return
            for val,dest in ((t,a),(not t,b)):
                cs=dict(conditions);cs[k]=val;push(dest,cs)
        if op=='move-result':
            need(pending is not None,'orphan move-result');put(arg,pending);pending=None
        else:
            pending=None
            if op.startswith('invoke-'):
                m=re.fullmatch(r'\{([^{}]*)\}, (L[^ ]+;->[^ ]+)',arg);need(m and '/range' not in op,'bad invoke')
                regs,target=m.groups();actual=tuple(get(r) for r in regs.split(', ') if r)
                ev('call',op,target,actual)
                mem.clear()  # No reads forwarded across any call.
                if not target.endswith(')V'):
                    need(target.endswith(')I') or target.endswith(')Z'),'unexpected invocation result '+target)
                    pending=('invoke',len(events)-1)
            elif op in ('iget','iget-object','iget-boolean'):
                dst,obj,field=p
                need(get(obj)==this and field in fields,'unapproved read '+line)
                need(op==fields[field][0],'read type mismatch')
                if field not in mem:
                    ev('read',field)
                    mem[field]=('read',len(events)-1,field)
                put(dst,mem[field])
            elif op in ('iput','iput-object','iput-boolean'):
                src,obj,field=p
                need(get(obj)==this and field in fields and not fields[field][1],'unapproved write '+line)
                need(op==fields[field][0].replace('iget','iput'),'write type mismatch')
                ev('write',field,get(src));mem[field]=get(src)
            elif op in ('const/4','const/16','const/high16','const'):
                put(p[0],('int',int(p[1],0)))
            elif op=='move':put(p[0],get(p[1]))
            elif op in ('add-int/2addr','sub-int/2addr'):
                put(p[0],(op.split('/')[0],get(p[0]),get(p[1])))
            elif op in ('sub-int','add-int'):
                put(p[0],(op,get(p[1]),get(p[2])))
            elif op in ('add-int/lit8','div-int/lit8'):
                put(p[0],(op.split('/')[0],get(p[1]),('int',int(p[2],0))))
            elif op in ('if-eq','if-ne','if-eqz','if-nez'):
                if op.endswith('z'): a,b,lab=get(p[0]),('int',0),p[1]
                else: a,b,lab=get(p[0]),get(p[1]),p[2]
                need(lab in labels,'bad label')
                equal=op in ('if-eq','if-eqz')
                if (a==b) or (a[0]==b[0]=='int'):
                    push(labels[lab] if (a==b)==equal else nxt,dict(conditions));continue
                k=('equal',)+tuple(sorted((a,b),key=repr))
                condition(k,equal,labels[lab],nxt);continue
            elif op=='goto':
                need(arg in labels,'bad goto');nxt=labels[arg]
            elif op in ('return','return-void'):
                ev('return',op,get(arg) if arg else None)
                out.add((frozenset(conditions.items()),tuple(events)));continue
            else:raise ValueError('unknown instruction '+line)
        push(nxt,dict(conditions),pending)
        need(len(out)<4096 and len(stack)<4096,'path limit')
    need(out,'no returns')
    return out

def verify(generated,accepted,typ=TYPE):
    need(typ==TYPE,'wrong scoped type')
    g=Path(generated).read_text();a=Path(accepted).read_text()
    need(g.splitlines()[0]==a.splitlines()[0]=='.class final '+TYPE,'class identity')
    gm,am=methods(g),methods(a)
    need(gm.keys()==am.keys()==SIGS|{CTOR},'method ABI set')
    need(nd(METHOD.sub('',g))==nd(METHOD.sub('',a)),'field/class metadata changed')
    fields={}
    for l in a.splitlines():
        if not l.startswith('.field '):continue
        words=l.removeprefix('.field ').split();name,desc=words[-1].split(':')
        need(words[:-1] in ([],['final']),'non-plain field')
        fields[TYPE+'->'+name+':'+desc]=('iget-object' if desc.startswith('L') else 'iget-boolean' if desc=='Z' else 'iget','final' in words)
    need(len(fields)==12,'field set mismatch')
    need(nd(gm[CTOR])==nd(am[CTOR]),'constructor not identical')
    counts={}
    for sig in sorted(SIGS):
        need(gm[sig].splitlines()[0]==am[sig].splitlines()[0],'method access drift')
        x,y=symbolic(gm[sig],fields),symbolic(am[sig],fields)
        if x!=y:
            for tag,delta in [('new-only',x-y),('old-only',y-x)]:
                if delta: print(tag,repr(next(iter(delta))))
            raise ValueError('observable trace mismatch '+sig+f' {len(x)}/{len(y)}')
        counts[sig]=len(x)
    print('PASS Tools ctor exact; 7 symbolic methods all paths',counts,'total',sum(counts.values()))
    return counts

if __name__=='__main__':
    import sys
    verify(*sys.argv[1:])
