"""Actual final runtime scope including version-only current source successor."""
import sys,importlib.util
from pathlib import Path
HERE=Path(__file__).resolve().parents[1];REV=HERE.parent
sys.path.insert(0,str(REV/'v2.7.3-dev.106'));sys.path.insert(0,str(REV/'v2.7.3-dev.106/tests'))
import verify_successor_scope as old
def main(parent,candidate,cache,helper,material,native):
    old.main(parent,candidate,cache,helper,material,native,candidate_lock=HERE/'candidate.json')
    sp=importlib.util.spec_from_file_location('whole_source108',HERE/'compose.py')
    current=importlib.util.module_from_spec(sp);sp.loader.exec_module(current)
    prior,surface,catalog=current.owners();surface.verify_final(helper);catalog.verify_final(helper);current.prior107.ShortsComplete(prior,current.prior107.shorts_proofs()).verify_final(helper)
    modern=current.modern_proof().data
    from verify_modern_projection import methods
    import hashlib
    g=methods((helper/'e/e/a/ModernShorts.smali').read_text())
    for row in modern['methods'].values():
        assert hashlib.sha256(g[row['actual_method']].encode()).hexdigest()==row['actual_sha256'],'actual ModernShorts projected method drift'
    assert len(g)==modern['inventory']['actual_methods']==108
    assert all(current.sha(helper/'e/e/a'/n)==v for n,v in modern['adapters'].items()),'actual ModernShorts callback drift'
    print('PASS final ModernShorts 84/108 method provenance and existing runtime exact',flush=True)
    print('PASS final current full SelectionSurface owner, approved runtime raw unchanged',flush=True)
if __name__=='__main__':main(*map(Path,sys.argv[1:]))
