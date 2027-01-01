"""Compile the captured Java lambdas, but never package their old enclosing app code.

Only the D8-generated adapters are owned here. Their invoked methods are verified
in the current parent/final DEX, not replaced by pre-migration Java method bodies.
"""
import re, os, shutil
from pathlib import Path
from zipfile import ZipFile
from owner import checked_file, digest, need, read_json

PKG = 'e/e/a/'
MODERN = 'ModernShorts'
GENERATED = '.source "D8$$SyntheticClass"'
SHELLS = {'ModernShorts','ModernShorts$1','ModernShorts$2','ModernShorts$Feed','ModernShorts$Home',
          'ModernShorts$Item','ModernShorts$Result','ModernShorts$State','ShortsRules'}
META = re.compile(r'(?m)^# annotations\n\.annotation runtime Lcom/android/tools/r8/annotations/LambdaMethod;\n'
                  r'    holder = "(Le/e/a/ModernShorts;)"\n    method = "(lambda\$[0-9]+)"\n'
                  r'    proto = "(\([^"\n]*\)[^"\n]+)"\n\.end annotation\n\n\n')
def canonical(text, generated, accepted):
    a=META.search(text)
    need(a and len(META.findall(text))==1 and text.count(GENERATED)==1, 'unrecognized synthetic debug metadata')
    holder,method,proto=a.groups()
    call=holder+'->'+method+proto
    invokes=re.findall(r'(?m)^    invoke-static(?:/range)? \{[^}\n]*\}, ([^\n]+)$',text)
    need(invokes==[call], 'LambdaMethod metadata disagrees with actual SAM delegation')
    from_type='L'+PKG+generated+';'
    need(text.splitlines()[0]=='.class public final synthetic '+from_type, 'synthetic self descriptor')
    return META.sub('',text).replace(from_type,'L'+PKG+accepted+';'), method+proto

class CallbackOwner:
    def __init__(self,root,manifest,*,parent,accepted,competing=()):
        self.root=root
        self.data=d=read_json(manifest)
        need(set(d)=={'schema','version','public_parent','accepted_candidate','sources','definitions'} and
             d['schema']==1 and d['public_parent']==parent and d['accepted_candidate']==accepted,
             'captured adapter baseline drift')
        self.sources=[checked_file(root,s) for s in d['sources']]
        need([str(p.relative_to(root)) for p in self.sources]==[
            'extensions/extension/src/main/java/e/e/a/ModernShorts.java',
            'extensions/extension/src/main/java/e/e/a/ShortsRules.java'], 'unexpected callback source scope')
        self.defs=d['definitions']
        need(set(self.defs)=={'L'+PKG+MODERN+'$$ExternalSyntheticLambda'+str(i)+';' for i in range(32)} and
             not set(self.defs)&set(competing),'callback definition scope/overlap')
        seen=set()
        for typ,row in self.defs.items():
            need(set(row)=={'generated','generated_sha256','sha256','target'} and
                 re.fullmatch(r'ModernShorts\$[0-9]+', row['generated']) and
                 row['generated'] not in seen and all(re.fullmatch(r'[0-9a-f]{64}',row[k]) for k in ('sha256','generated_sha256')),
                 'callback alias or hash drift')
            seen.add(row['generated'])
        self.names={MODERN}
    def compile(self,abi,cache,work,runner,*,javac=None,trace_abi=()):
        need(not trace_abi,'unexpected callback trace ABI')
        out=work/'program';out.mkdir()
        prefix=[javac,'-source','8','-target','8'] if javac else ['java','-jar',cache/'deps/ecj.jar','-8','-nowarn']
        runner(*prefix,'-proc:none','-encoding','UTF-8','-g','-cp',
               os.pathsep.join(map(str,(cache/'deps/api28.jar',abi))),'-d',out,*self.sources)
        files={p.relative_to(out).as_posix() for p in out.rglob('*.class')}
        need(files=={PKG+n+'.class' for n in SHELLS}, 'callback source classfile or ABI helper inventory drift')
        return out

    def verify(self,abi,cache,work,parent,final,runner,smali_cp,*,stage=False):
        work.mkdir()
        out=self.compile(abi,cache,work,runner)
        # The D8 shell and helper ABI are proof inputs, NEVER runtime donors.
        jar=work/'projection.jar'
        with ZipFile(jar,'x') as z:
            for p in sorted(out.rglob('*.class')):
                z.write(p,p.relative_to(out).as_posix())
        d8=work/'dex';d8.mkdir()
        runner('java','-Xmx512m','-cp',cache/'deps/r8.jar','com.android.tools.r8.D8',
               '--debug','--min-api','26','--lib',cache/'deps/api28.jar',
               '--lib',Path(shutil.which('java')).resolve().parents[1],'--classpath',abi,'--output',d8,jar)
        need({x.name for x in d8.iterdir()}=={'classes.dex'},'unexpected callback proof output')
        decoded=work/'decoded'
        runner('java','-Xmx256m','-cp',smali_cp,'com.android.tools.smali.baksmali.Main','d','-a','26','-j','1',
               d8/'classes.dex','-o',decoded)
        expected_files={PKG+n+'.smali' for n in SHELLS|{row['generated'] for row in self.defs.values()}}
        annotation='com/android/tools/r8/annotations/LambdaMethod.smali'
        need(digest(decoded/annotation)=='580b7431e46832fc80a158ea731b7c047701383b9109606512ff5cad56d27df6',
             'unexpected D8 debugger annotation definition')
        expected_files.add(annotation)
        need({p.relative_to(decoded).as_posix() for p in decoded.rglob('*.smali')}==expected_files,'unexpected D8 callback projection class inventory')
        need(not stage or parent.resolve()!=final.resolve(),'never stage into the parent')
        finals={}
        products={}
        for typ,row in sorted(self.defs.items()):
            rel=typ[1:-1]+'.smali'; old=parent/rel; dest=final/rel; name=old.stem
            g=decoded/(PKG+row['generated']+'.smali')
            need(digest(g)==row['generated_sha256'] and digest(old)==row['sha256'] and digest(dest)==row['sha256'],
                 'D8 callback raw/parent/final proof drift '+name)
            canonical_def,target=canonical(g.read_text(),g.stem,name)
            need(canonical_def.encode()==old.read_bytes() and row['target']==target,'callback ABI/opcode/capture/frame mismatch '+name)
            finals[target]=typ
            products[dest]=canonical_def.encode()
        need(len(finals)==len(self.defs),'ambiguous callback targets')
        # Link to real implementations, not to stale historical Java.
        for tree in (parent,final):
            owner=(tree/(PKG+MODERN+'.smali')).read_text()
            for target in finals:
                need(len(re.findall(r'(?m)^\.method [^\n]*\bstatic\b [^\n]*'+re.escape(target)+r'$',owner))==1,
                     'missing live callback target '+target)
        if stage:
            # Assembly consumes the ECJ/D8-derived code here. The old definition
            # is only a regression oracle; never stage an enclosing Java body.
            for dest,data in products.items():
                dest.write_bytes(data)
        print('PASS 32 Java lambda-derived D8 adapters; all captures, targets, ABI, code and registers identical; excluded every historical enclosing body',flush=True)
