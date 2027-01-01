"""Verify the finalized current Java/Kotlin CodeQL database without uploading it."""
import csv,json,os,subprocess,tempfile
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2]
OWNER='2.7.3-dev.1'
PHASE3='2.7.3-dev.2'
contract=json.loads((ROOT/'porting/current-build.json').read_text())
if contract['source_owner'] not in (OWNER,PHASE3):
    print('No phase-2 current trace contract on this revision')
    raise SystemExit(0)
def need(ok,msg):
    if not ok:raise ValueError(msg)
path=Path(os.environ['CODEQL_TRACE_CLI'])
dbs=json.loads(os.environ['CODEQL_TRACE_DATABASES'])
java=[Path(v) for k,v in dbs.items() if k in ('java','java-kotlin')]
need(path.is_file() and len(java)==1 and java[0].is_dir(),'missing finalized Java/Kotlin CodeQL database')
query=ROOT/'.github/codeql/kotlin-trace/VerifyMixedSource.ql'
expected={f'porting/revisions/v{OWNER}/java/e/e/a/ShortsCard274.java',
          f'porting/revisions/v{OWNER}/kotlin/e/e/a/ShortsPostedTime272.kt'}
ui_expected=set()
older=set()
if contract['source_owner']==PHASE3:
    manifest=json.loads((ROOT/'porting/revisions'/('v'+PHASE3)/'ui-ownership.json').read_text())
    ui_expected={r['source']['path'] for r in manifest['sources'].values()}
    ui_expected.add('porting/source-ownership/java/e/e/a/CommentSearch268.java')
    older={f'porting/revisions/{batch}/java/e/e/a/{name}'
           for batch,names in manifest['historical_security_sources'].items() for name in names}
with tempfile.TemporaryDirectory() as temp:
    bqrs=Path(temp)/'proof.bqrs';rows=Path(temp)/'proof.csv'
    # Use the same official CodeQL bundle and already installed library packs
    # as the normal analysis; no separate scanner or new runtime dependency.
    subprocess.run([path,'query','run','--database',java[0],'--output',bqrs,query],check=True,cwd=ROOT)
    subprocess.run([path,'bqrs','decode','--format=csv','--output',rows,bqrs],check=True)
    with rows.open(newline='') as f:
        values={row[0] for row in list(csv.reader(f))[1:] if row}
    if contract['source_owner']==OWNER:
        values={v for v in values if v.endswith(('/ShortsCard274.java','/ShortsPostedTime272.kt'))}
        need(values==expected,'actual Kotlin/Java extraction or historical-owner drift: '+str(sorted(values)))
    else:
        # Some genuinely historical revisions predate the named callable.
        # Accept only those explicit audit paths, never current superseded
        # v2.7.1 variants; all authoritative current callables are mandatory.
        need(values-older==expected|ui_expected,'current source/extraction owner drift: '+str(sorted(values)))
        print('PASS CodeQL actual current Java UI/CommentSearch callables; earlier audit paths',len(values&older),flush=True)
    print('PASS CodeQL actual parse callables extracted from both authoritative current sources',flush=True)
