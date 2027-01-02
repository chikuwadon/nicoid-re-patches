"""Fail-closed successor method proof fixtures using actual compiler code."""
import copy,json,sys
from pathlib import Path
from video_details_next import *
R,G,P,A,M=map(Path,sys.argv[1:]);s=json.loads(M.read_text());old=module(R,P1);engine=module(R,ENGINE);alias={r['generated']:n for n,r in s['adapters'].items()}
def reject(name,fn):
    try:fn()
    except (ValueError,AssertionError):print('PASS reject',name)
    else:raise AssertionError('accepted '+name)
for n,k,src,dst in [
 ('VideoDetails','captureSeriesSource267(Lorg/json/JSONObject;Landroid/os/Bundle;)V','nicoid_series_owner267','wrong_owner'),
 ('VideoDetails','addLike(Landroid/widget/LinearLayout;Lorg/json/JSONObject;Z)V','->bindLike(','->wrongBind('),
 ('VideoDetails','metadata(Lorg/json/JSONObject;)Ljava/lang/String;','"mylist"','"other"'),
 ('VideoDetails$SeriesPage','lambda$5$e-e-a-VideoDetails$SeriesPage(Le/e/a/NetworkTask;ILorg/json/JSONArray;)V','move p2, p1','move p2, p3'),
 ('VideoDetails$TreePage','lambda$3$e-e-a-VideoDetails$TreePage(Le/e/a/NetworkTask;ILorg/json/JSONArray;)V','const/4 p1, 0x0','const/4 p1, 0x1')]:
    a=old.methods((A/(PKG+n+'.smali')).read_text())[k];g=old.methods(old.outer_alias((G/(PKG+n+'.smali')).read_text(),alias))[k];need(src in g,'negative fixture anchor '+k);mode=s['partial'][n]['methods'][k]['mode'];reject(k,lambda:compare_method(a,g.replace(src,dst,1),n,k,mode,old,engine))
bad=copy.deepcopy(s);bad['partial']['VideoDetails']['unproven'].pop();reject('incomplete residual census',lambda:verify_pair(R,G,P,A,bad))
bad=copy.deepcopy(s);bad['partial']['VideoDetails']['methods']['captureSeriesSource267(Lorg/json/JSONObject;Landroid/os/Bundle;)V']['paths'][0]+=1;reject('altered path count',lambda:verify_pair(R,G,P,A,bad))
print('PASS 7 focused successor negative fixtures',flush=True)
