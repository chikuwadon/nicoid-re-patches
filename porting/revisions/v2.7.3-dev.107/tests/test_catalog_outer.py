"""Mutations of actual generated proven catalog instructions must fail."""
import pathlib,tempfile,shutil,sys
from verify_catalog_outer import verify
p,a=map(pathlib.Path,sys.argv[1:])
cases=[
 ('PlaylistCatalogD2','invoke-static {p0, p1}, Le/e/a/CatalogData281;->index','invoke-static {p1, p0}, Le/e/a/CatalogData281;->index'),
 ('PlaylistCatalogD2','"nicoid-catalog-end-D2"','"different-tag"'),
 ('PlaylistCatalogD2','add-int/lit8 v1, v1, -0x1','add-int/lit8 v1, v1, -0x2'),
 ('PlaylistCatalogD2','invoke-static {v1, v0, p0}, Le/e/a/PlaylistVisualD2;->mount','invoke-static {v1, v0, p0}, Le/e/a/PlaylistVisualD2;->mountWrong'),
 ('PlaylistCatalogD2','.field final query:Landroid/widget/EditText;','.field query:Landroid/widget/EditText;'),
 ('CatalogReorder98','invoke-virtual {p0}, Le/e/a/CatalogReorder98;->clearHover()V','invoke-virtual {p0}, Le/e/a/CatalogReorder98;->save()V'),
 ('CatalogReorder98','invoke-virtual {v0, v2}, Ljava/util/ArrayList;->add(Ljava/lang/Object;)Z','invoke-virtual {v0, v2}, Ljava/util/ArrayList;->remove(Ljava/lang/Object;)Z'),
 ('CatalogReorder98','const-string v1, "Could not save the order"','const-string v1, "Could not load"'),
 ('CatalogReorder98','.method static lambda$back$0(','.method public static lambda$back$0('),
]
passed=0
for owner,before,after in cases:
 # Every pinned mutation must target an actual instruction or member.
 source=(p/(owner+'.smali')).read_text()
 assert before in source,before
 with tempfile.TemporaryDirectory() as td:
  d=pathlib.Path(td)
  for other in ('CatalogReorder98','PlaylistCatalogD2'):shutil.copyfile(p/(other+'.smali'),d/(other+'.smali'))
  (d/(owner+'.smali')).write_text(source.replace(before,after,1))
  try:verify(d,a)
  except (KeyError,ValueError):passed+=1
  else:raise AssertionError('mutation accepted '+before)
assert passed==len(cases)==9,passed
print('PASS strict catalog outer proof mutations',passed)
