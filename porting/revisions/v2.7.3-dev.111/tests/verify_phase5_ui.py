"""Byte-retained current queue, playback UI and legacy UI source subsets.
Only the exact named class/method scope is accepted, never a DEX donor.
"""
import hashlib,importlib.util,re
from pathlib import Path
H=Path(__file__).resolve().parents[2]
def load(n,p):
    s=importlib.util.spec_from_file_location(n,p);m=importlib.util.module_from_spec(s);s.loader.exec_module(m);return m
cc=load('p5b1_comment_typed',H/'v2.7.3-dev.110/tests/verify_comment_sources.py')
v=cc.engine(H/'v2.7.3-dev.109/tests/proof_engine.py')
M=v.M
sha=lambda s:hashlib.sha256(s.encode()).hexdigest()
def need(ok,msg):
    if not ok:raise ValueError(msg)
def alias(s,names,lambdas):
    # Simultaneous map; no accidental cascaded collision.
    s=re.sub(r'Le/e/a/[^;]+;',lambda m:'Le/e/a/'+names.get(m[0][7:-1],m[0][7:-1])+';',s)
    for old,new in lambdas.items():
        s=s.replace('->'+old+'(','->'+new+'(')
        s=re.sub(r'(?m)^(\.method [^\n]* )'+re.escape(old)+r'\(',r'\g<1>'+new+'(',s)
    return s

def exhaustive(body,prefix=(),throw_at=None,max_branches=22):
    rows={}
    def walk(p):
        try:rows[p]=v.trace(body,p,max_branches=max_branches,throw_at=throw_at)
        except v.NeedChoice:
            need(len(p)<max_branches,'complete finite branch proof');walk(p+(False,));walk(p+(True,))
    walk(prefix);return rows

def complete_effects(a,b):
    # Unlike a normal-only path comparison, explore all continuation choices
    # after a caught exception (e.g. retry count and detach guards).
    ah,_,_,aa,_,_,ac=v.parse(a);bh,_,_,ba,_,_,bc=v.parse(b)
    need(ah==bh and aa==ba and [x[0] for x in ac]==[x[0] for x in bc],'method metadata/catch ordering')
    ap,bp=exhaustive(a),exhaustive(b);need(ap==bp,'all normal effects')
    if not ac:return len(ap),0
    # For the two distinct catches of ratioOf, independently retain each
    # original protected range and destination. Normal events above have
    # already compared the complete ordered handler sets on every operation.
    count=0
    for typ in dict.fromkeys(x[0] for x in ac):
        if len(ac)>1:
            need(len(ac)==2 and set(x[0] for x in ac)=={'Ljava/lang/ReflectiveOperationException;','Ljava/lang/RuntimeException;'},'reviewed distinct ratioOf exception table')
            sub=lambda s:'\n'.join(l for l in s.splitlines() if not l.strip().startswith('.catch ') or l.strip().startswith('.catch '+typ+' '))
            aa,bb=sub(a),sub(b);ar,br=exhaustive(aa),exhaustive(bb);need(ar==br,'individual catch protected scope')
        else:aa,bb,ar=a,b,ap
        seen=set()
        for p,e in ar.items():
            for i,(ev,hs) in enumerate(e):
                if not hs:continue
                need(hs==(typ,),'exact selected catch route')
                pre=p[:sum(x[0][0]=='branch' for x in e[:i])]
                if (i,pre) in seen:continue
                seen.add((i,pre));x,y=exhaustive(aa,pre,i),exhaustive(bb,pre,i);need(x==y,'caught effect continuation');count+=len(x)
    return len(ap),count

def cuts(a,b,old,new,old_regs,new_regs,old_fixed=None,new_fixed=None):
    ca={old:('iteration',old_regs,old_fixed or {})};cg={new:('iteration',new_regs,new_fixed or {})}
    # Complete prefix establishes corresponding live state, then arbitrary
    # corresponding live state at loop head proves each iteration/exit.
    x=v.compare(a,b,cuts_a=ca,cuts_g=cg,max_branches=20)
    y=v.compare(a,b,cuts_a=ca,cuts_g=cg,start='iteration',max_branches=20)
    return x[0]+y[0],x[1]+y[1]

def proof(owner,k,a,b,mode,whole_a,whole_b):
    need(a.splitlines()[0]==b.splitlines()[0],'selected method ABI '+owner+' '+k)
    aa,bb=cc.as_static(a,'Le/e/a/'+owner+';'),cc.as_static(b,'Le/e/a/'+owner+';')
    if mode=='exact':need(cc.norm(v,a)==cc.norm(v,b),'exact method '+owner+' '+k);return 0,0
    if mode=='effects':return complete_effects(aa,bb)
    if mode=='glass-parent-loop':return cuts(aa,bb,':goto_d',':goto_c',['p0','v0'],['p0','v0'],{'v1':0},{'v1':0})
    if mode=='glass-child-loop':return cuts(aa,bb,':goto_79',':goto_76',['p0','p1','p2','v0'],['p0','p1','p2','v1'])
    if mode=='ambient-parent-loop':return cuts(aa,bb,':goto_1',':goto_0',['p0','p1'],['p0','p1'])
    if mode=='activity-parent-loop':return cuts(aa,bb,':goto_1',':goto_1',['p0','v0'],['p0','v0'])
    if mode=='ranking-final-paint':
        need('.field private final paint:Landroid/graphics/Paint;' in whole_a and '.field private final paint:Landroid/graphics/Paint;' in whole_b,'immutable ranking paint field')
        field='Le/e/a/PlaybackPresentation$RankingButton;->paint:Landroid/graphics/Paint;'
        write='iput-object v0, p0, '+field;read='iget-object v0, p0, '+field
        need(whole_a.count('->paint:Landroid/graphics/Paint;')>=4 and len(re.findall(r'(?m)^    iput-object [^\n]*->paint:Landroid/graphics/Paint;',whole_a))==1,'sole initialized field store')
        lines=aa.splitlines();writes=[i for i,l in enumerate(lines) if l.strip()==write];reads=[i for i,l in enumerate(lines) if l.strip()==read]
        need(len(writes)==1 and len(reads)==3 and min(reads)>writes[0] and all(l.strip()!=read for l in bb.splitlines()),'exact compiler final-read elimination')
        # v0 remains the constructed paint across all three receiver calls.
        segment=[l.strip() for l in lines[writes[0]+1:] if l.strip() and not l.strip().startswith(('#','.line'))]
        need(segment[0]==read and not any(re.match(r'(?:move-result(?:-object)?|move(?:-object)?|const(?:/4)?|new-instance|sget(?:-object)?) v0\b',l) for l in segment),'paint receiver live')
        aa='\n'.join(l for l in lines if l.strip()!=read)
        return complete_effects(aa,bb)
    if mode=='ranking-integer-shift':
        # Java signed int multiply by 2/4 and shl have identical low 32 bits;
        # retain the int-to-float conversion and all subsequent float effects.
        mappings={'shl-int/lit8 v3, v0, 0x1':'mul-int/lit8 v3, v0, 0x2','shl-int/lit8 p1, v0, 0x2':'mul-int/lit8 p1, v0, 0x4'}
        for old,new in mappings.items():need(bb.count(old)==1 and new not in bb,'reviewed two shift sites');bb=bb.replace(old,new)
        return complete_effects(aa,bb)
    raise ValueError('unreviewed proof mode '+mode)

def verify_group(gen,actual,group):
    gen=Path(gen);actual=Path(actual);mapping=group['aliases'];lambdas=group.get('lambda_aliases',{})
    need(len(set(mapping.values()))==len(mapping),'injective generated adapter aliases')
    outputs={p.stem:p for p in gen.glob('*.smali')}
    need({p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in outputs.values()}==group['generated'],'D8 definition inventory and SHA')
    out={}
    for n,row in sorted(group['owners'].items()):
        p=actual/(n+'.smali');x=p.read_text();raw=outputs[row['generated']].read_text();y=alias(raw,mapping,lambdas)
        need(sha(x)==row['actual_sha256'] and sha(raw)==row['generated_sha256'],'all owner inputs pinned '+n)
        if group['raw_exact']:need(x==y,'actual queue complete raw definition after synthetic alias')
        am,gm=v.methods(x),v.methods(y)
        need(len(am)==row['actual_count'] and set(row['methods'])<=set(am)&set(gm),'exact selected method definition inventory '+n)
        if row['complete']:
            hd=lambda s:[l for l in v.nd(M.sub('',s)) if not l.startswith('.source ')]
            need(hd(x)==hd(y) and set(am)==set(gm)==set(row['methods']),'complete class and member ABI '+n)
        receipt={}
        for k,z in row['methods'].items():
            a,b=am[k],gm[k];need(sha(a)==z['actual_sha256'] and sha(b)==z['generated_sha256'],'method body pins '+n+' '+k)
            p,e=proof(n,k,a,b,z['mode'],x,y);need([p,e]==z['paths'],'all reviewed effects '+n+' '+k)
            receipt[k]=z
        out[n]=receipt
    return out
