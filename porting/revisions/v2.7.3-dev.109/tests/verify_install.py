"""Selected ModernShorts install and two actual callback proofs.
No runtime donor: the only normalization is known constant Boolean boxing
and fixed Object[1] construction, whose ordinary Java effects are identical.
OOM/linkage errors are not claimed; original accepted binary stays intact.
"""
from pathlib import Path
import re,sys
import proof_engine as v
def normalize_install(x):
 old='''    new-array v8, v6, [Ljava/lang/Object;

    invoke-static {v7}, Ljava/lang/Boolean;->valueOf(Z)Ljava/lang/Boolean;

    move-result-object v9

    aput-object v9, v8, v7'''
 new='''    invoke-static {v7}, Ljava/lang/Boolean;->valueOf(Z)Ljava/lang/Boolean;

    move-result-object v9

    filled-new-array {v9}, [Ljava/lang/Object;

    move-result-object v8'''
 v.need(x.count(old)==1,'exact Boolean box/array initializer source anchor')
 # At this actual site v6=1 and v7=0. Neither operation or subsequent
 # Object[0] store can throw an ordinary Exception, and the array does not
 # escape until the following reflection invocation. Both code sequences
 # retain that invocation's exact handler and argument value.
 v.need(x.count('    const/4 v6, 0x1\n\n    const/4 v7, 0x0')==1 and x.count('    invoke-virtual {v0, v5, v8}, Ljava/lang/reflect/Method;->invoke(Ljava/lang/Object;[Ljava/lang/Object;)Ljava/lang/Object;')==1,'Boolean constant/escape anchor')
 return x.replace(old,new,1)
def mapped(g,a):
 targets={**v.TARGETS,**{i:i-4 for i in range(17,27)}}
 aliases,bindings=v.actual_aliases(g,a,targets)
 gm=v.methods((g/'ModernShorts.smali').read_text());am=v.methods((a/'ModernShorts.smali').read_text())
 def pair(k):
    old=k.replace(k.split('(')[0],'lambda$'+str(targets[int(k.split('$')[1].split('(')[0])])) if k.startswith('lambda$') else k
    x=am[old];y=gm[k].replace(k,old)
    for p,q in aliases.items():y=y.replace(p,q)
    return x,y
 return gm,am,pair
def enumerate_paths(body,*,cuts,start=None,prefix=(),throw_at=None,max_branches=24):
    results={}
    def walk(choices):
        try:results[choices]=v.trace(body,choices,throw_at=throw_at,max_branches=max_branches,cuts=cuts,start=start)
        except v.NeedChoice:
            v.need(len(choices)<max_branches,'unproven branch budget')
            walk(choices+(False,));walk(choices+(True,))
    walk(prefix)
    v.need(results,'no actual execution paths');return results
def install_proof(x,y):
    x=normalize_install(x)
    # Prefix contains both try/catch scopes. Every route that reaches the
    # join proves the exact activity, state, video live values and constants.
    a={':goto_9d':('afterReflection',('v1','v2','v3'),{'v4':-1,'v6':1,'v7':0},{'p0':'v1','p1':'v2'})}
    b={':goto_9e':('afterReflection',('v1','v2','v3'),{'v4':-1,'v6':1,'v7':0},{'p0':'v1','p1':'v2'})}
    p=enumerate_paths(x,cuts=a);q=enumerate_paths(y,cuts=b)
    v.need(p==q,'install prefix ordered effect mismatch')
    sp=enumerate_paths(x,cuts=a,start='afterReflection');sq=enumerate_paths(y,cuts=b,start='afterReflection')
    v.need(sp==sq,'install post-reflection full coverage mismatch')
    injection=set()
    for chosen,events in p.items():
        for i,(ev,handlers) in enumerate(events):
            if handlers:
                n=sum(1 for t,_ in events[:i] if t[0]=='branch')
                injection.add((chosen[:n],i))
    failures=0
    for prefix,i in sorted(injection,key=repr):
        ex=enumerate_paths(x,cuts=a,prefix=prefix,throw_at=i);ey=enumerate_paths(y,cuts=b,prefix=prefix,throw_at=i)
        v.need(ex==ey,'install caught reflection Exception continuation mismatch')
        failures+=len(ex)
    print('PASS current install exact ordered effects',len(p),'prefix paths',len(sp),'post-reflection paths',len(injection),'distinct exception sites/prefixes',failures,'caught continuation paths')
    return len(p)+len(sp),failures
if __name__=='__main__':
    g,a=map(Path,sys.argv[1:]);gm,am,pair=mapped(g,a)
    k='install(Landroid/app/Activity;Le/e/a/ModernShorts$State;I)V';x,y=pair(k)
    print(install_proof(x,y))
