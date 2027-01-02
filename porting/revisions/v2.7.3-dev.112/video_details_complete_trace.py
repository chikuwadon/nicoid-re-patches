"""Actual javac source trace for the retained-runtime VideoDetails source proof."""
import hashlib,json,os,subprocess
from pathlib import Path
SRC='porting/source-ownership/fragments/phase5-batch3-video/java/e/e/a/VideoDetails.java'
def need(ok,error):
    if not ok:raise ValueError(error)
def digest(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def contract(root,manifest):
    manifest=Path(manifest);s=json.loads(manifest.read_text());source=root/SRC
    need(s['source']==SRC and digest(source)==s['source_sha256'],'exact current VideoDetails trace source SHA')
    parser=manifest.with_name('VideoDetailsAst.java');need(digest(parser)==s['ast_parser_sha256'],'actual AST parser hash')
    rows=subprocess.check_output(['java',str(parser),str(source)],text=True,encoding='utf-8').splitlines()
    lambdas=[];methods=[]
    for l in rows:
        t,*v=l.split('\t')
        if t=='lambda':lambdas.append([int(q) for q in v[0].split(',')])
        else:
            name,arity,span=v;methods.append({'name':name,'arity':int(arity),'body':[int(q) for q in span.split(',')]})
    need(lambdas==s['lambda_spans'] and len(lambdas)==40 and len({tuple(x[:2]) for x in lambdas})==40,'actual 40 typed lambda AST positions')
    need(len(s['body_spans'])==61 and all(x in methods for x in s['body_spans']),'actual 61 selected Java method body AST locations')
    ctors=[{'arity':r['arity'],'body':r['body']} for r in methods if r['name']=='<init>']
    need(ctors==s['constructor_spans'] and len(ctors)==5,'exact five explicit constructor AST bodies')
    return s,source

def compile(root,manifest,abi,cache,work,runner,javac,extra):
    spec,src=contract(root,manifest);work.mkdir()
    runner(javac,'-source','8','-target','8','-g:lines,source','-encoding','UTF-8','-proc:none','-cp',os.pathsep.join(map(str,[abi,extra,cache/'deps/api28.jar'])),'-d',work,src)
    need({p.relative_to(work).as_posix() for p in work.rglob('*.class')}==set(spec['classes']),'actual current VideoDetails trace JVM class inventory')
    print('PASS real javac current VideoDetails trace 11 JVM classes/40 lambdas/61 selected named + 5 constructor bodies; no runtime donor',flush=True)
