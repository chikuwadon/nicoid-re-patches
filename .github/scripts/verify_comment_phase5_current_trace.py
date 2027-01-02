"""Verify actual extracted six current Java archives/87 declared callables and one natural λ.
The other nine DEX definitions are exact generated initializer or natural SAM/lambda methods.
"""
import csv,hashlib,json,re,subprocess,tempfile
from pathlib import Path
from zipfile import ZipFile
def need(ok,msg):
    if not ok:raise ValueError(msg)
def expected_rows(root,s):
    old=json.loads((Path(root)/'porting/revisions/v2.7.3-dev.110/comment-ownership.json').read_text())
    rows={**s['proof']['methods'],'CommentMotionRules':old['proof']['methods']['Le/e/a/CommentMotionRules;']}
    expected=set();implicit=set()
    for t,r in rows.items():
        outer=t.split('$')[0];owner=t.split('$')[-1]
        path=s['source'][outer+'.java']['path']
        for k in r['methods']:
            n,tail=k.split('(',1);params=tail.split(')',1)[0]
            a=re.findall(r'\[+(?:L[^;]+;|[ZBCSIJFD])|L[^;]+;|[ZBCSIJFD]',params)
            need(''.join(a)==params,'method descriptor')
            if t.endswith('$$ExternalSyntheticLambda0') or n.startswith('lambda$') or n=='<clinit>' or (n=='<init>' and t in ('CommentMotionRules','ScrollingTimeline267')):
                implicit.add((t,k));continue
            tag=(path,'callable',owner,n,len(a),0,0)
            need(tag not in expected,'duplicate callable identity '+str(tag));expected.add(tag)
    need(len(expected)==87 and len(implicit)==9,'87 explicit current actual methods / 9 generated init-lambda-SAM methods')
    line,col=s['lambda_position']
    expected.add((s['source']['CommentStyle.java']['path'],'lambda','','',-1,line,col))
    return expected
def verify(root,cli,db,manifest):
    root=Path(root);db=Path(db);s=json.loads(Path(manifest).read_text())
    expected=expected_rows(root,s)
    with ZipFile(db/'src.zip') as z:
        for row in s['source'].values():
            path=row['path'];raw=(root/path).read_bytes()
            need(hashlib.sha256(raw).hexdigest()==row['sha256'],'exact authoritative comment source SHA '+path)
            members=[n for n in z.namelist() if n==path or n.endswith('/'+path)]
            need(len(members)==1 and z.read(members[0])==raw,'exact actual current comment archive '+path)
        # Do not count the preceding incomplete copies as the new full owner.
        prior={f"porting/source-ownership/fragments/phase5-comments/java/e/e/a/{n}.java" for n in ('CommentFrames','CommentRate221','CommentStyle','ScrollingTimeline267')}
        need(not any(any(n==p or n.endswith('/'+p) for p in prior) for n in z.namelist()),'superseded incomplete comment source was extracted')
    with tempfile.TemporaryDirectory() as t:
        b=Path(t)/'proof.bqrs';c=Path(t)/'proof.csv'
        subprocess.run([str(cli),'query','run','--database',str(db),'--output',str(b),str(root/'.github/codeql/kotlin-trace/VerifyCommentPhase5Current.ql')],check=True,cwd=root)
        subprocess.run([str(cli),'bqrs','decode','--format=csv','--output',str(c),str(b)],check=True)
        with c.open(newline='',encoding='utf-8') as f:rows=list(csv.reader(f))
    need(rows and len(rows[0])==7 and all(len(r)==7 for r in rows[1:]),'current comment extraction CSV shape')
    seen={(p,k,o,n,int(a),int(l),int(c)) for p,k,o,n,a,l,c in rows[1:]}
    need(expected<=seen,'missing current actual comment expression/callable '+str(sorted(expected-seen)))
    need({x for x in seen if x[1]=='lambda'}=={x for x in expected if x[1]=='lambda'},'actual single natural listener lambda position')
    print('PASS actual CodeQL complete current comment 87 named callable identities, 1 natural lambda, 9 exact D8 generated initializer/lambda/SAM method pins, 6 exact source archives',flush=True)
if __name__=='__main__':
    import sys
    verify(*sys.argv[1:5])
