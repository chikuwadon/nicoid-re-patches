"""Direct semantic mismatch rejection; no changes to actual files."""
import sys
from pathlib import Path
from phase5_b8_mypage_proof import *
def test(root,actual,generated):
    p7,p6,u,b5=setup(root);A=Path(actual);G=Path(generated)
    for method,old,new in [
      ('compose','add-int/lit8 v7, v7, 0x1','add-int/lit8 v7, v7, 0x2'),
      ('compose','Ljava/lang/LinkageError;','Ljava/lang/Exception;'),
      ('profile','Le/e/a/AccountPage$$ExternalSyntheticLambda1;-><init>','Le/e/a/AccountPage$$ExternalSyntheticLambda2;-><init>'),
      ('profile','const/4 v4, 0x0\n\n    goto :goto_335','const/4 v4, 0x1\n\n    goto :goto_335'),
      ('profile','const v15, 0x3fa66666','const v15, 0x3fa66667')]:
        n='MyPageLayout298'
        a,b=[u.v.methods((d/(n+'.smali')).read_text()) for d in (A,G)]
        k=next(k for k in a if k.startswith(method+'('));x,y=a[k],b[k]
        need(y.count(old)==1,'negative semantic mutation input')
        try:prove(root,p7,p6,u,b5,n,k,x,y.replace(old,new,1))
        except ValueError:pass
        else:raise ValueError('accepted semantic mutation '+method+' '+old)
        print('PASS reject',method,old.replace('\n',' '),flush=True)
if __name__=='__main__':test(*sys.argv[1:])
