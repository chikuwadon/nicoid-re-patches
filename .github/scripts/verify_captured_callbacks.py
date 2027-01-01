"""Prove actual CodeQL capture of all 32 Java lambdas, reusing its finalized DB."""
import csv
import hashlib
import json
import subprocess
import tempfile
from pathlib import Path
from zipfile import ZipFile

SOURCE='extensions/extension/src/main/java/e/e/a/ModernShorts.java'
SUPPORT='extensions/extension/src/main/java/e/e/a/ShortsRules.java'
EXPECTED={
    # Source start locations independently measured using JavaCompiler's
    # JavacTask.parse() and Trees.getSourcePositions() on the reviewed SHA.
    260:50, 285:48, 316:20, 317:39, 318:41, 322:40, 323:46,
    373:33, 389:27, 390:26, 427:37, 442:27, 443:33, 473:65,
    502:43, 513:79, 521:81, 523:83, 525:79, 527:35, 531:30,
    532:123, 546:22, 606:36, 610:70, 611:67, 654:27, 655:24,
    717:19, 725:30, 757:30, 875:26,
}

def need(ok,msg):
    if not ok:raise ValueError(msg)

def sources(root,db,manifest):
    recipe=json.loads(manifest.read_text())
    specs=recipe['sources']
    need([entry['path'] for entry in specs]==[SOURCE,SUPPORT] and len(recipe['definitions'])==len(EXPECTED)==32,
         'captured Java source scope mismatch')
    checked={}
    # Cumulative Gradle build disables historical generateNicoidVersion,
    # so source SHA is identical in working tree, proof and extractor archive.
    with ZipFile(db/'src.zip') as z:
        names=z.namelist()
        for spec in specs:
            rel=spec['path']; expected=spec['sha256']
            file=root/rel
            need(file.resolve()==file and file.is_file(),'unsafe captured source path '+rel)
            contents=file.read_bytes()
            need(hashlib.sha256(contents).hexdigest()==expected,'captured source SHA drift '+rel)
            members=[name for name in names if name==rel or name.endswith('/'+rel)]
            need(len(members)==1,'missing/ambiguous CodeQL archived source '+rel)
            need(z.read(members[0])==contents,'CodeQL archived source differs from manifest '+rel)
            checked[rel]=contents.decode('utf-8')
    return checked[SOURCE]

def validate(rows,source):
    lines=source.splitlines()
    positions=set();seen_lines=set()
    for row in rows:
        need(len(row)==5 and row[0]==SOURCE,'unexpected captured CodeQL row')
        line,column,endline,endcolumn=map(int,row[1:])
        need(line in EXPECTED and line not in seen_lines and (line,column) not in positions and
             line<=endline<=len(lines) and
             1<=column<=len(lines[line-1].encode('utf-8')) and
             1<=endcolumn<=len(lines[endline-1].encode('utf-8')) and
             (line,column)<=(endline,endcolumn) and lines[line-1].count('->')==1,
             'missing/duplicate/invalid Java lambda position '+str(row))
        positions.add((line,column));seen_lines.add(line)
    need(seen_lines==set(EXPECTED) and len(positions)==32,'CodeQL did not extract all 32 distinct Java lambdas')
    return len(positions)

def verify(root,cli,db,manifest):
    root=root.resolve()
    source=sources(root,db,manifest)
    query=root/'.github/codeql/kotlin-trace/VerifyCapturedCallbacks.ql'
    with tempfile.TemporaryDirectory() as temp:
        bqrs=Path(temp)/'callback-proof.bqrs'; decoded=Path(temp)/'callback-proof.csv'
        subprocess.run([cli,'query','run','--database',db,'--output',bqrs,query],check=True,cwd=root)
        subprocess.run([cli,'bqrs','decode','--format=csv','--output',decoded,bqrs],check=True)
        with decoded.open(newline='',encoding='utf-8') as f:
            rows=list(csv.reader(f))
        need(rows and len(rows[0])==5,'malformed CodeQL decoded output')
        count=validate(rows[1:],source)
    print(f'PASS CodeQL actual {count} distinct captured Java lambdas, manifest-pinned source archive; no extra compilation',flush=True)
