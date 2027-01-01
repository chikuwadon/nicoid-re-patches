"""Independent playback-tab return candidate; build from immutable public source parent."""
import argparse,copy,hashlib,importlib.util,json,os,shutil,sys,tempfile
from pathlib import Path
from zipfile import ZipFile
from edit import EDITS,HELPER,NATIVE,READY,RETURN,SERVICE,VER,apply
HERE=Path(__file__).resolve().parent; REV=HERE.parent; ROOT=REV.parents[1]
sys.path.insert(0,str(REV/'v2.7.3-dev.8'))
spec=importlib.util.spec_from_file_location('accepted_batch6',REV/'v2.7.3-dev.8/reproduce.py')
base=importlib.util.module_from_spec(spec);spec.loader.exec_module(base)
sys.path.pop(0)
previous=base.previous;sha,need,run=base.sha,base.need,base.run
VERSION='2.7.3-dev.100'
ADDED={'Le/e/a/PlaybackTabReturn;','Le/e/a/PlaybackTabReturn$Card;'}
PIN={'root':'607435ecaa8f6f6ba16d24d5d07f95efd6eb761c024d41941aa55a0259174e33',
     'host':'81cce8bb2cac40a23f8f42bf34e0db5494525eeb98b222800b91fb5d9857deda',
     'count':1848,'ops':582,'set':'e3e4fa995b5f15e3b5a75b5822b96dcdba57ac5f720b33962c8da9f49ac89c27'}
ABI=('VideoTabInlineController248','DirectBackground235','PlaybackReturn','HistoryRules','PopupReturn244','PopupReturn244$Pending','UiDialogs','DynamicTheme','PressFeedback','UiStrings','VideoMiniPlayer','PanelUi')
KEYS={'helper':'nicoid/helpers.mpe','native':'nicoid/method-delta.dex'}
def compile_bridge(helper,donor,cache,work,cp,javac=None):
    abi_root=work/'abi';abi_root.mkdir()
    for name in ABI:
        rel=Path('e/e/a')/(name+'.smali')
        source=donor/rel if name=='VideoTabInlineController248' else helper/rel
        dest=abi_root/rel;dest.parent.mkdir(parents=True,exist_ok=True);shutil.copyfile(source,dest)
    abi=work/'abi.jar'
    run(sys.executable,'-B',REV/'v2.6.5-dev.12/compile_abi.py',ROOT/'porting/tools/helper_compile_stubs.py',abi_root,abi)
    program=work/'program';program.mkdir()
    command=[javac,'--release','8'] if javac else ['java','-jar',cache/'deps/ecj.jar','-8','-nowarn']
    run(*command,'-g:none','-encoding','UTF-8','-proc:none','-cp',str(abi)+os.pathsep+str(cache/'deps/api28.jar'),'-d',program,HERE/'java/e/e/a/PlaybackTabReturn.java')
    need({'L'+p.relative_to(program).as_posix()[:-6]+';' for p in program.rglob('*.class')}==ADDED,'Java program scope')
    if javac:return
    jar=work/'program.jar';previous.prior.engine.jar_folder(program,jar)
    d8=work/'d8';d8.mkdir()
    run('java','-Xmx500m','-cp',cache/'deps/r8.jar','com.android.tools.r8.D8','--release','--min-api','26',
        '--lib',cache/'deps/api28.jar','--lib',Path(shutil.which('java')).resolve().parents[1],
        '--classpath',abi,'--output',d8,jar)
    generated=work/'generated';run('java','-Xmx300m','-cp',cp,previous.prior.BAK,'d','-a','26','-j','1',d8/'classes.dex','-o',generated)
    need(set(previous.prior.census(generated))==ADDED,'D8 program scope')
    for f in generated.rglob('*.smali'):
        dest=donor/f.relative_to(generated);dest.parent.mkdir(parents=True,exist_ok=True);shutil.copyfile(f,dest)
def base_raw(parent,cache,work):
    work.mkdir()
    lock=json.loads((base.HERE/'candidate.json').read_text())
    ui,groups,seq,callback,factory,lists=base.owners()
    raw=work/'raw.mpp'
    pins=previous.raw(parent,cache,work,raw,ui=ui,extra_ui=groups,leaves=seq,version=base.VERSION,inherited_leaves=True,callbacks=(callback,factory,lists))
    need(pins==lock['owners'] and sha(raw)==lock['raw'],'dev.8 canonical base mismatch')
    return raw
def overlay(source,cache,work,out,javac=None):
    lock=json.loads((base.HERE/'candidate.json').read_text())
    need(sha(source) in {lock['raw'],lock['mpp']},'unapproved dev.8 base')
    cp=previous.prior.ensure(cache)
    roots={};dexs={}
    with ZipFile(source) as z:
        for key,n in KEYS.items():
            dex=work/(key+'.dex');dex.write_bytes(z.read(n));root=work/('before-'+key)
            api={'035':'23','037':'24','038':'26','039':'28'}[dex.read_bytes()[4:7].decode()]
            run('java','-Xmx600m','-cp',cp,previous.prior.BAK,'d','-a',api,'-j','3',dex,'-o',root)
            roots[key]=root;dexs[key]=dex
    donor=work/'donor';apply(roots,donor)
    compile_bridge(roots['helper'],donor,cache,work,cp,javac)
    if javac:return
    tool=work/'tool';tool.mkdir()
    run('java','-jar',cache/'deps/ecj.jar','-17','-nowarn','-proc:none','-cp',cp,'-d',tool,REV/'v2.6.3-dev.9/OverlayDex9.java')
    changes={}
    for key,n in KEYS.items():
        names={HELPER,RETURN,VER} if key=='helper' else {NATIVE,READY,SERVICE}
        add=ADDED if key=='helper' else set()
        selected=work/('donor-'+key);selected.mkdir()
        for typ in {'L'+x+';' for x in names}|add:
            rel=Path(typ[1:-1]+'.smali')
            dest=selected/rel;dest.parent.mkdir(parents=True,exist_ok=True);shutil.copyfile(donor/rel,dest)
        area=work/('overlay-'+key);area.mkdir()
        changes[n]=previous.prior.engine.dex_set(dexs[key],roots[key],area,selected,{'L'+x+';' for x in names},add,cp,tool)
        need(all(int.from_bytes(changes[n][i:i+4],'little')<65536 for i in (64,80,88)),'DEX capacity')
    with ZipFile(source) as z,ZipFile(out,'x') as dst:
        changes.update(previous.reg.edit_registry(z,ADDED,cache,work,cp,tool,run,parent_pin=PIN))
        meta=z.read('META-INF/MANIFEST.MF')
        need(meta.count(b'\r\nVersion: 2.7.3-dev.8\r\n')==1,'version anchor')
        changes['META-INF/MANIFEST.MF']=meta.replace(b'\r\nVersion: 2.7.3-dev.8\r\n',b'\r\nVersion: 2.7.3-dev.100\r\n')
        dst.comment=z.comment
        for i in z.infolist():dst.writestr(copy.copy(i),changes.get(i.filename,z.read(i)),compresslevel=9)
    print('PASS limited DEX owner changes and dual registry',flush=True)
def build(parent,cache,out,initialize=False):
    with tempfile.TemporaryDirectory(dir=out.parent) as t:
        area=Path(t);raw=base_raw(parent,cache,area/'accepted')
        work=area/'fix';work.mkdir();candidate=area/'candidate.mpp'
        overlay(raw,cache,work,candidate)
        digest=sha(candidate)
        pack=base.module('pack_tabreturn',REV/'v2.6.4-dev.19/reproduce.py')
        pack.pack(REV/'v2.6.4-dev.19',cache,candidate,digest,out)
        result={'raw':digest,'mpp':sha(out),'bytes':out.stat().st_size}
        if initialize:(HERE/'candidate.json').write_text(json.dumps(result,indent=2)+'\n')
        else:need(result==json.loads((HERE/'candidate.json').read_text()),'candidate identity')
        print(result,flush=True)
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('parent',type=Path);p.add_argument('cache',type=Path);p.add_argument('out',type=Path)
    p.add_argument('--initialize',action='store_true');p.add_argument('--accepted-dev8',action='store_true')
    a=p.parse_args()
    if a.accepted_dev8:
        with tempfile.TemporaryDirectory(dir=a.out.parent) as t:overlay(a.parent.resolve(),a.cache.resolve(),Path(t),a.out.resolve())
    else:build(a.parent.resolve(),a.cache.resolve(),a.out.resolve(),a.initialize)
