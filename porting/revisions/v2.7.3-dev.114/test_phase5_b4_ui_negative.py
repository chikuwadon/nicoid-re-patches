"""Reject deliberate playback queue/shape/capture/ABI drift in proof inputs."""
import json,sys
from pathlib import Path
from phase5_b4_ui_proof import load_prior,verify_group,need
from phase5_b4_ui_extra import proof_extra
def run(root,generated,helper,material,manifest):
    import tempfile
    u=load_prior(root);v=u.v;cc=u.cc
    G=Path(generated);A=Path(helper);M=Path(material)
    d=json.loads(Path(manifest).read_text());tests=0
    def reject(fn,why):
        nonlocal tests
        try:fn()
        except (ValueError,AssertionError):tests+=1;return
        raise ValueError('negative test did not reject '+why)
    def changed(n,k,old,new):
        row=d['owners'][n];a=v.methods(((M if row['member']=='nicoid/material-slider.mpe' else A)/(n+'.smali')).read_text())[k]
        b=v.methods(u.alias((G/(row['generated']+'.smali')).read_text(),d['aliases'],{}))[k]
        need(b.count(old)==(2 if n=='CompactFeed257$2' and old=='move v4, v1' else 1),'mutation anchor '+n+' '+k)
        return a,b.replace(old,new,1)
    for n,k,old,new in [
      ('CompactFeed257$2','onClick(Landroid/view/View;)V','move v4, v1','move v4, v3'),
      ('PlaylistChromeD3$Bar','onLayout(ZIIII)V','move p3, p2','move p3, p1'),
      ('PlaylistChromeD3$Shelf','budget(I)I','const-wide/16 v2, 0x5','const-wide/16 v2, 0x6'),
      ('CompactFeed257$Glyph','draw(Landroid/graphics/Canvas;)V','add-int/lit8 p1, p1, 0x1','add-int/lit8 p1, p1, 0x2'),
      ('MyPageLayout298','validId(Ljava/lang/String;)Z','const/16 v4, 0x39','const/16 v4, 0x38')]:
        a,b=changed(n,k,old,new);reject(lambda:proof_extra(u,n,k,a,b),'typed optimizer/loop '+n)
    # Capturing the wrong page target or changing the stored like/route state
    # must be rejected by the ordered symbolic proof independently of SHA pins.
    for n,k,old,new in [
      ('PlaylistChromeD3','lambda$0(Le/e/a/LocalPlaylists$Page;Landroid/view/View;)V','->play(Le/e/a/LocalPlaylists$Page;)Z','->wrong(Le/e/a/LocalPlaylists$Page;)Z'),
      ('MyPageLayout298$Service','onClick(Landroid/view/View;)V','->open(Landroid/app/Activity;ILjava/lang/String;)V','->wrong(Landroid/app/Activity;ILjava/lang/String;)V'),
      ('Review181$4','onPreDraw()Z','"nicoid_liked"','"nicoid_wrong"')]:
        a,b=changed(n,k,old,new)
        reject(lambda:u.complete_effects(cc.as_static(a,'Le/e/a/'+n+';'),cc.as_static(b,'Le/e/a/'+n+';')),'actual invocation/state '+n)
    # Actual generated payload and class ABI inventory mandatory (not source-only).
    with tempfile.TemporaryDirectory() as t:
        p=Path(t)/'wrong.json';d['generated']['PlaylistChromeD3$3.smali']='0'*64
        p.write_text(json.dumps(d))
        reject(lambda:verify_group(root,generated,helper,material,p),'full generated definition hash')
    need(tests==9,'exact negative suite');print('PASS 9 fail-closed UI optimizer, loop, target/state and generated SHA mutations')
if __name__=='__main__':run(*sys.argv[1:])
