"""Fail-closed tests on the real generated/accepted proof inputs."""
import tempfile
from pathlib import Path
from verify_adapter_trace import verify
def check(root,groups):
    count=0
    for i,group in enumerate(groups):
        for typ,row in group.defs.items():
            if row.get('comparison')!='adapter-trace':continue
            rel=typ[1:-1]+'.smali'
            generated=root/('ui' if i==0 else 'ui-'+str(i))/'decoded'/rel
            reference=root/'before-helper'/rel
            original=generated.read_text()
            for before,after in [('.class ','.class public '),('return-void','nop\n    return-void'),('invoke-virtual','invoke-static'),('check-cast','unknown-cast')]:
                if before not in original:continue
                with tempfile.TemporaryDirectory() as t:
                    p=Path(t)/'bad.smali';p.write_text(original.replace(before,after,1))
                    try:verify(p,reference,typ)
                    except ValueError:count+=1
                    else:raise AssertionError('accepted mutated adapter '+typ)
    if count<8:raise ValueError('insufficient negative coverage')
    print('PASS real adapter proof mutation negatives',count,flush=True)
