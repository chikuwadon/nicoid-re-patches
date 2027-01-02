"""Reject concrete mutations in the actual source-derived proof definitions."""
from pathlib import Path
import contextlib,io,shutil,sys,tempfile
from verify_cards import verify
def check(generated,accepted):
    cases=[
      ('ShortsBrowser.smali','Ljava/util/Iterator;->hasNext()Z','Ljava/util/Iterator;->hasNext()I'),
      ('ShortsBrowser.smali','Le/e/a/ModernShorts$Item;->views:I','Le/e/a/ModernShorts$Item;->likes:I'),
      ('ShortsBrowser$Card.smali','Le/e/a/ListLayout279;->cardHeightSpec','Le/e/a/ListLayout279;->wrongHeightSpec'),
      ('ShortsBrowser$OrderRow.smali','Le/e/a/ShortsList278;->bindOrderRow','Le/e/a/ShortsList278;->wrongBindOrderRow'),
      ('ShortsBrowser$0.smali','holder = "Le/e/a/ShortsBrowser;"','holder = "Le/e/a/ModernShorts;"'),
      ('ShortsBrowser$Card$0.smali','proto = "','proto = "invalid')]
    with tempfile.TemporaryDirectory() as t:
        root=Path(t)/'mutated';shutil.copytree(generated,root)
        count=0
        for name,old,new in cases:
            p=root/name;original=p.read_text()
            if old not in original:raise ValueError('mutation fixture drift '+name)
            p.write_text(original.replace(old,new,1))
            try:
                with contextlib.redirect_stdout(io.StringIO()):verify(root,accepted)
            except (ValueError,KeyError):count+=1
            else:raise AssertionError('accepted changed emitted definition '+name)
            finally:p.write_text(original)
    print('PASS current Shorts UI proof negative cases',count,flush=True)
if __name__=='__main__':check(*map(Path,sys.argv[1:]))
