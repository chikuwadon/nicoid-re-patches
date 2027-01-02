"""Natural Java8 accessors: exact generated synthetic ABI and six calls.

The proof-source is derived from the single current ShortsBrowser source
by restoring private nested calls. It is never shipped as a runtime DEX.
"""
import hashlib,json,re
from pathlib import Path
from verify_shorts_attach_identity import methods,nd,need
ALIASES={'access$100':'access$200','access$200':'access$100'}
def h(s):return hashlib.sha256(s.encode()).hexdigest()
def natural(raw):
    source=raw.decode()
    for n,name in enumerate(('round','dp','text','label','showCounts','bindThumbnail')):
        pattern=rf'^    static [^\n]+ access\${n}00\([^\n]+\{{throw new AssertionError\(\);\}}\n'
        source,k=re.subn(pattern,'',source,flags=re.M);need(k==1,'exact shell removal')
        source=source.replace('access$'+str(n)+'00(',name+'(')
    need(source.endswith('}\n'),'source splice scope')
    return (source[:-2]+'''    private static GradientDrawable round(Context c,int color,int dp){return ShortsList278.round(c,color,dp);}
    private static void showCounts(TextView v,ModernShorts.Item item){ShortsList278.showCounts(v,item);}
    private static void bindThumbnail(ImageView v,ModernShorts.Item item){ShortsList278.bindThumbnail(v,item);}
}\n''').encode()
def verify(generated,actual,lock):
    a=methods(actual);g=methods(generated)
    keys={k for k in a if k.startswith('access$')}
    need(len(keys)==6 and keys==set(lock['actual']),'accessor inventory')
    need(len([k for k in g if k.startswith('access$')])==6,'unexpected extra natural accessor')
    for k in keys:
        name=k.split('(')[0];generated_key=ALIASES.get(name,name)+k[len(name):]
        need(h(a[k])==lock['actual'][k] and h(g[generated_key])==lock['generated'][generated_key],'raw accessor drift')
        need(nd(g[generated_key].replace(generated_key,k))==nd(a[k]),'natural compiler ABI/body drift')
    print('PASS all six natural Java8 compiler accessors, allowing only exact name aliases $100/$200; real definitions preserved',flush=True)
