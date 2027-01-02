# Narrow ordered proof additions. Each optimizer exception is pinned to the
# actual complete stream and revalidated by a full normalized comparison.
def proof_extra(u,n,k,a,b):
    import re
    v=u.v;cc=u.cc
    def need(ok):
        if not ok:raise ValueError("reviewed optimizer anchor")
    aa,bb=cc.as_static(a,'Le/e/a/'+n+';'),cc.as_static(b,'Le/e/a/'+n+';')
    if n=='CompactFeed257$2' and k=='onClick(Landroid/view/View;)V':
        # Both replacement moves source v1. CFG dominated by const/4 v1,0;
        # exact same instruction/branch stream proves no intervening write.
        orig=cc.norm(v,a);gen=cc.norm(v,b)
        need(orig.count('const/4 v1, 0x0')==1)
        need(gen.count('move v4, v1')==2)
        i=gen.index('const/4 v1, 0x0');end=max(j for j,l in enumerate(gen) if l=='move v4, v1')
        need([l for l in gen[i+1:end+1] if re.search(r'\bv1\b',l)]==['invoke-virtual {v0, v1}, Landroid/widget/ListView;->getChildAt(I)Landroid/view/View;','move v4, v1','move v4, v1'])
        gen=[('const/4 v4, 0x0' if l=='move v4, v1' else l) for l in gen]
        # Native scope and two zero replacements: full canonical equality.
        need(gen==orig)
        return 'zero-moves',0,0
    if n=='PlaylistChromeD3$Shelf' and k=='budget(I)I':
        orig=cc.norm(v,a);gen=cc.norm(v,b)
        need(gen.count('mul-long/2addr v0, v2')==1)
        gen=[('mul-long v0, v0, v2' if l=='mul-long/2addr v0, v2' else l) for l in gen]
        need(gen==orig)
        return 'wide-2addr',0,0
    if n=='PlaylistChromeD3$Bar' and k.startswith('onLayout('):
        orig=cc.norm(v,a);gen=cc.norm(v,b)
        need(gen.count('move p3, p2')==1)
        need(orig.count('const/4 p2, 0x0')==1)
        i=gen.index('const/4 p2, 0x0');j=gen.index('move p3, p2');need(gen[i:j]==['const/4 p2, 0x0','const/4 p3, 0x1',gen[j-1]] and gen[j-1].startswith('if-eq p1, p3,'))
        need(gen[gen.index('move p3, p2')-2]=='const/4 p3, 0x1')
        gen=[('const/4 p3, 0x0' if l=='move p3, p2' else l) for l in gen]
        need(orig==gen)
        return 'layout-zero-move',0,0
    if n=='CompactFeed257$Glyph' and k.startswith('draw('):
        ca={':goto_86':('iteration',['p0','p1','v9','v8'])}
        cb={':goto_85':('iteration',['p0','v3','v2','p1'])}
        p,e=v.compare(aa,bb,cuts_a=ca,cuts_g=cb,max_branches=20)
        q,f=v.compare(aa,bb,cuts_a=ca,cuts_g=cb,start='iteration',max_branches=20)
        return 'glyph-loop',p+q,e+f
    if n=='MyPageLayout298' and k.startswith('validId('):
        ca={':goto_1a':('iteration',['p0','v1'],{'v0':0,'v2':48})}
        cb={':goto_1a':('iteration',['p0','v1'],{'v0':0,'v2':48})}
        p,e=v.compare(aa,bb,cuts_a=ca,cuts_g=cb,max_branches=20)
        q,f=v.compare(aa,bb,cuts_a=ca,cuts_g=cb,start='iteration',max_branches=20)
        return 'valid-id-loop',p+q,e+f
    raise ValueError('no audited extra proof')
