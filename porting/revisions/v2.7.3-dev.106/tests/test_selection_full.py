import contextlib,io,sys,tempfile
from pathlib import Path
from verify_selection_full import verify as outer
from verify_header import verify as header
g=Path(sys.argv[1]);a=Path(sys.argv[2]);trace=Path(sys.argv[3])
h=g/'SelectionD4$Header.smali';ah=a/'SelectionD4$Header.smali';o=g/'SelectionD4.smali';ao=a/'SelectionD4.smali'
header(h,ah);outer(o,ao,trace)
tests_o=[
 ('const-string v0, "Selected"','const-string v0, "Wrong"'),
 ('Landroid/view/View;->setSelected(Z)V','Landroid/view/View;->setEnabled(Z)V'),
 ('if-eqz v0, :cond_3a','if-nez v0, :cond_3a'),
 ('const/4 v5, 0x4','const/4 v5, 0x3'),
 ('->catalogUpdate(Le/e/a/CatalogReorder98;)V','->catalogGeometry(Le/e/a/CatalogReorder98;)V'),
 ('Landroid/widget/LinearLayout;->indexOfChild(Landroid/view/View;)I','Landroid/widget/LinearLayout;->getChildCount()I'),
 ('.catch Ljava/lang/Exception;','.catch Ljava/lang/RuntimeException;'),
 ('const/16 v4, 0xd','const/16 v4, 0xc'),
 ('.method static lambda$0(','.method private static lambda$0('),
 ('->nativeEnabled(Landroid/widget/LinearLayout;I)V','->updateSelection(Le/e/a/PlaylistCatalogD2;)V'),
 ('const/16 p1, 0x1b','const/16 p1, 0x1a'),
]
tests_h=[
 ('.field final close:Landroid/widget/ImageButton;','.field close:Landroid/widget/ImageButton;'),
 ('invoke-virtual {p1, p2}, Landroid/widget/ImageButton;->setScaleType','invoke-virtual {p2, p1}, Landroid/widget/ImageButton;->setScaleType'),
 ('.method static lambda$0(','.method public static lambda$0('),
 ('const/16 p2, 0x1b','const/16 p2, 0x1a'),
 ('invoke-static {p0, p1}, Le/e/a/SelectionLogic280;->replace','invoke-static {p1, p0}, Le/e/a/SelectionLogic280;->replace')
]
count=0
with tempfile.TemporaryDirectory() as d:
 f=Path(d)/'mutated.smali'
 for p0,p1,tests,fn in [(o,ao,tests_o,lambda a,b:outer(a,b,trace)),(h,ah,tests_h,header)]:
  text=p0.read_text()
  for before,after in tests:
   if before not in text:raise ValueError('negative anchor drift '+before)
   f.write_text(text.replace(before,after,1))
   try:
    with contextlib.redirect_stdout(io.StringIO()):fn(f,p1)
   except ValueError:count+=1
   else:raise ValueError('mutation passed '+before)
print('PASS full SelectionD4/Header strict negative cases',count)
