"""Actual current source extraction, one merged Selection and one merged Shorts source."""
import sys,os,json,hashlib
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent.parent/"v2.7.3-dev.112"))
from compose import ROOT,REV,module,owners,run,prior106,prior107,modern_proof,need,HERE,phase5_owners,new_owners
VERSION="2.7.3-dev.118"
CURRENT=Path(__file__).resolve().parent
def main(work,android,history,cache,javac):
    approved,surface,catalog=owners()
    inherited,seq,stages,oldseq,prior_novel,life,cards,header,allseq,novel=approved
    trace=module('integrated_current_trace106',Path(__file__).resolve().parent/'trace_current_base.py')
    trace.main(work,android,history,cache,javac,successor={'version':VERSION,'owners':(inherited,allseq,novel),
               'combined_shorts_trace':True,'combined_selection_trace':True,'catalog_entry_abi':True,'current_surface_trace':True,'combined_catalog_trace':True})
    area=work/'related-glass';area.mkdir()
    sys.path.insert(0,str(REV/'v2.7.3-dev.104'))
    from glass_fix import compile
    compile(cache,area,run,javac=javac)
    abi=work/'mixed/compiler-only.jar'
    surface.compile(abi,cache,work/'surface-current-full',run,javac=javac)
    life_area=work/'modern-lifecycle';life_area.mkdir()
    life.compile(abi,cache,life_area,run,javac=javac)
    programs={l.owner:work/'runtime-leaves'/str(i)/'program' for i,l in enumerate(allseq.stages)}
    header.compile(abi,cache,work/'selection-current-full',run,programs['Le/e/a/SelectionLogic280;'],javac=javac)
    catalog.trace_compile(abi,cache,work/'catalog-current',run,{k:programs[k] for k in catalog.support},javac)
    combined_compile=module('current_shorts_trace107',REV/'v2.7.3-dev.107/shorts_trace_input.py').compile
    support={k:programs[k] for k in ('Le/e/a/ListLayout279;','Le/e/a/ShortsFlow276;','Le/e/a/ShortsList278;','Le/e/a/ShortsMetadata281;')}
    combined_compile(ROOT,abi,cache,work/'shorts-current-ui',run,support,javac)
    modern=modern_proof()
    prior109=REV/'v2.7.3-dev.109'
    trace_input=module('modern_complete_trace_input',prior109/'modern_trace_input.py')
    spec,derived=trace_input.contract(ROOT)
    need(spec['original_sha256']==modern.data['source']['sha256'] and set(spec['classes'])==set(modern.data['classes']) and len(spec['lambda_positions'])==35,'current full Modern trace source ownership')
    source=ROOT/spec['source'];source.parent.mkdir(parents=True,exist_ok=True)
    need(not source.exists() or source.read_bytes()==derived,'stale projected trace source')
    source.write_bytes(derived)
    trace_input.verify_ast(source,spec)
    run(sys.executable,"-B",prior109/"test_modern_complete_trace.py",ROOT/spec["original_source"],source,prior109/"modern-complete-trace.json")
    ci=module('complete_modern_trace_parent',ROOT/'porting/patcher-compat/ci/current_build.py')
    contract,_,_=ci.load(ROOT);parent=ci.fetch(cache,contract['public_parent'])
    from compose import previous
    net=modern.network(parent,cache,work/'modern-network-abi',run,previous.prior.ensure(cache,full=False))
    player=work/'ui-0/program'
    support=[life_area/'program',net,programs['Le/e/a/RuntimeLogic274;'],programs['Le/e/a/ShortsLogic275;'],programs['Le/e/a/ShortsFlow276;'],programs['Le/e/a/ShortsViewLogic277;'],programs['Le/e/a/ShortsList278;'],player,programs['Le/e/a/ListLayout279;'],programs['Le/e/a/ModernShortsLogic279;'],programs['Le/e/a/ModernShortsMenu280;'],programs['Le/e/a/ShortsMetadata281;']]
    need((player/'e/e/a/ShortsPlayer276.class').is_file() and all(p.is_dir() for p in support),'actual prior helper classes for current Modern trace')
    out=work/'modern-current-projection';out.mkdir()
    run(javac,'-source','8','-target','8','-g:lines,source','-encoding','UTF-8','-proc:none','-cp',
        os.pathsep.join(map(str,[*support,abi,cache/'deps/api28.jar'])),'-d',out,source)
    need({p.relative_to(out).as_posix() for p in out.rglob('*.class')}==set(spec['classes']),'actual current ModernShorts trace class inventory')
    print('PASS exact reversible complete ModernShorts trace aliases with original ABI wrappers, actual 6 classes',flush=True)
    print('PASS actual full SelectionD4/Header and current Shorts source trace, catalog/index/metadata helpers',flush=True)
    from compose import prior110
    playback,_,_=prior110.phase5_owners()
    data=next(g for g in playback.data['groups'] if g['id']=='data')
    base=work/'phase5-playback-current';base.mkdir();sdk=playback.sdk_abi(cache,base/'sdk-abi',run)
    omit={'SessionOrder265','QueueSession265','PlaybackPresentation','PlaybackTransfer221','PopupReturn244','VideoTabInlineController248'}
    sources=[ROOT/x for x in data['sources'] if Path(x).stem not in omit]
    # All prior data sources now have explicit successor trace routes.
    # Fail closed if the exact earlier data inventory changes rather than
    # invoking javac with no input or silently omitting an additional class.
    expected={x for x in data['classes'] if Path(x).stem.split('$',1)[0] not in omit}
    need(not sources and not expected and {Path(x).stem for x in data['sources']}==omit,'all six prior data source owners explicitly superseded/reused')
    # The current exact successor emits the old Alignment and all inset leaves;
    # the old partial source is not compiled twice. The inline successor also
    # includes the exact prior Parked/Request declarations.
    import sys as _sys
    _sys.path.insert(0,str(CURRENT))
    sys.path.insert(0,str(REV/'v2.7.3-dev.115'));sys.path.insert(0,str(CURRENT))
    prior_insets_owner=module("insets_prior115",REV/"v2.7.3-dev.115/insets_dialogs_owner.py").InsetsDialogs
    from dialogs_final_owner import DialogsFinal
    from compose import PARENT
    prior_insets=prior_insets_owner();prior_area=base/'insets-current';prior_area.mkdir();stub=prior_insets.stubs(cache,prior_area/'stub',run)
    source=prior_insets.sources[0];out=prior_area/'insets15';out.mkdir()
    run(javac,'-source','8','-target','8','-g:lines,source','-encoding','UTF-8','-proc:none','-cp',os.pathsep.join(map(str,[stub,sdk,abi,cache/'deps/api28.jar'])),'-d',out,source)
    need({p.relative_to(out).as_posix() for p in out.rglob('*.class')}==set(prior_insets.data['groups']['insets15']['classes']),'actual unchanged full NormalVideoInsets extraction')
    run(sys.executable,'-B',CURRENT/'dialogs_more_trace.py')
    dm=DialogsFinal(PARENT,'58f8532aa4e2494c5ea5b10486e7a0978cc9fc34da245ebfb648ce36ba7642ab')
    dm.trace(cache,base/'dialogs-more',abi,stub,run,javac)
    old=json.loads((REV/'v2.7.3-dev.116/dialogs-next-ownership.json').read_text())
    g=next(g for g in old['groups'] if g['id']=='listener');out=base/'listener';out.mkdir()
    run(javac,'-source','8','-target','8','-g:lines,source','-encoding','UTF-8','-proc:none','-cp',os.pathsep.join(map(str,[base/'dialogs-more/stub',stub,abi,cache/'deps/api28.jar'])),'-d',out,ROOT/g['source']['path'])
    need({p.relative_to(out).as_posix() for p in out.rglob('*.class')}==set(g['classes']),'actual retained fully proven listener source')

    ui,comment,video=phase5_owners()
    oldrev=REV/'v2.7.3-dev.111'
    media3=work/'accepted/current-abi/media3-compiler-only.jar';need(media3.is_file(),'reuse exact verified Media3 trace ABI')
    own,mini,vd=new_owners()
    cp=previous.prior.ensure(cache,full=False)
    trace_new(work,cache,parent,abi,media3,ui,own,mini,cp,javac)
    comment.compile_trace(abi,cache,work/'phase5-comment-current',run,javac)
    net=vd.network(parent,cache,work/'video-details-network-abi',run,cp)
    module('actual_phase5_complete_video_trace',HERE/'video_details_complete_trace.py').compile(ROOT,HERE/'video-details-complete.json',abi,cache,work/'phase5-video-details-complete',run,javac,net)
    print('PASS actual current Phase5 state, Mini/Direct and complete VideoDetails source extraction; predecessor actual Java coverage retained',flush=True)
def trace_new(work,cache,parent,abi,media3,ui,own,mini,cp,javac,output=None):
    output=output or work/'phase5-batch8'
    output.mkdir()
    sys.path.insert(0,str(CURRENT))
    from compose import PARENT
    prior4=REV/'v2.7.3-dev.114'
    sys.path.insert(0,str(prior4));sys.path.insert(0,str(REV/'v2.7.3-dev.116'));sys.path.insert(0,str(REV/'v2.7.3-dev.117'));sys.path.insert(0,str(CURRENT))
    ready=module('residual_trace_prior4',prior4/'playback_residual_owner.py').PlaybackResidualOwner(ROOT,PARENT,'f88f87bb5a22c0a19c1fc6147632741ca0624a3e7fc1cce1f78b3b844f416215')
    current=module('ui_trace_prior4',prior4/'current_ui_owner.py').CurrentUiOwner()
    MiniNextOwner=module("mini_prior115",REV/"v2.7.3-dev.115/mini_next_owner.py").MiniNextOwner
    from mini_complete_owner import MiniCompleteOwner
    from inline_final_owner import InlineFinalOwner
    from state_next_owner import StateNextOwner
    from ui_final_owner import UiFinalOwner
    from selected_ui_next_owner import SelectedUiNext
    # Exactly one trace source per current Java family. Earlier actual DEX
    # proofs are retained by canonical compose; successor archives carry all
    # prior method/callback identities with new locations, checked by AST.
    run(sys.executable,'-B',CURRENT/'ui_trace_successor.py')
    verify=module('state_trace114',REV/'v2.7.3-dev.112/playback_current_trace.py').verify
    # successor manifest carries complete prior source scope plus 9 new methods.
    # Its AST is verified using the same pinned backend; no duplicated source.
    verify(ROOT,CURRENT/'state-trace-successor.json')
    ui_stub=ui.stub(abi,[media3],cache,output/'ui-stub',run)
    for g in ui.data['groups']:
        if g['id'] not in ('queue','glass'):continue
        out=output/g['id'];out.mkdir();run(javac,'-source','8','-target','8','-g:lines,source','-encoding','UTF-8','-proc:none','-cp',os.pathsep.join(map(str,[media3,abi,cache/'deps/api28.jar'])),'-d',out,*[ROOT/r['path'] for r in g['sources']])
        need({p.relative_to(out).as_posix() for p in out.rglob('*.class')}==set(g['trace_classes']),'actual retained UI group')
    stub=own.stubs(parent,cache,output/'state-stub',run,cp)
    support=[stub,work/'playback/program',work/'playback/compiler-only.jar',media3,abi]
    from compose import BASE
    run(sys.executable,'-B',CURRENT/'inline_trace_contract.py')
    InlineFinalOwner(ROOT,BASE,'58f8532aa4e2494c5ea5b10486e7a0978cc9fc34da245ebfb648ce36ba7642ab').compile_trace(cache,output/'inline-final',[work/'playback/program',stub,media3,abi],run,javac)
    exact=StateNextOwner(ROOT,PARENT,'cd6803fedb48dd6a28571880162805fb35d27a781dfe24c84c3ec25c2e395b54')
    mini5=MiniNextOwner(ROOT,PARENT,'ef96d00e60f4644082ebe304317533584e06bcfc2bea6cd1077fb0b3d749780c')
    nextstub=mini5.stub(cache,output/'mini-stub',run)
    new=json.loads((CURRENT/'playback-remaining-ownership.json').read_text())
    from native_interface_abi import build as interface_abi
    state_dir=output/'state-final';state_dir.mkdir();native=state_dir/'native-interface-abi.jar';interface_abi(REV/'v2.7.3-dev.117/native-interface-abi.json',native)
    handoff=exact.stub(cache,state_dir/'handoff',run)
    g=next(g for g in new['groups'] if g['id']=='state');out=state_dir/'program';out.mkdir()
    run(javac,'-source','8','-target','8','-g:lines,source','-encoding','UTF-8','-proc:none','-cp',os.pathsep.join(map(str,[native,nextstub,handoff,*support,cache/'deps/api28.jar'])),'-d',out,*[ROOT/r['path'] for r in g['sources']])
    need({p.relative_to(out).as_posix() for p in out.rglob('*.class')}==set(g['classes']),'exact current state trace')
    out=output/'factory';out.mkdir();source=next(ROOT/r['path'] for r in own.data['sources'] if r['path'].endswith('PopupReturnFactories.java'))
    run(javac,'-source','8','-target','8','-g','-encoding','UTF-8','-proc:none','-cp',os.pathsep.join(map(str,[*support,cache/'deps/api28.jar'])),'-d',out,source)
    need({p.relative_to(out).as_posix() for p in out.rglob('*.class')}=={'e/e/a/PopupReturnFactories.class'},'actual retained typed factory')
    mini_support=mini.support(abi,cache,output/'mini-support',run)
    # Retain exact earlier state and PlayerIcons sources, supersede Mini and
    # Presentation and MyPage only; their prior DEX proof stages still run.
    MiniCompleteOwner(ROOT,PARENT,'704e81389685b6351b957094625f21b4de102f144200a99d44f3b383bc0ef252').compile_trace(cache,output/'mini-complete',abi,nextstub,mini_support[-1],run,javac)
    for g in new['groups']:
        if g['id']=='state':continue
        out=output/('current-'+g['id']);out.mkdir()
        run(javac,'-source','8','-target','8','-g:lines,source','-encoding','UTF-8','-proc:none','-cp',os.pathsep.join(map(str,[ui_stub,media3,abi,cache/'deps/api28.jar'])),'-d',out,*[ROOT/r['path'] for r in g['sources']])
        need({p.relative_to(out).as_posix() for p in out.rglob('*.class')}==set(g['classes']),'exact current Presentation/Icons trace')
    stub2=current.nico_stubs(cache,output/'nico-stub',abi,abi,run)
    # Every prior B4 current UI source has an explicit successor route.
    need({Path(r['path']).stem for r in current.ui['sources']}=={'MyPageLayout298','MyPageWebChrome300','CompactFeed257','PlaylistChromeD3','Review181'},'all old UI families explicitly superseded')
    need({Path(r['path']).stem for r in current.nico['sources']}=={'NicolivePlayerFrame','NicoliveUi'},'one combined current Nico provenance source group')
    page=module('mypage_prior115',REV/'v2.7.3-dev.115/mypage_owner.py').MyPageOwner()
    g=next(g for g in page.data['groups'] if g['id']=='web')
    out=output/'retained-mypage-web';out.mkdir()
    run(javac,'-source','8','-target','8','-g:lines,source','-encoding','UTF-8','-proc:none','-cp',os.pathsep.join(map(str,[abi,cache/'deps/api28.jar'])),'-d',out,ROOT/g['source']['path'])
    need({p.relative_to(out).as_posix() for p in out.rglob('*.class')}==set(g['classes']),'actual unchanged MyPage Web source')
    previous=SelectedUiNext()
    for g in previous.data['groups']:
        if g['id'] in ('layout','playlist'):continue
        name=g['id'];out=output/('retained-ui-'+name);out.mkdir()
        cp2=[abi]
        if name=='hybrid':cp2.insert(0,module('compact_sdk_trace118',REV/'v2.7.3-dev.116/compact_feed_sdk_abi.py').create(cache/'deps/api28.jar',output/'compact-sdk'))
        run(javac,'-source','8','-target','8','-g:lines,source','-encoding','UTF-8','-proc:none','-cp',os.pathsep.join(map(str,[*cp2,cache/'deps/api28.jar'])),'-d',out,ROOT/g['source']['path'])
        need({p.relative_to(out).as_posix() for p in out.rglob('*.class')}==set(g['classes']),'exact retained Compact/Playlist')
    older=json.loads((REV/'v2.7.3-dev.117/phase5-b7-ui-ownership.json').read_text());g=next(g for g in older['groups'] if g['id']=='nico');out=output/'nico';out.mkdir()
    run(javac,'-source','8','-target','8','-g:lines,source','-encoding','UTF-8','-proc:none','-cp',os.pathsep.join(map(str,[stub2,media3,abi,cache/'deps/api28.jar'])),'-d',out,*[ROOT/r['path'] for r in g['sources']])
    need({p.relative_to(out).as_posix() for p in out.rglob('*.class')}==set(g['classes']),'exact retained Nico source')
    UiFinalOwner().trace(cache,output/'ui-final',abi,run,javac)
    from playlist_final_owner import PlaylistFinal
    PlaylistFinal().trace(cache,output/'playlist-final',abi,run,javac)
    print('PASS single real current Phase5 batch4 Java extraction paths and retained actual predecessors',flush=True)
if __name__=='__main__':main(*map(Path,sys.argv[1:]))
