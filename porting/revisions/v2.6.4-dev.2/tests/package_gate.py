"""Compare a locally applied qualification APK and its MPP against the canonical 2.6.3 proof.
Arguments: candidate.mpp candidate.apk stable.mpp stable.apk proof-directory output-directory.
Set FINGERPRINT_CP to the runtime classpath of Fingerprint.java and Google smali.
"""
import hashlib,zipfile,zlib,struct,json,sys,io,subprocess,os,re
from pathlib import Path as P
mpp,apk,bm,ba,proof,out=map(P,sys.argv[1:]);out.mkdir(exist_ok=True,parents=True)
def sha(data):return hashlib.sha256(data).hexdigest()
def pack(p):
 with zipfile.ZipFile(p) as z:
  assert not z.testzip() and len(set(z.namelist()))==len(z.namelist())
  entries={i.filename:(sha(z.read(i)),i.file_size,i.compress_size) for i in z.infolist()}
  dex={}
  def inspect(key,b):
   assert b[:4]==b'dex\n' and b[7]==0 and struct.unpack_from('<I',b,32)[0]==len(b) and hashlib.sha1(b[32:]).digest()==b[12:32] and struct.unpack_from('<I',b,8)[0]==zlib.adler32(b[12:]),key
   val=[struct.unpack_from('<I',b,i)[0] for i in (64,72,80,88,96)]
   assert all(v<=65536 for v in val[:4]),(key,val)
   dex[key]=dict(zip(('types','protos','fields','methods','classes'),val),version=b[4:7].decode())
  for n in entries:
   if n.endswith(('.mpe','.dex')): inspect(n,z.read(n))
   elif n.endswith('.zip'):
    with zipfile.ZipFile(io.BytesIO(z.read(n)))as sub:
     assert not sub.testzip() and len(set(sub.namelist()))==len(sub.namelist())
     for k in sub.namelist():
      if k.endswith('.dex'):inspect(n+'!'+k,sub.read(k))
  return entries,dex
def require_hash(p,want):
 got=sha(p.read_bytes());assert got==want,(p.name,got);return got
require_hash(bm,'1483abb8db01e9bd3f6eb45b4a0722ecb2379659855be1d5312ed8dd5027ea69')
require_hash(ba,'92ce253893126cc7fbbab630a72fa4dcc41ad90fefb99f63bbf7f5c2ee15e175')
def diff(a,b):
 return {'added':sorted(b.keys()-a.keys()),'removed':sorted(a.keys()-b.keys()),'changed':sorted(n for n in a.keys()&b.keys()if a[n]!=b[n])}
outdata={}
for key,old,new in [('mpp',bm,mpp),('apk',ba,apk)]:
 oe,od=pack(old);ne,nd=pack(new);d=diff({k:v[0]for k,v in oe.items()},{k:v[0]for k,v in ne.items()});assert (not d['added'] and not d['removed']) if key=='mpp' else all(re.fullmatch(r'classes[0-9]*\.dex',x)for x in d['added']+d['removed']),d
 if key=='mpp':
  reg='app/nicoid/patches/LegacyOkHttpPrune262'
  assert set(d['changed'])=={'META-INF/MANIFEST.MF',reg+'.class','classes.dex','nicoid/helpers.mpe'},d
  with zipfile.ZipFile(old)as zo,zipfile.ZipFile(new)as zn:
   before=zo.read('META-INF/MANIFEST.MF');after=zn.read('META-INF/MANIFEST.MF');assert after==before.replace(b'Version: 2.6.3\r\n',b'Version: 2.6.4-dev.2\r\n')
   def root(archive,fn):
    z=out/(fn+'.zip'); fp=out/(fn+'.tsv');
    with zipfile.ZipFile(z,'w')as wrap:wrap.writestr('classes.dex',archive.read('classes.dex'))
    subprocess.run(['java','-Xmx300m','-XX:ActiveProcessorCount=2','-cp',os.environ['FINGERPRINT_CP'],'Fingerprint',str(z),str(fp)],check=True);return dict(l.split('\t',1)for l in fp.read_text().splitlines())
   root_delta=diff(root(zo,'root-old'),root(zn,'root-new'));assert root_delta==dict(added=[],removed=[],changed=['L'+reg+';']), root_delta
   assert nd['classes.dex']['version']==od['classes.dex']['version']=='038'
  assert all(od[k]==nd[k]for k in od if k not in ('nicoid/helpers.mpe','classes.dex'))
  j=out/'helper.zip'
  with zipfile.ZipFile(new)as z,zipfile.ZipFile(j,'w')as archive:archive.writestr('classes.dex',z.read('nicoid/helpers.mpe'))
 else:
  assert all(re.fullmatch(r'classes\d*\.dex',n)for n in d['changed']),d;j=new
 fp=out/(key+'.tsv')
 subprocess.run(['java','-Xmx560m','-XX:ActiveProcessorCount=2','-cp',os.environ['FINGERPRINT_CP'],'Fingerprint',str(j),str(fp)],check=True)
 def tsv(p): return dict(line.split('\t',1)for line in p.read_text().splitlines())
 basefp=proof/('proof/stable.tsv' if key=='mpp' else 'applied-proof/classes.tsv')
 if not basefp.exists():
  basefp=out/(key+'-baseline.tsv');source=old
  if key=='mpp':
   source=out/'helper-baseline.zip'
   with zipfile.ZipFile(old)as z,zipfile.ZipFile(source,'w')as archive:archive.writestr('classes.dex',z.read('nicoid/helpers.mpe'))
  subprocess.run(['java','-Xmx560m','-XX:ActiveProcessorCount=2','-cp',os.environ['FINGERPRINT_CP'],'Fingerprint',str(source),str(basefp)],check=True)
 base=tsv(basefp); cand=tsv(fp);dt=diff(base,cand)
 allowed={'Le/e/a/BikeRunSelector;','Le/e/a/BikeRunSelector$Choice;','Le/e/a/PatchVersion237;'}
 assert not dt['removed'] and set(dt['changed'])==allowed,dt
 assert dt['added'] and all(t.startswith('Le/e/a/internal/survival/')for t in dt['added']),dt
 assert all('Le/e/a/internal/survival/'+role+';' in cand for role in ('Run','Run$Obj','Combat','World','Progress'))
 if key=='mpp':
  with zipfile.ZipFile(new)as z:
   for member in ('classes.dex',reg+'.class'):
    actual={x.decode() for x in re.findall(rb'Le/e/a/internal/survival/[A-Za-z0-9_$/]+;',z.read(member))}
    assert actual==set(dt['added']),(member,actual.symmetric_difference(dt['added']))
 totals=lambda x: sum(v[1] for v in x.values()); totalsz=lambda x:sum(v[2] for v in x.values())
 entry_sizes={n:dict(before_uncompressed=oe.get(n,[0,0,0])[1],after_uncompressed=ne.get(n,[0,0,0])[1],before_compressed=oe.get(n,[0,0,0])[2],after_compressed=ne.get(n,[0,0,0])[2]) for n in set(oe)|set(ne) if oe.get(n)!=ne.get(n)}
 outdata[key]=dict(before_dex=od,entry_sizes=entry_sizes,file=new.name,sha256=sha(new.read_bytes()),base_bytes=old.stat().st_size,bytes=new.stat().st_size,bytes_delta=new.stat().st_size-old.stat().st_size,payload_bytes_delta=totals(ne)-totals(oe),compressed_member_bytes_delta=totalsz(ne)-totalsz(oe),member_delta=d,type_delta=dt,identical_original_types=sum(k in cand and v==cand[k]for k,v in base.items()if not k.startswith('asset:')),identical_nonDEX=sum(k in cand and v==cand[k] for k,v in base.items()if k.startswith('asset:')),dex=nd)
assert outdata['apk']['type_delta']==outdata['mpp']['type_delta']
assert outdata['apk']['bytes_delta'] <= 500000, '500,000 byte APK cap'
(out/'independent-package.json').write_text(json.dumps(outdata,indent=2,ensure_ascii=False))
for k,v in outdata.items():print('%s %s: delta bytes=%d, new types=%d, unchanged original=%d, unchanged non-DEX=%d, modified=%s'%(k,v['sha256'],v['bytes_delta'],len(v['type_delta']['added']),v['identical_original_types'],v['identical_nonDEX'],v['type_delta']['changed']))
