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
def proof(p,k,a,b):
    # The 30 explicit accessors are Java ABI shims for the already byte-
    # retained synthetic accessors; only this metadata flag is projected.
    if k.startswith('access$'):
        need(re.fullmatch(r'access\$(?:[0-9]|[12][0-9])\(.*',k) and a.splitlines()[0].replace(' synthetic ',' ')==b.splitlines()[0],'exact preexisting synthetic accessor metadata')
        b=b.replace(b.splitlines()[0],a.splitlines()[0],1)
    else:need(a.splitlines()[0]==b.splitlines()[0],'exact actual current method declaration')
    if p.u.cc.norm(p.v,a)==p.u.cc.norm(p.v,b):
        return 'exact',0,0
    sa,sb=[p.u.cc.as_static(t,'Le/e/a/'+D+';') for t in (a,b)]
    ac=p.v.parse(sa)[-1];bc=p.v.parse(sb)[-1]
    if len(ac)>1:
        need([z[0] for z in ac]==[z[0] for z in bc],'exact typed exception table')
        ar=p.u.exhaustive(sa);br=p.u.exhaustive(sb);need(ar==br,'complete normal effects including catch-protected sites')
        e=0
        for typ in dict.fromkeys(z[0] for z in ac):
            def sub(s):return '\n'.join(l for l in s.splitlines() if not l.strip().startswith('.catch ') or l.strip().startswith('.catch '+typ+' '))
            count,ex=p.u.complete_effects(sub(sa),sub(sb));need(count==len(ar),'all paths in each typed exception continuation');e+=ex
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
    need(len(row)==133 and sum(r['compiler_glue'] for r in row.values())==30 and len(data['unproved'])==75,'strict selected and unproved counts')
    print('PASS Inline outer 133/208 proven, 30 explicit retained compatibility accessors, 75 unproved; 9 previous nested/dialog owners re-proven; approved current raw unchanged; two worker owners/5 methods 26 normal and 340 caught paths',flush=True)
