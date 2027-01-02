"""Mutations exercise actual new proof paths, not candidate hash alone."""
from pathlib import Path
from tempfile import TemporaryDirectory
import sys,subprocess
from verify_catalog_residual import residual
g,a=map(Path,sys.argv[1:]);g=g/'CatalogReorder98.smali';a=a/'CatalogReorder98.smali'
subprocess.run([sys.executable,'-B',Path(__file__).with_name('test_playlist_complete.py'),g.parent,a.parent],check=True)
new=g.read_text();old=a.read_text()
cases=[
 ('new','local_catalog_sort98_','wrong_catalog_sort98_'),
 ('new','->startDragAndDrop(','->startDragWrong('),
 ('old','const/16 v1, 0x18','const/16 v1, 0x17'),
 ('new','Discard changes to the order?','wrong-question'),
 ('new','Le/e/a/CatalogSelectionStyle292;->create','Le/e/a/CatalogSelectionStyle292;->bad'),
 ('new','Ljava/util/Collections;->sort','Ljava/util/Collections;->swap'),
 ('new','Le/e/a/PlaylistCatalogD2;->install','Le/e/a/PlaylistCatalogD2;->detach'),
 ('new','Le/e/a/SelectionD4;->catalogCheck(','Le/e/a/SelectionD4;->wrongCheck('),
 ('new','Le/e/a/LocalPlaylists;->change','Le/e/a/LocalPlaylists;->wrongChange'),
 ('new','Landroid/widget/ScrollView;->smoothScrollBy','Landroid/widget/ScrollView;->scrollBy'),
 ('new','Le/e/a/CatalogReorder98;->stage(Landroid/view/View;Ljava/lang/String;)V','Le/e/a/CatalogReorder98;->badStage(Landroid/view/View;Ljava/lang/String;)V'),
 ('new','->getChildAt(I)Landroid/view/View;','->badChildAt(I)Landroid/view/View;'),
 ('new','.field final owner:','.field owner:'),
 ('new','Ljava/lang/Object;-><init>()V','Ljava/lang/Object;->badInit()V')
]
for side,b,c in cases:
    raw=new if side=='new' else old
    assert b in raw,b
    with TemporaryDirectory() as tmp:
        x=Path(tmp)/'x.smali';x.write_text(raw.replace(b,c,1))
        try:residual(x if side=='new' else g,a if side=='new' else x)
        except (ValueError,KeyError,AssertionError):continue
        raise AssertionError('unsafe residual mutation accepted: '+b)
print('PASS',len(cases),'strict Catalog constructor/branch/loop/ABI mutations')
