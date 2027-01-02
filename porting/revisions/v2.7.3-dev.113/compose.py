"""Exact dev112 source checkpoint, then scoped independent defect overlays."""
from pathlib import Path
from zipfile import ZipFile
import argparse,copy,hashlib,importlib.util,json,sys,tempfile,shutil
HERE=Path(__file__).resolve().parent;REV=HERE.parent;ROOT=REV.parents[1]
sys.path.insert(0,str(HERE));import fix_edits as edit
sp=importlib.util.spec_from_file_location('prior112',REV/'v2.7.3-dev.112/compose.py');prior=importlib.util.module_from_spec(sp);sp.loader.exec_module(prior)
need,sha,run=prior.need,prior.sha,prior.run
VERSION='2.7.3-dev.113'; BASE=prior.BASE; PARENT=prior.PARENT
MEMBERS={'helper':'nicoid/helpers.mpe','native':'nicoid/method-delta.dex'}
VER=edit.VERSION; BR='e/e/a/PlaybackTabReturn'; CARD=BR+'$Card'
ENGINE=prior.previous.prior.engine

def typ(n):return 'L'+n+';'
def overlay(source,cache,work,out):
    pin=json.loads((REV/'v2.7.3-dev.112/candidate.json').read_text());need(sha(source) in (pin['raw'],pin['mpp']),'exact dev112 input')
    cp=prior.previous.prior.ensure(cache);roots={};dexs={}
    for key,entry in MEMBERS.items():
        f=work/(key+'.dex');root=work/('before-'+key)
        with ZipFile(source) as z:f.write_bytes(z.read(entry))
        run('java','-Xmx600m','-cp',cp,prior.previous.prior.BAK,'d','-a','26','-j','3',f,'-o',root);roots[key]=root;dexs[key]=f
    tool=work/'tool';tool.mkdir();run('java','-jar',cache/'deps/ecj.jar','-17','-nowarn','-proc:none','-cp',cp,'-d',tool,REV/'v2.6.3-dev.9/OverlayDex9.java')
    # Compile exact Java successor, then assert the entire approved UI class is unchanged.
    ui=prior.module('approved_ui113',REV/'v2.7.3-dev.102/reproduce_ui.py');old=ui.old
    old.HERE=HERE;old.ABI+=('FeedbackMedia','MediaArtwork248','DialogColors')
    area=work/'bridge';area.mkdir();donor=area/'donor';f=donor/(edit.CONTROLLER+'.smali');f.parent.mkdir(parents=True);shutil.copyfile(roots['helper']/(edit.CONTROLLER+'.smali'),f)
    old.compile_bridge(roots['helper'],donor,cache,area,cp)
    need((roots['helper']/(CARD+'.smali')).read_bytes()==(donor/(CARD+'.smali')).read_bytes(),'approved dev102 UI bytecode drift')
    defs={'helper':{BR:lambda _: (donor/(BR+'.smali')).read_text(),edit.CONTROLLER:edit.controller,edit.BACKUP:edit.settings,VER:lambda s:edit.once(s,'"2.7.3-dev.112"','"'+VERSION+'"')},'native':{edit.FRAGMENT:edit.fragment}}
    changes={};pins={}
    for key,entry in MEMBERS.items():
        selected=work/('selected-'+key);selected.mkdir()
        for n,fn in defs[key].items():
            rel=n+'.smali';f=selected/rel;f.parent.mkdir(parents=True,exist_ok=True);f.write_text(fn((roots[key]/rel).read_text()))
        dst=work/('overlay-'+key);dst.mkdir()
        changes[entry]=ENGINE.dex_set(dexs[key],roots[key],dst,selected,{typ(n) for n in defs[key]},set(),cp,tool)
        need(all(int.from_bytes(changes[entry][i:i+4],'little')<65536 for i in (64,80,88)),'DEX capacity')
        pins[key]={typ(n):{'before':sha(roots[key]/(n+'.smali')),'after':sha(dst/'after'/(n+'.smali'))} for n in defs[key]}
    with ZipFile(source) as z,ZipFile(out,'x') as dst:
        m=z.read('META-INF/MANIFEST.MF');needle=b'\r\nVersion: 2.7.3-dev.112\r\n';need(m.count(needle)==1,'manifest exact version')
        changes['META-INF/MANIFEST.MF']=m.replace(needle,b'\r\nVersion: 2.7.3-dev.113\r\n');dst.comment=z.comment
        for info in z.infolist():dst.writestr(copy.copy(info),changes.get(info.filename,z.read(info)),compresslevel=9)
    run(sys.executable,'-B',HERE/'tests/verify_delta.py',source,out,work)
    return pins

def build(parent,cache,out,initialize=False):
    with tempfile.TemporaryDirectory(dir=out.parent) as t:
        area=Path(t);base,pins=prior.compose_raw(parent,cache,area);lock=json.loads((REV/'v2.7.3-dev.112/candidate.json').read_text())
        need(sha(base)==lock['raw'] and pins==lock['owners'],'exact source checkpoint 112')
        stage=area/'fix113';stage.mkdir();raw=area/'candidate113.raw';pins=overlay(base,cache,stage,raw)
        pack=prior.module('pack113',REV/'v2.6.4-dev.19/reproduce.py');digest=sha(raw)
        if initialize:pack.pack(REV/'v2.6.4-dev.19',cache,raw,digest,out)
        else:
            lock=json.loads((HERE/'candidate.json').read_text());need(lock['raw']==digest and lock['scopes']==pins,'exact reviewed output')
            pack.pack(REV/'v2.6.4-dev.19',cache,raw,digest,out,parent=parent,parent_sha=BASE,output_sha=lock['mpp'])
        with ZipFile(raw) as a,ZipFile(out) as b:need(a.namelist()==b.namelist() and all(a.read(n)==b.read(n) for n in a.namelist()),'compression drift')
        result={'mpp':sha(out),'bytes':out.stat().st_size,'raw':digest,'scopes':pins,'owners':pins['helper']}
        if initialize:(HERE/'candidate.json').write_text(json.dumps(result,indent=2,sort_keys=True)+'\n')
        else:need(result==lock,'exact reviewed candidate')
        print('CANDIDATE',json.dumps(result,sort_keys=True),flush=True)
if __name__=='__main__':
    ap=argparse.ArgumentParser()
    for n in ('parent','cache','out'):ap.add_argument(n,type=Path)
    ap.add_argument('--initialize',action='store_true');a=ap.parse_args();build(a.parent.resolve(),a.cache.resolve(),a.out.resolve(),a.initialize)
