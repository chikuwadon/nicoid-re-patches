import sys,tempfile,contextlib,io
from pathlib import Path
from verify_tools_trace import verify
g=Path(sys.argv[1]);a=Path(sys.argv[2]);s=g.read_text()
tests=[
 ('.field a:I','.field volatile a:I'),
 ('const/16 v0, 0x30','const/16 v0, 0x31'),
 ('->getMeasuredWidth()I','->getMeasuredHeight()I'),
 ('invoke-virtual {p0, p2, p3}, Le/e/a/PlaylistCatalogD2$Tools;->addView','invoke-virtual {p0, p3, p2}, Le/e/a/PlaylistCatalogD2$Tools;->addView'),
 ('sub-int/2addr p0, p2','add-int/2addr p0, p2'),
 ('if-eq p0, v0, :cond_16','if-ne p0, v0, :cond_16'),
 ('iput v2, p0, Le/e/a/PlaylistCatalogD2$Tools;->n:I','iput v1, p0, Le/e/a/PlaylistCatalogD2$Tools;->n:I'),
 ('invoke-virtual {p0, v4, v2}, Le/e/a/PlaylistCatalogD2$Tools;->fit','invoke-virtual {p0, v4, v1}, Le/e/a/PlaylistCatalogD2$Tools;->fit'),
 ('if-eqz p1, :cond_1e','if-nez p1, :cond_1e'),
 ('move p2, p3','xor-int/2addr p2, p3'),
]
verify(g,a)
with tempfile.TemporaryDirectory() as d:
 f=Path(d)/'probe.smali'
 for old,new in tests:
  if old not in s: raise ValueError('negative target drift '+old)
  f.write_text(s.replace(old,new,1))
  try:
   with contextlib.redirect_stdout(io.StringIO()):verify(f,a)
  except ValueError:pass
  else:raise ValueError('accepted mutation '+old)
print('PASS Tools negative',len(tests))
