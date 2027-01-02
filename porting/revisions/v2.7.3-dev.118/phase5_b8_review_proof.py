"""Current Review source-only proof, with legitimate ECJ debug-local profile."""
import inspect,re,json,sys
from pathlib import Path
from phase5_b8_mypage_proof import setup,need,paths
def extended(u,multiple=False):
    # The existing typed interpreter already handles wide operands and all
    # caught events. Extend one reviewed primitive conversion only.
    cc=u.cc;fn=inspect.getsource(cc.engine)
    marker="    v=types.ModuleType('comment_current_proof_engine')";need(fn.count(marker)==1,'pinned extension marker')
    a="('int-to-float','float-to-int','long-to-float','int-to-long','float-to-double')";b=a[:-1]+",'long-to-int','int-to-double')"
    fn=fn.replace(marker,"    assert s.count("+repr(a)+")==1\n    s=s.replace("+repr(a)+","+repr(b)+")\n"+marker)
    if multiple:
        anchor='    s=path.read_text()'
        old='        if throw_at==i:'
        new="        if throw_at==i or (isinstance(throw_at,tuple) and i in throw_at):"
        need(fn.count(anchor)==1,'pinned dual exception selector')
        fn=fn.replace(anchor,anchor+'\n    assert s.count('+repr(old)+')==1\n    s=s.replace('+repr(old)+','+repr(new)+')')
    env=dict(cc.__dict__);exec(fn,env)
    return env['engine'](Path(cc.__file__).resolve().parents[2]/'v2.7.3-dev.109/tests/proof_engine.py')
def fullscreen(u,b5,a,b):
    # Debug vars preserve the otherwise dead 'watch' reference through the
    # local loop. All v18 uses are pure copies; v5 is not live at the loop
    # boundary. The start-from-arbitrary-state symbolic proof below omits
    # v5/v18 and rejects any subsequent read before a real definition.
    ops=[l.strip() for l in b.splitlines() if l.strip() and not l.strip().startswith(('.','#')) and re.search(r'\bv18\b',l)]
    need(ops==['move-object/from16 v18, v5']*3+['move-object/from16 v5, v18']+['move-object/from16 v18, v5']*2,'all exact dead debug-local copies')
    for op in set(ops):b=b.replace('    '+op+'\n','')
    ca={':goto_93':('streams',['p0','v3','v7','v5','v4','v8'],{'v0':'B0','v1':'ss','v2':0,'v9':1,'v10':'height','v11':'width'})}
    cb={':goto_93':('streams',['v1','v3','v8','v6','v15','v9'],{'v0':'B0','v2':'ss','v4':0,'v10':1,'v11':'height','v12':'width'})}
    return b5.cut_effects(u.v,a,b,ca,cb,(None,'streams'))
def legacy(u,a,b):
    # Actual native branch and gesture state are kept completely unchanged.
    # Compare every normal path, exact catch classification, every individual
    # protected operation, then each nested finally cleanup/rethrow failure.
    q=extended(u,True)
    x,y=paths(q,a,{},None),paths(q,b,{},None)
    need(x==y and len(x)==534,'all legacy normal paths and ordered handlers')
    primary=secondary=0;seen=set()
    for choices,es in x.items():
        for i,(event,handlers) in enumerate(es):
            if not handlers:continue
            need(len(handlers)==1 and handlers[0] in ('Ljava/lang/Exception;','Ljava/lang/Throwable;'),'exact primary catch class')
            pre=choices[:sum(z[0][0]=='branch' for z in es[:i])]
            if (i,pre) in seen:continue
            seen.add((i,pre))
            p,r=paths(q,a,{},None,pre,i),paths(q,b,{},None,pre,i);need(p==r,'all primary caught operations');primary+=len(p)
            if handlers==('Ljava/lang/Throwable;',):
                second=set()
                for ch,events in p.items():
                    for j,(ev,hs) in enumerate(events):
                        if j<=i or not hs:continue
                        need(hs==('Ljava/lang/Exception;',),'cleanup and rethrow preserve outer catch')
                        prior=ch[:sum(z[0][0]=='branch' for z in events[:j])]
                        if (j,prior) in second:continue
                        second.add((j,prior))
                        p2,r2=paths(q,a,{},None,prior,(i,j)),paths(q,b,{},None,prior,(i,j))
                        need(p2==r2,'all secondary finally cleanup/rethrow paths');secondary+=len(p2)
    need((primary,secondary)==(5944,288),'exact legacy primary/secondary coverage')
    return len(x),primary+secondary
def prove(root,p7,p6,u,b5,n,k,a,b):
    v=u.v;cc=u.cc
    if n=='Review181' and k.startswith('access$1('):
        need(a.startswith('.method static synthetic access$1(') and b.startswith('.method static access$1('),'explicit source projection of retained generated accessor')
        need(cc.norm(v,a.replace('.method static synthetic ','.method static ',1))==cc.norm(v,b),'exact compiler forwarding instructions; runtime flags unchanged')
        need(a.count('Le/e/a/Review181;->bindLike(Landroid/widget/FrameLayout;Lorg/json/JSONObject;Landroid/app/Activity;)V')==1,'exact actual forward target')
        return 'retained-synthetic-glue',0,0
    if n=='Review181' and k.startswith(('restorePosition(','lambda$6(','bindLike(')):
        need(a.splitlines()[0]==b.splitlines()[0],'method ABI')
        # Do not normalize allocation/boxing order. Explicit Java arrays +
        # standard local debug information reproduce actual early allocation.
        old=u.v;u.v=extended(u)
        try:np,ep=u.complete_effects(a,b)
        finally:u.v=old
        return 'reflection-allocation-order',np,ep
    if n=='Review181' and k.startswith('seekTouchLegacy('):
        need(a.splitlines()[0]==b.splitlines()[0],'method ABI')
        np,ep=legacy(u,a,b);return 'legacy-native-gesture-finally',np,ep
    if n=='Review181' and k.startswith('portraitFullscreen('):
        need(a.splitlines()[0]==b.splitlines()[0],'method ABI')
        np,ep=fullscreen(u,b5,a,b);return 'fullscreen-stream-loop',np,ep
    return p7.prove(root,u,p6,b5,n,k,a,b)
def verify(root,standard,vars_actual,actual,manifest):
    p7,p6,u,b5=setup(root);d=json.loads(Path(manifest).read_text());S=Path(standard);V=Path(vars_actual);A=Path(actual)
    need({q.name:p6.digest(q) for q in S.glob('*.smali')}==d['generated'],'exact standard D8 definitions')
    need({q.name:p6.digest(q) for q in V.glob('*.smali')}==d['vars_generated'],'exact debug-local D8 definitions')
    for n,row in d['owners'].items():
        x=A/(n+'.smali');y=S/(row['generated']+'.smali');z=V/(row['generated']+'.smali')
        need(p6.digest(x)==row['actual_sha256'] and p6.digest(y)==row['generated_sha256'] and p6.digest(z)==row['vars_generated_sha256'],'actual/generated input pins')
        raw=x.read_text();derived=u.alias(y.read_text(),d['aliases'],{});vars_body=u.alias(z.read_text(),d['aliases'],{})
        a,b,c=map(u.v.methods,(raw,derived,vars_body))
        need(len(a)==row['actual_count'] and set(row['methods'])<=set(a)&set(b)&set(c),'method inventory')
        if row['complete']:
            hdr=lambda q:[l for l in u.v.nd(u.v.M.sub('',q)) if not l.startswith('.source ')]
            need(hdr(raw)==hdr(p7.adapter_header(u,n,raw,derived)) and set(a)==set(b)==set(row['methods']),'unchanged prior nested metadata/method ABI')
        for k,r in row['methods'].items():
            aa=a[k];bb=c[k] if r.get('profile')=='vars' else b[k]
            need(u.sha(aa)==r['actual_sha256'] and u.sha(bb)==r['generated_sha256'],'exact per-method pins')
            mode,np,ep=prove(root,p7,p6,u,b5,n,k,aa,bb);need(mode==r['mode'] and [np,ep]==r['paths'],'whole ordered proof')
    print('PASS current Review successor',flush=True)
if __name__=='__main__':verify(*sys.argv[1:])
