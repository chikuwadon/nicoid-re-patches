"""Focused negative checks against actual approved class and compiled proof."""
from pathlib import Path
import sys,json
from verify_media import *
G=Path(sys.argv[1]);A=Path(sys.argv[2]);a=methods((A/'ModernShorts.smali').read_text());g=methods((G/'ModernShorts.smali').read_text())
full=json.loads((Path(__file__).resolve().parents[1]/'full-proof.json').read_text());lock={'methods':full['media'],'bindings':full['media_bindings']}
aliases={'Le/e/a/'+Path(b['generated']).stem+';':'Le/e/a/'+Path(b['actual']).stem+';' for b in lock['bindings']}
mutations=[
 ('lambda$29','openShortsGet','openApi'),
 ('lambda$29','->response(Lorg/json/JSONArray;Ljava/util/ArrayList;Ljava/net/HttpURLConnection;)V','->skipResponse(Lorg/json/JSONArray;Ljava/util/ArrayList;Ljava/net/HttpURLConnection;)V'),
 ('lambda$30','Oversized search response','Oversized ignored'),
 ('lambda$30','->addSuppressed(Ljava/lang/Throwable;)V','->discardSuppressed(Ljava/lang/Throwable;)V'),
 ('touch','0xdc','0xdd'),
 ('openVideos','->shuffle(Ljava/util/List;)V','->sort(Ljava/util/List;)V'),
 ('restoreLayout','setScaleType','setOtherType'),
 ('fillVideo','fullViewport','brokenViewport')]
for name,old,new in mutations:
 keys=[k for k in lock['methods'] if k.startswith(name+'(') and old in g[lock['methods'][k]['generated_method']]]
 need(len(keys)==1,'negative fixture scope '+name)
 key=keys[0];gkey=lock['methods'][key]['generated_method']
 try:verify_pair(a[key],g[gkey].replace(old,new,1),key,gkey,aliases)
 except (ValueError,KeyError,AssertionError):print('PASS reject',name,old,flush=True)
 else:raise AssertionError('accepted negative '+name)
