"""Inspect and execute the actual selector branch bytecode decoded from a patched APK. Not an Android emulator."""
from pathlib import Path as P
import re,sys,zipfile,tempfile,subprocess
OLD=('Le/e/a/internal/standard150/BikeRun;','Le/e/a/BikeRun;','Le/e/a/internal/classic131/BikeRun;')
NEW='Le/e/a/internal/survival/Survival;'
def method(text,signature):return re.search(r'(?ms)^\.method [^\n]*'+re.escape(signature)+r'\n(.*?)^\.end method',text)[1]
def trace(body,n):
 ops=[x.strip() for x in body.splitlines() if x.strip() and not x.strip().startswith(('.','#'))]
 targets={v:i for i,v in enumerate(ops) if v.startswith(':')}
 a={'p2':n,'p0':'choice'};pc=0;dismiss=0;opened=[]
 for _ in range(50):
  line=ops[pc];pc+=1
  if line.startswith(':'):continue
  if line=='return-void':return (dismiss,opened)
  if line.startswith('const/4 '):
   reg,val=line[8:].split(', ');a[reg]=int(val,0);continue
  if line.startswith('if-'):
   pred,args=line.split(' ',1);t=args.split(', ');v=a[t[0]];dest=t[-1]
   take={'if-ltz':lambda:v<0,'if-gt':lambda:v>a[t[1]],'if-nez':lambda:v!=0,'if-ne':lambda:v!=a[t[1]],'if-eq':lambda:v==a[t[1]]}[pred]()
   if take:pc=targets[dest]
  elif line.startswith('iget-object '):
   dst=line.split(' ',1)[1].split(', ')[0];a[dst]=line.split('->')[1].split(':')[0]
  elif line.endswith('Dialog;->dismiss()V'):assert a['v0']=='host';dismiss+=1
  elif line.endswith('->open(Landroid/app/Activity;)V'):assert a['v0']=='activity';opened.append(line.split('}, ')[1].split('->')[0])
  else:raise ValueError('unhandled selector op '+line)
 raise ValueError('selector did not terminate')
def gate(apk,cp,modern):
 with tempfile.TemporaryDirectory() as t:
  w=P(t);ids=['e/e/a/BikeRunSelector','e/e/a/BikeRunSelector$Choice','e/e/a/GameLauncher219','e/e/a/internal/standard150/BikeRun$Track']
  if modern:ids+=['e/e/a/internal/survival/Survival']
  with zipfile.ZipFile(apk) as z:
   for n in z.namelist():
    if not re.fullmatch(r'classes\d*\.dex',n):continue
    p=w/n;p.write_bytes(z.read(n))
    subprocess.run(['java','-XX:ActiveProcessorCount=1','-Xmx160m','-cp',cp,'com.android.tools.smali.baksmali.Main','d','-a','28','-j','1','--classes',','.join('L'+i+';' for i in ids),str(p),'-o',str(w/'smali')],check=True)
  def read(i):return (w/('smali/'+i+'.smali')).read_text()
  assert all((w/('smali/'+i+'.smali')).is_file() for i in ids)
  selector,choice,launcher,track=map(read,ids[:4]);assert 'Le/e/a/BikeRunSelector;->open(Landroid/app/Activity;)' in launcher
  op=method(selector,'open(Landroid/app/Activity;)V')
  assert op.index('BikeRecordVersion220;->migrate')<op.index('standard150/BikeRun;->open')
  assert '->isTitleHit(' in track and '->showFor(' in track and '->performClick()Z' in track
  show=method(selector,'showFor(Landroid/view/View;)V')
  assert show.count('aput-object')==(4 if modern else 3) and show.count('->setItems(')==1
  assert ('v2.0' in show)==modern and 'v1.4.3' in show and 'v1.3.1' in show
  on=method(choice,'onClick(Landroid/content/DialogInterface;I)V')
  valid=OLD+((NEW,)if modern else ())
  for n in [-2147483648,-1,0,1,2,3,4,99,2147483647]:
   assert trace(on,n)==((1,[valid[n]])if 0<=n<len(valid) else(0,[])),n
  if modern:assert '.method public static open(Landroid/app/Activity;)V' in read(ids[-1])
 print('PASS entry selector '+('candidate' if modern else 'baseline')+': launcher, migration, title tap, item count and nine actual handler paths')
if __name__=='__main__':gate(P(sys.argv[1]),sys.argv[2],sys.argv[3]=='candidate')
