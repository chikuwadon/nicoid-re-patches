"""Validate approved nested Cast SDK member and narrow compile-only ABI."""
import io,zipfile,hashlib,re,json
from pathlib import Path
def sha(x):
 if isinstance(x,Path):x=x.read_bytes()
 return hashlib.sha256(x).hexdigest()
def need(x,m):
 if not x:raise ValueError(m)
CAST='bb259741bee08bae064af25d1735760caa8fd99e1eaecc697e362d59f35422d0'
SDK='567800b3b7f95c121d75a5cbeb14a9a86f6cfa35f2cb120413f74491aa85fe56'
TYPES={
 'CastGlyph282':{'raw':'877e2ff1005031e2eb64054215bd708fa03c6d94b2c5c369db2c7811657c8885','header':'.class public final Le/e/a/CastGlyph282;','methods':['public static draw(Landroid/graphics/Canvas;Landroid/graphics/Paint;)V'],'source':'261fd5556e1fc0f46eedc2f683a90fc72b5cc3cf8aa4453a5b3f9f6d247aa01d','class':'098a22032ffb83d7c490054d3c78e52d6361ac55a7f17f137502595612dd8dc2'},
 'PlayerActions281':{'raw':'15787862c2a8025ee0363d15fc23c5435148cb762b13074539ef27203c4ef5e9','header':'.class final Le/e/a/PlayerActions281;','methods':['static feedback(Landroid/view/View;)V','static ripple(Landroid/view/View;Landroid/graphics/drawable/Drawable;)Landroid/graphics/drawable/Drawable;'],'source':'4415e19fe30c9c88f2b5268a9987aeee1cda1dc2765f7384e6562c6d937055a6','class':'aee6b6c4590ca580fc4801d8e1382969d781ffd70d9987f9ea4f38d67d503aaf'},
}
def extract(mpp,target):
 with zipfile.ZipFile(mpp) as z:
  raw=z.read('nicoid/cast-sdk.zip');need(sha(raw)==CAST,'actual nested Cast SDK archive')
 with zipfile.ZipFile(io.BytesIO(raw)) as z:
  dex=z.read('sdk-3.dex');need(sha(dex)==SDK,'actual sdk-3.dex')
 Path(target).write_bytes(dex)
def verify(decoded,source,classes):
 for n,p in TYPES.items():
  f=Path(decoded)/'e/e/a'/(n+'.smali');need(sha(f)==p['raw'],'actual raw '+n);s=f.read_text();need(s.startswith(p['header']+'\n'),'type flags '+n)
  for m in p['methods']:need(len(re.findall(r'(?m)^\.method '+re.escape(m)+'$',s))==1,'member ABI '+n)
  need(sha(Path(source)/'e/e/a'/(n+'.java'))==p['source'],'narrow stub source '+n);need(sha(Path(classes)/'e/e/a'/(n+'.class'))==p['class'],'compiled stub class '+n)
 return {'archive_sha256':CAST,'sdk3_sha256':SDK,'types':TYPES,'compile_only':True}
if __name__=='__main__':
 import sys
 receipt=verify(*map(Path,sys.argv[1:4]));Path(sys.argv[4]).write_text(json.dumps(receipt,indent=2,sort_keys=True)+'\n')
