"""Current dev114 MyPage layout/web UI proof-only successor, retained DEX."""
import hashlib,importlib.util,inspect,json,re,sys,types
from pathlib import Path
from glyph_proof import proof as glyph
def need(ok,msg):
    if not ok:raise ValueError(msg)
def sha(s):return hashlib.sha256(s.encode()).hexdigest()
def digest(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def load_prior(root):
    p=Path(root)/'porting/revisions/v2.7.3-dev.111/tests/verify_phase5_ui.py'
    z=importlib.util.spec_from_file_location('ui111_b5',p);m=importlib.util.module_from_spec(z);z.loader.exec_module(m);return m
def cut_effects(v,a,b,ca,cb,starts):
    total=caught=0
    for start in starts:
        # Compare complete symbolic tree; iterate full path/continuation
        # including all catch-protected operations from each cutpoint.
        x=v.paths(a,25,cuts=ca,start=start);y=v.paths(b,25,cuts=cb,start=start)
        need(x==y,'prefix/loop induction effects')
        def complete(body,cuts,prefix=()):
            try:v.trace(body,prefix,max_branches=25,cuts=cuts,start=start)
            except v.NeedChoice:
                need(len(prefix)<25,'complete induction branch inventory')
                complete(body,cuts,prefix+(False,));complete(body,cuts,prefix+(True,))
        complete(a,ca);complete(b,cb)
        total+=len(x);seen=set()
        for choices,events in x.items():
            for i,(event,handlers) in enumerate(events):
                if not handlers:continue
                need(len(handlers)==1,'single reviewed number formatting catch')
                before=choices[:sum(e[0][0]=='branch' for e in events[:i])]
                if (before,i) in seen:continue
                seen.add((before,i))
                need(v.trace(a,before,throw_at=i,cuts=ca,start=start)==v.trace(b,before,throw_at=i,cuts=cb,start=start),'caught loop continuation')
                caught+=1
    return total,caught
def icon_face(v,cc,a,b):
    x,y=cc.norm(v,a),cc.norm(v,b)
    # The only divergence is the two-condition motion choice. The preceding
    # constructor consumes original color/kind as-is; the suffix consumes only
    # glyph and unchanged c/b. Check prefix and suffix complete raw op stream.
    ia=x.index('invoke-direct {p2, p0, p3, p4}, Le/e/a/MyPageWebChrome300;-><init>(Landroid/content/Context;II)V')
    ib=y.index(x[ia]);need(x[:ia+1]==y[:ib+1],'exact icon-face prefix')
    suffix='invoke-virtual {p1, p2}, Landroid/widget/Button;->setForeground(Landroid/graphics/drawable/Drawable;)V'
    xa,ya=x.index(suffix),y.index(suffix);need(x[xa:]==y[ya:],'exact icon-face suffix')
    def choice(rows):
        labels={l:i for i,l in enumerate(rows) if l.startswith(':')};out={}
        for color in [0,1,2,-1,-2147483648,2147483647]:
            regs={'p3':color};events=[];pc=0;steps=0
            while pc<len(rows):
                l=rows[pc];pc+=1;steps+=1;need(steps<30,'acyclic branch')
                if l.startswith(':'):continue
                p=l.replace(',','').split();op=p[0]
                if op=='const/4':regs[p[1]]=int(p[2],0)
                elif op in ('if-eqz','if-nez'):
                    if (regs[p[1]]==0)==(op=='if-eqz'):pc=labels[p[2]]
                elif op=='if-ne':
                    if regs[p[1]]!=regs[p[2]]:pc=labels[p[3]]
                elif op=='goto':pc=labels[p[1]]
                elif op=='sget':
                    need(p[2] in ('Le/e/a/IconMotion265;->PREVIOUS:I','Le/e/a/IconMotion265;->CLOSE_ICON:I'),'only motion constants');regs[p[1]]=p[2];events.append(('read',p[2]))
                elif op=='invoke-static':
                    m=re.fullmatch(r'invoke-static \{p1, p2, ([vp]\d+)\}, Le/e/a/IconMotion265;->wrap\(Landroid/view/View;Landroid/graphics/drawable/Drawable;I\)Landroid/graphics/drawable/Drawable;',l);need(m,'exact wrap args');events.append(('wrap',regs[m[1]]))
                elif l=='move-result-object p2':events.append(('glyph-return',))
                else:raise ValueError('unknown icon choice '+l)
            out[color]=events
        need(out[2]==out[-1]==out[-2147483648]==out[2147483647]==[],'all non-0/1 color domain retains glyph')
        return out
    need(choice(x[ia+1:xa])==choice(y[ib+1:ya]),'complete finite motion choice partition')
    return 6,0
def mix(v,cc,a,b):
    x=cc.norm(v,a);y=cc.norm(v,b)
    need(y.count('or-int/2addr p0, v1')==1 and y.count('return p0')==1,'terminal commutative OR only')
    idx=y.index('or-int/2addr p0, v1')
    need(y[idx-1]=='const/high16 p0, -0x1000000' and y[idx+1]=='return p0','terminal exact integer operand anchor')
    y[idx:idx+2]=['or-int/2addr v1, p0','return v1']
    need(x==y,'all loop operations and branches exact')
    return 0,0
def action(v,cc,a,b):
    # Extend pinned interpreter solely for identical typed int[1] state arrays.
    # Source engine's existing sealed one-reference-array rule gets a separate
    # typed [I alternative, preserving allocations, writes and catch effects.
    fn=inspect.getsource(cc.engine)
    anchor='    s=path.read_text()'
    need(fn.count(anchor)==1,'pinned engine transformation anchor')
    fn=fn.replace(anchor,anchor+'\n    s=s.replace(\'\\\\[Ljava/lang/(?:Object|String|Class);\',\'(?:(?:\\\\[Ljava/lang/(?:Object|String|Class);)|(?:\\\\[I))\',1)\n    s=s.replace("(\'[Ljava/lang/Class;\',1)}","(\'[Ljava/lang/Class;\',1),(\'[I\',1)}",1)\n    s=s.replace("(\'array-write\',\'aput-object\',v,ix,item)","(\'array-write\',\'aput\' if typ==\'[I\' else \'aput-object\',v,ix,item)",1)')
    env=dict(cc.__dict__);exec(fn,env);q=env['engine'](Path(cc.__file__).resolve().parents[2]/'v2.7.3-dev.109/tests/proof_engine.py')
    # Both actual [I initializers and terminal state array widths exactly hold.
    for s in (a,b):
        need(len(re.findall(r'(?m)^    filled-new-array \{[^}]+\}, \[I$',s))==1 and len(re.findall(r'(?m)^    new-array [^\n]+, \[I$',s))==1,'reviewed exact integer array scope')
    def norm(x):
        if isinstance(x,tuple):
            y=tuple(norm(z) for z in x)
            if len(y)==3 and y[0]=='or-int':return (y[0],*sorted(y[1:],key=repr))
            return y
        if isinstance(x,list):return [norm(z) for z in x]
        if isinstance(x,dict):return {k:norm(z) for k,z in x.items()}
        return x
    def paths(body,prefix=(),throw_at=None):
        z={}
        def visit(p):
            try:z[p]=q.trace(body,p,throw_at=throw_at,max_branches=22)
            except q.NeedChoice:
                need(len(p)<22,'all normal/caught paths');visit(p+(False,));visit(p+(True,))
        visit(prefix);return z
    aa,bb=paths(a),paths(b);need(norm(aa)==norm(bb),'complete action normal path and catch sets')
    # Each catch type handled independently; full handlers in the normal
    # events compared above preserve exact ordered exception classification.
    caught=0
    for typ in ('Ljava/lang/RuntimeException;','Ljava/lang/LinkageError;'):
        sub=lambda s:'\n'.join(l for l in s.splitlines() if not l.strip().startswith('.catch ') or l.strip().startswith('.catch '+typ+' '))
        x,y=sub(a),sub(b);xp,yp=paths(x),paths(y);need(norm(xp)==norm(yp),'isolated catch scope')
        seen=set()
        for p,es in xp.items():
            for i,(ev,hs) in enumerate(es):
                if not hs:continue
                need(hs==(typ,),'single typed catch')
                pre=p[:sum(event[0][0]=='branch' for event in es[:i])]
                if (pre,i) in seen:continue
                seen.add((pre,i));xr,yr=paths(x,pre,i),paths(y,pre,i);need(norm(xr)==norm(yr),'all caught UI fallback paths');caught+=len(xr)
    return len(aa),caught
def prove(u,n,k,a,b):
    v=u.v;cc=u.cc
    need(a.splitlines()[0]==b.splitlines()[0],'method ABI')
    if cc.norm(v,a)==cc.norm(v,b):return 'exact',0,0
    aa,bb=[cc.as_static(z,'Le/e/a/'+n+';') for z in (a,b)]
    if n.endswith('$Glyph') and k=='build()V':p,e=glyph(a,b);return 'shape-switch',p,e
    if n.endswith('$Row') and k=='onMeasure(II)V':
        cs={':goto_5f':('layout',['p0','p1','p2','v0','v1','v2','v6'],{'v5':0}),':goto_65':('fit',['p0','p1','p2','v0','v1','v5'])}
        p,e=cut_effects(v,aa,bb,cs,cs,(None,'layout','fit'));return 'row-loop',p,e
    if n=='MyPageLayout298' and k.startswith('fitLabel('):
        ca={':goto_b7':('iter',['v0','v1','v5','v6','v8','v9','v10','v13','v14','v15','v17','v2'],{'v3':0,'v4':1,'v11':3,'v12':4,'v16':2})}
        cb={':goto_b6':('iter',['v0','v1','v5','v6','v8','v9','v10','v13','v14','v15','v7','v2'],{'v3':0,'v4':1,'v11':3,'v12':4,'v16':2,'p0':1096810496})}
        p,e=cut_effects(v,a,b,ca,cb,(None,'iter'));return 'fit-loop',p,e
    if n=='MyPageLayout298' and k.startswith('number('):
        ca={':goto_18':('iter',['p0','v0','v1'])};cb={':goto_17':('iter',['p0','v0','v1'])}
        p,e=cut_effects(v,a,b,ca,cb,(None,'iter'));return 'number-loop',p,e
    if n=='MyPageLayout298' and k.startswith('validId('):
        cs={':goto_1a':('iter',['p0','v1'],{'v0':0,'v2':48})}
        p,e=cut_effects(v,a,b,cs,cs,(None,'iter'));return 'valid-id-loop',p,e
    if n=='MyPageWebChrome300' and k.startswith('mix('):p,e=mix(v,cc,a,b);return 'mix-terminal',p,e
    if n=='MyPageWebChrome300' and k.startswith('iconFace('):p,e=icon_face(v,cc,a,b);return 'motion-choice',p,e
    if n=='MyPageWebChrome300' and k.startswith('action('):p,e=action(v,cc,a,b);return 'action-catches',p,e
    p,e=u.complete_effects(aa,bb);return 'effects',p,e
def verify(root,generated,actual,manifest,group_id):
    u=load_prior(root);v=u.v;A=Path(actual);G=Path(generated);d=json.loads(Path(manifest).read_text());group=next(g for g in d['groups'] if g['id']==group_id)
    need({p.name:digest(p) for p in G.glob('*.smali')}==group['generated'],'exact real D8 generated definitions')
    for n,row in group['owners'].items():
        p=A/(n+'.smali');q=G/(n+'.smali');x,y=p.read_text(),q.read_text()
        need(digest(p)==row['actual_sha256'] and digest(q)==row['generated_sha256'],'actual/candidate source definition pins')
        a,b=v.methods(x),v.methods(y);need(len(a)==row['actual_count'] and set(row['methods'])<=set(a)&set(b),'reviewed member inventory')
        if row['complete']:
            h=lambda s:[l for l in v.nd(v.M.sub('',s)) if not l.startswith('.source ')]
            need(h(x)==h(y) and set(a)==set(b)==set(row['methods']),'complete field/method/annotation ABI')
        for k,z in row['methods'].items():
            aa,bb=a[k],b[k];need(sha(aa)==z['actual_sha256'] and sha(bb)==z['generated_sha256'],'exact method input pins')
            mode,p,e=prove(u,n,k,aa,bb);need(mode==z['mode'] and [p,e]==z['paths'],'reviewed effect proof')
    print('PASS actual successor',group_id,flush=True)
if __name__=='__main__':verify(*sys.argv[1:])
