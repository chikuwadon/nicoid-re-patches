"""Reject drift in actual generated UI bytecode and natural callback forwarding."""
import shutil,tempfile,sys,json
from pathlib import Path
from verify_ui_complete import verify,load,NAMES,need
def run(g,a,interpreter,mapping):
    v=load(interpreter)
    ms=v.methods((g/'ModernShorts.smali').read_text())
    by_name={next(k for k in ms if k.startswith(n+'(')):n for n in NAMES}
    rev={n:k for k,n in by_name.items()}
    cases=[
        ('register', 'sput-boolean', 'sput-byte'),
        ('attach', '"nicoid_re_shorts_index"', '"_wrong_index"'),
        ('bootstrap', '->shortsRanking(', '->wrongRanking('),
        ('interactive', '->getHeight()I', '->getWidth()I'),
        ('buildHome', '->footerHeight284(', '->wrongFooter('),
        ('settings', '->setDefault(', '->wrongDefault('),
        ('showList', '->glassCustom257(', '->wrongGlass('),
    ]
    for n,old,new in cases:
        body=ms[rev[n]];need(old in body,'test mutation anchor '+n)
        with tempfile.TemporaryDirectory() as t:
            out=Path(t)/'smali';shutil.copytree(g,out)
            p=out/'ModernShorts.smali';p.write_text(p.read_text().replace(body,body.replace(old,new,1),1))
            try:verify(out,a,interpreter,mapping)
            except (ValueError,KeyError,AssertionError,StopIteration):pass
            else:raise AssertionError('accepted mutation '+n)
    # Mutate proof-only helper body and one genuine generated callback target.
    for name,target,replacement in [('ModernShorts.smali','const/4 p0, -0x2','const/4 p0, -0x1')]:
        with tempfile.TemporaryDirectory() as t:
            out=Path(t)/'smali';shutil.copytree(g,out)
            p=out/name;s=p.read_text();block=ms['progressHeight(Landroid/app/Activity;Landroid/widget/LinearLayout;)I'];need(target in block,'helper')
            p.write_text(s.replace(block,block.replace(target,replacement),1))
            try:verify(out,a,interpreter,mapping)
            except (ValueError,KeyError,AssertionError,StopIteration):pass
            else:raise AssertionError('accepted helper mutation')
    with tempfile.TemporaryDirectory() as t:
        out=Path(t)/'smali';shutil.copytree(g,out)
        # One existing same-format D8 SAM field alteration must fail closed.
        for p in out.glob('ModernShorts$[0-9]*.smali'):
            s=p.read_text()
            if any('method = "lambda$'+str(n)+'"' in s for n in mapping):
                need('f$0:' in s,'capture mutation');p.write_text(s.replace('f$0:','f$9:',1));break
        else:raise AssertionError('no selected adapter')
        try:verify(out,a,interpreter,mapping)
        except (ValueError,KeyError,AssertionError,StopIteration):pass
        else:raise AssertionError('accepted callback capture mutation')
    print('PASS 9 strict UI source/method/helper/capture negative cases',flush=True)
if __name__=='__main__':run(*map(Path,sys.argv[1:4]),{int(k):v for k,v in json.loads(sys.argv[4]).items()})
