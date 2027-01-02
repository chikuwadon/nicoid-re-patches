"""Unbounded cut-state induction for the two order-dialog callback loops.
All live arguments and loop-carried state are related at each header.
Exact prefix, one arbitrary iteration/backedge, transition and return
effects preserve the complete sequence for any feasible iteration count.
"""
import re,json
from pathlib import Path
from verify_shorts_order_identity import methods,signatures,bind,semantic_lines,need
def proof(body,cuts,side):
    lines=semantic_lines(body);sig=lines[0];p=sig.split('(',1)[1].split(')',1)[0];types=re.findall(r'\[*(?:L[^;]+;|[ZBCSIF])',p);need(''.join(types)==p and ' static ' in sig and lines[1].startswith('.registers '),'loop parameter scope')
    total=int(lines[1].split()[1]);base=total-len(types)
    def reg(r):
        need(re.fullmatch('[vp][0-9]+',r),'loop register')
        n=int(r[1:])+(base if r[0]=='p' else 0);need(0<=n<total,'loop register range');return n
    labels={};ins=[]
    for line in lines[2:-1]:
        if line.startswith(':'):need(line not in labels,'duplicate loop label');labels[line]=len(ins)
        else:need(not line.startswith('.'),'unreviewed loop metadata');ins.append(line)
    points={}
    for name,row in cuts.items():
        label,live,constants=row
        pc=labels[label[side]];state={k:tuple(map(reg,v[side] if isinstance(v[side],tuple) else (v[side],))) for k,v in live.items()};fixed={reg(k):v for k,v in constants[side].items()}
        all_regs=[r for rr in state.values() for r in rr]
        need(pc not in points and len(set(all_regs))==len(all_regs) and not set(all_regs)&set(fixed),'loop cut-state collision')
        points[pc]=(name,state,fixed)
    coverage=set();outputs={}
    def walk(pc,env,events,seen,pending=None,enter=False):
        while 0<=pc<len(ins):
            if pc in points and not enter:
                name,state,fixed=points[pc]
                need(all(all(x in env and env[x]==env[rr[0]] for x in rr) for rr in state.values()) and all(env.get(r)==v for r,v in fixed.items()),'loop live-state/alias/fixed value drift')
                return {tuple(events+[('cut',name,tuple((k,env[rr[0]]) for k,rr in state.items()))])}
            enter=False
            need(pc not in seen,'unreviewed cycle');seen.add(pc);coverage.add(pc)
            op,_,arg=ins[pc].partition(' ');pc+=1;a=arg.split(', ')
            def get(r):n=reg(r);need(n in env,'uninitialized loop register '+r+' '+op);return env[n]
            def put(r,v):env[reg(r)]=v
            def event(*v):events.append(tuple(v))
            if op.startswith('move-result'):
                need(pending is not None,'missing loop result');v,t=pending;need(op==('move-result-object' if t.startswith(('L','[')) else 'move-result'),'loop result category');put(arg,v);pending=None;continue
            pending=None
            if op.startswith('invoke-'):
                m=re.fullmatch(r'\{([^{}]*)\}, (L[^ ]+;->[^ ]+)',arg);need(m,'loop invocation')
                rr,target=m.groups()
                if op.endswith('/range'):
                    i,j=map(reg,rr.split(' .. '));vals=tuple(get('v'+str(k)) for k in range(i,j+1))
                else:vals=tuple(get(r) for r in rr.split(', ') if r)
                event('invoke',op.removesuffix('/range'),target,vals)
                t=target.rsplit(')',1)[1]
                if t!='V':pending=(('result',len(events)-1,t),t)
            elif op=='new-instance':
                dst,t=a;event('new',t);put(dst,('new',len(events)-1,t))
            elif op=='check-cast':r,t=a;event('cast',get(r),t)
            elif op.startswith('iget'):
                dst,obj,field=a;event('read',op,get(obj),field);put(dst,('read',len(events)-1,field))
            elif op.startswith('iput'):
                src,obj,field=a;event('write',op,get(obj),field,get(src))
            elif op=='array-length':
                dst,arr=a;event('array-length',get(arr));put(dst,('length',len(events)-1))
            elif op.startswith('aget'):
                dst,arr,ix=a;event('array-read',op,get(arr),get(ix));put(dst,('element',len(events)-1))
            elif op.startswith('const-string'):dst,v=a;put(dst,json.loads(v))
            elif re.fullmatch(r'const(?:/4|/16|/high16)?',op):dst,v=a;put(dst,int(v,0))
            elif op.startswith('move'):dst,src=a;put(dst,get(src))
            elif op=='add-int/lit8':dst,r,v=a;put(dst,('add-int',get(r),int(v,0)))
            elif op in ('if-eqz','if-nez','if-ge','if-lt'):
                if op.endswith('z'):pred=('zero',get(a[0]));yes=op=='if-eqz'
                else:pred=('lt',get(a[0]),get(a[1]));yes=op=='if-lt'
                result=set()
                for value in (False,True):
                    result|=walk(labels[a[-1]] if value==yes else pc,dict(env),events+[('branch',pred,value)],set(seen))
                return result
            elif op.startswith('goto'):pc=labels[arg]
            elif op=='return-void':return {tuple(events+[('return-void',)])}
            else:raise ValueError('unreviewed loop opcode '+op)
        raise ValueError('loop fell through')
    initial={reg('p'+str(i)):('arg',i,t) for i,t in enumerate(types)}
    outputs['prefix']=walk(0,initial,[],set())
    for pc,(name,state,fixed) in points.items():
        env={r:('live',k) for k,rr in state.items() for r in rr};env.update(fixed)
        outputs[name]=walk(pc,env,[],set(),enter=True)
    need(coverage==set(range(len(ins))),'uncovered loop instructions')
    return outputs
POPUP={'menu':((':goto_11',':goto_e'),{'activity':('p0','p0'),'text':('p1','p1'),'names':(('v7','p2'),'p2'),'items':('p3','p3'),'state':('p4','p4'),'rows':('p5','p5'),'list':('p6','p6'),'popup':('v8','p7'),'index':('v1','v1')},({'v0':0},{'v0':0}))}
SAVE={'current':((':goto_9',':goto_9'),{'iterator':('p0','p0'),'activity':('p1','p1'),'home':('p2','p2'),'state':('p3','p3'),'ids':('p4','p4')},({},{})),
      'saved':((':goto_23',':goto_17'),{'iterator':('p0','p5'),'activity':('p1','p1'),'home':('p2','p2'),'state':('p3','p3'),'ids':('p4','p4')},({},{}))}
def verify(generated,accepted):
    g=methods(Path(generated).read_text());a=methods(Path(accepted).read_text());pairs=signatures(g,a)
    count=0
    for k,l in pairs:
        if l.startswith('lambda$showOrder$8('):cuts=POPUP
        elif l.startswith('lambda$showOrder$9('):cuts=SAVE
        else:continue
        old,new=a[l],bind(g[k]);x,y=proof(old,cuts,0),proof(new,cuts,1)
        need(x==y,'arbitrary-loop cut-state effect drift '+l);count+=sum(map(len,x.values()))
        # A real increment/branch mutation in the generated loop must fail.
        old_op,mut=('add-int/lit8 v1, v1, 0x1','add-int/lit8 v1, v1, 0x2') if cuts is POPUP else ('if-nez v0, :cond_50','if-eqz v0, :cond_50')
        need(new.count(old_op)==1,'missing actual loop mutation anchor')
        try:need(x==proof(new.replace(old_op,mut,1),cuts,1),'changed loop invariant')
        except ValueError:pass
        else:raise ValueError('unsafe loop mutation accepted')
    need(count==9,'loop cut partition path coverage')
    print('PASS Shorts popup and save unbounded cut-state induction',count,'paths and 2 mutations')
if __name__=='__main__':
    import sys
    verify(*sys.argv[1:])
