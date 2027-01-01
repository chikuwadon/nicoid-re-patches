"""Source/DEX identity proof for existing catalog and selection SAM adapters."""
import hashlib
import os,re,shutil
from pathlib import Path
from owner import checked_file,digest,need,read_json
from list_factory_binding import bind_list,compiler_abi,ROLES

PKG='e/e/a/'
FACTORY='ListCallbackFactories'
SOURCE='porting/source-ownership/java/batch6/e/e/a/ListCallbackFactories.java'
TYPES={'L'+PKG+'CatalogReorder98$'+str(i)+';' for i in range(16) if i!=1} | {
       'L'+PKG+'SelectionD4$'+str(i)+';' for i in range(8)} | {
       'L'+PKG+'SelectionD4$Header$'+str(i)+';' for i in range(2)}
RESERVED=('VideoTabInlineController248','NicoidVideoFragment','PlaybackTransfer221','MiniSession225',
          'DirectBackground235','PopupReturn244','TabKeepD7','QueueSession265')
SAM_DEFS={
    PKG+'LocalPlaylists$Edit.smali':'ae7f364673364b5a4f8486860962bfbe9a0cb2f4a7545ac1c74c85c6b696a01c',
    PKG+'PlaylistStorage$Edit.smali':'bae9a1a0bc2e78ba03091621d9300e6594980cf2c2cdb56aaa7ed745a2ebbf02',
}
ANNOTATION='com/android/tools/r8/annotations/LambdaMethod.smali'
ANNOTATION_SHA='580b7431e46832fc80a158ea731b7c047701383b9109606512ff5cad56d27df6'
META=re.compile(r'(?m)^# annotations\n\.annotation runtime Lcom/android/tools/r8/annotations/LambdaMethod;\n'
                r'    holder = "(?P<holder>Le/e/a/(?:CatalogReorder98|SelectionD4(?:\$Header)?);)"\n'
                r'    method = "(?P<method>lambda\$[A-Za-z0-9$-]+)"\n'
                r'    proto = "(?P<proto>\([^"\n]*\)[^"\n]+)"\n\.end annotation\n\n\n')

def unreserved(*texts):
    need(not any(name in value for name in RESERVED for value in texts),'reserved playback owner in callback scope')

def canonical(text,generated,accepted,target,kind):
    unreserved(text,accepted,target)
    matches=list(META.finditer(text))
    need(len(matches)==1 and text.count('.source "D8$$SyntheticClass"')==1,'unexpected D8 callback metadata')
    m=matches[0];holder,method,proto=m.group('holder','method','proto')
    need(holder+'->'+method+proto==target,'D8 LambdaMethod metadata target drift')
    invokes=re.findall(r'(?m)^    invoke-(virtual|static)(?:/range)? \{[^}\n]*\}, ([^\n]+)$',text)
    need(invokes==[('static' if kind==6 else 'virtual',target)],'D8 callback invocation kind/target drift')
    from_type='L'+PKG+generated+';'
    need(text.splitlines()[0]=='.class public final synthetic '+from_type,'unexpected D8 synthetic self descriptor')
    if kind==5:
        # Historic debug annotation names the source method before D8's
        # virtual-target lowering suffix. Preserve that exact annotation.
        suffix='$e-e-a-CatalogReorder98'
        need(holder=='Le/e/a/CatalogReorder98;' and method.endswith(suffix),'unexpected virtual source debug name')
        text=text[:m.start('method')]+method[:-len(suffix)]+text[m.end('method'):]
    return text.replace(from_type,accepted)

def live_definition(tree,target,kind):
    typ,method=target.split('->',1)
    need(typ in {'Le/e/a/CatalogReorder98;','Le/e/a/SelectionD4;','Le/e/a/SelectionD4$Header;'},'unexpected callback target owner')
    text=(tree/(typ[1:-1]+'.smali')).read_text()
    expected='static synthetic' if kind==6 else 'synthetic'
    found=re.findall(r'(?m)^\.method '+expected+' '+re.escape(method)+r'\n[\s\S]*?^\.end method$',text)
    need(len(found)==1,'missing or changed access of live callback target '+target)
    unreserved(found[0])
    return found[0].encode()

def check_sam(tree):
    # Real DEX inherited abstract SAM shape must remain unchanged before and
    # after the purely compile-only classfile ABI correction.
    need(all(digest(tree/rel)==sha for rel,sha in SAM_DEFS.items()),'real inherited SAM declaration drift')

class ListCallbackOwner:
    def __init__(self,root,manifest,*,parent,accepted,competing=()):
        self.root=root;d=self.data=read_json(manifest)
        need(set(d)=={'schema','version','public_parent','accepted_candidate','source','class_sha256','binding_sha256','definitions'} and
             d['schema']==1 and d['public_parent']==parent and d['accepted_candidate']==accepted,'list factory baseline drift')
        self.source=checked_file(root,d['source']);need(d['source']['path']==SOURCE,'callback factory source boundary drift')
        unreserved(self.source.read_text())
        self.defs=d['definitions'];need(set(self.defs)==TYPES and not TYPES&set(competing),'list factory definition scope/overlap')
        roles=set();generated=set()
        for typ,row in self.defs.items():
            need(set(row)=={'role','generated','generated_sha256','sha256','target_sha256','binding'} and
                 row['role'] in ROLES and row['role'] not in roles and
                 re.fullmatch(FACTORY+r'\$\d+',row['generated']) and row['generated'] not in generated,'callback role/alias drift')
            roles.add(row['role']);generated.add(row['generated'])
            need(set(row['binding'])=={'handle_kind','target','sam','factory_proto','instantiated_sam'} and
                 row['binding']['handle_kind'] in (5,6),'unsupported lambda binding')
            unreserved(typ,*map(str,row['binding'].values()))
            need(all(re.fullmatch('[0-9a-f]{64}',h) for h in (
                row['generated_sha256'],row['sha256'],row['target_sha256'],d['class_sha256'],d['binding_sha256'])),
                'invalid callback factory hash')
        need(roles==set(ROLES) and generated=={FACTORY+'$'+str(i) for i in range(25)},'callback alias scope drift')
        self.names={FACTORY}

    def compile(self,abi,cache,work,runner,*,javac=None,trace_abi=()):
        need(not trace_abi,'unexpected callback trace ABI')
        corrected=compiler_abi(abi,work)
        out=work/'program';out.mkdir()
        prefix=[javac,'-source','8','-target','8'] if javac else ['java','-jar',cache/'deps/ecj.jar','-8','-nowarn']
        runner(*prefix,'-proc:none','-encoding','UTF-8','-g','-cp',
               os.pathsep.join(map(str,(cache/'deps/api28.jar',corrected))),'-d',out,self.source)
        f=out/(PKG+FACTORY+'.class')
        need({p.relative_to(out).as_posix() for p in out.rglob('*.class')}=={PKG+FACTORY+'.class'},'callback factory class inventory drift')
        return f

    def verify(self,abi,cache,work,parent,final,runner,smali_cp):
        check_sam(parent);check_sam(final)
        work.mkdir();factory=self.compile(abi,cache,work,runner)
        need(digest(factory)==self.data['class_sha256'],'unexpected ECJ factory code')
        bound,evidence=bind_list(factory.read_bytes())
        proof=work/(FACTORY+'.class');proof.write_bytes(bound)
        need(digest(proof)==self.data['binding_sha256'] and
             evidence=={row['role']:row['binding'] for row in self.defs.values()},'unexpected JVM bootstrap binding')
        d8=work/'dex';d8.mkdir()
        runner('java','-Xmx512m','-cp',cache/'deps/r8.jar','com.android.tools.r8.D8',
               '--debug','--min-api','26','--lib',cache/'deps/api28.jar',
               '--lib',Path(shutil.which('java')).resolve().parents[1],'--classpath',work/'list-compiler-only.jar','--output',d8,proof)
        need({p.name for p in d8.iterdir()}=={'classes.dex'},'unexpected D8 proof inventory')
        decoded=work/'decoded'
        runner('java','-Xmx256m','-cp',smali_cp,'com.android.tools.smali.baksmali.Main','d','-a','26','-j','1',
               d8/'classes.dex','-o',decoded)
        expected={PKG+row['generated']+'.smali' for row in self.defs.values()}|{PKG+FACTORY+'.smali',ANNOTATION}
        need({p.relative_to(decoded).as_posix() for p in decoded.rglob('*.smali')}==expected and
             digest(decoded/ANNOTATION)==ANNOTATION_SHA,'unexpected D8 proof type inventory/metadata definition')
        targets=set()
        for typ,row in self.defs.items():
            rel=typ[1:-1]+'.smali';old=parent/rel;dest=final/rel;g=decoded/(PKG+row['generated']+'.smali')
            b=row['binding'];target=b['target'];kind=b['handle_kind'];targets.add(target)
            need(digest(g)==row['generated_sha256'] and digest(old)==row['sha256'] and digest(dest)==row['sha256'],
                 'list factory raw/parent/final adapter drift '+typ)
            need(canonical(g.read_text(),g.stem,typ,target,kind).encode()==old.read_bytes(),
                 'list factory adapter descriptor/capture/register/opcode drift '+typ)
            live_definition(parent,target,kind)
            need(hashlib.sha256(live_definition(final,target,kind)).hexdigest()==row['target_sha256'],'live callback body drift '+target)
        need(len(targets)==len(self.defs)==25,'ambiguous callback targets')
        print('PASS 25 typed Java factory D8 adapters, 14 static and 11 real virtual targets, exact definitions and reserved scope; never packages factory/aliases/SAM proof view',flush=True)
