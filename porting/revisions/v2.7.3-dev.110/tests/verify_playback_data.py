"""Actual D8 current source proofs, no changed runtime definition.

Only the exact local source-name/line metadata, same-owner final field read
immediately following its store, and one ignored exception-handler local
are normalized. All ordered calls, field effects and control paths remain.
"""
import hashlib,importlib.util,re
from pathlib import Path
H=Path(__file__).resolve().parents[2]
def module(name,path):
    spec=importlib.util.spec_from_file_location(name,path);m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m);return m
v=module('p5prior_typed',H/'v2.7.3-dev.108/tests/verify_playlist_complete.py')
METHOD=re.compile(r'(?ms)^\.method [^\n]+\n.*?^\.end method$')
FULL={'PlaybackPresentation$PortraitMode','PlaybackTransfer221$Transfer','QueueSession265$State','QueueSession265$Trip','QueueSession265$Flight','SessionOrder265','SessionOrder265$Item','PopupReturn244$Pending','VideoTabInlineController248$Parked','VideoTabInlineController248$Request'}
PARTIAL={'PlaybackPresentation':{'fitBounds(Landroid/graphics/Rect;IIIIF)V'}}
def need(ok,msg):
    if not ok:raise ValueError(msg)
def sha(s):return hashlib.sha256(s.encode()).hexdigest()
def methods(s):return {x.splitlines()[0].split()[-1]:x for x in METHOD.findall(s)}
def nd(s,owner):
    lines=v.nd(s)
    src=[x for x in lines if x.startswith('.source ')]
    need(src in ([],['.source "'+owner.split('$',1)[0]+'.java"']),'exact expected source-name metadata')
    return [x for x in lines if not x.startswith('.source ')]
def immediate_read(x,field,op):
    hits=[i for i,y in enumerate(x) if y.startswith('iput-'+op+' ') and y.endswith('->'+field)]
    need(len(hits)==1,'exact final field write')
    i=hits[0];need(x[i+1]=='iget-'+op+' '+x[i].split(' ',1)[1],'immediate same final-field value read')
    return x[:i+1]+x[i+2:]
def pending_transform(x):
    # An unchanged catch Exception region protects the same operations; the
    # discarded exception local is overwritten by the next iget. Both exits
    # continue with the identical NaN/infinite/nonpositive speed validation.
    block=['.catch Ljava/lang/Exception; {:try_start_39 .. :try_end_4d} :catch_4e','goto :goto_4f',':catch_4e','move-exception v0',':goto_4f']
    hits=[i for i in range(len(x)) if x[i:i+len(block)]==block];need(len(hits)==1,'exact empty catch flow')
    i=hits[0];need(x[i+len(block)]=='iget v0, p0, Le/e/a/PopupReturn244$Pending;->speed:F','discarded exception overwritten, no use')
    x=x[:i]+['.catch Ljava/lang/Exception; {:try_start_39 .. :try_end_4d} :catch_4d',':catch_4d']+x[i+len(block):]
    x=[q.replace(':cond_66',':cond_64').replace(':cond_68',':cond_66') for q in x]
    return x
def verify_data(g,a):
    rows={}
    for n in sorted(FULL|set(PARTIAL)):
        s=(a/(n+'.smali')).read_text();t=(g/(n+'.smali')).read_text();am,gm=methods(s),methods(t)
        if n in FULL:
            need(set(am)==set(gm),'complete data method inventory '+n)
            need(nd(METHOD.sub('',s),n)==nd(METHOD.sub('',t),n),'exact data class/field annotation ABI '+n)
            keys=set(am)
        else:keys=PARTIAL[n]
        for k in sorted(keys):
            x,y=am[k],gm[k];xn,yn=nd(x,n),nd(y,n);paths=0;kind='exact executable'
            if xn!=yn:
                if n.startswith('VideoTabInlineController248$'):
                    op,field=('object','tab:Le/e/a/SavedTabs227$Tab;') if n.endswith('$Parked') else ('boolean','create:Z')
                    need(any(q.startswith('.field final '+field) for q in nd(s,n)),'existing final field declaration')
                    xn=immediate_read(xn,field,op)
                    old,new=v.proof('\n'.join(xn)),v.proof(y)
                    need(old==new,'constructor ordered effects mismatch '+n);paths=len(old[1][0]);kind='exact initialized final field read + exhaustive paths'
                elif n=='PopupReturn244$Pending':
                    xn=pending_transform(xn)
                    # sole redundant label from the old failure branch moves
                    # to immediately before its unchanged store/return.
                    b=[':cond_64','iput p1, p0, Le/e/a/PopupReturn244$Pending;->speed:F',':cond_66','return-void']
                    need(xn[-5:-1]==b,'exact speed validation continuation')
                    need(xn==yn,'ignored catch exception / control flow mismatch');kind='exact ignored catch-local and label projection'
                else:raise ValueError('unexpected nonexact method '+n+' '+k)
            rows[n+'->'+k]={'actual_sha256':sha(x),'generated_sha256':sha(y),'kind':kind,'paths':paths}
    need(len(FULL)==10 and len(rows)==38 and sum(r['paths'] for r in rows.values())==7,'exact data proof coverage')
    print('PASS ten complete playback/queue data types, 37 complete methods + one geometry method, 7 exhaustive constructor paths, exact ignored catch flow',flush=True)
    return rows
