"""Branch-only validation: immutable parent, no uploads, no promotion."""
import argparse,json,os
from pathlib import Path
from reproduce import ROOT,HERE,REV,base,base_raw,overlay,sha,need,previous,run,ADDED
from edit import controller,HELPER
import importlib.util
spec=importlib.util.spec_from_file_location("isolated_playback_verify",HERE/"verify_playback_tab.py")
verifier=importlib.util.module_from_spec(spec);spec.loader.exec_module(verifier)
verify=verifier.verify

def main(cache,work,javac=None):
    ci=base.module('isolated_tab_ci',ROOT/'porting/patcher-compat/ci/current_build.py')
    contract,_,_=ci.load(ROOT)
    need(contract['version']=='2.7.3-dev.8','accepted base changed')
    parent=ci.fetch(cache,contract['public_parent'])
    work.mkdir(parents=True,exist_ok=False)
    if javac:
        cp=previous.prior.ensure(cache,full=False)
        area=work/'public';area.mkdir()
        roots=previous.inputs(parent,area,cp)
        helper=roots['helper'][0]
        # Preserve the complete inherited ABI for javac, including both
        # controller interfaces and their enclosing hierarchy. It remains
        # compiler-only and must never be added to the candidate DEX.
        controller_file=helper/(HELPER+'.smali')
        controller_file.write_text(controller(controller_file.read_text()))
        abi=previous.prior.make_abi(roots,work)
        program=work/'program';program.mkdir()
        run(javac,'--release','8','-g:none','-encoding','UTF-8','-proc:none',
            '-cp',os.pathsep.join(map(str,[abi,cache/'deps/api28.jar'])),
            '-d',program,HERE/'java/e/e/a/PlaybackTabReturn.java')
        need({'L'+p.relative_to(program).as_posix()[:-6]+';' for p in program.rglob('*.class')}==ADDED,'unexpected traced program definitions')
        print('PASS playback-tab Java source traced')
        return
    accepted=base_raw(parent,cache,work/'accepted')
    raw=work/'raw.mpp';area=work/'overlay';area.mkdir();overlay(accepted,cache,area,raw)
    lock=json.loads((HERE/'candidate.json').read_text())
    need(sha(raw)==lock['raw'],'raw candidate drift')
    pack=base.module('pack_tab_isolated',REV/'v2.6.4-dev.19/reproduce.py')
    candidate=work/'patches-2.7.3-dev.100.mpp'
    pack.pack(REV/'v2.6.4-dev.19',cache,raw,lock['raw'],candidate)
    need(sha(candidate)==lock['mpp'] and candidate.stat().st_size==lock['bytes'],'candidate drift')
    verify(accepted,candidate,cache)
    print('PASS isolated private source build and actual MPP regression; never uploaded')
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('cache',type=Path);p.add_argument('work',type=Path);p.add_argument('--javac',type=Path)
    a=p.parse_args();main(a.cache.resolve(),a.work.resolve(),a.javac)
