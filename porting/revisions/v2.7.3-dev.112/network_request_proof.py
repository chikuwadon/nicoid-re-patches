"""Exact current VideoDetails authenticated request and unbounded read-loop induction.

The real source D8 preserves the public stable openApi and all effects. Both
separate cutpoint cells prove all normal and caught Exception/Throwable paths;
including close, addSuppressed, cancellation, size cap, cookie generation/status,
and release/disconnect. Runtime code is retained, not replaced.
"""
SIG='request(Ljava/lang/String;Ljava/lang/String;ZLe/e/a/NetworkTask;Ljava/lang/String;)Lorg/json/JSONObject;'
ACTUAL={':goto_be':('read',['v1','p3','p4','v3','v4','v8','v9','v10',('p2','UTF-8','fixed'),('p0',0,'fixed'),('p1',0,'fixed'),('v0',200,'fixed'),('v2',300,'fixed')])}
GENERATED={':goto_ca':('read',['v7','v2','v3','v13','v14','v5','v6','v9',('v10','UTF-8','fixed'),('v1',0,'fixed'),('v11',200,'fixed'),('v12',300,'fixed'),('v4',2,'fixed'),('v0','Session changed','fixed')])}
def need(ok,msg):
    if not ok:raise ValueError(msg)
def compare(a,g,engine):
    # Every referenced register that survives an iteration is bound in the
    # common cutpoint. Actual/generated both have one real read loop backedge.
    for text,cuts in ((a,ACTUAL),(g,GENERATED)):
        header,_,_,_,ls,labels,_=engine.parse(text);need(header.endswith(' '+SIG),'exact network API descriptor')
        label=next(iter(cuts));need(label in labels,'exact read cutpoint')
        need(sum(l.startswith('goto') and l.rsplit(' ',1)[-1]==label for l in ls)==1,'exact single read loop backedge')
        need('Ljava/io/InputStream;->read([B)I' in ls[labels[label]+1],'actual read instruction cutpoint')
    results=[list(engine.compare(a,g,max_branches=16,cuts_a=ACTUAL,cuts_g=GENERATED,start=st,nested=True)) for st in (None,'read')]
    need(results==[[38,1068],[53,430]],'exact source network continuation census')
    return [sum(r[0] for r in results),sum(r[1] for r in results)]
