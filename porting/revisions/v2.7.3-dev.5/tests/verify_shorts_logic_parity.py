"""Compare real old and new DEX Shorts methods and their unchanged data ABI."""
import argparse,hashlib,importlib.util,json,os,sys,tempfile
from pathlib import Path
from zipfile import ZipFile,ZIP_STORED

HERE=Path(__file__).resolve().parent
spec=importlib.util.spec_from_file_location('previous_leaf_oracle',HERE.parents[1]/'v2.7.3-dev.3/tests/verify_runtime_logic_parity.py')
previous=importlib.util.module_from_spec(spec);spec.loader.exec_module(previous)
need,run,selected,class_head=previous.need,previous.run,previous.selected,previous.class_head
def sha(p):return hashlib.file_digest(p.open('rb'),'sha256').hexdigest()
def h(s):return hashlib.sha256(s.encode()).hexdigest()

OLD_PINS={'b617940948c72e23ea14cc536ff1400ea914a8967e928397958d550eac236c90',
          '79eb3d24b9cf9e67244b1463d9dc7bddf30b2a05421ab7efee6307c70097f2a6'}
HELPER='ShortsLogic275'
SUPPORT={'ModernShorts$Item','ModernShorts$Home','ModernShorts$State','ModernShorts$Feed','PaidVideos'}

def project(mpp,work,cache,projector,manifest,new):
    work.mkdir();dex=work/'original.dex';src=work/'original';target=work/'slice/e/e/a';target.mkdir(parents=True)
    with ZipFile(mpp) as z:
        need(z.testzip() is None and len(set(z.namelist()))==len(z.namelist()),'archive integrity')
        dex.write_bytes(z.read('nicoid/helpers.mpe'))
    methods={typ[7:-1]:rows for typ,rows in manifest['methods'].items()}
    inventory=set(methods)|SUPPORT|({HELPER} if new else set())
    run('java','-Xmx240m','-cp',str(cache/'new/*'),'com.android.tools.smali.baksmali.Main',
        'd','-a','28','-j','1','--classes',','.join('Le/e/a/'+n+';' for n in sorted(inventory)),dex,'-o',src)
    actual=src/'e/e/a'
    need({p.stem for p in actual.glob('*.smali')}==inventory,'bad oracle owner inventory')
    for name,want in methods.items():
        s=(actual/(name+'.smali')).read_text();ms=selected(s,want)
        for sig,m in ms.items():
            need(h(m)==want[sig]['after' if new else 'before'],'actual method pin drift '+name+' '+sig)
        (target/(name+'.smali')).write_text(class_head(s,name)+'\n\n'+'\n\n'.join(ms.values())+'\n')
    support={}
    for name in SUPPORT:
        p=actual/(name+'.smali');s=p.read_text();support[name]=sha(p)
        # Keep complete actual Item and Feed implementations; Home/State only
        # need the original data fields accessed by the tested methods and their
        # actual constructors. Other UI/network field types are not projected.
        if name in ('ModernShorts$Item','ModernShorts$Feed'):
            (target/p.name).write_bytes(p.read_bytes());continue
        if name=='ModernShorts$Home':fields=['.field anchors:Ljava/util/LinkedHashSet;'];wants={'<init>()V'}
        elif name=='ModernShorts$State':fields=['.field feed:Le/e/a/ModernShorts$Feed;'];wants={'<init>()V'}
        else:
            fields=[line for line in s.splitlines() if line.startswith('.field ')]
            wants={'<clinit>()V','required(Ljava/lang/String;)Z','id(Ljava/lang/String;)Ljava/lang/String;'}
        need(all(f in s.splitlines() for f in fields),'oracle actual field drift')
        ms=selected(s,wants)
        (target/p.name).write_text(class_head(s,name)+'\n'+'\n'.join(fields)+'\n\n'+'\n\n'.join(ms.values())+'\n')
    if new:
        f=actual/(HELPER+'.smali')
        need(sha(f)==manifest['generated_sha256'],'actual new helper SHA drift')
        (target/f.name).write_bytes(f.read_bytes())
    sliced=work/'project.dex'
    run('java','-Xmx200m','-cp',str(cache/'new/*'),'com.android.tools.smali.smali.Main','a','-a','26','-j','1',work/'slice','-o',sliced)
    sys.path.insert(0,str(projector))
    from enjarify.parsedex import DexFile
    from enjarify.jvm import writeclass
    from enjarify.jvm.optimization import options
    jar=work/'project.jar';classes=set()
    with ZipFile(jar,'w',ZIP_STORED) as z:
        for c in DexFile(sliced.read_bytes()).classes:
            name=c.name.decode('ascii');c.parseData();z.writestr(name+'.class',writeclass.toClassFile(c,options.NONE));classes.add(name)
    need(classes=={'e/e/a/'+n for n in inventory},'projected class scope drift')
    return jar,support

def main():
    p=argparse.ArgumentParser()
    for name in ('baseline','candidate','cache','repo'):p.add_argument(name,type=Path)
    a=p.parse_args();base,candidate,cache,repo=(getattr(a,n).resolve() for n in ('baseline','candidate','cache','repo'))
    need(sha(base) in OLD_PINS,'unreviewed baseline')
    manifest=json.loads((HERE.parent/'shorts-logic.json').read_text())
    sys.path.insert(0,str(repo/'porting/tests'))
    from current_runtime_regression import test_inputs,CACHE_MANIFEST
    projector=test_inputs(cache,json.loads(CACHE_MANIFEST.read_text()))
    api=cache/'deps/api28.jar'
    with tempfile.TemporaryDirectory(prefix='nre-shorts-logic-') as td:
        t=Path(td)
        old,osup=project(base,t/'old',cache,projector,manifest,False)
        new,nsup=project(candidate,t/'new',cache,projector,manifest,True)
        need(osup==nsup,'existing Shorts data or paid-video definitions changed')
        out=t/'tests';out.mkdir()
        run('java','-Xmx180m','-jar',cache/'deps/ecj.jar','-8','-nowarn','-proc:none','-cp',api,'-d',out,HERE/'ShortsLogicParity.java')
        run('java','-Xmx240m','-cp',os.pathsep.join(map(str,(out,api))),'ShortsLogicParity',old,new)
        print('Exact old/new real DEX Shorts oracle',sha(base),sha(candidate),'unchanged supporting owners',len(osup),flush=True)
if __name__=='__main__':main()
