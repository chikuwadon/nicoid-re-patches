"""Compare actual selected DEX bodies via the existing JVM projector."""
import argparse,hashlib,json,os,re,subprocess,sys,tempfile
from pathlib import Path
from zipfile import ZipFile,ZIP_STORED
M=re.compile(r'(?ms)^\.method [^\n]+\n.*?^\.end method$')
T='Le/e/a/ShortsBrowser;';OWNER='ShortsBrowser';HELPER='ShortsMetadata281'
SUPPORT={'ModernShorts$Item','PaidVideos','ShortsCard274','ShortsPostedTime272Kt','RuntimeLogic274'}
COUNT='commentCount277(Le/e/a/ModernShorts$Item;Lorg/json/JSONObject;Lorg/json/JSONObject;)V'
def need(ok,msg):
    if not ok:raise ValueError(msg)
def sha(p):return hashlib.file_digest(p.open('rb'),'sha256').hexdigest()
def h(s):return hashlib.sha256(s.encode()).hexdigest()
def run(*x):subprocess.run(list(map(str,x)),check=True)
def methods(text):return {v.splitlines()[0].split()[-1]:v for v in M.findall(text)}
def head(text):
    rows=[l for l in text.splitlines() if l.startswith(('.class ','.super '))]
    need(len(rows)==2 and rows[1]=='.super Ljava/lang/Object;','invalid slice hierarchy');return '\n'.join(rows)+'\n'
def main():
    p=argparse.ArgumentParser()
    for k in ('baseline','candidate','cache','repo'):p.add_argument(k,type=Path)
    p.add_argument('--manifest',type=Path,default=Path(__file__).resolve().parent.parent/'shorts-metadata.json')
    p.add_argument('--support-pins',type=Path,default=Path(__file__).with_name('shorts-metadata-support.json'))
    p.add_argument('--probe-support',type=Path);a=p.parse_args()
    cache=a.cache.resolve();repo=a.repo.resolve();m=json.loads(a.manifest.read_text());pins=json.loads(a.support_pins.read_text())
    need(sha(a.baseline)==m['public_parent']['sha256'],'public baseline hash drift')
    sys.path.insert(0,str(repo/'porting/tests'))
    from current_runtime_regression import test_inputs,CACHE_MANIFEST
    projector=test_inputs(cache,json.loads(CACHE_MANIFEST.read_text()));sys.path.insert(0,str(projector))
    from enjarify.parsedex import DexFile
    from enjarify.jvm import writeclass
    from enjarify.jvm.optimization import options
    cp=str(cache/'new/*');api=cache/'deps/api28.jar'
    def extract(mpp,d,names):
        d.mkdir();raw=d/'helper.dex'
        with ZipFile(mpp) as z:need(z.testzip() is None,'invalid MPP');raw.write_bytes(z.read('nicoid/helpers.mpe'))
        run('java','-Xmx220m','-cp',cp,'com.android.tools.smali.baksmali.Main','d','-a','26','-j','1','--classes',','.join('Le/e/a/'+n+';' for n in sorted(names)),raw,'-o',d/'decoded')
        return d/'decoded/e/e/a'
    with tempfile.TemporaryDirectory(prefix='nre-shorts-meta-') as t:
        root=Path(t);old=extract(a.baseline,root/'base',{OWNER})
        candidate=a.candidate if a.probe_support else extract(a.candidate,root/'candidate',SUPPORT|{OWNER,HELPER})
        supports=a.probe_support or candidate
        # Public date/response exact hashes equal the approved dev105 bodies.
        # Existing, unchanged current parser/item/comment support is shared.
        for n in SUPPORT:need(sha(supports/(n+'.smali'))==pins['support'][n],'support definition drift '+n)
        before=methods((old/(OWNER+'.smali')).read_text());after=methods((candidate/(OWNER+'.smali')).read_text())
        need(h(before[COUNT])==pins['public_comment'] and h(after[COUNT])==pins['approved_comment'],'pre-hook provenance drift')
        if a.probe_support:
            accepted=methods((supports/(OWNER+'.smali')).read_text());need(h(accepted[COUNT])==pins['approved_comment'],'approved pre-hook drift')
        rows=m['methods'][T]
        for sig,row in rows.items():
            need(h(before[sig])==row['before'] and h(after[sig])==row['after'],'metadata method pin drift')
            if a.probe_support:need(h(accepted[sig])==row['before'],'actual approved metadata old method drift')
        helper=candidate/(HELPER+'.smali');need(sha(helper)==m['generated_sha256'],'generated metadata helper drift')
        def project(d,name,owner_methods,new=False):
            reduced=root/d/'slice/e/e/a';reduced.mkdir(parents=True)
            text=(old/(OWNER+'.smali')).read_text()
            (reduced/(OWNER+'.smali')).write_text(head(text)+'\n'+'\n\n'.join(owner_methods)+'\n')
            if new:(reduced/helper.name).write_bytes(helper.read_bytes())
            for n in SUPPORT:
                f=supports/(n+'.smali');s=f.read_text()
                if n in ('ModernShorts$Item','ShortsPostedTime272Kt'):
                    (reduced/f.name).write_bytes(f.read_bytes());continue
                wanted={'PaidVideos':{'<clinit>()V','required(Ljava/lang/String;)Z','id(Ljava/lang/String;)Ljava/lang/String;'},
                        'RuntimeLogic274':{'commentCount(Lorg/json/JSONObject;Lorg/json/JSONObject;)I'},
                        'ShortsCard274':{'<clinit>()V','posted(Lorg/json/JSONObject;Lorg/json/JSONObject;Ljava/lang/String;)Ljava/lang/String;','readPosted(Lorg/json/JSONObject;)Ljava/lang/String;','parse(Ljava/lang/String;)Ljava/lang/String;'}}[n]
                mm=methods(s);need(wanted<=mm.keys(),'support method inventory')
                fields=[x for x in s.splitlines() if x.startswith('.field ')]
                (reduced/f.name).write_text(head(s)+'\n'.join(fields)+'\n\n'+'\n\n'.join(mm[x] for x in sorted(wanted))+'\n')
            dex=root/d/'slice.dex';run('java','-Xmx220m','-cp',cp,'com.android.tools.smali.smali.Main','a','-a','26','-j','1',root/d/'slice','-o',dex)
            jar=root/d/'projected.jar';classes=set()
            with ZipFile(jar,'w',ZIP_STORED) as z:
                for c in DexFile(dex.read_bytes()).classes:
                    n=c.name.decode('ascii');c.parseData();z.writestr(n+'.class',writeclass.toClassFile(c,options.NONE));classes.add(n)
            need(classes=={'e/e/a/'+n for n in SUPPORT|{OWNER}|({HELPER} if new else set())},'unsupported JVM projection inventory')
            return jar
        jars=[project('public','public',[before[COUNT],*[before[sig] for sig in rows]]),
              project('approved','approved',[after[COUNT],*[before[sig] for sig in rows]]),
              project('new','new',[after[COUNT],*[after[sig] for sig in rows]],True)]
        stub=root/'stubs/android/util/Log.java';stub.parent.mkdir(parents=True);stub.write_text(
            'package android.util;public class Log{public static final java.util.List<Object> events=new java.util.ArrayList<>();public static int d(String t,String m){events.add(java.util.Arrays.asList("log",t,m));return 1;}}')
        classes=root/'classes';classes.mkdir()
        run('java','-Xmx190m','-jar',cache/'deps/ecj.jar','-8','-nowarn','-encoding','UTF-8','-proc:none','-cp',api,'-d',classes,stub,Path(__file__).with_name('ShortsMetadataParity.java'))
        run('java','-Xmx240m','-cp',os.pathsep.join(map(str,(classes,api))),'ShortsMetadataParity',*jars)
    print('Actual DEX methods and exact shared existing parser/item support; JVM boundary fixtures only, no network',flush=True)
if __name__=='__main__':main()
