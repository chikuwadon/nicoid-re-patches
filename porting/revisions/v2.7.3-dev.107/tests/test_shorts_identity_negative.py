"""Generated/current DEX proof negative fixtures; no production modifications."""
import shutil,tempfile,sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[4]/"porting/source-ownership"))
import verify_shorts_render_identity as render
import verify_shorts_attach_identity as attach
import verify_shorts_order_identity as order

def fail(name,fn):
    try:fn()
    except (ValueError,KeyError,AssertionError,StopIteration):
        print('PASS reject',name)
        return
    raise AssertionError('accepted '+name)
def changed(txt,old,new):
    if old not in txt:raise AssertionError('fixture missing')
    return txt.replace(old,new,1)
def run(render_tree,attach_tree,order_tree,actual,prior):
    a=(actual/'ShortsBrowser.smali').read_text();g=(render_tree/'ShortsBrowser.smali').read_text()
    ag=(render_tree/'ShortsBrowser$0.smali').read_text();aa=(actual/(render.ADAPTER+'.smali')).read_text()
    render.identity(g,a,ag,aa)
    fail('seed target invocation',lambda: render.identity(changed(g,'->nextLong()J','->nextInt()I'),a,ag,aa))
    fail('render sort mode argument',lambda:render.identity(changed(g,'{p1, p0, p2}, Le/e/a/ShortsChrome274;->sortLabel','{p1, p0, v0}, Le/e/a/ShortsChrome274;->sortLabel'),a,ag,aa))
    for root,validator,mutations in [
        (attach_tree, lambda r:attach.verify(r,actual,prior),[
            ('ShortsBrowser.smali','->setNumColumns(I)V','->setStretchMode(I)V'),
            ('ShortsBrowser.smali','if-lt v2, v3, :cond_21','if-ge v2, v3, :cond_21'),
            ('ShortsBrowser$0.smali','f$0','f$bad')]),
        (order_tree,lambda r:order.verify(r,actual),[
            ('ShortsBrowser.smali','->notifyDataSetChanged()V','->notifyDataSetInvalidated()V'),
            ('ShortsBrowser.smali','const p1, 0x800005','const p1, 0x800006'),
            ('ShortsBrowser.smali','shorts_manual_order','shorts_broken_order'),
            ('ShortsBrowser$0.smali','f$0','f$bad')])]:
        validator(root)
        with tempfile.TemporaryDirectory() as tmp:
            path=Path(tmp)/'smali';shutil.copytree(root,path)
            for rel,old,new in mutations:
                p=path/rel;raw=p.read_text();p.write_text(changed(raw,old,new))
                fail(rel+':'+old,lambda:validator(path))
                p.write_text(raw)
if __name__=='__main__':
    run(*map(Path,sys.argv[1:]))
