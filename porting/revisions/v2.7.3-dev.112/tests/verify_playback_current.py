"""Current state and continuation source provenance. Approved DEX is retained."""
import hashlib,importlib.util,re
from pathlib import Path
H=Path(__file__).resolve().parents[2]
s=importlib.util.spec_from_file_location('p5b2_effects',H/'v2.7.3-dev.111/tests/verify_phase5_ui.py')
u=importlib.util.module_from_spec(s);s.loader.exec_module(u)
need=u.need;v=u.v;sha=u.sha
def digest(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def methods(text):return v.methods(text)
def classabi(text):return [l for l in v.nd(u.M.sub('',text)) if not l.startswith('.source ')]
def proof(n,k,a,b,x,y,mode):
    need(a.splitlines()[0]==b.splitlines()[0],'exact selected declaration')
    if mode=='captured-final-read':
        need(n=='PlaybackTransfer221$2' and k=='run()V','limited captured-field proof')
        fields={'val$t':'Le/e/a/PlaybackTransfer221$Transfer;','val$attempt':'I'}
        for raw in (x,y):
            for f,t in fields.items():
                need(raw.splitlines().count('.field private final synthetic '+f+':'+t)==1,'immutable capture ABI')
                writes=re.findall(r'(?m)^    iput(?:-object)? \w+, p0, Le/e/a/PlaybackTransfer221\$2;->'+re.escape(f)+':'+re.escape(t)+r'$',raw)
                need(len(writes)==1 and writes[0] in methods(raw)['<init>(Le/e/a/PlaybackTransfer221$Transfer;I)V'],'sole constructor initialized capture')
        # Pure reads of initialized final fields on nonnull this are stable;
        # replace only these reads with typed uninterpreted capture values in the
        # proof, never in a runtime DEX. All other reads/effects/catches remain.
        pat=r'(?m)^    (iget(?:-object)?) (\w+), p0, Le/e/a/PlaybackTransfer221\$2;->(val\$(?:t|attempt)):(\S+)$'
        def fix(s):
            need('proof-only-capture-' not in s,'unexpected proof token')
            def f(m):
                op,reg,name,typ=m.groups();need(fields[name]==typ and op==('iget' if typ=='I' else 'iget-object'),'capture type')
                return '    const-string '+reg+', "proof-only-capture-'+typ+'-'+name+'"'
            result,count=re.subn(pat,f,s);need(count>0,'capture reads absent')
            need(not re.search(r'(?m)^    [is]get(?:-object)? .*Le/e/a/PlaybackTransfer221\$2;->val\$',result),'unexpected capture receiver')
            return result
        return u.complete_effects(u.cc.as_static(fix(a),'Le/e/a/PlaybackTransfer221$2;'),u.cc.as_static(fix(b),'Le/e/a/PlaybackTransfer221$2;'))
    if mode=='evict-loop':
        need(n=='TabKeepD7' and k=='evict(Ljava/util/LinkedHashMap;Ljava/lang/String;)Ljava/lang/String;','exact map traversal')
        return u.cuts(a,b,':cond_20',':goto_20',['p0','p1'],['p0','p1'])
    if mode=='intent-register-layout':
        need(n=='PlaybackTransfer221' and k.startswith('serviceIntent('),'exact position narrowing scope')
        changes=[
          ('long-to-int v0, v0\n\n    const-string v1, "nowpoti"\n\n    invoke-virtual {p0, v1, v0}', 'long-to-int v1, v0\n\n    const-string v0, "nowpoti"\n\n    invoke-virtual {p0, v0, v1}'),
          ('iget-object p2, p1, Le/e/a/PlaybackTransfer221$Transfer;->sourcePlayer:Ljava/lang/Object;\n\n    invoke-static {p1, p2}, Le/e/a/MiniPolicy263;->capture(Ljava/lang/Object;Ljava/lang/Object;)Z\n\n    move-result p2\n\n    const-string v0, "nicoid_mini_continue_263"\n\n    invoke-virtual {p0, v0, p2}', 'iget-object v0, p1, Le/e/a/PlaybackTransfer221$Transfer;->sourcePlayer:Ljava/lang/Object;\n\n    invoke-static {p1, v0}, Le/e/a/MiniPolicy263;->capture(Ljava/lang/Object;Ljava/lang/Object;)Z\n\n    move-result v0\n\n    const-string v1, "nicoid_mini_continue_263"\n\n    invoke-virtual {p0, v1, v0}')]
        # Two adjacent register-only renames, no changed value or use beyond
        # their calls. Retain long-to-int itself (signed low 32 bits).
        for old,new in changes:
            need(b.count(old)==1 and new not in b,'pinned register-only block')
            b=b.replace(old,new)
        need(u.cc.norm(v,a)==u.cc.norm(v,b),'complete executable after two dead-register renames')
        return 0,0
    return u.proof(n,k,a,b,mode,x,y)
def callback(text,generated,actual,target):
    owner,method=target.split('->');m,proto=method.split('(',1)
    annotation='# annotations\n.annotation runtime Lcom/android/tools/r8/annotations/LambdaMethod;\n    holder = "'+owner+'"\n    method = "'+m+'"\n    proto = "('+proto+'"\n.end annotation\n\n\n'
    need(text.count(annotation)==1,'actual generated lambda annotation/target')
    need(re.findall(r'(?m)^    invoke-static(?:/range)? \{[^}]+\}, ([^\n]+)$',text)==[target],'exact D8 continuation invocation')
    return text.replace(annotation,'').replace('Le/e/a/'+generated+';','Le/e/a/'+actual+';')
def verify(groot,croot,actual,public,d):
    result={}
    for n,row in d['owners'].items():
        a=actual/(n+'.smali');b=groot/(n+'.smali')
        x,y=a.read_text(),b.read_text();need(digest(a)==row['actual_sha256'] and digest(public/(n+'.smali'))==row['public_sha256'] and digest(b)==row['generated_sha256'],'selected owner pins '+n)
        am,gm=methods(x),methods(y)
        need(classabi(x)==classabi(y) and len(am)==row['actual_count'],'exact class, field, annotations '+n)
        if row['complete']:need(set(am)==set(gm)==set(row['methods']),'complete generated method ABI '+n)
        need(set(row['methods'])<=set(am)&set(gm),'selected methods exist')
        for k,z in row['methods'].items():
            aa,bb=am[k],gm[k];need(sha(aa)==z['actual_sha256'] and sha(bb)==z['generated_sha256'],'exact method pins '+n+' '+k)
            need(list(proof(n,k,aa,bb,x,y,z['mode']))==z['paths'],'ordered effects '+n+' '+k)
        result[n]=row
    for n,row in d['callbacks'].items():
        a=actual/(n+'.smali');b=croot/(row['generated']+'.smali')
        need(digest(a)==digest(public/(n+'.smali'))==row['actual_sha256'] and digest(b)==row['generated_sha256'],'exact callback raw pins')
        target=row['binding']['target'];owner,k=target.split('->');t=methods((actual/(owner[7:-1]+'.smali')).read_text())[k]
        need(t.splitlines()[0]=='.method static synthetic '+k and sha(t)==row['target_sha256'],'live continuation target pin')
        need(callback(b.read_text(),row['generated'],n,target)==a.read_text(),'actual callback RAW identity')
    return result
