"""Replay exact approved SelectionSurface historical edits, not a guessed UI reconstruction."""
import hashlib,json,sys,tempfile,subprocess
from pathlib import Path

TYP='Le/e/a/SelectionSurface263;'
FILE=Path('e/e/a/SelectionSurface263.smali')
BASE='08957bc84d9a3852ae025dccec4ac91bc84da4c541144e176a62842e97337596'
FIRST='d6535b6d212c14218c312aed31cd34c5ff2e3bca8a17b10b3d6ef9fb3b001b35'
GUARD_RAW='ef464d0a96796cc224f1039e727593efb3a366410622ef38c555a58155318814'
GUARD='bc7dd1cef653033f594b3cb0fced07982db68987f8219538d9ca30381ed27f00'
WRAP_RAW='28067ce190451e6f23ee1a08b7f03e9f9bda35b1fbcf6fdf6f566d8e6dce0b0c'
FINAL='756ebb43e09b4cd91e86dbab560cec5cb844a3b990887c1fc041207bac327231'
DELTA='6bf4abebd52ec9fc80f01230e0a8772635a6fed9cf7efdf3488455688eef08e0'
CHANGE='2c1c61e42c6683a4de7adc51ddd55193f31982d66f966eea7fde07cb7851f8d2'
WRAP='5b9ae3a675adf1f4ef0fdb727273f2e57319558eb67a6ac4a601db3107bbfac2'
ANCHOR='    if-eqz v1, :cond_11\n\n    return-object v0\n'
ROOT_GUARD='    if-eqz v1, :cond_11\n\n    invoke-virtual {v0}, Landroid/view/View;->getRootView()Landroid/view/View;\n\n    move-result-object v1\n\n    iget-object v2, p0, Le/e/a/SelectionSurface263;->row:Landroid/view/View;\n\n    invoke-virtual {v2}, Landroid/view/View;->getRootView()Landroid/view/View;\n\n    move-result-object v2\n\n    if-ne v1, v2, :cond_11\n\n    return-object v0\n'

def sha(data):return hashlib.sha256(data).hexdigest()
def need(ok,msg):
    if not ok:raise ValueError(msg)
def check(data,digest,msg):need(sha(data)==digest,msg+' pin drift')
def run(*args):subprocess.run(list(map(str,args)),check=True)

def replay(generated,accepted,repo,cache,destination):
    original=generated.read_bytes();target=accepted.read_bytes()
    check(original,BASE,'historical Java generation');check(target,FINAL,'accepted surface')
    ip=repo/'porting/integrated-v264';plan=json.loads((ip/'plan.json').read_text())
    row=next(x for x in plan['nicoid/helpers.mpe']['types'] if x['type']==TYP)
    need(row['path']=='delta/4/e/e/a/SelectionSurface263.json' and
         (row['parent_sha256'],row['sha256'],row['definition_sha256'])==(BASE,DELTA,FIRST),
         'historical integrated plan row')
    data=(ip/row['path']).read_bytes();check(data,DELTA,'integrated history')
    lines=original.decode().splitlines(keepends=True);cur=0;out=[]
    for start,stop,replacement in json.loads(data):
        need(type(start) is int and type(stop) is int and cur<=start<=stop<=len(lines) and
             isinstance(replacement,list) and all(isinstance(s,str) for s in replacement),'historical splice scope')
        out.extend(lines[cur:start]);out.extend(replacement);cur=stop
    first=''.join(out+lines[cur:]).encode();check(first,FIRST,'integrated result')
    # Validate the existing reviewed root-view guard implementation's source
    # pin; reproduce just its literal SelectionSurface anchor, not unrelated
    # PatchVersion changes.
    change=(repo/'porting/revisions/v2.6.5-dev.7/change.py').read_bytes();check(change,CHANGE,'old root guard source')
    s=first.decode();need(s.count(ANCHOR)==1,'root guard anchor')
    guard=s.replace(ANCHOR,ROOT_GUARD,1).encode();check(guard,GUARD_RAW,'root guard raw')
    # Explicit assemble/re-disassemble after history stages where branch
    # addresses must be recalculated. No full MPP or unrelated class builds.
    with tempfile.TemporaryDirectory(prefix='nre-surface-history-') as d:
        w=Path(d)
        def canonicalize(name,data):
            tree=w/(name+'-smali');dest=tree/FILE;dest.parent.mkdir(parents=True);dest.write_bytes(data)
            dex=w/(name+'.dex');decoded=w/(name+'-decoded');cp=cache/'new/*'
            run('java','-Xmx220m','-cp',cp,'com.android.tools.smali.smali.Main','a','-a','26','-j','1','-o',dex,tree)
            run('java','-Xmx220m','-cp',cp,'com.android.tools.smali.baksmali.Main','d','-a','28','-j','1','-o',decoded,dex)
            need({f.relative_to(decoded) for f in decoded.rglob('*.smali')}=={FILE},'unexpected history output')
            return (decoded/FILE).read_bytes()
        need(canonicalize('integrated',first)==first,'integrated canonical exact drift')
        guard=canonicalize('guard',guard);check(guard,GUARD,'root guard canonical')
        stage=repo/'porting/revisions/v2.7.1-dev.4';plan2=json.loads((stage/'shorts-plan.json').read_text())
        # Locate the exact owner row regardless of the plan's top-level layout.
        def rows(obj):
            if isinstance(obj,list):
                for x in obj:yield from rows(x)
            elif isinstance(obj,dict):
                if obj.get('owner')==TYP:yield obj
                for x in obj.values():yield from rows(x)
        found=list(rows(plan2));need(len(found)==1,'historical wrap plan owner')
        item=found[0]
        need((item['path'],item['before'],item['after'])==('patches/chrome/SelectionSurface263.patch',GUARD,WRAP_RAW),
             'historical wrap plan pin')
        patch=stage/item['path'];check(patch.read_bytes(),WRAP,'historical wrap patch')
        source=w/'wrap-original.smali';output=w/'wrap-patched.smali';source.write_bytes(guard)
        run('patch','--batch','--forward','--silent','--fuzz=0','-o',output,source,patch)
        raw=output.read_bytes();check(raw,WRAP_RAW,'historical wrap raw')
        final=canonicalize('wrap',raw);check(final,FINAL,'final history canonical')
        need(final==target,'three historical stages do not match accepted runtime')
    need(not destination.exists(),'existing chain output');destination.write_bytes(final)
    print('PASS SelectionSurface historical integrated splice + exact same-root guard + exact wrapSource, current actual raw identity')
if __name__=='__main__':
    if len(sys.argv)!=6:raise SystemExit('usage: verify_selection_surface_provenance.py GENERATED ACCEPTED REPO CACHE OUTPUT')
    replay(*map(Path,sys.argv[1:]))
