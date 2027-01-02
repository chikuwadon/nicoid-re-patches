"""Static evidence for retained historical adapter; does not prove absence of computed reflection."""
import hashlib,json,re,io
from pathlib import Path
from zipfile import ZipFile
H=Path(__file__).resolve().parent
OWNER='Le/e/a/MiniSession225$SurfaceKeeper$$ExternalSyntheticLambda0;'
TARGET='Le/e/a/MiniSession225$SurfaceKeeper;'
NAME='lambda$0$e-e-a-MiniSession225$SurfaceKeeper'
SIG=NAME+'(Landroid/view/View;)V'
def need(x,m):
 if not x:raise ValueError(m)
def sha(b):return hashlib.sha256(b).hexdigest()
def entries(z,prefix=''):
 for n in z.namelist():
  b=z.read(n)
  if n=='nicoid/cast-sdk.zip':
   with ZipFile(io.BytesIO(b)) as nested:yield from entries(nested,prefix+n+'/')
  else:yield prefix+n,b

def verify(candidate,helper=None):
 d=json.loads((H/'orphan-proof.json').read_text());simple=OWNER[1:-1].rsplit('/',1)[-1];dot=OWNER[1:-1].replace('/','.')
 seen={};hits=[]
 with ZipFile(candidate) as z:
  for p,b in entries(z):
   o=b.count(OWNER.encode());t=b.count(NAME.encode());di=b.count(dot.encode());si=b.count(simple.encode());
   if b.startswith(b'dex\n'):seen[p]={'owner_string_count':o,'dotted_owner_count':di,'target_name_count':t,'sha256':sha(b)}
   if o or t or di or si:hits.append((p,o,t,di,si))
 need(hits==[('nicoid/helpers.mpe',1,1,0,1)],'no other direct class or literal reflection hit in all MPP entries and nested Cast')
 prev={x['path']:{k:v for k,v in x.items() if k!='path'} for x in d['all_dex_payloads']};need(set(prev)==set(seen),'all top/nested DEX inventory')
 for p,r in seen.items():
  x=prev[p];need({k:v for k,v in x.items() if k!='sha256'}=={k:v for k,v in r.items() if k!='sha256'} and (p=='nicoid/helpers.mpe' or x['sha256']==r['sha256']),'exact historical residual binary scope '+p)
 if helper is not None:
  raw=Path(helper)/(OWNER[1:-1]+'.smali');text=raw.read_text();need(sha(raw.read_bytes())==d['prior_stock']['raw_sha256'],'approved preserved adapter raw')
  targets=(Path(helper)/(TARGET[1:-1]+'.smali')).read_text();need(not re.search(r'(?m)^\.method [^\n]*'+re.escape(SIG)+r'$',targets),'historical absent target still absent')
  hits=[];refs=[]
  for f in Path(helper).rglob('*.smali'):
   s=f.read_text()
   for line in s.splitlines():
    if OWNER in line:hits.append((f,line))
    if TARGET+'->'+SIG in line:refs.append((f,line))
  need(len(hits)==5 and all(f==raw for f,l in hits) and len(refs)==1 and refs[0][0]==raw,'no incoming code reference in helper and exact own unresolved target')
 print('PASS preserved historical synthetic adapter with absent target, no external static/literal incoming reference in all top-level and nested Cast payloads; computed reflection not ruled out',flush=True)
