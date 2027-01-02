"""Actual public-parent DEX vs final generated bridge/menu DEX reflection oracle."""
import argparse,hashlib,os,json,re,subprocess,sys,tempfile
from pathlib import Path
from zipfile import ZipFile,ZIP_STORED
M=re.compile(r'(?ms)^\.method [^\n]+\n.*?^\.end method$')
OWNER='ModernShorts';HELPER='ModernShortsMenu280';T='Le/e/a/ModernShorts;'
def need(ok,msg):
    if not ok:raise ValueError(msg)
def sha(p):return hashlib.file_digest(p.open('rb'),'sha256').hexdigest()
def h(s):return hashlib.sha256(s.encode()).hexdigest()
def run(*x):subprocess.run(list(map(str,x)),check=True)
STUBS={
'android/content/Intent.java':'package android.content;public class Intent{public final String label;public Intent(String s){label=s;}}',
'android/util/Log.java':'package android.util;public class Log{public static int w(String t,String m){test.Boundary.events.add(java.util.Arrays.asList("log",t,m));return 3;}}',
'test/Boundary.java':'package test;public class Boundary {public static int fault;public static java.util.List<Object> events=new java.util.ArrayList<>();}',
}
PREFIX='package com.sauzask.nicoid;import java.util.*;import android.content.Intent;import test.Boundary;public class NicoidTopActivity{'
SIGNATURE=' void a(ArrayList rows,boolean category,String title,String summary,Intent intent,int action)'
BODY='''{ Boundary.events.add(Arrays.asList("target",rows==null,category,title,summary,intent==null?null:intent.label,action));
 if(Boundary.fault==1)throw new IllegalStateException("before append");
 if(rows!=null)rows.add("inserted:"+title);
 if(Boundary.fault==2)throw new IllegalArgumentException("after append"); }'''
VARIANTS=[PREFIX+'public static'+SIGNATURE+BODY+'}',
          PREFIX+'private static'+SIGNATURE+BODY+'}',
          PREFIX+'public'+SIGNATURE+BODY+'}',
          PREFIX+'public static void a(ArrayList rows,boolean category,String title,String summary,Intent intent,long action){} }',
          PREFIX+'static {if(System.currentTimeMillis()>0)throw new IllegalStateException("init");} public static'+SIGNATURE+BODY+'}',
          PREFIX+'}',
          None]
def main():
    ap=argparse.ArgumentParser()
    for n in ('baseline','candidate','cache','repo'):ap.add_argument(n,type=Path)
    ap.add_argument('--manifest',type=Path,default=Path(__file__).resolve().parent.parent/'modern-menu.json');ap.add_argument('--probe',action='store_true');a=ap.parse_args()
    cache=a.cache.resolve();repo=a.repo.resolve();m=json.loads(a.manifest.read_text())
    need(sha(a.baseline)==m['public_parent']['sha256'],'oracle must use real public parent')
    sys.path.insert(0,str(repo/'porting/tests'))
    from current_runtime_regression import test_inputs,CACHE_MANIFEST
    projector=test_inputs(cache,json.loads(CACHE_MANIFEST.read_text()))
    sys.path.insert(0,str(projector))
    from enjarify.parsedex import DexFile
    from enjarify.jvm import writeclass
    from enjarify.jvm.optimization import options
    cp=str(cache/'new/*');api=cache/'deps/api28.jar'
    def extract(mpp,d,names):
        d.mkdir();raw=d/'helper.dex'
        with ZipFile(mpp) as z:need(z.testzip() is None,'invalid MPP');raw.write_bytes(z.read('nicoid/helpers.mpe'))
        run('java','-Xmx220m','-cp',cp,'com.android.tools.smali.baksmali.Main','d','-a','26','-j','1','--classes',
            ','.join('Le/e/a/'+n+';' for n in names),raw,'-o',d/'decoded')
        return d/'decoded/e/e/a'
    def project(inp,d,new):
        d.mkdir();names=[OWNER,HELPER] if new else [OWNER]
        actual=inp if a.probe and new else extract(inp,d/'raw',names)
        src=actual/(OWNER+'.smali');text=src.read_text();blocks={v.splitlines()[0].split()[-1]:v for v in M.findall(text)}
        sig,row=next(iter(m['methods'][T].items()));method=blocks[sig]
        need(h(method)==row['after' if new else 'before'],'actual menu body hash drift')
        # Old code calls the existing original diagnostic leaf. New code
        # logs directly, so no unrelated source/runtime types are loaded.
        chosen=[method]
        if not new:chosen.append(blocks['log(Ljava/lang/Exception;)V'])
        head=[l for l in text.splitlines() if l.startswith(('.class ','.super '))]
        need(len(head)==2 and head[0].endswith(' '+T) and head[1]=='.super Ljava/lang/Object;','wrong menu owner')
        reduced=d/'slice/e/e/a';reduced.mkdir(parents=True)
        (reduced/src.name).write_text('\n'.join(head)+'\n\n'+'\n\n'.join(chosen)+'\n')
        if new:
            f=actual/(HELPER+'.smali');need(sha(f)==m['generated_sha256'],'generated menu hash drift');(reduced/f.name).write_bytes(f.read_bytes())
        dex=d/'slice.dex';run('java','-Xmx220m','-cp',cp,'com.android.tools.smali.smali.Main','a','-a','26','-j','1',d/'slice','-o',dex)
        jar=d/'projected.jar';classes=set()
        with ZipFile(jar,'w',ZIP_STORED) as z:
            for c in DexFile(dex.read_bytes()).classes:
                n=c.name.decode('ascii');c.parseData();z.writestr(n+'.class',writeclass.toClassFile(c,options.NONE));classes.add(n)
        need(classes=={'e/e/a/'+n for n in names},'unexpected projection inventory');return jar
    with tempfile.TemporaryDirectory(prefix='nre-menu-parity-') as t:
        root=Path(t);old=project(a.baseline,root/'old',False);new=project(a.candidate,root/'new',True)
        classes=root/'classes';classes.mkdir();stub=root/'stubs'
        for n,s in STUBS.items():
            p=stub/n;p.parent.mkdir(parents=True,exist_ok=True);p.write_text(s)
        source=Path(__file__).with_name('ModernMenuParity.java')
        run('java','-Xmx190m','-jar',cache/'deps/ecj.jar','-8','-nowarn','-proc:none','-cp',api,'-d',classes,*stub.rglob('*.java'),source)
        fixtures=[]
        for i,v in enumerate(VARIANTS):
            out=root/f'fixture-{i}';out.mkdir();f=out/'NicoidTopActivity.java';jar=out/'classes.jar'
            if v is not None:
                f.write_text(v);run('java','-Xmx160m','-jar',cache/'deps/ecj.jar','-8','-nowarn','-proc:none','-cp',classes,'-d',out,f)
            with ZipFile(jar,'w',ZIP_STORED) as z:
                for c in sorted(out.rglob('*.class')):z.write(c,c.relative_to(out).as_posix())
            fixtures.append(jar)
        run('java','-Xmx240m','-cp',classes,'ModernMenuParity',old,new,*fixtures)
    print('Exact public-parent actual method + old log vs generated DEX + bridge; JVM boundary fixtures, not device.',flush=True)
if __name__=='__main__':main()
