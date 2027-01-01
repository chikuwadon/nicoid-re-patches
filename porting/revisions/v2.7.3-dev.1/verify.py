"""Validate the immediate public parent, all prior actual-MPP regressions and mixed owners."""
import json,sys,tempfile
from pathlib import Path
from zipfile import ZipFile
from reproduce import ROOT,REV,HERE,BASE,CARD,NEW,VER,VERSION,sha,need,run,module,verify_members
sys.path.insert(0,str(ROOT/'porting/patcher-compat/ci'))
from current_build import fetch
sys.path.insert(0,str(ROOT/'porting/tests'))
from current_runtime_regression import test_inputs,CACHE_MANIFEST

def advance(lock,rows):
    for owner,row in rows.items():
        old=lock['owners']['helper'].get(owner)
        need(old is None or old['after']==row['before'],'inherited owner mismatch '+owner)
        lock['owners']['helper'][owner]={'before':old['before'] if old else row['before'],'after':row['after']}

def main(parent,cache,candidate,*,version=VERSION,lock_path=None,extra_checks=(),extra_owners=(),extra_additions=()):
    need(sha(parent)==BASE,'wrong public stable parent')
    lock=json.loads((lock_path or HERE/'candidate.json').read_text())
    need(sha(candidate)==lock['mpp'] and candidate.stat().st_size==lock['bytes'],'unreviewed candidate')
    need(set(lock['owners'])=={CARD,NEW,VER}|set(extra_owners)|set(extra_additions),'invalid mixed owner scope')
    verify_members(parent,candidate,version=version,extra_additions=extra_additions)
    cumulative=json.loads((REV/'v2.7.1-release/candidate.json').read_text())
    stable=json.loads((REV/'v2.7.2-release/verification-lock.json').read_text())
    need(stable['sha256']==BASE and set(stable['owners'])=={'Le/e/a/SettingsBackup;',VER},'wrong import fix baseline')
    advance(cumulative,stable['owners']);advance(cumulative,lock['owners'])
    cumulative['mpp']=lock['mpp']
    previous=module('accepted2710',REV/'v2.7.1-dev.10/reproduce.py')
    previous.base4.VERSION=version
    accepted_plan=previous.plan
    def plan():
        p,native=accepted_plan()
        need(NEW not in p['helper_add'],'duplicated mixed owner')
        p['helper_add']=sorted(set(p['helper_add'])|{NEW}|set(extra_additions))
        return p,native
    previous.plan=plan;previous.base4.plan=plan
    sys.modules['reproduce']=previous
    verifier=module('accepted_full_regression',ROOT/'porting/canonical/2.7.1-dev.10/verify.py')
    ancestor=fetch(cache,stable['regression_parent'])
    with tempfile.TemporaryDirectory(dir=candidate.parent) as t:
        path=Path(t)/'mixed-regression-lock.json';path.write_text(json.dumps(cumulative))
        verifier.main(ancestor,cache,candidate,lock_path=path,registry_stages=(tuple(sorted({NEW}|set(extra_additions))),),
            extra_checks=(HERE/'tests/verify_mixed.py',*extra_checks))
    projector=test_inputs(cache,json.loads(CACHE_MANIFEST.read_text()))
    run(sys.executable,'-B',REV/'v2.7.2-dev.1/tests/run.py',candidate,projector,cache)
    run(sys.executable,'-B',ROOT/'porting/source-ownership/test_owner.py')
    print('PASS inherited full regression, mixed Java/Kotlin owner and settings import scopes')
if __name__=='__main__':main(*map(Path,sys.argv[1:]))
