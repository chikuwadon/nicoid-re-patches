from pathlib import Path
from tempfile import TemporaryDirectory
import sys,shutil
from verify_playlist_complete import verify
G,A=map(Path,sys.argv[1:])
x=(G/'PlaylistCatalogD2.smali').read_text()
cases=[
('wrong initial owner field','iput-object v1, v0, Le/e/a/PlaylistCatalogD2;->host:','iput-object v0, v0, Le/e/a/PlaylistCatalogD2;->host:'),
('wrong initial scope text','"#root"','"#other"'),
('wrong search glyph role','"nicoid-managed-input"','"wrong-managed-input"'),
('wrong mode role','const/16 v3, 0x24','const/16 v3, 0x25'),
('wrong callback restoration','->setOnEditorActionListener(', '->setUnexpectedEditorActionListener('),
('missing count final initialized','->catalogCount:Landroid/widget/TextView;','->catalogMissing:Landroid/widget/TextView;'),
('wrong loop iteration callback','->row(Landroid/view/View;Le/e/a/CatalogReorder98$Item;Ljava/util/HashMap;)V','->rowUnexpected(Landroid/view/View;Le/e/a/CatalogReorder98$Item;Ljava/util/HashMap;)V'),
('wrong row tag','"nicoid-catalog-end-D2"','"wrong-catalog-end-D2"'),
('wrong row width','const/16 v15, 0x163','const/16 v15, 0x164'),
('wrong playable attribute','->playable:Z','->playable2:Z'),
('wrong row motion role','const/16 v5, 0x1c','const/16 v5, 0x1d'),
('wrong final field access','.field final c:Landroid/content/Context;','.field c:Landroid/content/Context;'),
]
n=0
for name,old,new in cases:
 if old not in x:continue
 with TemporaryDirectory() as tmp:
  d=Path(tmp);shutil.copyfile(G/'CatalogReorder98.smali',d/'CatalogReorder98.smali');(d/'PlaylistCatalogD2.smali').write_text(x.replace(old,new,1))
  try:verify(d,A)
  except (ValueError,KeyError):n+=1
  else:raise AssertionError('mutation accepted '+name)
assert n>=10,n
print('PASS',n,'strict Playlist constructor/row/ownership mutations')
