"""Own only the reviewed D8 adapters from typed ShortsCallbackFactories Java.

The factory class and compile-only aliases are intentionally not runtime
owners. The emitted SAM bytecodes are compared to both real parent and final
definitions, then the existing identical canonical definition is retained.
"""
import os,re,shutil
from pathlib import Path
from zipfile import ZipFile
from owner import checked_file,digest,need,read_json
from shorts_factory_binding import bind,ROLES

PKG='e/e/a/'
FACTORY='ShortsCallbackFactories'
SOURCE='porting/source-ownership/java/batch5/e/e/a/ShortsCallbackFactories.java'
TYPES={'L'+PKG+'ShortsBrowser$$ExternalSyntheticLambda'+str(i)+';' for i in range(12)} | {
       'L'+PKG+'ShortsBrowser$Card$$ExternalSyntheticLambda'+str(i)+';' for i in range(3)} | {
       'L'+PKG+'ShortsBrowser$OrderRow$$ExternalSyntheticLambda0;'}
ANNOTATION='com/android/tools/r8/annotations/LambdaMethod.smali'
ANNOTATION_SHA='580b7431e46832fc80a158ea731b7c047701383b9109606512ff5cad56d27df6'
META=re.compile(r'(?m)^# annotations\n\.annotation runtime Lcom/android/tools/r8/annotations/LambdaMethod;\n'
                r'    holder = "(Le/e/a/ShortsBrowser(?:\$Card|\$OrderRow)?;)"\n'
                r'    method = "(lambda\$[A-Za-z0-9$-]+)"\n'
                r'    proto = "(\([^"\n]*\)[^"\n]+)"\n\.end annotation\n\n\n')

def canonical(text,generated,accepted,target,kind):
    matches=META.findall(text)
    need(len(matches)==1 and text.count('.source "D8$$SyntheticClass"')==1,'unexpected D8 callback metadata')
    holder,method,proto=matches[0]
    need(holder+'->'+method+proto==target,'D8 LambdaMethod metadata target drift')
    invokes=re.findall(r'(?m)^    invoke-(virtual|static)(?:/range)? \{[^}\n]*\}, ([^\n]+)$',text)
    need(invokes==[('static' if kind==6 else 'virtual',target)],'D8 callback invocation kind/target drift')
    from_type='L'+PKG+generated+';'
    need(text.splitlines()[0]=='.class public final synthetic '+from_type,'unexpected D8 synthetic self descriptor')
    return META.sub('',text).replace(from_type,accepted)

def live_definition(tree,tar,kind):
    typ,method=tar.split('->',1)
    text=(tree/(typ[1:-1]+'.smali')).read_text()
    found=re.findall(r'(?m)^\.method ([^\n]*) '+re.escape(method)+r'\n[\s\S]*?^\.end method$',text)
    expected='static synthetic' if kind==6 else 'synthetic'
    need(found==[expected],'missing or changed access of live callback target '+tar)
    # Target bodies intentionally stay in the enclosing runtime owner.
    return re.search(r'(?m)^\.method '+expected+' '+re.escape(method)+r'\n[\s\S]*?^\.end method$',text)[0].encode()

class ShortsCallbackOwner:
    def __init__(self,root,manifest,*,parent,accepted,competing=()):
        self.root=root;d=self.data=read_json(manifest)
        need(set(d)=={'schema','version','public_parent','accepted_candidate','source','class_sha256','binding_sha256','definitions'} and
             d['schema']==1 and d['public_parent']==parent and d['accepted_candidate']==accepted,'shorts factory baseline drift')
        self.source=checked_file(root,d['source']);need(d['source']['path']==SOURCE,'callback factory source boundary drift')
        self.defs=d['definitions'];need(set(self.defs)==TYPES and not TYPES&set(competing),'shorts factory definition scope/overlap')
        roles=set();generated=set()
        for typ,row in self.defs.items():
            need(set(row)=={'role','generated','generated_sha256','sha256','target_sha256','binding'} and
                 row['role'] in ROLES and row['role'] not in roles and
                 re.fullmatch(FACTORY+r'\$\d+',row['generated']) and row['generated'] not in generated,'callback role/alias drift')
            roles.add(row['role']);generated.add(row['generated'])
            need(set(row['binding'])=={'handle_kind','target','sam','factory_proto','instantiated_sam'} and
                 row['binding']['handle_kind'] in (5,6),'unsupported lambda binding')
            need(all(re.fullmatch('[0-9a-f]{64}',h) for h in (
                row['generated_sha256'],row['sha256'],row['target_sha256'],d['class_sha256'],d['binding_sha256'])),
                'invalid callback factory hash')
        need(roles==set(ROLES) and generated=={FACTORY+'$'+str(i) for i in range(16)},'callback alias scope drift')
        self.names={FACTORY}

    def compile(self,abi,cache,work,runner,*,javac=None,trace_abi=()):
        need(not trace_abi,'unexpected callback trace ABI')
        out=work/'program';out.mkdir()
        prefix=[javac,'-source','8','-target','8'] if javac else ['java','-jar',cache/'deps/ecj.jar','-8','-nowarn']
        runner(*prefix,'-proc:none','-encoding','UTF-8','-g','-cp',
               os.pathsep.join(map(str,(cache/'deps/api28.jar',abi))),'-d',out,self.source)
        f=out/(PKG+FACTORY+'.class')
        need({p.relative_to(out).as_posix() for p in out.rglob('*.class')}=={PKG+FACTORY+'.class'},'callback factory class inventory drift')
        return f

    def verify(self,abi,cache,work,parent,final,runner,smali_cp):
        work.mkdir();factory=self.compile(abi,cache,work,runner)
        need(digest(factory)==self.data['class_sha256'],'unexpected ECJ factory code')
        bound,evidence=bind(factory.read_bytes())
        proof=work/(FACTORY+'.class');proof.write_bytes(bound)
        need(digest(proof)==self.data['binding_sha256'] and
             evidence=={row['role']:row['binding'] for row in self.defs.values()},'unexpected JVM bootstrap binding')
        d8=work/'dex';d8.mkdir()
        runner('java','-Xmx512m','-cp',cache/'deps/r8.jar','com.android.tools.r8.D8',
               '--debug','--min-api','26','--lib',cache/'deps/api28.jar',
               '--lib',Path(shutil.which('java')).resolve().parents[1],'--classpath',abi,'--output',d8,proof)
        need({p.name for p in d8.iterdir()}=={'classes.dex'},'unexpected D8 proof inventory')
        decoded=work/'decoded'
        runner('java','-Xmx256m','-cp',smali_cp,'com.android.tools.smali.baksmali.Main','d','-a','26','-j','1',
               d8/'classes.dex','-o',decoded)
        expected={PKG+row['generated']+'.smali' for row in self.defs.values()}|{PKG+FACTORY+'.smali',ANNOTATION}
        need({p.relative_to(decoded).as_posix() for p in decoded.rglob('*.smali')}==expected and
             digest(decoded/ANNOTATION)==ANNOTATION_SHA,'unexpected D8 proof type inventory/metadata definition')
        import hashlib
        targets=set()
        for typ,row in self.defs.items():
            rel=typ[1:-1]+'.smali';old=parent/rel;dest=final/rel;g=decoded/(PKG+row['generated']+'.smali')
            b=row['binding'];target=b['target'];kind=b['handle_kind'];targets.add(target)
            need(digest(g)==row['generated_sha256'] and digest(old)==row['sha256'] and digest(dest)==row['sha256'],
                 'shorts factory raw/parent/final adapter drift '+typ)
            need(canonical(g.read_text(),g.stem,typ,target,kind).encode()==old.read_bytes(),
                 'shorts factory adapter descriptor/capture/register/opcode drift '+typ)
            live_definition(parent,target,kind)
            need(hashlib.sha256(live_definition(final,target,kind)).hexdigest()==row['target_sha256'],'live callback body drift '+target)
        need(len(targets)==len(self.defs)==16,'ambiguous callback targets')
        print('PASS 16 typed Java factory D8 adapters, 12 static and 4 real virtual targets, exact parent/final definitions; never packages factory/aliases',flush=True)
