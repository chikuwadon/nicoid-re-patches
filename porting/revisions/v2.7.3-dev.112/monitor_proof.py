"""Scoped Java monitor equivalence for existing VideoDetails total lock paths."""
import re
MONITOR_NAMES={'clearSessionDetails314()V','syncDetailsEpoch314()V','queueMetadataCache265(Ljava/lang/String;J)Ljava/lang/String;','rememberDetails(Ljava/lang/String;Lorg/json/JSONObject;)V','shortDetails(Landroid/app/Activity;)V'}
def need(ok,msg):
    if not ok:raise ValueError(msg)
def projection(body,engine):
    header,total,args,annotations,ls,labels,handlers=engine.parse(body)
    sig=header.rsplit(' ',1)[-1];need(sig in MONITOR_NAMES and not annotations,'reviewed cache monitor method')
    enter=[(i,l.split()[1]) for i,l in enumerate(ls) if l.startswith('monitor-enter ')];exit_=[(i,l.split()[1]) for i,l in enumerate(ls) if l.startswith('monitor-exit ')]
    need(len(enter)==1 and len(exit_)==(3 if sig.startswith('shortDetails(') else 2),'one acquire/two release branches')
    at,lock=enter[0];need(ls[at-1]=='sget-object '+lock+', Le/e/a/VideoDetails;->DETAILS:Ljava/util/Map;','same final cache lock field')
    need(all(r==lock for _,r in exit_) and all(t=='*' or (sig.startswith('shortDetails(') and t=='Ljava/lang/Exception;') for t,*_ in handlers),'same receiver/only catchall release')
    base=total-sum(2 if x in ('J','D') else 1 for x in args)
    def absreg(r):return int(r[1:])+(base if r[0]=='p' else 0)
    # Complete CFG proof over the lock-held bit, including conservative catch
    # edges. A write to the receiver after release is harmless; any possible
    # write while held, unmatched release, or return/throw while held rejects.
    todo=[(0,False)];seen=set()
    while todo:
        i,held=todo.pop()
        if (i,held) in seen:continue
        seen.add((i,held));need(0<=i<len(ls),'falls through without method return')
        line=ls[i];opcode=line.split(' ',1)[0];before_held=held
        if held and opcode.startswith(('const','move','iget','sget','aget','new-','add','sub','mul','div','rem','and','or','xor','shl','shr','ushr','cmp','check-cast','instance-of','array-length','neg','not')):
            m=re.match(r'\S+ ([vp]\d+)(?:,|$)',line);need(m is not None,'unknown effect on lock '+line)
            need(absreg(m[1])!=absreg(lock),'acquired lock register overwritten '+line)
            if 'wide' in opcode or opcode.endswith(('-long','-double')):need(absreg(m[1])+1!=absreg(lock),'wide assignment clobbers lock')
        if opcode=='monitor-enter':need(not held and i==at,'double monitor-enter');held=True
        if opcode=='monitor-exit':need(held and (i,lock) in exit_,'release without matching lock');held=False
        catch=[h for _,a,b,h in handlers if a<=i<b]
        if opcode.startswith(('invoke-','iget','sget','iput','sput','aget','aput','new-','check-cast','array-length','const-class','div','rem','throw','monitor-enter')):
            for h in catch:todo.append((h,before_held))
        if opcode.startswith('return') or opcode=='throw':
            need(not held,'method exit while lock held');continue
        if opcode.startswith('goto'):todo.append((labels[line.rsplit(' ',1)[-1]],held));continue
        if opcode.startswith('if-'):todo.append((labels[line.rsplit(' ',1)[-1]],held))
        todo.append((i+1,held))
    need((at,False) in seen and all((i,True) in seen for i,_ in exit_),'both monitor release paths proven reachable')
    # The original may protect the handler's release differently from D8's
    # redundant self-handler. Once monitor-enter succeeded, Java cannot throw
    # NPE/IllegalMonitorStateException on monitor-exit of this exact owned lock.
    # Normalize only that unreachable exceptional edge; retain enter/exit as
    # distinct typed effect calls and all other protected instructions exactly.
    reverse={v:k for k,v in labels.items()};before={};after={};out=[]
    for i,line in enumerate(ls):
        if line.startswith('monitor-enter '):out.append('invoke-static {'+lock+'}, Lproof/JavaMonitor;->enter(Ljava/lang/Object;)V')
        elif line.startswith('monitor-exit '):
            before[i]=f':pm_before_{i}';after[i]=f':pm_after_{i}'
            out.extend([before[i],'invoke-static {'+lock+'}, Lproof/JavaMonitor;->exit(Ljava/lang/Object;)V',after[i]])
        else:out.append(line)
    # Handle protected regions as exact split intervals excluding releases.
    for typ,a,b,h in handlers:
        start=reverse[a]; directive='.catchall' if typ=='*' else '.catch '+typ
        for i in sorted(before):
            if a<=i<b:
                if a<i:out.append(f'{directive} {{{start} .. {before[i]}}} {reverse[h]}')
                a=i+1;start=after[i]
        if a<b:out.append(f'{directive} {{{start} .. {reverse[b]}}} {reverse[h]}')
    return '\n'.join([header,'    .registers '+str(total),*out,'.end method'])

def compare(a,g,engine):
    # Exact observable effect sequence, including acquire/release and incoming
    # exception continuations. All effects outside the impossible release
    # exception remain unchanged.
    aa,gg=projection(a,engine),projection(g,engine)
    return list(engine.compare(aa,gg,max_branches=10,nested=True))
