"""Identity ownership proof for one existing lifecycle implementation."""
import importlib.util
import os,re,shutil
from pathlib import Path
from owner import checked_file,digest,need,read_json

T='Le/e/a/ModernShorts$2;'
PKG='e/e/a/'
NAME='ModernShorts$2'
SOURCE='porting/source-ownership/java/batch8/e/e/a/ModernShorts$2.java'
PROOF='porting/revisions/v2.7.3-dev.105/tests/verify_lifecycle_trace.py'

class LifecycleOwner:
    def __init__(self,root,manifest,*,parent,accepted,competing=()):
        self.root=root;d=self.data=read_json(manifest)
        need(set(d)=={'schema','version','public_parent','accepted_candidate','source','proof','definitions'} and
             d['schema']==1 and d['public_parent']==parent and d['accepted_candidate']==accepted,
             'lifecycle owner baseline drift')
        self.source=checked_file(root,d['source']);proof=checked_file(root,d['proof'])
        need(d['source']['path']==SOURCE and d['proof']['path']==PROOF,'lifecycle source/proof scope drift')
        self.defs=d['definitions'];need(set(self.defs)=={T} and T not in set(competing),'lifecycle owner collision')
        row=self.defs[T]
        need(set(row)=={'sha256','generated_sha256','registration'} and row['registration']=='inherited-absent' and
             all(re.fullmatch('[0-9a-f]{64}',row[k]) for k in ('sha256','generated_sha256')),'lifecycle exact proof drift')
        sp=importlib.util.spec_from_file_location('exact_lifecycle_trace',proof);self.proof=importlib.util.module_from_spec(sp);sp.loader.exec_module(self.proof)
        self.names={NAME}

    def compile(self,abi,cache,work,runner,*,javac=None,trace_abi=()):
        need(not trace_abi,'unexpected lifecycle trace ABI')
        out=work/'program';out.mkdir()
        prefix=[javac,'-source','8','-target','8'] if javac else ['java','-jar',cache/'deps/ecj.jar','-8','-nowarn']
        runner(*prefix,'-g:lines,source','-encoding','UTF-8','-proc:none','-cp',
               os.pathsep.join(map(str,(abi,cache/'deps/api28.jar'))),'-d',out,self.source)
        rel=PKG+NAME+'.class'
        need({p.relative_to(out).as_posix() for p in out.rglob('*.class')}=={rel},'lifecycle compile inventory drift')
        return out/rel

    def verify(self,abi,cache,work,parent,final,runner,smali_cp):
        work.mkdir();program=self.compile(abi,cache,work,runner)
        d8=work/'dex';d8.mkdir()
        runner('java','-Xmx400m','-cp',cache/'deps/r8.jar','com.android.tools.r8.D8',
               '--debug','--min-api','26','--lib',cache/'deps/api28.jar',
               '--lib',Path(shutil.which('java')).resolve().parents[1],'--classpath',abi,'--output',d8,program)
        need({p.name for p in d8.iterdir()}=={'classes.dex'},'lifecycle proof D8 inventory drift')
        decoded=work/'decoded'
        runner('java','-Xmx240m','-cp',smali_cp,'com.android.tools.smali.baksmali.Main','d','-a','26','-j','1',
               d8/'classes.dex','-o',decoded)
        rel=PKG+NAME+'.smali';row=self.defs[T]
        need({p.relative_to(decoded).as_posix() for p in decoded.rglob('*.smali')}=={rel},'lifecycle proof type inventory drift')
        need(digest(parent/rel)==row['sha256']==digest(final/rel) and digest(decoded/rel)==row['generated_sha256'],
             'lifecycle raw parent/final/generated provenance drift')
        self.proof.verify(decoded/rel,parent/rel,T)
        # Never copy the Java-derived lifecycle into the output. The existing
        # type, debug metadata and all callbacks keep their real exact bytes.
