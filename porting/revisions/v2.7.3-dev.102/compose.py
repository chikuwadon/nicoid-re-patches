"""Compose the reviewed playback owners on the current public-parent recipe.

The accepted batch-6 raw is an in-process definition checkpoint. There is no
dev.100/101 reconstruction, compression, acquisition or persistent cache.
"""
import argparse,copy,json,sys,tempfile
from pathlib import Path
from zipfile import ZipFile
from reproduce_ui import HERE,ROOT,REV,old,sha,need,run
VERSION='2.7.3-dev.102'
def compose_raw(parent,cache,area,source_owners=None):
    lock=json.loads((HERE/'candidate.json').read_text())
    if source_owners is None:
        raw8=old.base_raw(parent,cache,area/'batch6')
        source_owners=old.base.owners()
    else:
        # A source-only successor is acceptable here only if the complete
        # approved batch-six raw checkpoint is still byte-identical.
        ui,groups,seq,callback,factory,lists=source_owners
        b=area/'batch6';b.mkdir();raw8=b/'raw.mpp'
        pin=json.loads((old.base.HERE/'candidate.json').read_text())
        pins=old.previous.raw(parent,cache,b,raw8,ui=ui,extra_ui=groups,leaves=seq,
                              version=old.base.VERSION,inherited_leaves=True,callbacks=(callback,factory,lists))
        need(pins==pin['owners'] and sha(raw8)==pin['raw'],'source successor changed approved batch6 checkpoint')
    # Retain the previous actual-source compilation and donor negative checks.
    ui,groups,_,_,_,_=source_owners
    check=old.base.module
    b=area/'batch6'
    check('callback_negatives',old.base.prior.prior.HERE/'tests/test_callback_owner.py').check(ROOT,old.base.prior.prior.HERE/'shorts-callbacks.json',b/'before-helper',b/'callback-0/decoded')
    check('factory_negatives',old.base.prior.HERE/'tests/test_shorts_callback_owner.py').check(ROOT,old.base.prior.HERE/'shorts-browser-callbacks.json',b/'before-helper',b/'callback-1')
    check('list_negatives',old.base.HERE/'tests/test_list_callback_owner.py').check(ROOT,old.base.HERE/'list-callbacks.json',b/'before-helper',b/'callback-2',b/'mixed/compiler-only.jar')
    check('adapter_negatives',old.base.HERE/'tests/test_adapter_proofs.py').check(b,[ui,*groups])
    stage=area/'playback';stage.mkdir()
    raw=area/'composed.mpp'
    orig_here,orig_abi,orig_apply=old.HERE,old.ABI,old.apply
    def apply(roots,donor):
        orig_apply(roots,donor)
        f=donor/(old.VER+'.smali')
        text=f.read_text();need(text.count('"2.7.3-dev.100"')==1,'version anchor')
        f.write_text(text.replace('"2.7.3-dev.100"','"'+VERSION+'"'))
    try:
        old.HERE=HERE;old.ABI=orig_abi+('FeedbackMedia','MediaArtwork248','DialogColors');old.apply=apply
        old.overlay(raw8,cache,stage,area/'overlay.mpp')
    finally:
        old.HERE=orig_here;old.ABI=orig_abi;old.apply=orig_apply
    with ZipFile(area/'overlay.mpp') as a,ZipFile(raw,'x') as b:
        b.comment=a.comment
        for info in a.infolist():
            data=a.read(info)
            if info.filename=='META-INF/MANIFEST.MF':
                needle=b'\r\nVersion: 2.7.3-dev.100\r\n'
                need(data.count(needle)==1,'manifest version')
                data=data.replace(needle,b'\r\nVersion: 2.7.3-dev.102\r\n')
            b.writestr(copy.copy(info),data,compresslevel=9)
    print('DIRECT raw',sha(raw),'approved',lock['raw'],flush=True)
    need(sha(raw)==lock['raw'],'direct composition differs from approved raw')
    return raw

def build(parent,cache,out):
    lock=json.loads((HERE/'candidate.json').read_text())
    need(out.resolve()==out and not out.exists() and not out.is_relative_to(cache),'unsafe output')
    with tempfile.TemporaryDirectory(dir=out.parent) as tmp:
        raw=compose_raw(parent,cache,Path(tmp))
        pack=old.base.module('pack_playback_integrated',REV/'v2.6.4-dev.19/reproduce.py')
        pack.pack(REV/'v2.6.4-dev.19',cache,raw,lock['raw'],out,parent=parent,parent_sha=old.base.BASE,output_sha=lock['mpp'])
        with ZipFile(raw) as a,ZipFile(out) as b:
            need(a.namelist()==b.namelist() and all(a.read(n)==b.read(n) for n in a.namelist()),'compression drift')
        need(sha(out)==lock['mpp'] and out.stat().st_size==lock['bytes'],'approved candidate identity')
        print('PASS direct canonical source recreation',lock,flush=True)
if __name__=='__main__':build(*[Path(x).resolve() for x in sys.argv[1:]])
