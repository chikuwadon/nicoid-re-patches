"""Exact Java source-only inline callback/return state and existing dialog listener evidence."""
import hashlib,importlib.util,json,re
from pathlib import Path

def need(ok,msg):
    if not ok:raise ValueError(msg)
def digest(path):return hashlib.sha256(Path(path).read_bytes()).hexdigest()
def sha(s):return hashlib.sha256(s.encode()).hexdigest()
def module(name,path):
    spec=importlib.util.spec_from_file_location(name,path);m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m);return m
D='VideoTabInlineController248'
NEW={D+'$1',D+'$2',D+'$3',D+'$5',D+'$6',D+'$Return248','UiDialogs$1'}
PRIOR={D+'$Parked',D+'$Request'}
ALIASES={D+'$4':D+'$5',D+'$5':D+'$6'}
CATCHES=['Ljava/lang/RuntimeException;','Ljava/lang/LinkageError;']
def normline(s):return re.sub(r'(?m)^    \.line [0-9]+\n','',s)
def alias(s,old,new):
    need(old==new or ALIASES.get(old)==new,'exact declared anonymous alias')
    return s.replace('Le/e/a/'+old+';','Le/e/a/'+new+';')
def captures(p,n,k,a,b,x,y):
    # Only optimizer-eliminated reads of immutable, initialized capture fields
    # on nonnull this. No mutable field or collaborator access may be removed.
    fields={'this$0':'Le/e/a/'+D+';'}
    if n==D+'$3':fields['val$p']='Le/e/a/'+D+'$Request;'
    need((n,k) in ((D+'$3','run()V'),(D+'$5','onClick(Landroid/view/View;)V')),'limited own capture reads')
    def check(s):
        methods=p.methods(s);ctor=[m for h,m in methods.items() if h.startswith('<init>')]
        need(len(ctor)==1,'sole capture constructor')
        for name,typ in fields.items():
            flag='final synthetic' if name=='this$0' else 'private final synthetic'
            need(s.splitlines().count('.field '+flag+' '+name+':'+typ)==1,'exact immutable capture declaration')
            target='Le/e/a/'+n+';->'+name+':'+typ
            writes=re.findall(r'(?m)^    iput-object [^\n]+, '+re.escape(target)+r'$',s)
            need(len(writes)==1 and writes[0] in ctor[0] and ', p0, ' in writes[0],'sole initialization write')
            need(not re.search(r'(?m)^    [is]put(?:-object)? .*'+re.escape(target)+r'$',s.replace(writes[0],'')),'no subsequent field mutation')
        return ctor[0]
    ca,cb=check(x),check(y)
    need(p.u.cc.norm(p.v,ca)==p.u.cc.norm(p.v,cb),'capture constructor exact before normalization')
    def fix(s):
        pat=r'(?m)^    iget-object (\w+), p0, Le/e/a/'+re.escape(n)+r';->(this\$0|val\$p):(\S+)$'
        def f(m):
            need(fields.get(m[2])==m[3],'exact capture read type')
            return '    const-string '+m[1]+', "proof-only-inline-capture-'+m[2]+'"'
        z,c=re.subn(pat,f,s)
        need(c>0 and 'proof-only-inline-capture-' not in s,'present captures, fresh proof values')
        need(not re.search(r'(?m)^    [is]get(?:-object)? .*Le/e/a/'+re.escape(n)+r';->(?:this\$0|val\$p):',z),'no alternative receiver')
        return z
    return fix(a),fix(b)
def dual(p,a,b):
    # RuntimeException and LinkageError are unrelated catch types. Verify
    # complete ordered normal event handler sets first, then each route with
    # every exceptional continuation; never erase either handler.
    ac=p.v.parse(a)[-1];bc=p.v.parse(b)[-1]
    need([x[0] for x in ac]==CATCHES==[x[0] for x in bc],'exact two catch types and ordering')
    ar=p.u.exhaustive(a);br=p.u.exhaustive(b);need(ar==br,'full normal effects/catch protected sites')
    count=0
    for typ in CATCHES:
        def sub(s):return '\n'.join(l for l in s.splitlines() if not l.strip().startswith('.catch ') or l.strip().startswith('.catch '+typ+' '))
        n,e=p.u.complete_effects(sub(a),sub(b));need(n==len(ar),'same normal paths retained');count+=e
    return len(ar),count
def prove(p,oldproof,n,k,a,b,x,y):
    need(a.splitlines()[0]==b.splitlines()[0],'exact method declaration')
    if n in PRIOR:
        # Reuse exactly the previously reviewed narrow immediately initialized
        # final-field read proof. Neither body is a new ownership claim.
        op,field=('object','tab:Le/e/a/SavedTabs227$Tab;') if n.endswith('$Parked') else ('boolean','create:Z')
        need(any(q.startswith('.field final '+field) for q in oldproof.nd(x,n)),'prior final declaration')
        aa=oldproof.immediate_read(oldproof.nd(a,n),field,op)
        aa,bb=oldproof.v.proof('\n'.join(aa)),oldproof.v.proof(b)
        need(aa==bb,'prior constructor ordered effects')
        return 'prior-initialized-final',len(aa[1][0]),0
    if n=='UiDialogs$1':
        need(normline(a)==normline(b),'dialog exact executable, all debug except line numbers')
        return 'line-only',0,0
    if p.u.cc.norm(p.v,a)==p.u.cc.norm(p.v,b):return 'exact',0,0
    mode='effects'
    if (n,k) in ((D+'$3','run()V'),(D+'$5','onClick(Landroid/view/View;)V')):
        a,b=captures(p,n,k,a,b,x,y);mode='immutable-capture-effects'
    aa,bb=[p.u.cc.as_static(s,'Le/e/a/'+n+';') for s in (a,b)]
    if k=='run()V' and n in (D+'$3',D+'$Return248'):
        paths,exc=dual(p,aa,bb);return mode+'-dual-catch',paths,exc
    paths,exc=p.u.complete_effects(aa,bb);return mode,paths,exc

def inspect(rev,actual,generated,dialog,public):
    p=module('inline_nicolive_engine',rev/'v2.7.3-dev.114/tests/verify_nicolive.py').engine(rev)
    prior=module('inline_prior_data',rev/'v2.7.3-dev.110/tests/verify_playback_data.py')
    inverse={v:k for k,v in ALIASES.items()}
    rows={}
    for n in sorted(NEW|PRIOR):
        g=inverse.get(n,n);a=actual/(n+'.smali');f=(dialog if n=='UiDialogs$1' else generated)/(g+'.smali')
        x=a.read_text();raw=f.read_text();y=alias(raw,g,n)
        need(digest(a)==digest(public/(n+'.smali')),'unchanged public/actual nested owner '+n)
        need(p.classabi(x)==p.classabi(y),'full class field/annotation ABI '+n)
        am,gm=p.methods(x),p.methods(y);need(am.keys()==gm.keys(),'all method declarations '+n)
        selected={}
        for k,v in am.items():
            mode,a1,e=prove(p,prior,n,k,v,gm[k],x,y)
            selected[k]={'mode':mode,'paths':[a1,e],'actual_sha256':sha(v),'generated_sha256':sha(gm[k]) if n!='UiDialogs$1' else sha(normline(gm[k]))}
        rows[n]={'actual_sha256':digest(a),'public_sha256':digest(public/(n+'.smali')),'generated_type':g,
                 'generated_sha256':digest(f) if n!='UiDialogs$1' else sha(normline(raw)),
                 'complete':True,'actual_count':len(am),'methods':selected,'prior':n in PRIOR}
    return rows

def bindings(actual,rows):
    # Exact current enclosing methods and all directly resolved app callees,
    # including synthetic accessor bodies. The entire latest controller and
    # dialogs are also pinned by the owner, so cross-tab/Glass changes cannot
    # be clobbered by an old source shell.
    p=re.compile(r'(?ms)^\.method [^\n]+\n.*?^\.end method$')
    def methods(t):return {m.splitlines()[0].split()[-1]:m for m in p.findall(t)}
    out={};unresolved=set()
    for n in rows:
        s=(actual/(n+'.smali')).read_text()
        for owner,k in re.findall(r'(?m)^    invoke-[^ ]+ \{[^}]*\}, Le/e/a/([^;]+);->([^\n]+)$',s):
            f=actual/(owner+'.smali')
            m=methods(f.read_text()) if f.is_file() else {}
            if k in m:out[owner+'->'+k]=sha(m[k])
            else:unresolved.add(owner+'->'+k)
        en=re.search(r'(?m)^    value = Le/e/a/([^;]+);->([^\n]+)$',s)
        if en:
            owner,k=en.groups();m=methods((actual/(owner+'.smali')).read_text())[k]
            need('Le/e/a/'+n+';' in m,'actual declaring method references existing nested class')
            out[owner+'->'+k]=sha(m)
    return {'direct':out,'not_directly_defined_in_helper':sorted(unresolved)}

def verify(rev,actual,generated,dialog,public,data):
    need(inspect(rev,actual,generated,dialog,public)==data['owners'],'all exact selected proof receipts')
    need(bindings(actual,data['owners'])==data['bindings'],'exact current live direct targets')
    need(sum(x['actual_count'] for x in data['owners'].values() if not x['prior'])==16,'seven complete new types')
    need(set(data['owners'])==NEW|PRIOR and sum(x['actual_count'] for x in data['owners'].values() if x['prior'])==2,'two predecessor constructors')
    print('PASS Inline six current complete types + UiDialogs scroll listener; 16 new methods, two prior constructors re-proved, all exact target bindings',flush=True)
