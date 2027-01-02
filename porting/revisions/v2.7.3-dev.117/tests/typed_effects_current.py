"""Use the existing full nested-catch proof. Only add typed numeric conversions."""
import hashlib,types
def need(x,msg):
    if not x:raise ValueError(msg)
def engine(path):
    s=path.read_text()
    def once(a,b):
        nonlocal s
        need(s.count(a)==1,'exact previous interpreter anchor '+a[:40]);s=s.replace(a,b,1)
    once("    def put(r,v,wide=False):","    def getwide(r):\n        v=get(r);need(env.get(reg(r)+1)==('high',v),'wide input pair');return v\n    def put(r,v,wide=False):")
    once("elif op in ('int-to-float','float-to-int','long-to-float','int-to-long'):\n            dst,src=p;put(dst,(op,get(src)),op.endswith('-long'))","elif op in ('int-to-float','float-to-int','long-to-float','int-to-long','float-to-double','int-to-double','double-to-float','double-to-int','long-to-int'):\n            dst,src=p;put(dst,(op,getwide(src) if op.startswith(('long-','double-')) else get(src)),op.endswith(('-long','-double')))")
    once("dst,x,y=p;put(dst,(op,get(x),get(y)))","dst,x,y=p;read=getwide if op.endswith(('-long','-double')) else get;put(dst,(op,read(x),read(y)))")
    # move-exception values are real non-null Throwable objects on every
    # typed catch entry. Resolve ONLY that identity-vs-null predicate.
    once("if pred in facts:truth=facts[pred]","if pred in facts:truth=facts[pred]\n        elif pred[0]=='eq' and ((a==0 and isinstance(b,tuple) and b and b[0]=='exception') or (b==0 and isinstance(a,tuple) and a and a[0]=='exception')):truth=False")
    once('dst,val=p;put(dst,json.loads(val))',"dst,val=arg.split(', ',1);put(dst,json.loads(val))")
    m=types.ModuleType('later_typed_effects');exec(compile(s,str(path),'exec'),m.__dict__);return m
