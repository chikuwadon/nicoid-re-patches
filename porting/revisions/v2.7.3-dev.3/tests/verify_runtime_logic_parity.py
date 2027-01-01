"""Project only actual, verified DEX leaf methods; compare old/new via host JVM.

Old MPP may be the pinned published stable 2.7.2 (unchanged target methods)
or the device-approved dev.2. The candidate must carry the real new type, the
old bridge definitions, and unchanged actual Item/PaidVideos supporting logic.
UI class initializers and unrelated methods are outside this host fixture.
"""
from pathlib import Path
from zipfile import ZipFile, ZIP_STORED
import argparse, hashlib, json, os, re, subprocess, sys, tempfile

ROOT = Path(__file__).resolve()
OLD_PINS = {
    'b617940948c72e23ea14cc536ff1400ea914a8967e928397958d550eac236c90': 'public 2.7.2',
    'd809d36a034a719bdfe94b7564e5d73423f35d44d1f800111e56bfb2dd1ceb19': 'approved 2.7.3-dev.2',
}
TARGETS = {
    'ShortsBrowser': {
        'randomRank(Ljava/lang/String;J)J': '0494db5e31f51aecc708e5b7e9dbb4f10e8db0483e30fbe63bb15c0c89cf15d9',
        'commentCount277(Le/e/a/ModernShorts$Item;Lorg/json/JSONObject;Lorg/json/JSONObject;)V': '9e66884e449b1f9fd3b858279d0385a5c4edd6be2a278ca64e69b0828befab5a',
    },
    'CatalogReorder98': {
        'folderMiddle(FI)Z': '00933ec0fbbb0842289373f8ba77cf550c0eb5868695642d192b59fe25418799',
        'canMoveInto(II)Z': 'aa43e3af4d02e4207284cff2d28f56d5ab9806fdb54b5fbe813c1aede1896e08',
    },
    'PlaylistCatalogD2': {
        'wraps(IIII)Z': 'c19e746907967779feaaa6cf3dec624e41396abf56639ee4260ca9f7fe927810',
    },
}
HELPER = 'RuntimeLogic274'
DELEGATES = {
    'randomRank(Ljava/lang/String;J)J': 'randomRank(Ljava/lang/String;J)J',
    'commentCount277(Le/e/a/ModernShorts$Item;Lorg/json/JSONObject;Lorg/json/JSONObject;)V':
        'commentCount(Lorg/json/JSONObject;Lorg/json/JSONObject;)I',
    'folderMiddle(FI)Z': 'folderMiddle(FI)Z',
    'canMoveInto(II)Z': 'canMoveInto(II)Z',
    'wraps(IIII)Z': 'wraps(IIII)Z',
}
METHOD = re.compile(r'(?ms)^\.method [^\n]+\n.*?^\.end method')
def sha(p): return hashlib.file_digest(p.open('rb'), 'sha256').hexdigest()
def body_hash(s): return hashlib.sha256(s.encode()).hexdigest()
def need(ok, msg):
    if not ok: raise AssertionError(msg)
def run(*args):
    subprocess.run(list(map(str,args)), check=True)
def selected(s, want):
    found = {}
    for m in METHOD.findall(s):
        sig = m.splitlines()[0].rsplit(' ',1)[-1]
        if sig in want:
            need(sig not in found,'duplicate method '+sig); found[sig]=m
    need(found.keys()==set(want),'method inventory '+str(set(want)-found.keys()))
    return found
def class_head(s, owner):
    cl = next(l for l in s.splitlines() if l.startswith('.class '))
    su = next(l for l in s.splitlines() if l.startswith('.super '))
    need(cl.endswith(' Le/e/a/'+owner+';') and su=='.super Ljava/lang/Object;', 'owner boundary '+owner)
    return cl+'\n'+su+'\n'
def project(mpp, side, cache, projector, is_new):
    work = side; work.mkdir()
    dex=work/'original.dex'; src=work/'original'; reduced=work/'slice/e/e/a'; reduced.mkdir(parents=True)
    with ZipFile(mpp) as z:
        need(z.testzip() is None and len(set(z.namelist()))==len(z.namelist()), 'MPP integrity')
        dex.write_bytes(z.read('nicoid/helpers.mpe'))
    original=set(TARGETS)|{'ModernShorts$Item','PaidVideos'}|({HELPER} if is_new else set())
    run('java','-Xmx220m','-cp',str(cache/'new/*'),'com.android.tools.smali.baksmali.Main',
        'd','-a','28','-j','1','--classes',','.join('Le/e/a/'+n+';' for n in sorted(original)),dex,'-o',src)
    actual=src/'e/e/a'
    need({p.stem for p in actual.glob('*.smali')}==original,'bad extracted inventory')
    proof={}
    for name,want in TARGETS.items():
        text=(actual/(name+'.smali')).read_text()
        methods=selected(text,want)
        for sig,m in methods.items():
            if not is_new:
                need(body_hash(m)==want[sig], 'old MPP method pin drift '+name+'->'+sig)
            else:
                link='Le/e/a/'+HELPER+';->'+DELEGATES[sig]
                need(m.count(link)==1,'expected exact helper delegation '+name+'->'+sig)
            proof[name+'->'+sig]=body_hash(m)
        (reduced/(name+'.smali')).write_text(class_head(text,name)+'\n\n'+'\n\n'.join(methods.values())+'\n')
    # Preserve the actual Item ABI and constructors; only unrelated PaidVideos
    # rendering paths are omitted. Actual required/id/clinit are projected, not stubbed.
    item=(actual/'ModernShorts$Item.smali').read_bytes(); (reduced/'ModernShorts$Item.smali').write_bytes(item)
    paid=(actual/'PaidVideos.smali').read_text()
    m=selected(paid,{'<clinit>()V','required(Ljava/lang/String;)Z','id(Ljava/lang/String;)Ljava/lang/String;'})
    fields=[l for l in paid.splitlines() if l.startswith('.field ')]
    (reduced/'PaidVideos.smali').write_text(class_head(paid,'PaidVideos')+'\n'+'\n'.join(fields)+'\n\n'+'\n\n'.join(m.values())+'\n')
    if is_new:
        (reduced/(HELPER+'.smali')).write_bytes((actual/(HELPER+'.smali')).read_bytes())
    testdex=work/'slice.dex'
    run('java','-Xmx160m','-cp',str(cache/'new/*'),'com.android.tools.smali.smali.Main',
        'a','-a','26','-j','1',work/'slice','-o',testdex)
    sys.path.insert(0,str(projector))
    from enjarify.parsedex import DexFile
    from enjarify.jvm import writeclass
    from enjarify.jvm.optimization import options
    jar=work/'projected.jar'; classes=set()
    with ZipFile(jar,'w',ZIP_STORED) as z:
        for c in DexFile(testdex.read_bytes()).classes:
            n=c.name.decode('ascii'); c.parseData(); z.writestr(n+'.class',writeclass.toClassFile(c,options.NONE))
            classes.add(n)
    need(classes=={'e/e/a/'+n for n in original},'projected program scope drift')
    return jar,proof,item,m
def main():
    ap=argparse.ArgumentParser()
    ap.add_argument('baseline',type=Path); ap.add_argument('candidate',type=Path)
    ap.add_argument('cache',type=Path); ap.add_argument('repo',type=Path)
    ap.add_argument('--self-check',action='store_true')
    a=ap.parse_args(); base,cand,cache,repo=(getattr(a,n).resolve() for n in ('baseline','candidate','cache','repo'))
    need(sha(base) in OLD_PINS,'unreviewed old oracle MPP')
    sys.path.insert(0,str(repo/'porting/tests'))
    from current_runtime_regression import test_inputs, CACHE_MANIFEST
    projector=test_inputs(cache,json.loads(CACHE_MANIFEST.read_text()))
    # Existing API jar contains the real Android JSONObject implementation.
    api=cache/'deps/api28.jar'
    with tempfile.TemporaryDirectory(prefix='nre-runtime-logic-') as d:
        w=Path(d)
        old,oldproof,item,paid=project(base,w/'old',cache,projector,False)
        new,newproof,newitem,newpaid=project(cand,w/'new',cache,projector,not a.self_check)
        need(item==newitem and paid==newpaid,'existing Item or supporting actual paid-video code changed')
        dst=w/'tests'; dst.mkdir()
        run('java','-Xmx160m','-jar',cache/'deps/ecj.jar','-8','-nowarn','-proc:none','-cp',api,'-d',dst,ROOT.with_name('RuntimeLogicParity.java'))
        run('java','-Xmx160m','-cp',os.pathsep.join(map(str,(dst,api))),'RuntimeLogicParity',old,new,str(not a.self_check).lower())
        print('Oracle',OLD_PINS[sha(base)],sha(base),'candidate',sha(cand),'old method hashes',json.dumps(oldproof,sort_keys=True))
        print('New bridge hashes',json.dumps(newproof,sort_keys=True))
if __name__=='__main__': main()
