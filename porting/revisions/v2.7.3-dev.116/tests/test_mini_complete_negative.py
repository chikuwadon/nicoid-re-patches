from pathlib import Path
import sys,json
from verify_mini_complete import predecessor
CASES=[('MiniSession225$Session','apply(F)V','->layoutFloating(Landroid/widget/FrameLayout;)Z','->layoutFloatingWrong(Landroid/widget/FrameLayout;)Z'),('MiniSession225$Session','attach(Landroid/app/Activity;)V','->reservedHeight(Landroid/view/View;I)I','->reservedHeightWrong(Landroid/view/View;I)I'),('DirectBackground235$State','apply(F)V','->setAlpha(F)V','->setScaleX(F)V'),('DirectBackground235$State','attach(Landroid/app/Activity;)V','->closing:Z','->restoring:Z')]
def run(rev,actual,generated):
 p=predecessor(rev);ctx=p.context(rev);mini,c,v,u,e=ctx;alias=json.loads((rev/'v2.7.3-dev.112/mini-background-ownership.json').read_text())['active_aliases']
 for n,k,a,b in CASES:
  old=v.methods((actual/'e/e/a'/(n+'.smali')).read_text())[k];raw=v.methods(mini.aliases((generated/'e/e/a'/(n+'.smali')).read_text(),alias))[k];p.need(a in raw,'actual mutation anchor '+n)
  try:p.proof(n,k,old,raw.replace(a,b,1),ctx)
  except (ValueError,AssertionError):continue
  raise ValueError('unrejected effect mutation '+n+' '+k)
 print('PASS 4 terminal Mini/Direct semantic negative mutations rejected',flush=True)
if __name__=='__main__':run(*map(Path,sys.argv[1:]))
