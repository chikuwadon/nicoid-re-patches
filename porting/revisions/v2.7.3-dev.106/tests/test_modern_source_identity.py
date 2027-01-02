"""Fail closed on real retryHome source/parent/generated/proof drift."""
import copy,json,tempfile
from pathlib import Path
from verify_modern_source_identity import verify,methods,normalized,RETRY

def check(root,manifest,generated,parent,final):
    d=json.loads(manifest.read_text());n=0
    with tempfile.TemporaryDirectory() as t:
        t=Path(t)
        def reject(f):
            try:f()
            except ValueError:return 1
            raise AssertionError('invalid source proof accepted')
        p=t/'manifest.json'
        for fn in [
            lambda m:m['counts'].update(nondebug_exact=30),
            lambda m:m.update(adopted=m['adopted']+['openVideos()V']),
            lambda m:m['method_evidence'][RETRY].update(normalized_sha256='0'*64),
            lambda m:m['source'].update(sha256='0'*64),
        ]:
            q=copy.deepcopy(d);fn(q);p.write_text(json.dumps(q))
            n+=reject(lambda:verify(root,p,generated,parent,final))
        for role,path in [('generated',generated),('parent',parent),('final',final)]:
            raw=path.read_text();body=methods(raw)[RETRY]
            changed=body.replace('->isEmpty()Z','->isBlank()Z')
            assert changed!=body
            f=t/(role+'.smali');f.write_text(raw.replace(body,changed,1))
            args=[generated,parent,final];args[('generated','parent','final').index(role)]=f
            n+=reject(lambda:verify(root,manifest,*args))
    print('PASS',n,'retryHome identity negative cases')
if __name__=='__main__':
    import sys
    check(*map(Path,sys.argv[1:]))
