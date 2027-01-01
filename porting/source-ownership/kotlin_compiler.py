"""Pinned host-only Kotlin compilation. Never packages the compiler/stdlib."""
import concurrent.futures
import hashlib,json,os,subprocess,tempfile
from pathlib import Path

HERE=Path(__file__).resolve().parent

def need(ok,msg):
    if not ok:raise ValueError(msg)

def sha(path):
    with path.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()

def tools(cache):
    lock=json.loads((HERE/'kotlin-tool-lock.json').read_text())
    location=Path(os.environ.get('NICOID_KOTLIN_TOOL_CACHE',str(cache/'kotlin'))).absolute()
    need(location.resolve()==location,'unsafe Kotlin tool cache')
    location.mkdir(parents=True,exist_ok=True)
    def fetch(item):
        name,row=item
        jar=location/(name+'.jar')
        need(jar.resolve()==jar,'symlink in Kotlin tool cache')
        def ok(p):return p.is_file() and p.stat().st_size==row['bytes'] and sha(p)==row['sha256']
        if not jar.exists():
            with tempfile.TemporaryDirectory(dir=location) as td:
                part=Path(td)/'download.jar'
                for mirror in ('https://repo.maven.apache.org/maven2/','https://repo1.maven.org/maven2/','https://maven-central.storage-download.googleapis.com/maven2/'):
                    result=subprocess.run(['curl','--disable','-fsSL','--proto','=https','--proto-redir','=https','--connect-timeout','10','--max-time','180','--max-filesize',str(row['bytes']),'-o',str(part),mirror+row['maven']],check=False)
                    if result.returncode==0 and ok(part):
                        os.replace(part,jar);break
                else:raise ValueError('Kotlin compiler input unavailable: '+name)
        need(ok(jar),'unverified Kotlin host tool: '+name)
        return name,jar
    with concurrent.futures.ThreadPoolExecutor(max_workers=4) as pool:
        jars=dict(pool.map(fetch,sorted(lock.items())))
    return jars

def compile_kotlin(cache,source,out):
    jars=tools(cache)
    cp=os.pathsep.join(str(jars[n]) for n in sorted(jars))
    out.mkdir(parents=True,exist_ok=True)
    # Kotlin/stdlib exists only in compiler and compile-only classpaths. The
    # narrow bridge explicitly passes non-null formatter constants. Suppress
    # runtime assertion generation: inherited Intrinsics is a reduced ABI.
    subprocess.run(['java','-Xmx512m','-cp',cp,'org.jetbrains.kotlin.cli.jvm.K2JVMCompiler',
        '-no-stdlib','-no-reflect','-classpath',str(jars['kotlin-stdlib']),
        '-jvm-target','1.8','-module-name','nicoidShortsTime',
        '-Xno-param-assertions','-Xno-call-assertions','-Xno-receiver-assertions',
        '-d',str(out),str(source)],check=True)
    need({p.relative_to(out).as_posix() for p in out.rglob('*.class')}
        =={'e/e/a/ShortsPostedTime272Kt.class'},'unexpected Kotlin synthetic/program types')
    print('KOTLIN 2.4.21 SOURCE',source,sha(source),flush=True)
    return jars['kotlin-stdlib']
