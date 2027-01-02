"""UI-only successor of the approved isolated playback candidate."""
import argparse,copy,importlib.util,json,os,re,shutil,sys,tempfile
from pathlib import Path
from zipfile import ZipFile
HERE=Path(__file__).resolve().parent; REV=HERE.parent; ROOT=REV.parents[1]
OLD=REV/'v2.7.3-dev.101'
BASE100=REV/'v2.7.3-dev.100'
sys.path.insert(0,str(BASE100))
spec=importlib.util.spec_from_file_location('approved_playback',BASE100/'reproduce.py')
old=importlib.util.module_from_spec(spec);spec.loader.exec_module(old)
sha,need,run=old.sha,old.need,old.run
spec101=importlib.util.spec_from_file_location('previous_ui',OLD/'reproduce_ui.py')
previous_ui=importlib.util.module_from_spec(spec101);spec101.loader.exec_module(previous_ui)
BRIDGE='e/e/a/PlaybackTabReturn'; CARD=BRIDGE+'$Card'; VER=old.VER
ENTRY='nicoid/helpers.mpe'
EXPECTED={'L'+CARD+';','L'+VER+';'}
VERSION='2.7.3-dev.102'

def compile_ui(helper,donor,cache,work,cp):
    controller=Path(old.HELPER+'.smali')
    dest=donor/controller;dest.parent.mkdir(parents=True,exist_ok=True)
    shutil.copyfile(helper/controller,dest)
    old_here,old_abi=old.HERE,old.ABI
    try:
        old.HERE=HERE;old.ABI=old_abi+('FeedbackMedia','MediaArtwork248','DialogColors')
        old.compile_bridge(helper,donor,cache,work,cp)
    finally:old.HERE,old.ABI=old_here,old_abi

def methods(s):
    return {m.group(1):m.group() for m in re.finditer(r'^\.method [^\n]* ([^\s]+)\n(?s:.*?)^\.end method$',s,re.M)}

def verify_button(ctor):
    # Decode the constant dp arguments in the real compiled constructor,
    # rather than accepting a textual reference to a padding setter.
    values={}; pending=None; observed={}
    names={'setPaddingRelative':(('dp',24),('dp',8),('dp',24),('dp',8)),
           'setMinHeight':(('dp',48),),'setMinimumHeight':(('dp',48),),
           'setCompoundDrawablePadding':(('dp',8),),'setSingleLine':(0,)}
    for row in ctor.splitlines():
        row=row.strip()
        m=re.fullmatch(r'const(?:/4|/16)? (v\d+), (-?0x[0-9a-f]+|\d+)',row)
        if m:values[m[1]]=int(m[2],0);continue
        m=re.fullmatch(r'move(?:/from16|/16)? (v\d+), (v\d+)',row)
        if m:values[m[1]]=values.get(m[2]);continue
        m=re.fullmatch(r'move-result (v\d+)',row)
        if m:values[m[1]]=pending;pending=None;continue
        if row.startswith('invoke-'):
            pending=None
            m=re.match(r'invoke-\w+ \{([^}]*)\}, (.*)',row)
            if not m:continue
            args=m[1].split(', ');target=m[2]
            if 'PlaybackTabReturn;->access$0(Landroid/content/Context;I)I' in target:
                pending=('dp',values.get(args[-1]))
            elif target.startswith('Landroid/widget/Button;->'):
                name=target.split('->')[1].split('(')[0]
                if name in names:observed[name]=tuple(values.get(arg) for arg in args[1:])
    need(observed==names,'compiled button dimensions: '+str(observed))
    need(ctor.index('Landroid/widget/Button;->setBackground(')<ctor.index('Landroid/widget/Button;->setPaddingRelative('),
         'button padding is reset by background')
    need(re.search(r'const/4 (v\d+), -0x2\s+invoke-direct \{v\d+, \1, \1\}, Landroid/widget/LinearLayout\$LayoutParams;-><init>\(II\)V',ctor),
         'button must wrap content in both axes')

def overlay(approved,cache,work,out):
    lock=json.loads((OLD/'candidate.json').read_text())
    need(sha(approved) in {lock['raw'],lock['mpp']},'unexpected dev.101')
    cp=old.previous.prior.ensure(cache)
    dex=work/'helper.dex';root=work/'before'
    with ZipFile(approved) as z:dex.write_bytes(z.read(ENTRY))
    run('java','-Xmx600m','-cp',cp,old.previous.prior.BAK,'d','-a','26','-j','3',dex,'-o',root)
    donor=work/'donor'
    compile_ui(root,donor,cache,work,cp)
    # The outer helper carries the session ownership and lifecycle contract.
    # Its exact compiled definitions must be unchanged; never package it.
    a=(root/(BRIDGE+'.smali')).read_text(); b=(donor/(BRIDGE+'.smali')).read_text()
    need(a==b,'outer session owner compiled definition changed')
    oldcard=methods((root/(CARD+'.smali')).read_text())
    newcard=methods((donor/(CARD+'.smali')).read_text())
    for name in ('onClick(Landroid/view/View;)V','onAttachedToWindow()V','onDetachedFromWindow()V','run()V'):
        need(oldcard[name]==newcard[name],f'UI-only lifecycle/action drift: {name}')
    selected=work/'selected'; selected.mkdir()
    for name in (CARD,VER):
        rel=Path(name+'.smali');dest=selected/rel;dest.parent.mkdir(parents=True,exist_ok=True)
        if name==CARD:shutil.copyfile(donor/rel,dest)
        else:
            body=(root/rel).read_text()
            need(body.count('"2.7.3-dev.101"')==1,'version anchor')
            dest.write_text(body.replace('"2.7.3-dev.101"','"2.7.3-dev.102"'))
    tool=work/'tool';tool.mkdir()
    run('java','-jar',cache/'deps/ecj.jar','-17','-nowarn','-proc:none','-cp',cp,'-d',tool,REV/'v2.6.3-dev.9/OverlayDex9.java')
    area=work/'overlay';area.mkdir()
    helper=old.previous.prior.engine.dex_set(dex,root,area,selected,EXPECTED,set(),cp,tool)
    need(all(int.from_bytes(helper[i:i+4],'little')<65536 for i in (64,80,88)),'DEX capacity')
    with ZipFile(approved) as z,ZipFile(out,'x') as dst:
        mf=z.read('META-INF/MANIFEST.MF')
        need(mf.count(b'\r\nVersion: 2.7.3-dev.101\r\n')==1,'manifest version')
        changes={ENTRY:helper,'META-INF/MANIFEST.MF':mf.replace(b'\r\nVersion: 2.7.3-dev.101\r\n',b'\r\nVersion: 2.7.3-dev.102\r\n')}
        dst.comment=z.comment
        for i in z.infolist():dst.writestr(copy.copy(i),changes.get(i.filename,z.read(i)),compresslevel=9)
    print('PASS two UI/version owners only; outer session owner, action and attach/detach bytecode unchanged',flush=True)

def verify(approved,candidate,cache,apk=None):
    cp=old.previous.prior.ensure(cache)
    with ZipFile(approved) as a,ZipFile(candidate) as b:
        need(a.namelist()==b.namelist(),'archive inventory')
        need({n for n in a.namelist() if a.read(n)!=b.read(n)}=={ENTRY,'META-INF/MANIFEST.MF'},'unexpected archive member change')
    with tempfile.TemporaryDirectory() as t:
        area=Path(t)
        roots=[]
        for i,p in enumerate((approved,candidate)):
            d=area/(str(i)+'.dex');root=area/str(i);roots.append(root)
            with ZipFile(p) as z:d.write_bytes(z.read(ENTRY))
            run('java','-Xmx600m','-cp',cp,old.previous.prior.BAK,'d','-a','26','-j','3',d,'-o',root)
        a,b=map(old.previous.prior.census,roots)
        need(a.keys()==b.keys(),'helper definitions changed')
        diff={n for n in a if (roots[0]/(n[1:-1]+'.smali')).read_bytes()!=(roots[1]/(n[1:-1]+'.smali')).read_bytes()}
        need(diff==EXPECTED,'helper owners changed: '+str(diff))
        m=[methods((r/(CARD+'.smali')).read_text()) for r in roots]
        for n in ('onClick(Landroid/view/View;)V','onAttachedToWindow()V','onDetachedFromWindow()V','run()V'):
            need(m[0][n]==m[1][n],f'control behavior changed: {n}')
        card=(roots[1]/(CARD+'.smali')).read_text()
        ctor=m[1]['<init>(Landroid/content/Context;Ljava/lang/Object;Ljava/lang/String;Landroid/app/Service;)V']
        verify_button(ctor)
        for token in ('renderMode','refreshArtwork','displayedThumbnail','cachedThumbnail','infoThumbnail','blurredCrop','boxBlur','FeedbackMedia;->art','MediaArtwork248;->key','setFilterBitmap','setMinimumHeight','setCompoundDrawablesRelative','PressFeedback;->neutral','0x7f0801b2','"B1"','"i0"','"thumbImage"','"e.e.a.y0"'):
            need(token in card,'missing UI contract '+token)
        need('glassPref27' not in card,'Glass preference must not gate backdrop')
        for token in ('setMinHeight','setMinimumWidth','setCompoundDrawablePadding','setSingleLine'):
            need(token in ctor,'button sizing contract '+token)
        for token in ('Ljava/net/','Lokhttp3/','Ljava/io/','Landroid/view/PixelCopy;','Landroid/view/SurfaceView;','->recycle()','->loadCandidate('):
            need(token not in card,'unexpected background side effect '+token)
        if apk:
            found=False
            with ZipFile(apk) as z:
                for i,n in enumerate(z.namelist()):
                    if not re.fullmatch(r'classes(?:\d+)?\.dex',n):continue
                    d=area/(str(i)+'-apk.dex');d.write_bytes(z.read(n))
                    root=area/(str(i)+'-apk')
                    run('java','-Xmx600m','-cp',cp,old.previous.prior.BAK,'d','-a','26','-j','2','--classes','L'+CARD+';',d,'-o',root)
                    f=root/(CARD+'.smali')
                    if f.is_file():
                        need(not found,'duplicate Card in APK');found=True
                        need('->refreshArtwork(' in f.read_text() and '->renderMode(' in f.read_text(),'applied UI hooks missing')
            need(found,'Card missing in applied APK')
    print('PASS archive and full helper DEX equality outside Card/version; same control methods; no network/capture',flush=True)

def main(cache,work,approved=None,javac=None,initialize=False):
    ci=old.base.module('isolated_ui_ci',ROOT/'porting/patcher-compat/ci/current_build.py')
    contract,_,_=ci.load(ROOT)
    need(contract['version']=='2.7.3-dev.8','accepted base changed')
    work.mkdir(parents=True,exist_ok=False)
    if javac:
        parent=ci.fetch(cache,contract['public_parent'])
        cp=old.previous.prior.ensure(cache,full=False)
        area=work/'public';area.mkdir();roots=old.previous.inputs(parent,area,cp)
        c=roots['helper'][0]/(old.HELPER+'.smali');c.write_text(old.EDITS[old.HELPER](c.read_text()))
        abi=old.previous.prior.make_abi(roots,work)
        program=work/'program';program.mkdir()
        run(javac,'--release','8','-g:none','-encoding','UTF-8','-proc:none','-cp',os.pathsep.join(map(str,[abi,cache/'deps/api28.jar'])),'-d',program,HERE/'java/e/e/a/PlaybackTabReturn.java')
        need({'L'+p.relative_to(program).as_posix()[:-6]+';' for p in program.rglob('*.class')}==old.ADDED,'traced program scope')
        print('PASS actual UI Java source traced');return
    if approved is None:
        parent=ci.fetch(cache,contract['public_parent'])
        raw8=old.base_raw(parent,cache,work/'accepted8')
        raw100=work/'accepted100.mpp';area=work/'old';area.mkdir()
        old.overlay(raw8,cache,area,raw100)
        need(sha(raw100)==json.loads((BASE100/'candidate.json').read_text())['raw'],'dev.100 source recreation')
        approved=work/'accepted101.mpp';area=work/'previous-ui';area.mkdir()
        previous_ui.overlay(raw100,cache,area,approved)
        need(sha(approved)==json.loads((OLD/'candidate.json').read_text())['raw'],'dev.101 source recreation')
    raw=work/'raw.mpp';area=work/'ui';area.mkdir();overlay(approved,cache,area,raw)
    pack=old.base.module('pack_tab_ui',REV/'v2.6.4-dev.19/reproduce.py')
    candidate=work/f'patches-{VERSION}.mpp'
    pack.pack(REV/'v2.6.4-dev.19',cache,raw,sha(raw),candidate)
    lock={'raw':sha(raw),'mpp':sha(candidate),'bytes':candidate.stat().st_size}
    with ZipFile(raw) as a,ZipFile(candidate) as b:need(a.namelist()==b.namelist() and all(a.read(n)==b.read(n) for n in a.namelist()),'compression drift')
    verify(approved,candidate,cache)
    if initialize:(HERE/'candidate.json').write_text(json.dumps(lock,indent=2)+'\n')
    else:need(lock==json.loads((HERE/'candidate.json').read_text()),'candidate identity')
    print('PASS candidate',lock,flush=True)
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('cache',type=Path);p.add_argument('work',type=Path);p.add_argument('--approved',type=Path);p.add_argument('--javac',type=Path);p.add_argument('--initialize',action='store_true')
    a=p.parse_args();main(a.cache.resolve(),a.work.resolve(),a.approved.resolve() if a.approved else None,a.javac,a.initialize)
