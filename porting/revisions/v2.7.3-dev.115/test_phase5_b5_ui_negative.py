"""Reject deliberate geometry, loop, TLS-independent chrome behavior drift."""
import sys
from pathlib import Path
from phase5_b5_ui_proof import load_prior,prove,need
def test(root,actual,layout,web):
    u=load_prior(root);v=u.v;A=Path(actual);L=Path(layout);W=Path(web);count=0
    tests=[
      ('MyPageLayout298$Glyph','build()V',L,'0x40e00000','0x40e00001'),
      ('MyPageLayout298$Row','onMeasure(II)V',L,'add-int/lit8 v2, v2, 0x1','add-int/lit8 v2, v2, 0x2'),
      ('MyPageLayout298','fitLabel(Landroid/view/View;)Z',L,'const v10, 0x3fb9999a','const v10, 0x3fb9999b'),
      ('MyPageLayout298','number(Ljava/lang/Object;)Ljava/lang/String;',L,'Ljava/lang/NumberFormatException;','Ljava/lang/IllegalArgumentException;'),
      ('MyPageWebChrome300','mix(III)I',W,'add-int/lit8 v0, v0, 0x8','add-int/lit8 v0, v0, 0x7'),
      ('MyPageWebChrome300','iconFace(Landroid/content/Context;Landroid/widget/Button;Ljava/lang/String;II)Landroid/widget/Button;',W,'->CLOSE_ICON:I','->NEXT:I'),
      ('MyPageWebChrome300','action(Landroid/content/Context;Ljava/lang/String;I)Landroid/widget/Button;',W,'Ljava/lang/LinkageError;','Ljava/lang/Error;'),
      ('MyPageWebChrome300','action(Landroid/content/Context;Ljava/lang/String;I)Landroid/widget/Button;',W,'const v5, 0x101009c','const v5, 0x101009d'),
    ]
    for n,k,G,old,new in tests:
        a=v.methods((A/(n+'.smali')).read_text())[k];b=v.methods((G/(n+'.smali')).read_text())[k]
        need(old in b,'negative anchor '+n+' '+old)
        bad=b.replace(old,new,1)
        try:prove(u,n,k,a,bad)
        except (ValueError,AssertionError):count+=1;continue
        raise ValueError('negative not rejected '+n+' '+old)
    need(count==len(tests),'all selected mutations rejected');print('PASS',count,'successor UI semantic mutation rejections')
if __name__=='__main__':test(*sys.argv[1:])
