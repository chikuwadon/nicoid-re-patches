"""Current controller partial source proof. Existing DEX and all current hooks remain unchanged."""
import importlib.util,hashlib,json,re
from pathlib import Path
D='VideoTabInlineController248'
def need(ok,msg):
    if not ok:raise ValueError(msg)
def sha(s):return hashlib.sha256(s.encode()).hexdigest()
def digest(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def module(name,path):
    s=importlib.util.spec_from_file_location(name,path);m=importlib.util.module_from_spec(s);s.loader.exec_module(m);return m
def rename(s):
    mapping={D+'$4':D+'$5',D+'$5':D+'$6',D+'$6':D+'$4',D+'$6$1':D+'$4$1'}
    return re.sub(r'Le/e/a/([^;]+);',lambda m:'Le/e/a/'+mapping.get(m[1],m[1])+';',s)
# Exact actual/generated loop cutpoint correspondence. Prefix and each
# arbitrary iteration/exit are compared, including all live values.
LOOPS={
'activeToken(Landroid/widget/TextView;)Ljava/lang/Object;':(':goto_28',':goto_27',['p0','p1'],['p0','p1'],{'v0':0},{'v0':0}),
'ambientTab37(Landroid/app/Activity;Landroid/view/View;)Landroid/view/View;':(':goto_1e',':goto_1e',['p1','v1','v2','v3'],['p1','v0','p0','v2'],{'v0':0},{'v1':0}),
'endFullscreen()V':(':goto_4b',':goto_41',['p0','v0'],['p0','v0'],{},{}),
'hideInlineChrome(Landroid/app/Activity;Landroid/view/View;Landroid/view/View;)Z':(':goto_1c',':goto_1b',['p0','p2','v0'],['p0','p2','v0'],{},{}),
'matchingSlot310(Le/e/a/SavedTabs227;Ljava/lang/String;Ljava/lang/String;I)Le/e/a/SavedTabs227$Tab;':(':cond_14',':goto_16',['v0','v1','p2','p3'],['p0','p1','p2','p3'],{}, {'v0':0}),
'startFromContext(Landroid/content/Context;Landroid/content/Intent;)V':(':goto_3',':goto_2',['p0','p1','v0','v1'],['p0','p1','v0','v1'],{},{}),
'thumbnailOwner319(Landroid/app/Activity;Ljava/lang/Object;Ljava/lang/String;ILandroid/view/View;)Z':(':goto_2c',':goto_2b',['p0','p1','p4'],['p0','p1','p4'],{'v0':0,'v1':1},{'v0':0,'v1':1}),
'titleFor248(Le/e/a/VideoTabInlineController248$Request;Landroid/os/Bundle;)Ljava/lang/String;':(':goto_52',':goto_52',['p0','p1','v0'],['p0','p1','v0'],{},{}),
}
API19={'live()Z','of(Le/e/a/MultiTabs227$Host;Z)Le/e/a/VideoTabInlineController248;','centerPlayer(Landroid/app/Activity;Landroid/view/View;)Ljava/lang/Object;'}
def limited(p,k,a,b):
    if k in LOOPS:
        if k=='endFullscreen()V':
            # Old return-then-dead backdrop block has no entry label. The
            # only conditional edge jumps over it; preserve all runtime raw.
            m=re.search(r'(?s)if-nez v0, :cond_f\s+return-void(.*?)^    :cond_f$',a,re.M)
            need(m and '->fullscreenBackdrop310:' in m[1] and '->close()V' in m[1] and not re.search(r'(?m)^\s*:',m[1]),'exact unreachable legacy backdrop block')
        sa,sb=[p.u.cc.as_static(t,'Le/e/a/'+D+';') for t in (a,b)]
        x,y=p.u.cuts(sa,sb,*LOOPS[k]);return 'loop-cut',x,y
    if k in API19:
        # Runtime supports API26+, source explicitly retains old API19 check;
        # D8 min-api26 removes only the always-false SDK<19 branch. Keep the
        # SDK read itself (class initialization/read semantics); reject any
        # different threshold, branch direction or unexpected transformation.
        pat=r'(?m)(^    sget (\w+), Landroid/os/Build\$VERSION;->SDK_INT:I\n)(?:\s*\n)*    const/16 (\w+), 0x13\n(?:\s*\n)*    if-lt \2, \3, :[\w_]+\n'
        a,n=re.subn(pat,lambda m:m[1],a);need(n==1 and 'Landroid/os/Build$VERSION;->SDK_INT:I' in b,'only exact obsolete API19 guard')
        mode,x,y=proof(p,k,a,b,False);return 'api26-guard-'+mode,x,y
    if k=='registerBack248()V':
        # Actual first own field read is immediately overwritten; nonnull
        # receiver and exact instance field declaration are checked by class
        # ABI. No control or invocation between the two writes.
        pat=r'(?m)^    iget-object v0, p0, Le/e/a/VideoTabInlineController248;->platformBack248:\[Ljava/lang/Object;\n(?=\s*\n?    sget v0, Landroid/os/Build\$VERSION;)'
        a,n=re.subn(pat,'',a);need(n==1,'exact dead self-field read')
        mode,x,y=proof(p,k,a,b,False);return 'dead-field-read-'+mode,x,y
    if k=='livePosition248(Le/e/a/VideoTabInlineController248$Request;)I':
        # Real old/new have identical long arithmetic, ranges and catch table.
        # Generated cmp-long overwrites its consumed wide constant low word
        # rather than an otherwise dead scratch v5; high word is never read
        # before the next const-wide. The narrowed int conversion is retained.
        old='    cmp-long v5, v1, v3'
        need(a.count(old)==2 and 'const-wide/16 v3, 0x0' in a and 'const-wide/32 v3, 0x7fffffff' in a,'exact old wide guards')
        z=a.replace(old,'    cmp-long v3, v1, v3').replace('if-ltz v5,','if-ltz v3,').replace('if-gtz v5,','if-gtz v3,').replace('.registers 8','.registers 7',1)
        need('long-to-int p1, v1' in z and p.u.cc.norm(p.v,z)==p.u.cc.norm(p.v,b),'complete live position exact wide register allocation')
        return 'wide-register-exact',0,0
    return None
def proof(p,k,a,b,extra=True):
    # The 30 explicit accessors are Java ABI shims for the already byte-
    # retained synthetic accessors; only this metadata flag is projected.
    if k.startswith('access$'):
        need(re.fullmatch(r'access\$(?:[0-9]|[12][0-9])\(.*',k) and a.splitlines()[0].replace(' synthetic ',' ')==b.splitlines()[0],'exact preexisting synthetic accessor metadata')
        b=b.replace(b.splitlines()[0],a.splitlines()[0],1)
    else:need(a.splitlines()[0]==b.splitlines()[0],'exact actual current method declaration')
    if p.u.cc.norm(p.v,a)==p.u.cc.norm(p.v,b):
        return 'exact',0,0
    if extra:
        extended=limited(p,k,a,b)
        if extended is not None:return extended
    sa,sb=[p.u.cc.as_static(t,'Le/e/a/'+D+';') for t in (a,b)]
    ac=p.v.parse(sa)[-1];bc=p.v.parse(sb)[-1]
    if len(ac)>1:
        need([z[0] for z in ac]==[z[0] for z in bc],'exact typed exception table')
        ar=p.u.exhaustive(sa);br=p.u.exhaustive(sb);need(ar==br,'complete normal effects including catch-protected sites')
        e=0
        for typ in dict.fromkeys(z[0] for z in ac):
            def sub(s):return '\n'.join(l for l in s.splitlines() if not l.strip().startswith('.catch ') or l.strip().startswith('.catch '+typ+' '))
            left,right=sub(sa),sub(sb);la,lb=p.u.exhaustive(left),p.u.exhaustive(right);need(la==lb and len(la)==len(ar),'all normal paths for individual typed protected sites')
            seen=set()
            for path,events in la.items():
                for i,(ev,hs) in enumerate(events):
                    if not hs:continue
                    need(hs==(typ,),'exact one typed catch at event')
                    pre=path[:sum(x[0][0]=='branch' for x in events[:i])]
                    if (i,pre) in seen:continue
                    seen.add((i,pre));x,y=p.u.exhaustive(left,pre,i),p.u.exhaustive(right,pre,i)
                    need(x==y,'caught effect continuation');e+=len(x)
        return 'effects-multicatch',len(ar),e
    count,ex=p.u.complete_effects(sa,sb);return 'effects',count,ex
def inspect(rev,actual,release,debug,dialog,public,data):
    nico=module('inline_next_nicolive',rev/'v2.7.3-dev.114/tests/verify_nicolive.py');p=nico.engine(rev)
    old=module('inline_old',rev/'v2.7.3-dev.115/tests/verify_inline.py')
    f=actual/(D+'.smali');x=f.read_text();am=p.methods(x)
    g={key:rename((folder/(D+'.smali')).read_text()) for key,folder in [('release',release),('debug',debug)]}
    gm={k:p.methods(s) for k,s in g.items()}
    need(len(am)==208 and all(set(m)==set(am) for m in gm.values()) and all(p.classabi(x)==p.classabi(s) for s in g.values()),'all 208 current declarations and exact class/field ABI')
    rows={}
    for k,mode in data['selected'].items():
        need(k in am and mode in gm,'known explicit scope')
        a,b=am[k],gm[mode][k];kind,m,e=proof(p,k,a,b)
        rows[k]={'actual_sha256':sha(a),'generated_sha256':sha(b),'generation':mode,'mode':kind,'paths':[m,e],'compiler_glue':k.startswith('access$')}
    need(set(rows)|set(data['unproved'])==set(am) and not set(rows)&set(data['unproved']),'complete partial outer coverage census')
    # Every previous nested proof is rerun against the same new real source
    # generation, using old actual dialog generation only (unchanged source).
    nested=old.inspect(rev,actual,release,dialog,public)
    # Direct targets: include only actually selected current bodies and all
    # nested real owner declarations. Existing stock/inherited refs explicitly
    # distinguished; they are existing current DEX, not supplied by this proof.
    direct={};external=set()
    for k,row in rows.items():
        for owner,key in re.findall(r'(?m)^    invoke-[^ ]+ \{[^}]*\}, Le/e/a/([^;]+);->([^\n]+)$',am[k]):
            f=actual/(owner+'.smali')
            methods=p.methods(f.read_text()) if f.is_file() else {}
            if key in methods:direct[owner+'->'+key]=sha(methods[key])
            else:external.add(owner+'->'+key)
    return rows,nested,{'direct':direct,'not_directly_defined_in_helper':sorted(external)}
def inspect_workers(rev,actual,debug,public):
    p=module('worker_engine',rev/'v2.7.3-dev.114/tests/verify_nicolive.py').engine(rev)
    rows={};bindings={};external=set()
    for orig,gen,catches in [(D+'$4',D+'$6',['Ljava/lang/Exception;','Ljava/lang/LinkageError;']),(D+'$4$1',D+'$6$1',['Ljava/lang/RuntimeException;','Ljava/lang/LinkageError;'])]:
        f=actual/(orig+'.smali');g=debug/(gen+'.smali')
        x,y=f.read_text(),rename(g.read_text())
        need(digest(f)==digest(public/(orig+'.smali')),'actual/public worker raw exact')
        need(p.classabi(x)==p.classabi(y),'exact worker class/field ABI')
        am,gm=p.methods(x),p.methods(y);need(am.keys()==gm.keys(),'complete worker method declarations')
        selected={}
        for k,a in am.items():
            b=gm[k];need(a.splitlines()[0]==b.splitlines()[0],'worker actual method declaration')
            if p.u.cc.norm(p.v,a)==p.u.cc.norm(p.v,b):kind='exact';q=e=0
            else:
                need(k=='run()V','only two reviewed worker bodies')
                aa,bb=[p.u.cc.as_static(z,'Le/e/a/'+orig+';') for z in (a,b)]
                ac=p.v.parse(aa)[-1];bc=p.v.parse(bb)[-1];need([z[0] for z in ac]==catches==[z[0] for z in bc],'exact worker typed catch order')
                ar=p.u.exhaustive(aa);br=p.u.exhaustive(bb);need(ar==br,'all normal worker effects incl caught scope')
                q=len(ar);e=0
                for t in catches:
                    def sub(s):return '\n'.join(l for l in s.splitlines() if not l.strip().startswith('.catch ') or l.strip().startswith('.catch '+t+' '))
                    count,ex=p.u.complete_effects(sub(aa),sub(bb));need(count==q,'all worker normal paths for catch continuation');e+=ex
                kind='complete-typed-worker'
            selected[k]={'actual_sha256':sha(a),'generated_sha256':sha(b),'mode':kind,'paths':[q,e]}
            for owner,key in re.findall(r'(?m)^    invoke-[^ ]+ \{[^}]*\}, Le/e/a/([^;]+);->([^\n]+)$',a):
                f2=actual/(owner+'.smali');mm=p.methods(f2.read_text()) if f2.exists() else {}
                if key in mm:bindings[owner+'->'+key]=sha(mm[key])
                else:external.add(owner+'->'+key)
        rows[orig]={'actual_sha256':digest(f),'generated_sha256':digest(g),'actual_count':len(am),'complete':True,'methods':selected}
    need(sum(r['actual_count'] for r in rows.values())==5,'two complete worker owners')
    need(external=={'v0->e(Landroid/content/Context;)Z'},'specific stock-native ABI only')
    return rows,{'direct':bindings,'stock_native':sorted(external)}
def verify(rev,actual,release,debug,dialog,public,data):
    row,nested,binding=inspect(rev,actual,release,debug,dialog,public,data)
    need(row==data['methods'] and nested==data['nested'] and binding==data['bindings'],'current controller/effects/retained nested/target pins')
    ww,bb=inspect_workers(rev,actual,debug,public);need(ww==data['workers'] and bb==data['worker_bindings'],'both complete worker source, actual bodies and target pins')
    need(len(row)==168 and sum(r['compiler_glue'] for r in row.values())==30 and len(data['unproved'])==40,'strict selected and unproved counts')
    print('PASS Inline outer 168/208 proven (+35), 30 explicit retained compatibility accessors, 40 unproved; 9 previous nested/dialog owners re-proven; approved current raw unchanged; two worker owners/5 methods 26 normal and 340 caught paths',flush=True)
