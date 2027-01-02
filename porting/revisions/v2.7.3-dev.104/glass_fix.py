"""One reviewed presentation-only hook, with a source-owned native list selector."""
import hashlib,json,re,shutil
from pathlib import Path
HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[2]
M=re.compile(r'(?ms)^\.method [^\n]+\n.*?^\.end method$')
SIG='glassTabInset33(Landroid/app/Activity;Landroid/view/View;II)I'
OWNER='Le/e/a/UiDialogs;'
HELPER='Le/e/a/RelatedTabGlass280;'
REL='e/e/a/UiDialogs.smali';NEW='e/e/a/RelatedTabGlass280.smali'
ANCHOR='    move-object/from16 v0, p1\n\n    invoke-static {v1}, Le/e/a/MultiTabPlacement;->tabAtBottom(I)Z'
INSERT='''    invoke-static {v12}, Le/e/a/VideoTabInlineController248;->activeList263(Landroid/app/Activity;)Ljava/lang/Object;

    move-result-object v11

    instance-of v13, v11, Lcom/sauzask/nicoid/NicoidVideoListFragment;

    if-eqz v13, :related_legacy_104

    check-cast v11, Lcom/sauzask/nicoid/NicoidVideoListFragment;

    iget-object v11, v11, Lcom/sauzask/nicoid/NicoidVideoListFragment;->b0:Landroid/widget/ListView;

    invoke-static {v11, v0}, Le/e/a/RelatedTabGlass280;->visible(Landroid/widget/ListView;Landroid/view/View;)Landroid/view/ViewGroup;

    move-result-object v0

    goto/16 :goto_f1

    :related_legacy_104
'''
def need(ok,msg):
    if not ok:raise ValueError(msg)
def hashtext(s):return hashlib.sha256(s.encode()).hexdigest()
def digest(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def method(t):return {x.splitlines()[0].split()[-1]:x for x in M.findall(t)}[SIG]
def normalized(m):
    labels={a:':L'+str(i) for i,a in enumerate(re.findall(r'(?m)^    (:[A-Za-z0-9_]+)$',m))}
    return re.sub(r':[A-Za-z0-9_]+',lambda a:labels.get(a[0],a[0]),m)
def load():
    d=json.loads((HERE/'glass-owner.json').read_text())
    old=json.loads((HERE.parent/'v2.7.3-dev.103/candidate.json').read_text())
    need(d['schema']==1 and d['version']=='2.7.3-dev.104' and d['accepted_source_checkpoint']==old['mpp'] and
         d['accepted_raw']==old['raw'] and d['public_parent']['version']=='2.7.2' and
         d['owner']==OWNER and d['helper']==HELPER and d['method']==SIG and d['new_registration']==[HELPER],
         'related-list glass owner contract')
    source=ROOT/d['source']['path']
    need(source.resolve()==source and source.is_relative_to(ROOT) and digest(source)==d['source']['sha256'],'related-list authoritative source drift')
    return d
def verify_hook(text,d):
    """Remove exactly the new UI-route instructions, preserving all old CFG/calls."""
    body=method(text)
    need(hashtext(text)==d['after_owner'] and hashtext(body)==d['after_method'],'related-list final hook SHA')
    # Match exact opcodes and operands except the two assembly-local labels.
    pattern=re.escape(INSERT).replace(re.escape(':related_legacy_104'),r'(?P<legacy>:[A-Za-z0-9_]+)',1)
    pattern=pattern.replace(re.escape(':related_legacy_104'),r'(?P=legacy)',1)
    pattern=pattern.replace(re.escape(':goto_f1'),r'(?P<shared>:[A-Za-z0-9_]+)',1)
    matches=list(re.finditer(pattern,body))
    need(len(matches)==1,'related-list exact hook route')
    a=matches[0];shared=a['shared'];legacy=a['legacy']
    need(body.count(legacy)==2 and body[a.end():].startswith('    invoke-static {v1}, Le/e/a/MultiTabPlacement;->tabAtBottom(I)Z') and
         re.search(r'invoke-static \{v0\}, Le/e/a/PlaybackTabGlass316;->visible\(Landroid/view/View;\)Landroid/view/ViewGroup;\n\n    move-result-object v0\n\n    goto/16 '+re.escape(shared)+r'\n',body[a.end():]) is not None,
         'related-list branch target / original player fallback')
    restored=body[:a.start()]+body[a.end():]
    need(hashtext(normalized(restored))==d['before_normalized'],'original playback/info/general route CFG or instruction changed')
    return body
def verify_negative_hooks(text,d):
    # Re-pin each synthetic mutation before testing. The independent reverse
    # proof, not merely the final hash, must reject it.
    body=method(text)
    mutations=[
        ('wrong activity register', 'invoke-static {v12}, Le/e/a/VideoTabInlineController248;->activeList263', 'invoke-static {v0}, Le/e/a/VideoTabInlineController248;->activeList263'),
        ('wrong active list field', '->b0:Landroid/widget/ListView;', '->other:Landroid/widget/ListView;'),
        ('wrong source operand', 'invoke-static {v11, v0}, Le/e/a/RelatedTabGlass280;', 'invoke-static {v0, v11}, Le/e/a/RelatedTabGlass280;'),
        ('player resolver changed', 'Le/e/a/PlaybackTabGlass316;->visible(', 'Le/e/a/PlaybackTabGlass316;->other('),
        ('info button resolver changed', 'Le/e/a/VideoTabInlineController248;->infoGlassButton35(', 'Le/e/a/VideoTabInlineController248;->wrong('),
        ('preference changed', '"nicoid_glass_main_bars"', '"nicoid_other_bars"'),
        ('padding write changed', 'Le/e/a/UiDialogs;->glassListPadding33(', 'Le/e/a/UiDialogs;->wrong('),
    ]
    for name,old,new in mutations:
        need(old in body,'negative fixture anchor '+name)
        changed=body.replace(old,new,1);candidate=text.replace(body,changed)
        modified={**d,'after_owner':hashtext(candidate),'after_method':hashtext(changed)}
        try:verify_hook(candidate,modified)
        except ValueError:continue
        raise ValueError('related-list hook proof accepted '+name)
    print('PASS seven re-pinned hook route/ABI/control-flow negative mutations',flush=True)
def verify_final(root,d):
    need(digest(root/NEW)==d['generated_sha256'],'related-list final source class drift')
    verify_hook((root/REL).read_text(),d)
def compile(cache,work,run,*,javac=None):
    d=load();out=work/'program';out.mkdir()
    prefix=[javac,'-source','8','-target','8'] if javac else ['java','-jar',cache/'deps/ecj.jar','-8','-nowarn']
    run(*prefix,'-g:none','-encoding','UTF-8','-proc:none','-cp',cache/'deps/api28.jar','-d',out,ROOT/d['source']['path'])
    need({p.relative_to(out).as_posix() for p in out.rglob('*.class')}=={'e/e/a/RelatedTabGlass280.class'},'related-list compiled inventory')
    return out
def apply(root,donor,cache,work,cp,prior,run):
    d=load()
    need(not (root/NEW).exists() and not (donor/NEW).exists(),'duplicate related-list helper')
    p=root/REL;text=p.read_text();b=method(text)
    need(digest(p)==d['before_owner'] and hashtext(b)==d['before_method'] and hashtext(normalized(b))==d['before_normalized'] and b.count(ANCHOR)==1,'related-list parent/ABI/anchor')
    new=b.replace(ANCHOR,'    move-object/from16 v0, p1\n\n'+INSERT+'    invoke-static {v1}, Le/e/a/MultiTabPlacement;->tabAtBottom(I)Z')
    edit=text.replace(b,new)
    need(hashtext(edit)==d['donor_sha256'],'related-list donor scope')
    out=compile(cache,work,run);jar=work/'program.jar';prior.engine.jar_folder(out,jar)
    dd=work/'d8';dd.mkdir()
    run('java','-Xmx300m','-cp',cache/'deps/r8.jar','com.android.tools.r8.D8','--release','--min-api','26','--lib',cache/'deps/api28.jar','--lib',Path(shutil.which('java')).resolve().parents[1],'--output',dd,jar)
    decoded=work/'decoded';run('java','-Xmx200m','-cp',cp,prior.BAK,'d','-a','26','-j','1',dd/'classes.dex','-o',decoded)
    need({p.relative_to(decoded).as_posix() for p in decoded.rglob('*.smali')}=={NEW},'related-list D8 inventory')
    generated=decoded/NEW
    need(digest(generated)==d['generated_sha256'] and set(re.findall(r'Le/e/a/[A-Za-z0-9_$]+;',generated.read_text()))=={HELPER},'related-list generated scope / dependencies')
    (donor/REL).parent.mkdir(parents=True,exist_ok=True)
    (donor/REL).write_text(edit);shutil.copyfile(generated,donor/NEW)
    print('PASS exact related-list Java selector and one approved presentation-only branch',flush=True)
