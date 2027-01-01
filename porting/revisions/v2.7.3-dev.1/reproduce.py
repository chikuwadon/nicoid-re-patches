"""Java/Kotlin phase 2: one live date parser from immutable public v2.7.2."""
import argparse,copy,hashlib,importlib.util,json,os,re,shutil,sys,tempfile
from pathlib import Path
from collections import Counter
from zipfile import ZipFile
HERE=Path(__file__).resolve().parent;REV=HERE.parent;ROOT=REV.parents[1]
def module(name,path):
    spec=importlib.util.spec_from_file_location(name,path);m=importlib.util.module_from_spec(spec)
    sys.path.insert(0,str(path.parent))
    try:spec.loader.exec_module(m)
    finally:sys.path.pop(0)
    return m
prior=module('runtime271',REV/'v2.6.7-dev.1/reproduce.py')
need,sha,run,census=prior.need,prior.sha,prior.run,prior.census
kt=module('kotlin_host',ROOT/'porting/source-ownership/kotlin_compiler.py')
reg=module('registry_editor273',REV/'v2.7.1-dev.3/registry_current.py')
BASE='b617940948c72e23ea14cc536ff1400ea914a8967e928397958d550eac236c90'
BYTES=12014018
OLD,VERSION='2.7.2','2.7.3-dev.1'
H='nicoid/helpers.mpe';M='META-INF/MANIFEST.MF';JVM=reg.REG+'.class'
CARD='Le/e/a/ShortsCard274;';NEW='Le/e/a/ShortsPostedTime272Kt;';VER='Le/e/a/PatchVersion237;'
NESTED={CARD[:-1]+x+';' for x in ('$BottomInk','$Grid','$Thumbnail')}
PROGRAM={CARD,NEW}|NESTED
MEMBERS={H,M,'classes.dex',JVM}
SIG='.method static parse(Ljava/lang/String;)Ljava/lang/String;'
DELEGATE='Le/e/a/ShortsPostedTime272Kt;->parse(Ljava/lang/String;Ljava/time/format/DateTimeFormatter;Ljava/time/format/DateTimeFormatter;)Ljava/lang/String;'
def load():
    p=json.loads((HERE/'ownership.json').read_text(),object_pairs_hook=prior.unique)
    need(p['schema']==1 and p['base']==BASE and p['version']==VERSION and set(p['program'])==PROGRAM and p['new_registration']==[NEW],
         'invalid mixed source owner declaration')
    for rel,digest in p['sources'].items():
        f=HERE/rel
        need(f.resolve()==f and f.is_relative_to(HERE) and sha(f)==digest,'mixed source drift '+rel)
    need(p['sources'].keys()=={'java/e/e/a/ShortsCard274.java','kotlin/e/e/a/ShortsPostedTime272.kt'},'unexpected source set')
    return p
def inputs(parent,work,cp):
    need(parent.stat().st_size==BYTES and sha(parent)==BASE,'public parent drift')
    result={}
    with ZipFile(parent) as z:
        need(z.testzip() is None and len(z.namelist())==len(set(z.namelist()))==156,'parent archive')
        need(NEW not in prior.bundle_definitions(z),'new class already owned by parent')
        for key,name in sorted(prior.KEYS.items()):
            dex=work/(key+'.dex');dex.write_bytes(z.read(name));tree=work/('before-'+key)
            api={'035':'23','037':'24','038':'26','039':'28'}[dex.read_bytes()[4:7].decode()]
            run('java','-Xmx600m','-cp',cp,prior.BAK,'d','-a',api,'-j','3',dex,'-o',tree)
            result[key]=(tree,dex)
    return result
def compile_sources(roots,work,cache,javac=None):
    load();out=work/'program'
    stdlib=kt.compile_kotlin(cache,HERE/'kotlin/e/e/a/ShortsPostedTime272.kt',out)
    abi=prior.make_abi(roots,work,constants=('e/e/a/IconMotion265:OVERFLOW:I=35',))
    prefix=[javac,'-source','8','-target','8'] if javac else ['java','-jar',cache/'deps/ecj.jar','-8','-nowarn']
    run(*prefix,'-g:none','-encoding','UTF-8','-proc:none','-cp',os.pathsep.join(map(str,[out,abi,cache/'deps/api28.jar',stdlib])),'-d',out,HERE/'java/e/e/a/ShortsCard274.java')
    need({'L'+f.relative_to(out).as_posix()[:-6]+';' for f in out.rglob('*.class')}==PROGRAM,
         'Java/Kotlin program inventory or stub leak')
    return out,abi,stdlib
def check_inherited_owners(roots):
    owner=module('phase1_inherited',ROOT/'porting/source-ownership/owner.py').load(
        ROOT,ROOT/'porting/canonical/2.7.1',inherited=True)
    for typ,row in owner.types.items():
        p=roots[row['dex']][0]/(typ[1:-1]+'.smali')
        need(sha(p)==row['final_sha256'],'inherited Java owner drift '+typ)
    print('PASS inherited CommentSearch268 source owners',flush=True)
def methods(s):
    return {x.splitlines()[0]:x for x in re.findall(r'(?ms)^\.method [^\n]+\n.*?^\.end method\n?',s)}
def verify_card(old,new):
    a,b=old.read_text(),new.read_text();am,bm=methods(a),methods(b)
    need(am.keys()==bm.keys() and {k for k in am if am[k]!=bm[k]}=={SIG},'UI method scope drift')
    rx=r'(?ms)^\.method [^\n]+\n.*?^\.end method\n?'
    need(re.sub(rx,'',a)==re.sub(rx,'',b) and bm[SIG].count(DELEGATE)==1,'Java ABI/bridge drift')
def verify_generated(roots,decoded,plan):
    got=census(decoded);need(set(got)==PROGRAM,'mixed D8 inventory')
    source=roots['helper'][0]
    for owner,record in plan['program'].items():
        rel=owner[1:-1]+'.smali'
        if record['before'] is None:
            need(not (source/rel).exists(),'duplicate Kotlin type')
        else:need(sha(source/rel)==record['before'],'parent source-owned definition drift '+owner)
        need(got[owner]==record['after'],'generated source-owned definition drift '+owner)
    verify_card(source/(CARD[1:-1]+'.smali'),decoded/(CARD[1:-1]+'.smali'))
    # The generated Kotlin body cannot call the reduced runtime. Metadata is
    # an existing application definition, not a newly packaged stdlib.
    body=(decoded/(NEW[1:-1]+'.smali')).read_text()
    need(set(re.findall(r'Lkotlin/[^;\s]+;',body))=={'Lkotlin/Metadata;'}
         and 'Lorg/jetbrains/' not in body and 'Lkotlinx/' not in body,'Kotlin runtime closure drift')
def raw(parent,cache,work,out,*,ui=None,extra_ui=(),leaves=None,version=VERSION,inherited_leaves=False,callbacks=()):
    ui_groups=([ui] if ui is not None else [])+list(extra_ui)
    need(version==VERSION or any(version==g.data['version'] for g in ui_groups) or
         (inherited_leaves and leaves is not None and version==leaves.data['version']),'unexpected successor version')
    need(not inherited_leaves or leaves is not None,'missing inherited leaf owner')
    if leaves is not None:
        need(version==leaves.data['version'] or (inherited_leaves and
             any(version==g.data['version'] and g.data['accepted_candidate']!=leaves.data['accepted_candidate'] for g in ui_groups)),
             'unexpected leaf successor version')
    owner_sets=[set(g.defs) for g in ui_groups]+[set(c.defs) for c in callbacks]
    if leaves is not None:owner_sets.append(leaves.additions|leaves.replacements)
    seen=set(PROGRAM)|{VER}
    for group in owner_sets:
        need(not seen&group,'competing current source owners')
        seen|=group
    plan=load();cp=prior.ensure(cache);roots=inputs(parent,work,cp);check_inherited_owners(roots)
    area=work/'mixed';area.mkdir();program,abi,stdlib=compile_sources(roots,area,cache)
    jar=area/'program.jar';prior.engine.jar_folder(program,jar)
    d8=area/'d8';d8.mkdir()
    run('java','-Xmx640m','-cp',cache/'deps/r8.jar','com.android.tools.r8.D8','--release','--min-api','26',
        '--lib',cache/'deps/api28.jar','--lib',Path(shutil.which('java')).resolve().parents[1],
        '--classpath',abi,'--classpath',stdlib,'--output',d8,jar)
    decoded=area/'decoded'
    run('java','-Xmx300m','-cp',cp,prior.BAK,'d','-a','26','-j','1',d8/'classes.dex','-o',decoded)
    verify_generated(roots,decoded,plan)
    for index,group in enumerate(ui_groups):
        check=work/('ui' if index==0 else 'ui-'+str(index));check.mkdir()
        ui_program=group.compile(abi,cache,check,run)
        ui_jar=check/'program.jar';prior.engine.jar_folder(ui_program,ui_jar)
        ui_d8=check/'d8';ui_d8.mkdir()
        run('java','-Xmx640m','-cp',cache/'deps/r8.jar','com.android.tools.r8.D8','--release','--min-api','26',
            '--lib',cache/'deps/api28.jar','--lib',Path(shutil.which('java')).resolve().parents[1],
            *[v for p in group.compiled_abi for v in ('--classpath',p)],
            '--classpath',abi,'--output',ui_d8,ui_jar)
        ui_decoded=check/'decoded'
        run('java','-Xmx300m','-cp',cp,prior.BAK,'d','-a','26','-j','1',ui_d8/'classes.dex','-o',ui_decoded)
        def canonicalize(tree):
            dex=check/'canonicalized.dex';result=check/'canonicalized'
            run('java','-Xmx300m','-cp',cp,'com.android.tools.smali.smali.Main','a','-a','28','-j','1',tree,'-o',dex)
            run('java','-Xmx300m','-cp',cp,prior.BAK,'d','-a','28','-j','1',dex,'-o',result)
            return result
        group.verify_generated(ui_decoded,roots['helper'][0],runner=run,canonicalize=canonicalize,cache=cache)
    donor=work/'donor';donor.mkdir()
    old,dex=roots['helper']
    for owner in (CARD,NEW,VER):
        rel=owner[1:-1]+'.smali';p=donor/rel;p.parent.mkdir(parents=True,exist_ok=True)
        if owner==VER:
            s=(old/rel).read_text();needle='"'+OLD+'"';need(s.count(needle)==1,'version anchor')
            p.write_text(s.replace(needle,'"'+version+'"'))
        else:shutil.copyfile(decoded/rel,p)
    replacements={CARD,VER};additions={NEW}
    if leaves is not None:
        area=work/'runtime-leaves';area.mkdir()
        leaves.apply(roots,donor,cache,area,cp,prior,run,abi=abi)
        replacements|=leaves.replacements;additions|=leaves.additions
    for group in ui_groups:group.verify_donors((donor,))
    need(not any((donor/(typ[1:-1]+'.smali')).exists() for cb in callbacks for typ in cb.defs),'competing callback donor')
    tool=work/'tool';tool.mkdir()
    run('java','-jar',cache/'deps/ecj.jar','-17','-nowarn','-proc:none','-cp',cp,'-d',tool,REV/'v2.6.3-dev.9/OverlayDex9.java')
    overlay=work/'overlay-helper';overlay.mkdir()
    data=prior.engine.dex_set(dex,old,overlay,donor,replacements,additions,cp,tool)
    need(all(int.from_bytes(data[i:i+4],'little')<=65536-8192 for i in (64,80,88)),'DEX capacity')
    before,after=census(old),census(overlay/'after')
    for group in ui_groups:group.verify_final(overlay/'after')
    if leaves is not None:leaves.verify_final(overlay/'after')
    for index,cb in enumerate(callbacks):
        cb.verify(abi,cache,work/('callback-'+str(index)),old,overlay/'after',run,cp)
    need(not set(before)-set(after) and {n for n in after if before.get(n)!=after[n]}==replacements|additions,'unexpected actual helper delta')
    pins={n:{'before':before.get(n),'after':after[n]} for n in sorted(replacements|additions)}
    with ZipFile(parent) as source,ZipFile(out,'x') as dest:
        changes=reg.edit_registry(source,additions,cache,work,cp,tool,run,parent_pin=plan['registry_parent'])
        mf=source.read(M);needle=('\r\nVersion: '+OLD+'\r\n').encode()
        need(mf.count(needle)==1,'manifest version anchor')
        changes.update({H:data,M:mf.replace(needle,('\r\nVersion: '+version+'\r\n').encode())})
        dest.comment=source.comment
        for i in source.infolist():dest.writestr(copy.copy(i),changes.get(i.filename,source.read(i)),compresslevel=9)
    return pins
def verify_members(parent,candidate,*,version=VERSION,extra_additions=()):
    with ZipFile(parent) as a,ZipFile(candidate) as b:
        need(a.namelist()==b.namelist() and b.testzip() is None,'archive shape')
        need({k for k in a.namelist() if a.read(k)!=b.read(k)}==MEMBERS,'unreviewed archive scope')
        need(len(a.namelist())==156 and len(set(a.namelist()))==156,'archive member count')
        need(b.read(M)==a.read(M).replace(('\r\nVersion: '+OLD+'\r\n').encode(),('\r\nVersion: '+version+'\r\n').encode()),'unexpected manifest change')
        ca,cb=map(Counter,(prior.bundle_definitions(a),prior.bundle_definitions(b)))
        need(not ca-cb and cb-ca==Counter({t:1 for t in {NEW}|set(extra_additions)}) and all(cb[t]==1 for t in {NEW}|set(extra_additions)),'program/registration inventory drift')
def build(parent,cache,out,initialize=False):
    need(out.resolve()==out and not out.exists() and not out.is_relative_to(cache),'unsafe output')
    with tempfile.TemporaryDirectory(dir=out.parent) as td:
        work=Path(td);raw_mpp=work/'raw.mpp';pins=raw(parent,cache,work,raw_mpp);digest=sha(raw_mpp)
        lock={} if initialize else json.loads((HERE/'candidate.json').read_text())
        need(initialize or (lock['owners']==pins and lock['raw']==digest),'unreviewed canonical output')
        pack=module('pack273',REV/'v2.6.4-dev.19/reproduce.py')
        if initialize:pack.pack(REV/'v2.6.4-dev.19',cache,raw_mpp,digest,out)
        else:pack.pack(REV/'v2.6.4-dev.19',cache,raw_mpp,digest,out,parent=parent,parent_sha=BASE,output_sha=lock['mpp'])
        verify_members(parent,out)
        with ZipFile(raw_mpp) as a,ZipFile(out) as b:need(a.namelist()==b.namelist() and all(a.read(k)==b.read(k) for k in a.namelist()),'compression drift')
        result={'owners':pins,'raw':digest,'mpp':sha(out),'bytes':out.stat().st_size}
        need(initialize or lock==result,'canonical candidate mismatch')
        print('CANDIDATE',json.dumps(result,sort_keys=True),flush=True)
        if initialize:(HERE/'candidate.json').write_text(json.dumps(result,sort_keys=True,indent=2)+'\n')
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('parent',type=Path);p.add_argument('cache',type=Path);p.add_argument('out',type=Path);p.add_argument('--initialize',action='store_true');a=p.parse_args()
    build(a.parent,a.cache,a.out,a.initialize)
