from pathlib import Path
import os,sys,shutil
from reproduce import ROOT,module,HERE,PREV,KEYS,run,need,prior,abi_roots,apply_revision,reviewed
def main(work,android,previous,cache,javac):
    work.mkdir(parents=True,exist_ok=False);history=work/'accepted'
    run(sys.executable,'-B',PREV/'trace_current.py',history,android,previous,cache,javac)
    # Reuse the previous trace's canonical public disassembly and reviewed
    # Shorts overlay, then add only the new declarations and Java sources.
    current=history/'accepted'/'shorts';older=history/'accepted'/'accepted'/'current'
    area=work/'revised';area.mkdir();roots={k:(current/('before-'+k),current/(k+'.dex')) for k in KEYS}
    trees={k:area/('donor-'+k) for k in KEYS}
    for k,dst in trees.items():shutil.copytree(current/('donor-'+k),dst)
    cp=prior.ensure(cache,full=False);apply_revision(roots,trees,area,cp)
    abi=prior.make_abi(abi_roots(roots,trees,area),area);reviewed()
    out=area/'compiled';out.mkdir();files=sorted((HERE/'java').rglob('*.java'))
    deps=[history/'motion',current/'compiled',older/'compiled',abi,cache/'deps/api28.jar']
    trace=module('mixed_source_trace',ROOT/'porting/source-ownership/mixed_trace.py')
    files,mixed=trace.select(ROOT,work,files)
    need(all(x.exists() for x in deps),'missing reused trace classpath')
    if mixed:deps.insert(0,mixed)
    if files:run(javac,'-source','8','-target','8','-g:none','-encoding','UTF-8','-proc:none','-cp',os.pathsep.join(map(str,deps)),'-d',out,*files)
if __name__=='__main__':main(*map(Path,sys.argv[1:]))
