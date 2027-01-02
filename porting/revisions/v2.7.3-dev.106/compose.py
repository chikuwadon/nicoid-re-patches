"""Exact approved dev.105 checkpoint, two full Selection source proofs and five new leaves."""
import argparse,copy,json,sys,tempfile,importlib.util
from pathlib import Path
from zipfile import ZipFile
HERE=Path(__file__).resolve().parent;REV=HERE.parent;ROOT=REV.parents[1]
sp=importlib.util.spec_from_file_location('phase4_prior105',REV/'v2.7.3-dev.105/compose.py')
prior105=importlib.util.module_from_spec(sp);sp.loader.exec_module(prior105)
sys.path.insert(0,str(HERE));sys.path.insert(0,str(ROOT/'porting/source-ownership'))
prior104=prior105.prior104;prior103=prior105.prior103
previous=prior105.previous;module=prior105.module;need=prior105.need;sha=prior105.sha;run=prior105.run
from runtime_leaves import RuntimeLeaves,RuntimeLeafSequence
from header_owner import HeaderOwner
from entry_abi import build as entry_abi
VERSION='2.7.3-dev.106';BASE=prior105.BASE;PARENT=prior105.PARENT
ACCEPTED='ffda053327d71158eae4c2235fdd86fe1c81638a1db888e508b972b469663171'
DATE='date(Le/e/a/ModernShorts$Item;Lorg/json/JSONObject;Lorg/json/JSONObject;)V'
BROWSER='Le/e/a/ShortsBrowser;'
def owners():
    inherited,seq,stages,allseq,prior_novel,life,cards=prior105.owners()
    ui,groups,initial,cb,factory,lists=inherited
    competing=set(previous.PROGRAM)|{previous.VER}|set(ui.defs)|set(cb.defs)|set(factory.defs)|set(lists.defs)|allseq.additions|prior103.old.ADDED|{prior104.HELPER}|set(life.defs)|cards.defs
    competing|=set(json.loads((ROOT/'porting/canonical/2.7.1/ownership.json').read_text())['types'])
    for g in groups:competing|=g.defs.keys()
    header=HeaderOwner(PARENT,ACCEPTED,competing=competing)
    need(header.defs=={'Le/e/a/SelectionD4;','Le/e/a/SelectionD4$Header;'} and
         all(header.data['full_definition'][t]==allseq.final[t] for t in header.defs),'full Selection existing leaf overlap drift')
    competing|=header.defs
    novel=tuple(RuntimeLeaves(ROOT,HERE/(n+'.json'),parent=PARENT,accepted=ACCEPTED,competing=competing) for n in ('catalog-data','shorts-metadata'))
    need([sum(map(len,l.data['methods'].values())) for l in novel]==[3,2] and len(set.union(*(l.replacements for l in novel)))==3,'new leaf scope')
    final=RuntimeLeafSequence((*allseq.stages,*novel))
    need(sum(sum(map(len,l.data['methods'].values())) for l in final.stages)==71,'total bridge scope')
    date=novel[1].data['methods'][BROWSER][DATE]
    need(cards.data['outer_methods'][DATE]==date['before'],'approved selected date method before provenance')
    return inherited,seq,stages,allseq,prior_novel,life,cards,header,final,novel
def compose_raw(parent,cache,area,initialize=False):
    inherited,seq,stages,oldseq,prior_novel,life,cards,header,final,novel=owners()
    checkpoint=json.loads((REV/'v2.7.3-dev.105/candidate.json').read_text())
    need(checkpoint['mpp']==ACCEPTED,'accepted current dev105 drift')
    raw105,pins=prior105.compose_raw(parent,cache,area)
    need(sha(raw105)==checkpoint['raw'] and pins==checkpoint['owners'],'approved dev105 raw/source checkpoint')
    print('DIRECT raw105',sha(raw105),'accepted exact source checkpoint',flush=True)
    root=area/'batch8/overlay/after';dex=area/'batch8/overlay/output.dex'
    cp=previous.prior.ensure(cache);tool=area/'playback/tool';abi=area/'batch6/mixed/compiler-only.jar'
    stage=area/'batch9';stage.mkdir();donor=stage/'donor';donor.mkdir()
    decoded=header.verify(abi,cache,stage/'selection-full',root,run,cp,previous.prior,area/'batch8/compile-0/program.jar')
    run(sys.executable,'-B',HERE/'tests/test_selection_full.py',decoded/'e/e/a',root/'e/e/a',REV/'v2.7.3-dev.105/tests/verify_cards.py')
    script=module('modern_source_identity',HERE/'tests/verify_modern_source_identity.py')
    modern_rel='e/e/a/ModernShorts.smali';generated=area/'batch6/callback-0/decoded'/modern_rel
    script.verify(ROOT,HERE/'modern-source-identity.json',generated,area/'batch6/before-helper'/modern_rel,root/modern_rel)
    run(sys.executable,'-B',HERE/'tests/test_modern_source_identity.py',ROOT,HERE/'modern-source-identity.json',generated,area/'batch6/before-helper'/modern_rel,root/modern_rel)
    # Existing exact actual Entry producer, never a new program input.
    entry_abi(abi,area/'batch6/ui-5/program/e/e/a/PlaylistCatalogD2$Entry.class',stage/'compiler-entry.jar',root/'e/e/a/PlaylistCatalogD2$Entry.smali')
    with ZipFile(raw105) as z:need(dex.read_bytes()==z.read('nicoid/helpers.mpe'),'approved helper bytes')
    for i,leaf in enumerate(novel):
        sub=stage/('compile-'+str(i));sub.mkdir()
        leaf.apply({'helper':(root,dex)},donor,cache,sub,cp,previous.prior,run,abi=stage/'compiler-entry.jar' if i==0 else abi)
    oldver=root/(previous.VER[1:-1]+'.smali');newver=donor/(previous.VER[1:-1]+'.smali')
    text=oldver.read_text();need(text.count('"2.7.3-dev.105"')==1,'version literal')
    newver.write_text(text.replace('"2.7.3-dev.105"','"'+VERSION+'"'))
    replacements=set.union(*(l.replacements for l in novel))|{previous.VER};additions=set.union(*(l.additions for l in novel))
    overlay=stage/'overlay';overlay.mkdir()
    helper=previous.prior.engine.dex_set(dex,root,overlay,donor,replacements,additions,cp,tool)
    need(all(int.from_bytes(helper[i:i+4],'little')<=65536-8192 for i in (64,80,88)),'DEX capacity')
    before,after=previous.census(root),previous.census(overlay/'after')
    need(not set(before)-set(after) and {n for n in after if before.get(n)!=after[n]}==replacements|additions,'new exact leaf scope')
    pins={n:{'before':before.get(n),'after':after[n]} for n in sorted(replacements|additions)}
    result=overlay/'after';final.verify_final(result);cards.verify_final(result,successor_date=novel[1].data['methods'][BROWSER][DATE])
    header.verify_final(result)
    need(sha(result/'e/e/a/ModernShorts$2.smali')==life.defs['Le/e/a/ModernShorts$2;']['sha256'] and sha(result/modern_rel)==before['Le/e/a/ModernShorts;'],'lifecycle/modern source identity drift')
    for group in [inherited[0],*inherited[1]]:group.verify_final(result)
    prior104.verify_final(result,prior104.load())
    raw=area/'candidate106.raw'
    with ZipFile(raw105) as z,ZipFile(raw,'x') as output:
        changes=previous.reg.edit_registry(z,additions,cache,stage,cp,tool,run,parent_pin=json.loads((HERE/'registry-parent.json').read_text()))
        m=z.read('META-INF/MANIFEST.MF');needle=b'\r\nVersion: 2.7.3-dev.105\r\n'
        need(m.count(needle)==1,'manifest version')
        changes.update({'nicoid/helpers.mpe':helper,'META-INF/MANIFEST.MF':m.replace(needle,b'\r\nVersion: 2.7.3-dev.106\r\n')})
        output.comment=z.comment
        for info in z.infolist():output.writestr(copy.copy(info),changes.get(info.filename,z.read(info)),compresslevel=9)
    return raw,pins
def build(parent,cache,out,initialize=False):
    need(out.resolve()==out and not out.exists() and not out.is_relative_to(cache),'unsafe output')
    lock={} if initialize else json.loads((HERE/'candidate.json').read_text())
    with tempfile.TemporaryDirectory(dir=out.parent) as tmp:
        raw,pins=compose_raw(parent,cache,Path(tmp),initialize)
        digest=sha(raw);need(initialize or (pins==lock['owners'] and digest==lock['raw']),'unreviewed current raw')
        pack=module('pack_106',REV/'v2.6.4-dev.19/reproduce.py')
        if initialize:pack.pack(REV/'v2.6.4-dev.19',cache,raw,digest,out)
        else:pack.pack(REV/'v2.6.4-dev.19',cache,raw,digest,out,parent=parent,parent_sha=BASE,output_sha=lock['mpp'])
        with ZipFile(raw) as a,ZipFile(out) as b:need(a.namelist()==b.namelist() and all(a.read(n)==b.read(n) for n in a.namelist()),'compression drift')
        result={'raw':digest,'mpp':sha(out),'bytes':out.stat().st_size,'owners':pins}
        need(initialize or result==lock,'candidate pin')
        if initialize:(HERE/'candidate.json').write_text(json.dumps(result,sort_keys=True,indent=2)+'\n')
        print('CANDIDATE',json.dumps(result,sort_keys=True),flush=True)
if __name__=='__main__':
    ap=argparse.ArgumentParser()
    for name in ('parent','cache','out'):ap.add_argument(name,type=Path)
    ap.add_argument('--initialize',action='store_true');a=ap.parse_args()
    build(a.parent.resolve(),a.cache.resolve(),a.out.resolve(),a.initialize)
