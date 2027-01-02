"""Trace the existing combined Shorts source with the exactly reviewed new date bridge."""
import hashlib,importlib.util,json,os
from pathlib import Path
HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[2]
REL='porting/revisions/v2.7.3-dev.106/trace-java/e/e/a/ShortsBrowser.java'
DATE='date(Le/e/a/ModernShorts$Item;Lorg/json/JSONObject;Lorg/json/JSONObject;)V'
OLD='''        JSONObject count=video.optJSONObject("count");
        if(count==null)count=root.optJSONObject("count");
        i.likes=count==null?-1:count.optInt("like",-1);
        if(i.likes<0)i.likes=video.optInt("likeCount",root.optInt("likeCount",-1));
        i.posted=ShortsCard274.posted(root,video,i.posted);'''
NEW='''        ShortsMetadata281.date(i,root,video);'''
def need(ok,msg):
    if not ok:raise ValueError(msg)
def sha(raw):return hashlib.sha256(raw).hexdigest()
def combine(root=ROOT):
    path=root/'porting/revisions/v2.7.3-dev.105/shorts_trace_input.py'
    sp=importlib.util.spec_from_file_location('prior_combined_shorts_input',path)
    prior=importlib.util.module_from_spec(sp);sp.loader.exec_module(prior)
    _,raw=prior.contract(root);source=raw.decode()
    lock=json.loads((root/'porting/revisions/v2.7.3-dev.106/shorts-metadata.json').read_text())
    old=json.loads((root/'porting/revisions/v2.7.3-dev.105/shorts-ui-ownership.json').read_text())
    row=lock['methods']['Le/e/a/ShortsBrowser;'][DATE]
    need(row['before']==old['outer_methods'][DATE] and row['after']==sha(row['bridge'].encode()) and
         source.count(OLD)==1 and source.count('        commentCount277(i,root,video);')==1,'exact date successor source splice')
    return source.replace(OLD,NEW,1).encode()
def contract(root=ROOT):
    lock=json.loads((root/'porting/revisions/v2.7.3-dev.106/shorts-trace.json').read_text());raw=combine(root)
    need(set(lock)=={'schema','source','sha256','lambda_positions','classes'} and lock['schema']==1 and lock['source']==REL and sha(raw)==lock['sha256'],'combined successor Shorts trace SHA')
    need(set(lock['classes'])=={'e/e/a/ShortsBrowser'+x+'.class' for x in ('','$1','$Card','$OrderRow','$Cards','$OrderRows','$SearchGlyph')},'combined trace scope')
    return lock,raw
def compile(root,abi,cache,work,runner,support,javac):
    lock,raw=contract(root);src=root/REL
    need(not src.exists() and src.resolve()==src,'trace-only source collision')
    need(set(support)=={'Le/e/a/ListLayout279;','Le/e/a/ShortsFlow276;','Le/e/a/ShortsList278;','Le/e/a/ShortsMetadata281;'},'combined current helper inventory')
    src.parent.mkdir(parents=True,exist_ok=True);src.write_bytes(raw)
    out=work/'program';out.mkdir(parents=True)
    runner(javac,'-source','8','-target','8','-g:lines,source','-encoding','UTF-8','-proc:none','-cp',os.pathsep.join(map(str,[abi,*[support[t] for t in sorted(support)],cache/'deps/api28.jar'])),'-d',out,src)
    need({p.relative_to(out).as_posix() for p in out.rglob('*.class')}==set(lock['classes']),'actual combined successor Shorts trace class scope')
    print('PASS single actual current Shorts source trace, exact date prehook/Java delegate and earlier Card/OrderRow/adapter bodies',flush=True)
