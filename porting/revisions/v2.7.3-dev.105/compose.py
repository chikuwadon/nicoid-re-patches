"""Add reviewed source-only owners and disjoint Java method leaves to dev.104."""
import argparse,copy,json,sys,tempfile
from pathlib import Path
from zipfile import ZipFile
HERE=Path(__file__).resolve().parent;REV=HERE.parent;ROOT=REV.parents[1]
import importlib.util
sp=importlib.util.spec_from_file_location('phase4_prior104',REV/'v2.7.3-dev.104/compose.py')
prior104=importlib.util.module_from_spec(sp);sp.loader.exec_module(prior104)
sys.path.insert(0,str(HERE))
sys.path.insert(0,str(ROOT/"porting/source-ownership"))
prior103=prior104.prior103
previous=prior104.previous;module=prior104.module;need=prior104.need;sha=prior104.sha;run=prior104.run
from runtime_leaves import RuntimeLeaves,RuntimeLeafSequence
from java_fragments import JavaFragments
from lifecycle_owner import LifecycleOwner
from shorts_ui import ShortsUI,SUPPORT
VERSION='2.7.3-dev.105';BASE=prior104.BASE;PARENT=prior103.PARENT
ACCEPTED='b9ce082a1576c08bf650d237ea4f4dbc8e305aa92e44f359e476e624603ac7ff'
def owners():
    inherited,seq,stages=prior103.owners()
    ui,groups,initial,cb,factory,lists=inherited
    prior=groups[4];groups=list(groups)
    competing=set(previous.PROGRAM)|{previous.VER}|set(ui.defs)|set(cb.defs)|set(factory.defs)|set(lists.defs)|seq.additions|seq.replacements|prior103.old.ADDED|{prior104.HELPER}
    competing|=set(json.loads((ROOT/'porting/canonical/2.7.1/ownership.json').read_text())['types'])
    for i,g in enumerate(groups):
        if i!=4:competing|=g.defs.keys()
    fragments=JavaFragments(ROOT,HERE/'data-fragments.json',parent=PARENT,accepted=ACCEPTED,competing=competing)
    need(fragments.data['version']==VERSION and len(fragments.defs)==19 and all(fragments.defs[n]['sha256']==row['sha256'] for n,row in prior.defs.items()),'inherited fragments drift')
    groups[4]=fragments;competing|=fragments.defs.keys()
    life=LifecycleOwner(ROOT,HERE/'modern-lifecycle.json',parent=PARENT,accepted=ACCEPTED,competing=competing)
    competing|=life.defs.keys()
    # Existing OrderRow.bind is one immutable earlier Java bridge. The new
    # complete source reproduces that bridge rather than claiming a second
    # mutable donor owner for it; exact final class and method pins both apply.
    known={'Le/e/a/ShortsBrowser$OrderRow;':('Le/e/a/ShortsList278;','bind(Le/e/a/ModernShorts$Item;)V'),
           'Le/e/a/ShortsBrowser$Card;':('Le/e/a/ListLayout279;','onMeasure(II)V')}
    need(set(known)<=seq.replacements and all(
        [(s.owner,sig) for s in seq.stages if typ in s.replacements for sig in s.data['methods'][typ]]==[pair] for typ,pair in known.items()),'unexpected Shorts UI earlier bridge overlap')
    cards=ShortsUI(PARENT,ACCEPTED,competing-set(known))
    need(all(cards.data['full_definitions'][typ]==seq.final[typ] for typ in known),'complete Shorts UI source versus existing bridge contract')
    competing|=cards.defs
    novel=tuple(RuntimeLeaves(ROOT,HERE/(n+'.json'),parent=PARENT,accepted=ACCEPTED,competing=competing-seq.replacements) for n in ('selection-logic','modern-menu'))
    need([sum(map(len,x.data['methods'].values())) for x in novel]==[12,1] and len(set.union(*(x.replacements for x in novel)))==4,'new leaf scope')
    allseq=RuntimeLeafSequence((*seq.stages,*novel))
    return (ui,groups,initial,cb,factory,lists),seq,stages,allseq,novel,life,cards
def support_paths(area,initial,stages,*,trace=False,allseq=None):
    if trace:
        return {l.owner:area/'runtime-leaves'/str(i)/'program' for i,l in enumerate(allseq.stages) if l.owner in SUPPORT}
    result={l.owner:area/'batch6/runtime-leaves'/str(i)/'program.jar' for i,l in enumerate(initial.stages) if l.owner in SUPPORT}
    result.update({l.owner:area/'successor'/('compile-'+str(i))/'program.jar' for i,l in enumerate(stages) if l.owner in SUPPORT})
    need(set(result)==SUPPORT,'actual precompiled helper inventory')
    return result
def compose_raw(parent,cache,area,initialize=False):
    inherited,seq,stages,allseq,novel,life,cards=owners()
    accepted=json.loads((REV/'v2.7.3-dev.104/candidate.json').read_text())
    need(accepted['mpp']==ACCEPTED,'approved glass checkpoint drift')
    raw104,_=prior104.compose_raw(parent,cache,area,source_owners=(inherited,seq,stages))
    need(sha(raw104)==accepted['raw'],'approved glass raw checkpoint changed')
    print('DIRECT raw104',sha(raw104),'accepted exact source checkpoint',flush=True)
    root=area/'glass/overlay/after';dex=area/'glass/overlay/output.dex'
    cp=previous.prior.ensure(cache);tool=area/'playback/tool';abi=area/'batch6/mixed/compiler-only.jar'
    stage=area/'batch8';stage.mkdir();donor=stage/'donor';donor.mkdir()
    life.verify(abi,cache,stage/'lifecycle',area/'batch6/before-helper',root,run,cp)
    rel='e/e/a/ModernShorts$2.smali'
    run(sys.executable,'-B',HERE/'tests/test_lifecycle_trace.py',stage/'lifecycle/decoded'/rel,root/rel)
    run(sys.executable,'-B',HERE/'tests/verify_lifecycle_parity.py',parent,stage/'lifecycle/decoded'/rel,cache,ROOT)
    tools='e/e/a/PlaylistCatalogD2$Tools.smali'
    run(sys.executable,'-B',HERE/'tests/test_tools_trace.py',area/'batch6/ui-5/decoded'/tools,root/tools)
    cards.verify(abi,cache,stage/'cards',root,run,cp,previous.prior,support_paths(area,inherited[2],stages))
    run(sys.executable,'-B',HERE/'tests/test_shorts_ui_trace.py',stage/'cards/decoded/e/e/a',root/'e/e/a')
    with ZipFile(raw104) as z:need(dex.read_bytes()==z.read('nicoid/helpers.mpe'),'checkpoint helper')
    for i,leaf in enumerate(novel):
        sub=stage/('compile-'+str(i));sub.mkdir()
        leaf.apply({'helper':(root,dex)},donor,cache,sub,cp,previous.prior,run,abi=abi)
    oldver=root/(previous.VER[1:-1]+'.smali');newver=donor/(previous.VER[1:-1]+'.smali')
    text=oldver.read_text();need(text.count('"2.7.3-dev.104"')==1,'version literal')
    newver.write_text(text.replace('"2.7.3-dev.104"','"'+VERSION+'"'))
    replacements=set.union(*(l.replacements for l in novel))|{previous.VER};additions=set.union(*(l.additions for l in novel))
    overlay=stage/'overlay';overlay.mkdir()
    helper=previous.prior.engine.dex_set(dex,root,overlay,donor,replacements,additions,cp,tool)
    need(all(int.from_bytes(helper[i:i+4],'little')<=65536-8192 for i in (64,80,88)),'DEX capacity')
    before,after=previous.census(root),previous.census(overlay/'after')
    need(not set(before)-set(after) and {n for n in after if before.get(n)!=after[n]}==replacements|additions,'new exact leaf scope')
    pins={n:{'before':before.get(n),'after':after[n]} for n in sorted(replacements|additions)}
    allseq.verify_final(overlay/'after');cards.verify_final(overlay/'after')
    need(sha(overlay/'after'/rel)==life.defs['Le/e/a/ModernShorts$2;']['sha256'],'lifecycle approved raw drift')
    for g in [inherited[0],*inherited[1]]:g.verify_final(overlay/'after')
    prior104.verify_final(overlay/'after',prior104.load())
    raw=area/'candidate105.raw'
    with ZipFile(raw104) as z,ZipFile(raw,'x') as output:
        changes=previous.reg.edit_registry(z,additions,cache,stage,cp,tool,run,parent_pin=json.loads((HERE/'registry-parent.json').read_text()))
        m=z.read('META-INF/MANIFEST.MF');needle=b'\r\nVersion: 2.7.3-dev.104\r\n'
        need(m.count(needle)==1,'manifest version')
        changes.update({'nicoid/helpers.mpe':helper,'META-INF/MANIFEST.MF':m.replace(needle,b'\r\nVersion: 2.7.3-dev.105\r\n')})
        output.comment=z.comment
        for info in z.infolist():output.writestr(copy.copy(info),changes.get(info.filename,z.read(info)),compresslevel=9)
    return raw,pins
def build(parent,cache,out,initialize=False):
    need(out.resolve()==out and not out.exists() and not out.is_relative_to(cache),'unsafe output')
    lock={} if initialize else json.loads((HERE/'candidate.json').read_text())
    with tempfile.TemporaryDirectory(dir=out.parent) as tmp:
        raw,pins=compose_raw(parent,cache,Path(tmp),initialize)
        digest=sha(raw);need(initialize or (pins==lock['owners'] and digest==lock['raw']),'unreviewed current raw')
        pack=module('pack_105',REV/'v2.6.4-dev.19/reproduce.py')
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
