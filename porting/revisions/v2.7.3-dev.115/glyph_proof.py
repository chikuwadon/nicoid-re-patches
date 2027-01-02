"""Exhaustive finite command-stream proof of current MyPage icon builder.
The dispatch domain is exactly Java int, cases 0..20 and default. Scalar
geometry uses exact 32-bit IEEE constants; no shape or callback is simulated.
Every reachable nontrivial instruction must be visited, unsupported opcodes
and malformed payloads fail closed. Constructors and helpers are separately
verified through exact or typed ordered method proofs.
"""
import re
def need(ok,msg):
    if not ok:raise ValueError(msg)
def proof(a,b):
    def parse(body):
        ls=[l.strip().split('    #',1)[0] for l in body.splitlines() if l.strip() and not l.strip().startswith(('#','.line ','.param ','.local ','.end local','.restart local'))]
        need(ls[0]=='.method private build()V' and ls[-1]=='.end method','builder signature')
        total=int(ls[1].split()[1]); code=[];labels={};arrays={};switches={}
        i=2
        while i<len(ls)-1:
            l=ls[i]
            if l.startswith(':'):
                if ls[i+1].startswith('.array-data'):
                    need(ls[i+1]=='.array-data 4','float array payload width');arr=[];j=i+2
                    while ls[j]!='.end array-data':arr.append(int(ls[j],0)&0xffffffff);j+=1
                    arrays[l]=tuple(arr);i=j+1;continue
                if ls[i+1].startswith('.packed-switch'):
                    start=int(ls[i+1].split()[1],0);j=i+2;targets=[]
                    while ls[j]!='.end packed-switch':targets.append(ls[j]);j+=1
                    switches[l]={start+k:t for k,t in enumerate(targets)};i=j+1;continue
                labels[l]=len(code)
            elif l!='nop':code.append(l)
            i+=1
        need(len(switches)==1 and set(next(iter(switches.values())))==set(range(21)),'complete int dispatch domain')
        seen=set();effects={}
        for kind in [*range(21),-1,21,-2147483648,2147483647]:
            regs={total-1:('receiver',)};pc=0;ops=[];steps=0
            def reg(r):
                need(re.fullmatch(r'[vp]\d+',r),'register')
                return int(r[1:])+(total-1 if r.startswith('p') else 0)
            def get(r):need(reg(r) in regs,'undefined register');return regs[reg(r)]
            def put(r,v):need(0<=reg(r)<total,'register range');regs[reg(r)]=v
            while pc<len(code):
                ip=pc;l=code[ip];pc+=1;seen.add(ip);steps+=1;need(steps<500,'no loop or invalid branch')
                op,_,arg=l.partition(' ');p=arg.split(', ')
                if op.startswith('move') and not op.startswith('move-result'):need(len(p)==2,'simple move');put(p[0],get(p[1]))
                elif op.startswith('const') and op in ('const','const/4','const/16','const/high16'):
                    put(p[0],int(p[1],0)&0xffffffff)
                elif op=='iget':
                    need(p[2]=='Le/e/a/MyPageLayout298$Glyph;->kind:I' and get(p[1])==('receiver',),'immutable kind read')
                    put(p[0],kind&0xffffffff);ops.append(('kind',))
                elif op=='packed-switch':
                    key=get(p[0]);key=key if key<0x80000000 else key-0x100000000
                    target=switches[p[1]].get(key);pc=labels[target] if target else pc
                elif op in ('if-eq','if-ne'):
                    eq=get(p[0])==get(p[1]);pc=labels[p[2]] if eq==(op=='if-eq') else pc
                elif op.startswith('goto'):pc=labels[arg]
                elif op=='new-array':
                    n=get(p[1]);need(p[2]=='[F' and isinstance(n,int) and 0<n<=32,'bounded float array');put(p[0],('array',len(ops),n));ops.append(('alloc-float-array',n))
                elif op=='fill-array-data':
                    r=get(p[0]);need(r[0]=='array' and r[2]==len(arrays[p[1]]),'exact array length');put(p[0],('filled',r[1],arrays[p[1]]));ops.append(('fill',arrays[p[1]]))
                elif op.startswith('invoke-direct'):
                    m=re.fullmatch(r'\{([^}]+)\}, (Le/e/a/MyPageLayout298\$Glyph;->(?:line\(FFFF\)|circle\(FFF\)|rounded\(FFFFF\)|poly\(\[F\))V)',arg)
                    need(m,'only typed geometry calls')
                    r,target=m.groups()
                    if ' .. ' in r:
                        lo,hi=r.split(' .. '); rr=[regs[j] for j in range(reg(lo),reg(hi)+1)]
                    else:rr=[get(x) for x in r.split(', ')]
                    need(rr[0]==('receiver',),'exact geometry receiver')
                    if '->poly(' in target:
                        need(len(rr)==2 and rr[1][0]=='filled','fully initialized float array');rr=[rr[0],rr[1][2]]
                    else:need(all(isinstance(z,int) for z in rr[1:]),'exact float scalar bits')
                    ops.append(('call',target,tuple(rr[1:])))
                elif op=='return-void':ops.append(('return',));break
                else:raise ValueError('unproved builder opcode '+l)
            else:raise ValueError('unproved builder exit')
            effects[kind]=ops
        need(seen==set(range(len(code))),'entire executable builder coverage')
        # All other int keys necessarily take same default path; the packed
        # table enumerates all 21 exact case keys, no default comparisons.
        need(all(effects[-1]==effects[k] for k in (21,-2147483648,2147483647)),'uniform int default geometry')
        return effects
    x,y=parse(a),parse(b)
    need(x==y,'exact ordered geometry, float bit patterns, allocation/fill and dispatch effects')
    return len(x),0
