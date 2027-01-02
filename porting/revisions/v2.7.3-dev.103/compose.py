"""Rebase Phase4 source ownership on the approved integrated playback checkpoint."""
import argparse,copy,json,sys,tempfile,shutil
from pathlib import Path
from zipfile import ZipFile
HERE=Path(__file__).resolve().parent;REV=HERE.parent;ROOT=REV.parents[1]
sys.path.insert(0,str(REV/'v2.7.3-dev.102'))
from reproduce_ui import old,sha,need,run
base=old.base;previous=old.previous;module=base.module
integrated=module('integrated102_compose',REV/'v2.7.3-dev.102/compose.py')
VERSION='2.7.3-dev.103';BASE=base.BASE
from java_fragments import JavaFragments
from runtime_leaves import RuntimeLeaves,RuntimeLeafSequence
PARENT={'version':'2.7.2','bytes':previous.BYTES,'sha256':BASE}
ACCEPTED='ea86eab30373dc2851f3eec6f71f10787fa7dbbbcfead1f4ce4092e7ce90491d'
PIN={'root':'88263b365ec2822f861f3caad40ab84ec1ce592ddca4263719194ddeff7abdb3',
     'host':'9892cabda84b4759ac7ca29fd0401aa054b6a8b76818e9891b025b52438b61fe',
     'count':1850,'ops':584,'set':'65bc715f170d4e4676de690a70daa3bf2edf089ab3db5fe621e7dd1879c4e683'}
def owners():
    ui,groups,seq,cb,factory,lists=base.owners()
    prior=groups[4]
    competing=set(previous.PROGRAM)|{previous.VER}|set(ui.defs)|set(cb.defs)|set(factory.defs)|set(lists.defs)|seq.additions|seq.replacements|old.ADDED
    competing|=set(json.loads((ROOT/'porting/canonical/2.7.1/ownership.json').read_text())['types'])
    for i,g in enumerate(groups):
        if i!=4:competing|=g.defs.keys()
    data=JavaFragments(ROOT,HERE/'data-fragments.json',parent=PARENT,accepted=ACCEPTED,competing=competing)
    need(data.data['version']==VERSION and len(data.defs)==18 and
         all(data.defs[n]['sha256']==row['sha256'] for n,row in prior.defs.items()),'inherited fragment owner mismatch')
    groups[4]=data;competing|=data.defs.keys()
    glyph=JavaFragments(ROOT,HERE/'modern-glyph.json',parent=PARENT,accepted=ACCEPTED,competing=competing)
    need(set(glyph.defs)=={'Le/e/a/ModernShorts$1;'} and glyph.data['version']==VERSION,'modern glyph scope')
    groups.append(glyph);competing|=glyph.defs.keys()
    stages=[RuntimeLeaves(ROOT,HERE/(n+'.json'),parent=PARENT,accepted=ACCEPTED,competing=competing-seq.replacements)
            for n in ('list-layout','modern-logic')]
    need([sum(map(len,x.data['methods'].values())) for x in stages]==[11,7] and
         len(set.union(*(x.replacements for x in stages)))==4,'successor leaf method/owner scope')
    allseq=RuntimeLeafSequence((*seq.stages,*stages))
    return (ui,groups,seq,cb,factory,lists),allseq,stages

def compose_raw(parent,cache,area,initialize=False,source_owners=None):
    accepted=json.loads((REV/'v2.7.3-dev.102/candidate.json').read_text())
    need(accepted['mpp']==ACCEPTED,'approved playback contract drift')
    lock={} if initialize else json.loads((HERE/'candidate.json').read_text())
    inherited,seq,stages=owners() if source_owners is None else source_owners
    raw102=integrated.compose_raw(parent,cache,area,source_owners=inherited)
    need(sha(raw102)==accepted['raw'],'approved integrated checkpoint changed')
    run(sys.executable,'-B',HERE/'tests/verify_state30_oracle.py',area/'batch6/helper.dex',area/'batch6/ui-5/d8/classes.dex',cache,ROOT)
    p=area/'playback';root=p/'overlay-helper/after';dex=p/'overlay-helper/output.dex'
    cp=previous.prior.ensure(cache);tool=p/'tool';abi=area/'batch6/mixed/compiler-only.jar'
    with ZipFile(raw102) as z:
        need(dex.read_bytes()==z.read('nicoid/helpers.mpe'),'unexpected approved checkpoint helper')
    stage=area/'successor';stage.mkdir();donor=stage/'donor';donor.mkdir()
    roots={'helper':(root,dex)}
    for i,leaf in enumerate(stages):
        sub=stage/('compile-'+str(i));sub.mkdir()
        leaf.apply(roots,donor,cache,sub,cp,previous.prior,run,abi=abi)
    oldver=root/(previous.VER[1:-1]+'.smali');newver=donor/(previous.VER[1:-1]+'.smali')
    text=oldver.read_text();need(text.count('"2.7.3-dev.102"')==1,'version literal')
    newver.write_text(text.replace('"2.7.3-dev.102"','"'+VERSION+'"'))
    replacements=set.union(*(l.replacements for l in stages))|{previous.VER}
    additions=set.union(*(l.additions for l in stages))
    overlay=stage/'overlay';overlay.mkdir()
    helper=previous.prior.engine.dex_set(dex,root,overlay,donor,replacements,additions,cp,tool)
    need(all(int.from_bytes(helper[i:i+4],'little')<=65536-8192 for i in (64,80,88)),'DEX capacity')
    before,after=previous.census(root),previous.census(overlay/'after')
    need({n for n in after if before.get(n)!=after[n]}==replacements|additions,'candidate owner scope')
    pins={n:{'before':before.get(n),'after':after[n]} for n in sorted(replacements|additions)}
    for typ,row in seq.final.items():need(after[typ]==row,'new or inherited final leaf drift')
    seq.verify_final(overlay/'after')
    for g in [inherited[0],*inherited[1]]:g.verify_final(overlay/'after')
    raw=area/'final.mpp'
    with ZipFile(raw102) as z,ZipFile(raw,'x') as outzip:
        changes=previous.reg.edit_registry(z,additions,cache,stage,cp,tool,run,parent_pin=PIN)
        m=z.read('META-INF/MANIFEST.MF');needle=b'\r\nVersion: 2.7.3-dev.102\r\n'
        need(m.count(needle)==1,'manifest version')
        changes.update({'nicoid/helpers.mpe':helper,'META-INF/MANIFEST.MF':m.replace(needle,b'\r\nVersion: 2.7.3-dev.103\r\n')})
        outzip.comment=z.comment
        for info in z.infolist():outzip.writestr(copy.copy(info),changes.get(info.filename,z.read(info)),compresslevel=9)
    need(initialize or (pins==lock['owners'] and sha(raw)==lock['raw']),'unreviewed final raw')
    return raw,pins

def build(parent,cache,out,initialize=False):
    need(out.resolve()==out and not out.exists() and not out.is_relative_to(cache),'unsafe output')
    lock={} if initialize else json.loads((HERE/'candidate.json').read_text())
    with tempfile.TemporaryDirectory(dir=out.parent) as tmp:
        raw,pins=compose_raw(parent,cache,Path(tmp),initialize=initialize)
        digest=sha(raw)
        need(initialize or (pins==lock['owners'] and digest==lock['raw']),'unreviewed final raw')
        pack=module('pack_103',REV/'v2.6.4-dev.19/reproduce.py')
        if initialize:pack.pack(REV/'v2.6.4-dev.19',cache,raw,digest,out)
        else:pack.pack(REV/'v2.6.4-dev.19',cache,raw,digest,out,parent=parent,parent_sha=BASE,output_sha=lock['mpp'])
        with ZipFile(raw) as a,ZipFile(out) as b:need(a.namelist()==b.namelist() and all(a.read(n)==b.read(n) for n in a.namelist()),'compression drift')
        result={'raw':digest,'mpp':sha(out),'bytes':out.stat().st_size,'owners':pins}
        need(initialize or result==lock,'candidate MPP pin')
        if initialize:(HERE/'candidate.json').write_text(json.dumps(result,sort_keys=True,indent=2)+'\n')
        print('CANDIDATE',json.dumps(result,sort_keys=True),flush=True)
if __name__=='__main__':
    ap=argparse.ArgumentParser()
    for name in ('parent','cache','out'):ap.add_argument(name,type=Path)
    ap.add_argument('--initialize',action='store_true');a=ap.parse_args()
    build(a.parent.resolve(),a.cache.resolve(),a.out.resolve(),a.initialize)
