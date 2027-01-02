"""Run the real current MPP through inherited full regression and integrated owners."""
import json,sys,tempfile
from pathlib import Path
from zipfile import ZipFile
from collections import Counter
sys.path.insert(0,str(Path(__file__).resolve().parent.parent/"v2.7.3-dev.102"))
from reproduce_ui import HERE,REV,ROOT,old,sha,need,run
CURRENT=Path(__file__).resolve().parent
def main(parent,cache,candidate,*,successor=None):
    b=old.base;prev=old.previous
    _,_,leaves,_,_,_=b.owners()
    accepted=json.loads((HERE/'candidate.json').read_text());lock=json.loads((HERE/'integration-ownership.json').read_text())
    need(accepted['mpp']==lock['approved_mpp'],'approved integrated source checkpoint drift')
    pin=accepted if successor is None else successor['candidate']
    version='2.7.3-dev.102' if successor is None else successor['version']
    new_add=set() if successor is None else successor['additions']
    need(sha(parent)==lock['public_parent'] and sha(candidate)==pin['mpp'] and candidate.stat().st_size==pin['bytes'],'exact approved public parent and current candidate')
    playback_add=old.ADDED
    inherited_add={prev.NEW}|leaves.additions
    additional_registry=() if not new_add else successor.get('registration_stages',(tuple(sorted(new_add)),))
    flattened=[n for stage in additional_registry for n in stage]
    need(len(flattened)==len(set(flattened)) and set(flattened)==new_add,'successor registration stage scope')
    with ZipFile(parent) as a,ZipFile(candidate) as z:
        need(a.namelist()==z.namelist() and z.testzip() is None,'archive shape')
        need({k for k in a.namelist() if a.read(k)!=z.read(k)}==prev.MEMBERS|{old.KEYS['native']},'archive member scope')
        manifest=a.read('META-INF/MANIFEST.MF').replace(b'\r\nVersion: 2.7.2\r\n',('\r\nVersion: '+version+'\r\n').encode())
        need(z.read('META-INF/MANIFEST.MF')==manifest,'manifest')
        x,y=map(Counter,(prev.prior.bundle_definitions(a),prev.prior.bundle_definitions(z)))
        need(not x-y and y-x==Counter({t:1 for t in inherited_add|playback_add|new_add}),'runtime inventory')
    cumulative=json.loads((REV/'v2.7.1-release/candidate.json').read_text())
    stable=json.loads((REV/'v2.7.2-release/verification-lock.json').read_text())
    need(stable['sha256']==lock['public_parent'] and set(stable['owners'])=={'Le/e/a/SettingsBackup;',prev.VER},'stable owner baseline')
    def advance(key,rows):
        for typ,row in rows.items():
            prior=cumulative['owners'][key].get(typ)
            need(prior is None or prior['after']==row['before'],'inherited owner mismatch '+typ)
            cumulative['owners'][key][typ]={'before':prior['before'] if prior else row['before'],'after':row['after']}
    advance('helper',stable['owners'])
    advance('helper',json.loads((b.HERE/'candidate.json').read_text())['owners'])
    # Version owner was advanced by the batch6 checkpoint. All other playback
    # owner inputs are unchanged by batch6; its version's before proof is the
    # current batch6 definition rather than the stable parent version string.
    changes={k:dict(v) for k,v in lock['owners'].items()}
    changes['helper'][prev.VER]=dict(changes['helper'][prev.VER])
    changes['helper'][prev.VER]['before']=cumulative['owners']['helper'][prev.VER]['after']
    for key,rows in changes.items():advance(key,rows)
    if successor is not None:
        for checkpoint in successor.get('checkpoints',()):advance('helper',checkpoint['owners'])
        advance('helper',pin['owners'])
        advance('native',pin['scopes']['native'])
    cumulative['mpp']=pin['mpp']
    previous=b.module('accepted2710',REV/'v2.7.1-dev.10/reproduce.py')
    previous.base4.VERSION=version
    accepted_plan=previous.plan
    def plan():
        p,native=accepted_plan()
        need(not (inherited_add|playback_add|new_add)&set(p['helper_add']),'duplicated owner')
        p['helper_add']=sorted(set(p['helper_add'])|inherited_add|playback_add|new_add)
        return p,native
    previous.plan=plan;previous.base4.plan=plan
    sys.modules['reproduce']=previous
    verifier=b.module('accepted_full_regression',ROOT/'porting/canonical/2.7.1-dev.10/verify.py')
    # The old Shorts gate pins the entire pre-fix native fragment. Advance
    # that one exact pin via the successor while executing every old route,
    # method and other owner assertion on the actual integrated MPP.
    superseded=REV/'v2.7.1-dev.7/tests/verify_shorts_playback_inherited.py'
    need(sha(superseded)=='b765f0555055c77e2e32a38ea0d59fc3ddce82f41e70381492004b2562865d72','historical Shorts gate drift')
    original_run=verifier.run
    def checked_run(*args):
        if len(args)>2 and args[2]==superseded:
            args=(*args[:2],CURRENT/'tests/verify_shorts_playback_successor.py',*args[3:])
        return original_run(*args)
    verifier.run=checked_run
    ci=b.module('integration_ci',ROOT/'porting/patcher-compat/ci/current_build.py')
    ancestor=ci.fetch(cache,stable['regression_parent'])
    with tempfile.TemporaryDirectory(dir=candidate.parent) as t:
        path=Path(t)/'integrated-regression-lock.json';path.write_text(json.dumps(cumulative))
        verifier.main(ancestor,cache,candidate,lock_path=path,
                      registry_stages=(tuple(sorted(inherited_add)),tuple(sorted(playback_add)))+additional_registry,
                      extra_checks=(REV/'v2.7.3-dev.1/tests/verify_mixed.py',
                                    REV/'v2.7.3-dev.2/tests/verify_ui_owners.py',
                                    (HERE/'tests/verify_integration_scope.py' if successor is None else successor['scope_check'])))
    sys.path.insert(0,str(ROOT/'porting/tests'))
    from current_runtime_regression import test_inputs,CACHE_MANIFEST
    projector=test_inputs(cache,json.loads(CACHE_MANIFEST.read_text()))
    run(sys.executable,'-B',REV/'v2.7.2-dev.1/tests/run.py',candidate,projector,cache)
    run(sys.executable,'-B',ROOT/'porting/source-ownership/test_owner.py')
    for check in (REV/'v2.7.3-dev.3/tests/verify_runtime_logic_parity.py',
                  REV/'v2.7.3-dev.5/tests/verify_catalog_logic_parity.py',
                  REV/'v2.7.3-dev.5/tests/verify_shorts_logic_parity.py',
                  REV/'v2.7.3-dev.6/tests/verify_catalog_order_parity.py',
                  REV/'v2.7.3-dev.6/tests/verify_shorts_flow_parity.py',
                  REV/'v2.7.3-dev.7/tests/verify_shorts_view_parity.py',b.HERE/'tests/verify_shorts_list_parity.py'):
        run(sys.executable,'-B',check,parent,candidate,cache,ROOT)
    print('PASS integrated actual MPP full inherited regression, import and playback owner scopes',flush=True)
if __name__=='__main__':main(*[Path(x).resolve() for x in sys.argv[1:]])
