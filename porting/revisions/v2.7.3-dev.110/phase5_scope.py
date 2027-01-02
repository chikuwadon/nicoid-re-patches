"""Exact actual MPP classification; source-proof counts are not app language ratios."""
import hashlib,json,struct,sys
from collections import Counter
from pathlib import Path
from zipfile import ZipFile
H=Path(__file__).resolve().parent
FOCUS=('PlayerIcons','VideoDetails','UiDialogs','PlaybackPresentation','NormalVideoInsets','CommentFrames','CommentMotion','CommentRate221','CommentStyle','ScrollingTimeline267','NicolivePlayerFrame','NicoliveUi','MyPageLayout298','MyPageWebChrome300','PlaybackTabGlass316','CompactFeed257','PlaylistChromeD3','Review181','SessionOrder265','CommentMotionRules')
PLAYBACK=('DirectBackground235','MiniSession225','PlaybackTransfer221','PopupReturn244','QueueSession265','TabKeepD7','VideoTabInlineController248','PlaybackTabReturn','NicoidVideoFragment','NicoidPopupViewService')
def need(ok,msg):
    if not ok:raise ValueError(msg)
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def key(x):return x.rsplit('/',1)[-1].removesuffix(';').split('$',1)[0]
def classes(d):
    u=lambda o:struct.unpack_from('<I',d,o)[0]
    so,to,co,c=u(60),u(68),u(100),u(96)
    def leb(p):
        x=0;s=0
        while True:
            b=d[p];p+=1;x|=(b&127)<<s
            if not b&128:return x,p
            s+=7;need(s<35,'invalid ULEB')
    def s(i):
        _,p=leb(u(so+i*4));return d[p:d.index(0,p)].decode('utf-8')
    out={}
    for i in range(c):
        q=co+32*i;t=s(u(to+4*u(q)));p=u(q+24);n=[]
        if p:
            for _ in range(4):v,p=leb(p);n.append(v)
        else:n=[0]*4
        need(t not in out,'duplicate definition')
        out[t]={'fields':n[0]+n[1],'methods':n[2]+n[3]}
    return out
def classify(member,t):
    if member=='classes.dex':return 'host-manager'
    if member=='nicoid/method-delta.dex':return 'native-partial-hook'
    if member=='nicoid/helpers.mpe':
        if t.startswith('Le/e/a/internal/'):return 'internal-historical-variants'
        if t=='LCommentFollowRulesTest;':return 'inherited-test-definition-audit'
        if (t.startswith('Le/e/a/') and t.count('/')==3) or t.startswith('Lcom/sauzask/nicoid/') or t=='Lnicoid/network238/AuthenticatedWrite241;':return 'named-app-provisional'
    if member=='nicoid/material-slider.mpe':return 'named-app-provisional'
    if member=='nicoid/helpers-stable.mpe' and t.startswith('Lnicoid/') and not t.startswith(('Lnicoid/network238/kotlin/','Lnicoid/network238/okhttp3/','Lnicoid/network238/okio/')):return 'named-app-provisional'
    return 'stable-library-or-third-party-boundary'
def census(p):
    rows={};members={};categories=Counter()
    with ZipFile(p) as z:
        for n in z.namelist():
            d=z.read(n)
            if not d.startswith(b'dex\n'):continue
            c=classes(d);members[n]=len(c)
            for t,details in c.items():
                need(t not in rows,'duplicate actual DEX descriptor '+t)
                rows[t]={'member':n,'category':classify(n,t),**details};categories[rows[t]['category']]+=1
    return rows,members,dict(categories)
def inventory(p,prior,full,partial):
    rows,members,categories=census(p)
    direct={t for t,v in rows.items() if v['category']=='named-app-provisional'}
    focus={t for t in direct if key(t) in FOCUS or key(t) in PLAYBACK}
    native={t for t,v in rows.items() if v['category']=='native-partial-hook' and key(t) in PLAYBACK}
    need(prior<=direct and full<=focus-prior and partial<=focus-prior-full,'explicit eligible source scopes')
    remaining=focus-prior-full
    m={'members':members,'categories':categories,'payload_app_definitions':len(rows)-members['classes.dex'],
       'all_inventory_sha256':hashlib.sha256(json.dumps(rows,sort_keys=True,separators=(',',':')).encode()).hexdigest(),
       'priority_types':sorted(focus),'playback_native_partial_types':sorted(native),'prior_complete_source_types':sorted(prior),
       'phase5_complete_types':sorted(full),'phase5_partial_types':sorted(partial),'remaining_priority_types':sorted(remaining),
       'priority_families':{f:{'types':sum(key(t)==f for t in focus),'methods':sum(v['methods'] for t,v in rows.items() if t in focus and key(t)==f),'fields':sum(v['fields'] for t,v in rows.items() if t in focus and key(t)==f)} for f in sorted(set(FOCUS+PLAYBACK)) if any(key(t)==f for t in focus)},
       'summary':{'named_app_pool':len(direct),'prior_complete':len(prior),'phase5_priority_total':len(focus),'phase5_already_prior':len(focus&prior),'phase5_pending_before':len(focus-prior),'phase5_new_complete':len(full),'phase5_remaining':len(remaining),'remaining_partial':len(partial),'remaining_unstarted':len(remaining-partial),'broader_unclassified_app_pool':len(direct-prior-focus),'native_playback_partial':len(native)}}
    # First-batch selected partial methods are explicit and disjoint across
    # the pinned data/UI/comment/VideoDetails source proofs.
    pp=json.loads((H/'playback-proof.json').read_text());cm=json.loads((H/'comment-ownership.json').read_text());vd=json.loads((H/'video-details.json').read_text())
    partial_selected=(sum('Le/e/a/'+k.split('->')[0]+';' in partial for k in pp['data'])+
        sum('Le/e/a/'+k.split('->')[0]+';' in partial for k in pp['icons']['methods'])+
        sum('Le/e/a/'+k.split('->')[0]+';' in partial for k in pp['insets'])+
        cm['actual_scope']['partial_methods']+sum(len(r['methods']) for r in vd['partial'].values()))
    total=sum(rows[t]['methods'] for t in focus);previous=sum(rows[t]['methods'] for t in focus&prior);new_full=sum(rows[t]['methods'] for t in full)
    need((total,previous,new_full,partial_selected)==(1560,36,195,73),'exact method proof count')
    m['priority_method_counts']={'total':total,'prior_complete':previous,'new_complete_type_methods':new_full,'new_partial_methods':partial_selected,'new_selected':new_full+partial_selected,'unproven_remaining':total-previous-new_full-partial_selected}
    m['playback_prior_frozen_helper_source_complete']=sorted((focus&prior|full)&{t for t in direct if key(t) in PLAYBACK})
    need(len(m['playback_prior_frozen_helper_source_complete'])==9,'per-type playback source ownership progression')
    return m,rows
def verify(candidate):
    lock=json.loads((H/'phase5-scope.json').read_text())
    observed,_=inventory(candidate,set(lock['prior_complete_source_types']),set(lock['phase5_complete_types']),set(lock['phase5_partial_types']))
    need(observed==lock,'exact whole actual DEX inventory / reviewed Phase5 ownership scope')
    print('PASS exact actual app DEX inventory and selected Phase5 scope',lock['summary'],flush=True)
if __name__=='__main__':verify(Path(sys.argv[1]))
