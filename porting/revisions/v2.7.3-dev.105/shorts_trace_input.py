"""Deterministically combine two reviewed production proof sources for one
actual CodeQL javac extraction, excluding duplicate compile-only nested shells.
This derived source is never used to construct the runtime donor.
"""
import hashlib,json,os
from pathlib import Path
HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[2]
REL='porting/revisions/v2.7.3-dev.105/trace-java/e/e/a/ShortsBrowser.java'
OLD='porting/revisions/v2.7.3-dev.7/shorts-adapters.json'
CURRENT='porting/revisions/v2.7.3-dev.105/shorts-ui-ownership.json'
def need(ok,msg):
    if not ok:raise ValueError(msg)
def sha(raw):return hashlib.sha256(raw).hexdigest()
def read(root,row):
    p=root/row['path'];raw=p.read_bytes()
    need(p.resolve()==p and sha(raw)==row['sha256'],'actual authoritative Shorts source SHA')
    return raw.decode('utf-8')
def combine(root=ROOT):
    old=json.loads((root/OLD).read_text())
    current=json.loads((root/CURRENT).read_text())
    need(set(old['definitions'])=={'Le/e/a/ShortsBrowser$Cards;','Le/e/a/ShortsBrowser$OrderRows;','Le/e/a/ShortsBrowser$1;','Le/e/a/ShortsBrowser$SearchGlyph;'} and len(current['outer_methods'])==14,'combined Shorts exact owner scope')
    a=read(root,old['sources']['ShortsBrowser']);b=read(root,current['source'])
    # Take each genuine body verbatim from its proved source. The three
    # replaced class shells have no current owned code and are excluded.
    old_start='    private static class Cards extends BaseAdapter {'
    old_end='    private static final class OrderRows extends BaseAdapter {'
    new_begin='    // The Cards instance is separately owned by the prior verified Java'
    new_end='    static GradientDrawable access$000'
    need(all(s.count(k)==1 for s,k in ((a,old_start),(a,old_end),(b,new_begin),(b,new_end))) and a.endswith('}\n') and b.endswith('}\n'),'source splice anchor drift')
    cards=a[a.index(old_start):a.index(old_end)]
    rest=a[a.index(old_end):-2]
    combined=b[:b.index(new_begin)]+cards+b[b.index(new_end):-2]+rest+'}\n'
    # Add exactly the imports the old real SearchGlyph and Cards require.
    imports='import android.graphics.Canvas;\nimport android.graphics.ColorFilter;\nimport android.graphics.Paint;\nimport android.graphics.PixelFormat;\nimport android.graphics.drawable.Drawable;\nimport java.util.Collections;\n'
    anchor='import android.app.Activity;\n'
    need(combined.count(anchor)==1 and not any(l in combined for l in imports.splitlines()),'import collision')
    return combined.replace(anchor,anchor+imports).encode('utf-8')
def contract(root=ROOT):
    p=root/'porting/revisions/v2.7.3-dev.105/shorts-trace.json'
    lock=json.loads(p.read_text());raw=combine(root)
    need(set(lock)=={'schema','source','sha256','lambda_positions','classes'} and lock['schema']==1 and lock['source']==REL and sha(raw)==lock['sha256'],'combined Shorts source drift')
    need(set(lock['classes'])=={'e/e/a/ShortsBrowser'+x+'.class' for x in ('','$1','$Card','$OrderRow','$Cards','$OrderRows','$SearchGlyph')},'combined source class scope')
    return lock,raw
def compile(root,abi,cache,work,runner,support,javac):
    lock,raw=contract(root);src=root/REL
    need(not src.exists() and src.resolve()==src,'trace-only source collision')
    src.parent.mkdir(parents=True,exist_ok=True);src.write_bytes(raw)
    out=work/'program';out.mkdir(parents=True)
    runner(javac,'-source','8','-target','8','-g:lines,source','-encoding','UTF-8','-proc:none','-cp',os.pathsep.join(map(str,[abi,*[support[t] for t in sorted(support)],cache/'deps/api28.jar'])),'-d',out,src)
    need({p.relative_to(out).as_posix() for p in out.rglob('*.class')}==set(lock['classes']),'actual one-pass combined Shorts trace class scope')
    print('PASS single actual current Shorts source trace: real Card/OrderRow and prior four adapter definitions, compile-only duplicates excluded',flush=True)
