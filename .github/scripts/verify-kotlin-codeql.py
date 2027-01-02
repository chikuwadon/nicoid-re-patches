"""Verify the finalized current Java/Kotlin CodeQL database without uploading it."""
import csv,hashlib,json,os,subprocess,tempfile
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2]
OWNER='2.7.3-dev.1'
PHASE3='2.7.3-dev.2'
PHASE4='2.7.3-dev.3'
BATCH2='2.7.3-dev.4'
BATCH3='2.7.3-dev.5'
BATCH4='2.7.3-dev.6'
BATCH5='2.7.3-dev.7'
BATCH6='2.7.3-dev.8'
contract=json.loads((ROOT/'porting/current-build.json').read_text())
phase5_ninth=contract['source_owner']=='2.7.3-dev.119'
phase5_eighth=contract['source_owner']=='2.7.3-dev.118' or phase5_ninth
phase5_seventh=contract['source_owner']=='2.7.3-dev.117' or phase5_eighth
phase5_sixth=contract['source_owner']=='2.7.3-dev.116' or phase5_seventh
phase5_fifth=contract['source_owner']=='2.7.3-dev.115' or phase5_sixth
phase5_fourth=contract['source_owner']=='2.7.3-dev.114' or phase5_fifth
cross_tab=contract['source_owner']=='2.7.3-dev.113' or phase5_fourth
phase5_third=contract['source_owner']=='2.7.3-dev.112' or cross_tab
phase5_next=contract['source_owner']=='2.7.3-dev.111' or phase5_third
phase5=contract['source_owner']=='2.7.3-dev.110' or phase5_next
batch12=contract['source_owner']=='2.7.3-dev.109' or phase5
batch11=contract['source_owner']=='2.7.3-dev.108' or batch12
batch10=contract['source_owner']=='2.7.3-dev.107' or batch11
batch9=contract['source_owner']=='2.7.3-dev.106' or batch10
if batch10:catalog_doc=json.loads((ROOT/'porting/revisions'/('v2.7.3-dev.108' if batch11 else 'v2.7.3-dev.107')/'catalog-outer-ownership.json').read_text())
batch8=contract['source_owner']=='2.7.3-dev.105' or batch9
glass_fix=contract['source_owner']=='2.7.3-dev.104' or batch8
successor=contract['source_owner']=='2.7.3-dev.103' or glass_fix
integrated=contract['source_owner']=='2.7.3-dev.102' or successor
playback_source='porting/revisions/v2.7.3-dev.'+('113' if cross_tab else '102')+'/java/e/e/a/PlaybackTabReturn.java'
# The integrated owner inherits the complete batch6 extraction inventory;
# additionally require the actual approved playback Java callables below.
if integrated:
    contract={**contract,'source_owner':BATCH6}
if contract['source_owner'] not in (OWNER,PHASE3,PHASE4,BATCH2,BATCH3,BATCH4,BATCH5,BATCH6):
    print('No phase-2 current trace contract on this revision')
    raise SystemExit(0)
def need(ok,msg):
    if not ok:raise ValueError(msg)
path=Path(os.environ['CODEQL_TRACE_CLI'])
dbs=json.loads(os.environ['CODEQL_TRACE_DATABASES'])
java=[Path(v) for k,v in dbs.items() if k in ('java','java-kotlin')]
need(path.is_file() and len(java)==1 and java[0].is_dir(),'missing finalized Java/Kotlin CodeQL database')
query=ROOT/'.github/codeql/kotlin-trace/VerifyMixedSource.ql'
expected={f'porting/revisions/v{OWNER}/java/e/e/a/ShortsCard274.java',
          f'porting/revisions/v{OWNER}/kotlin/e/e/a/ShortsPostedTime272.kt'}
ui_expected=set()
older=set()
if contract['source_owner'] in (PHASE3,PHASE4,BATCH2,BATCH3,BATCH4,BATCH5,BATCH6):
    manifest=json.loads((ROOT/'porting/revisions'/('v'+PHASE3)/'ui-ownership.json').read_text())
    ui_expected={r['source']['path'] for r in manifest['sources'].values()}
    ui_expected.add('porting/source-ownership/java/e/e/a/CommentSearch268.java')
    older={f'porting/revisions/{batch}/java/e/e/a/{name}'
           for batch,names in manifest['historical_security_sources'].items() for name in names}
leaf_path=None
extra_names={'NgWidgets269.java','SeriesProgress268.java','SeriesProgressUi268.java','RuntimeLogic274.java'}
if contract['source_owner'] in (PHASE4,BATCH2,BATCH3,BATCH4,BATCH5,BATCH6):
    recipe=ROOT/'porting/revisions'/('v'+PHASE4)
    for name in ('ng','series'):
        family=json.loads((recipe/(name+'-ownership.json')).read_text())
        for row in family['sources'].values():
            ui_expected.add(row['source']['path'])
            older.add(row['historical_source']['path'])
    leaf_path=json.loads((recipe/'runtime-logic.json').read_text())['source']['path']
    ui_expected.add(leaf_path)
batch2_names={'BookmarkUi268.java','Bookmarks268.java','BookmarkMeta269.java','CommentSearchUi268.java','ModernShorts.java','CatalogReorder98.java','PlaylistCatalogD2.java'}
fragments={}
if contract['source_owner'] in (BATCH2,BATCH3,BATCH4,BATCH5,BATCH6):
    recipe=ROOT/'porting/revisions'/('v'+BATCH2)
    for name in ('bookmark','comment-ui'):
        family=json.loads((recipe/(name+'-ownership.json')).read_text())
        for row in family['sources'].values():
            # The original security-audit source is retained. The previously
            # authoritative composite Java source is superseded in batch 3,
            # and it must not be extracted a second time.
            path_name=row['source']['path']
            if name=='comment-ui' and contract['source_owner'] in (BATCH3,BATCH4,BATCH5,BATCH6):
                successor_version=BATCH5 if contract['source_owner'] in (BATCH5,BATCH6) else BATCH3
                successor=json.loads((ROOT/'porting/revisions'/('v'+successor_version)/'comment-ui-ownership.json').read_text())
                path_name=successor['sources']['CommentSearchUi268']['source']['path']
            ui_expected.add(path_name)
            older.add(row['historical_source']['path'])
    fragment_recipe=ROOT/'porting/revisions'/('v2.7.3-dev.105' if batch8 else 'v2.7.3-dev.103' if successor else 'v'+contract['source_owner'])
    fragment_names=['data-fragments']+(['shorts-adapters'] if contract['source_owner'] in (BATCH4,BATCH5,BATCH6) else [])
    for filename in fragment_names:
        recipe_path=ROOT/'porting/revisions'/('v'+BATCH5) if filename=='shorts-adapters' and contract['source_owner']==BATCH6 else fragment_recipe
        fragment=json.loads((recipe_path/(filename+'.json')).read_text())
        for name,row in fragment['sources'].items():
            path_name=row['path']
            if batch8 and filename=='shorts-adapters':
                trace_recipe=ROOT/'porting/revisions/v2.7.3-dev.107' if batch10 else ROOT/'porting/revisions/v2.7.3-dev.106' if batch9 else fragment_recipe
                trace_short=json.loads((trace_recipe/'shorts-trace.json').read_text())
                path_name=trace_short['source']
            if batch9 and name=='SelectionD4':
                header_doc=json.loads((ROOT/'porting/revisions/v2.7.3-dev.106/header-ownership.json').read_text())
                path_name=header_doc['source']['path']
            if batch10 and name in catalog_doc['sources']:path_name=catalog_doc['sources'][name]['path']
            ui_expected.add(path_name)
            fragments[path_name]={t.rsplit('$',1)[1][:-1] for t in fragment['definitions']
                                  if t.split('/')[-1].startswith(name+'$') and not t.rsplit('$',1)[1][:-1].isdigit()}
            if batch8 and filename=='shorts-adapters':fragments[path_name]|={'Card','OrderRow','ShortsBrowser'}
            if batch9 and name=='SelectionD4':fragments[path_name]|={'SelectionD4','Header'}
            if batch10 and name in catalog_doc['sources']:fragments[path_name].add(name)
new_names={'CatalogLogic275.java','ShortsLogic275.java'}
new_helpers={}
if contract['source_owner'] in (BATCH3,BATCH4,BATCH5,BATCH6):
    recipe=ROOT/'porting/revisions'/('v'+BATCH3)
    for name,callables in [('catalog',{'fold','match','normalize','outside','tailPadding','currentGroup','changed'}),
                           ('shorts',{'thumbnail','nextAnchor'})]:
        path_name=json.loads((recipe/(name+'-logic.json')).read_text())['source']['path']
        ui_expected.add(path_name);new_helpers[path_name]=callables
batch4_names={'CatalogOrder276.java','ShortsFlow276.java','ShortsBrowser.java'}
if contract['source_owner'] in (BATCH4,BATCH5,BATCH6):
    recipe=ROOT/'porting/revisions'/('v'+BATCH4)
    for filename,callables in [('catalog-order',{'validateOrder','normal'}),
                               ('shorts-flow',{'append','savedRank','containsPreferenceKey','moveShortPreview','resetShortPreview'})]:
        path_name=json.loads((recipe/(filename+'.json')).read_text())['source']['path']
        ui_expected.add(path_name);new_helpers[path_name]=callables
batch5_names={'SelectionSurface263.java','ShortsViewLogic277.java'}
if contract['source_owner'] in (BATCH5,BATCH6):
    recipe=ROOT/'porting/revisions'/('v'+BATCH5)
    path_name=json.loads((recipe/'shorts-view-logic.json').read_text())['source']['path']
    ui_expected.add(path_name);new_helpers[path_name]={'active','cooldown','dp','color','tint'}
    surface=json.loads((recipe/'selection-surface-ownership.json').read_text())['sources']['SelectionSurface263']['source']['path']
    if batch10:
        surface_doc=json.loads((ROOT/'porting/revisions/v2.7.3-dev.107/surface-ownership.json').read_text())
        surface=surface_doc['source']['path']
    ui_expected.add(surface)
batch6_names={'ShortsList278.java','SelectionD4.java'}
if contract['source_owner']==BATCH6:
    recipe6=ROOT/'porting/revisions'/('v'+BATCH6)
    path_name=json.loads((recipe6/'shorts-list.json').read_text())['source']['path']
    ui_expected.add(path_name);new_helpers[path_name]={'appended','filters','storedOrder','sortNames','round','text','showCounts','bindThumbnail','bindOrderRow'}
if successor:
    recipe7=ROOT/'porting/revisions/v2.7.3-dev.103'
    new_sources={}
    if batch10:new_sources[surface]=surface_doc['source']['sha256']
    for file,names in [('list-layout',{'find','item','row','clearHover','ids','breakdown','detach','hideIme','place','section','cardHeightSpec'}),
                       ('modern-logic',{'find','prefs','hasTitle','removeMovedMenuRows','isRefreshing','setRefreshing','log'})]:
        row=json.loads((recipe7/(file+'.json')).read_text())['source']
        ui_expected.add(row['path']);new_helpers[row['path']]=names;new_sources[row['path']]=row['sha256']
    glyph=json.loads((recipe7/'modern-glyph.json').read_text())['sources']['ModernShorts']
    selection=header_doc['source'] if batch9 else json.loads((fragment_recipe/'data-fragments.json').read_text())['sources']['SelectionD4']
    ui_expected.add(glyph['path']);new_sources[glyph['path']]=glyph['sha256']
    new_sources[selection['path']]=selection['sha256']
    if glass_fix:
        glass=json.loads((ROOT/'porting/revisions/v2.7.3-dev.104/glass-owner.json').read_text())['source']
        ui_expected.add(glass['path']);new_sources[glass['path']]=glass['sha256']
if batch8:
    recipe8=ROOT/'porting/revisions/v2.7.3-dev.105'
    playlist=json.loads((recipe8/'data-fragments.json').read_text())['sources']['PlaylistCatalogD2']
    if batch10:
        playlist=catalog_doc['sources']['PlaylistCatalogD2']
        catalog=catalog_doc['sources']['CatalogReorder98']
        new_sources[catalog['path']]=catalog['sha256']
    new_sources[playlist['path']]=playlist['sha256']
    current_card={'path':trace_short['source'],'sha256':trace_short['sha256']}
    lifecycle=json.loads((recipe8/'modern-lifecycle.json').read_text())['source']
    for row in (current_card,lifecycle):
        ui_expected.add(row['path']);new_sources[row['path']]=row['sha256']
    for filename,names in [('selection-logic',{'on','head','local','catalogChecked','nativeEnabled','unmark','replace','restore','update','catalogSelection','mode','updateSelection'}),('modern-menu',{'addMenuRow'})]:
        row=json.loads((recipe8/(filename+'.json')).read_text())['source']
        ui_expected.add(row['path']);new_helpers[row['path']]=names;new_sources[row['path']]=row['sha256']
if batch9:
    recipe9=ROOT/'porting/revisions/v2.7.3-dev.106'
    for file,names in [('catalog-data',{'commitCatalog','reorder','index'}),('shorts-metadata',{'date','response'})]:
        source=json.loads((recipe9/(file+'.json')).read_text())['source']
        ui_expected.add(source['path']);new_helpers[source['path']]=names;new_sources[source['path']]=source['sha256']
    retry=json.loads((recipe9/'modern-source-identity.json').read_text())['source']
    ui_expected.add(retry['path']);new_sources[retry['path']]=retry['sha256']
if batch12:
    recipe12=ROOT/'porting/revisions/v2.7.3-dev.109'
    modern_doc=json.loads((recipe12/'modern-complete.json').read_text())
    modern_trace=json.loads((recipe12/'modern-complete-trace.json').read_text())
    modern_path=modern_trace['source'];ui_expected.add(modern_path);new_sources[modern_path]=modern_trace['sha256']
elif batch11:
    recipe11=ROOT/'porting/revisions/v2.7.3-dev.108'
    modern_doc=json.loads((recipe11/'modern-projection.json').read_text())
    modern_trace=json.loads((recipe11/'modern-projection-trace.json').read_text())
    modern_path=modern_trace['source'];ui_expected.add(modern_path);new_sources[modern_path]=modern_trace['sha256']
if integrated:ui_expected.add(playback_source)
with tempfile.TemporaryDirectory() as temp:
    bqrs=Path(temp)/'proof.bqrs';rows=Path(temp)/'proof.csv'
    # Use the same official CodeQL bundle and already installed library packs
    # as the normal analysis; no separate scanner or new runtime dependency.
    subprocess.run([path,'query','run','--database',java[0],'--output',bqrs,query],check=True,cwd=ROOT)
    subprocess.run([path,'bqrs','decode','--format=csv','--output',rows,bqrs],check=True)
    with rows.open(newline='') as f:
        results=[row for row in list(csv.reader(f))[1:] if row]
        need(all(len(row)==3 for row in results),'invalid actual extraction proof shape')
        values={row[0] for row in results}
        if contract['source_owner'] not in (PHASE4,BATCH2,BATCH3,BATCH4,BATCH5,BATCH6):
            values={v for v in values if Path(v).name not in extra_names}
        if contract['source_owner'] not in (BATCH2,BATCH3,BATCH4,BATCH5,BATCH6):
            values={v for v in values if Path(v).name not in batch2_names}
        if contract['source_owner'] not in (BATCH3,BATCH4,BATCH5,BATCH6):
            values={v for v in values if Path(v).name not in new_names}
        if contract['source_owner'] not in (BATCH4,BATCH5,BATCH6):
            values={v for v in values if Path(v).name not in batch4_names}
        if contract['source_owner'] not in (BATCH5,BATCH6):
            values={v for v in values if Path(v).name not in batch5_names}
        if contract['source_owner']!=BATCH6:
            values={v for v in values if Path(v).name not in batch6_names}
        if not batch12:
            values={v for v in values if '/v2.7.3-dev.109/trace-java/' not in v}
        if not batch11:
            values={v for v in values if '/batch11-catalog/' not in v and '/v2.7.3-dev.108/trace-java/' not in v}
        if not batch10:
            values={v for v in values if not ('/batch10/' in v or '/batch10-catalog/' in v or '/v2.7.3-dev.107/trace-java/' in v)}
        if not batch9:
            values={v for v in values if not ("/batch9-header/" in v or "/v2.7.3-dev.106/trace-java/" in v or v.endswith(('/CatalogData281.java','/ShortsMetadata281.java','extensions/extension/src/main/java/e/e/a/ModernShorts.java')))}
        if not batch8:
            values={v for v in values if not ("/batch8/" in v or "/batch8-cards/" in v or "/v2.7.3-dev.105/trace-java/" in v or v.endswith(('/SelectionLogic280.java','/ModernShortsMenu280.java')))}
        if not glass_fix:
            values={v for v in values if not v.endswith('/RelatedTabGlass280.java')}
    if contract['source_owner']==OWNER:
        values={v for v in values if v.endswith(('/ShortsCard274.java','/ShortsPostedTime272.kt'))}
        need(values==expected,'actual Kotlin/Java extraction or historical-owner drift: '+str(sorted(values)))
    else:
        # Some genuinely historical revisions predate the named callable.
        # Accept only those explicit audit paths, never current superseded
        # v2.7.1 variants; all authoritative current callables are mandatory.
        need(values-older==expected|ui_expected,'current source/extraction owner drift: '+str(sorted(values)))
        if leaf_path is not None:
            need({row[1] for row in results if row[0]==leaf_path}==
                 {'randomRank','commentCount','folderMiddle','canMoveInto','wraps'},
                 'current leaf callable inventory drift')
            print('PASS CodeQL actual Java runtime five leaf callables and 3 current UI/data sources',flush=True)
        if fragments:
            for path_name,names in fragments.items():
                need({row[2] for row in results if row[0]==path_name and row[1] not in {'onScroll','onScrollStateChanged','onClick','onTextChanged','onEditorAction','onItemSelected','onNothingSelected'}}==names,
                     'current nested data fragment extraction drift '+path_name)
            print('PASS CodeQL actual Bookmark/comment UI sources and',sum(map(len,fragments.values())),'nested data callables',flush=True)
        for path_name,names in new_helpers.items():
            need({row[1] for row in results if row[0]==path_name}==names,'current successor leaf extraction drift '+path_name)
        if new_helpers:
            glyph_path='porting/source-ownership/java/'+('batch5' if contract['source_owner'] in (BATCH5,BATCH6) else 'batch3')+'/e/e/a/CommentSearchUi268.java'
            need(any(row==[glyph_path,'draw','Glyph'] for row in results),'actual current Glyph Java extraction missing')
            print('PASS CodeQL actual Catalog/Shorts successor leaf callables',sum(map(len,new_helpers.values())),flush=True)
        if contract['source_owner'] in (BATCH4,BATCH5,BATCH6):
            browser=current_card['path'] if batch8 else 'porting/source-ownership/fragments/'+('batch5' if contract['source_owner'] in (BATCH5,BATCH6) else 'batch4')+'/java/e/e/a/ShortsBrowser.java'
            need({row[1] for row in results if row[0]==browser and row[1] in {'onScroll','onScrollStateChanged'}}==
                 {'onScroll','onScrollStateChanged'},'actual scroll callback source extraction drift')
            print('PASS CodeQL actual new nested adapter constructors/scroll callback and seven Java flow/order methods',flush=True)
            from verify_captured_callbacks import verify
            verify(ROOT,path,java[0],ROOT/'porting/revisions'/('v'+BATCH4)/'shorts-callbacks.json')
        if contract['source_owner'] in (BATCH5,BATCH6):
            need({r[1] for r in results if r[0]==glyph_path and r[2]=='State'}=={'open','close','onViewDetachedFromWindow'},'current Java State callable proof')
            if batch10:
                # The real surface has instance field initializers too.
                # Do not treat those extractor-generated Callable entities
                # as distinct declared DEX methods: prove every named real
                # method and its constructor, exactly as for SelectionD4.
                expected_names={k.split('(',1)[0] for k in surface_doc['methods']} - {'<init>'}
                actual_names={r[1] for r in results if r[0]==surface and r[2]=='SelectionSurface263'}
                need(len(expected_names)==21 and expected_names<=actual_names and actual_names-expected_names in ({'SelectionSurface263'},{'<init>'}) and not any(r[0]==surface and r[2]!='SelectionSurface263' for r in results),'current complete surface 22 declared callable extraction: seen '+str(sorted(actual_names))+' missing '+str(sorted(expected_names-actual_names)))
                print('PASS actual complete current SelectionSurface 22 Java callables, superseded composite not extracted',flush=True)
                for n,row in catalog_doc['sources'].items():
                    methods={sig.split('(',1)[0] for sig in row['selected']} - {'<clinit>','<init>'}
                    actual={r[1] for r in results if r[0]==row['path'] and r[2]==n}
                    if batch11:
                        need(methods<=actual and actual-methods in ({n},{'<init>'}),'current complete catalog declared constructors/methods '+n+' extra '+str(sorted(actual-methods))+' missing '+str(sorted(methods-actual)))
                    else:need(actual==methods,'current partial catalog real declared methods '+n+' extra '+str(sorted(actual-methods))+' missing '+str(sorted(methods-actual)))
                print('PASS actual Catalog/Playlist '+('73 declared callables (including both constructors)' if batch11 else '57 explicitly declared selected callables')+' plus pinned static initialization and 11 predecessor nested sources',flush=True)
            else:need({r[1] for r in results if r[0]==surface}=={'source','draw','wrap'},'historical surface Java extraction')
            prefix='porting/source-ownership/fragments/'+('batch6' if contract['source_owner']==BATCH6 else 'batch5')+'/java/e/e/a/'
            for file,names in [('CatalogReorder98.java',{'onItemSelected','onNothingSelected'}),('PlaylistCatalogD2.java',{'onClick','onTextChanged','onEditorAction'})]:
                source_path=playlist['path'] if batch8 and file=='PlaylistCatalogD2.java' else prefix+file
                if batch10:source_path=catalog_doc['sources'][file.removesuffix('.java')]['path']
                need({r[1] for r in results if r[0]==source_path and r[1] in names}==names,'catalog anonymous callable extraction')
            need([browser,'draw','SearchGlyph'] in results,'current SearchGlyph extraction')
            from verify_shorts_factories import verify as verify_factories
            verify_factories(ROOT,path,java[0],ROOT/'porting/revisions'/('v'+BATCH5)/'shorts-browser-callbacks.json')
            print('PASS CodeQL actual five view leaves, State, drawable, current catalog callbacks and '+('complete surface' if batch10 else 'composite surface'),flush=True)
        if contract['source_owner']==BATCH6:
            need([(selection['path'] if successor else prefix+'SelectionD4.java'),'draw','Mark'] in results,'current Mark drawable extraction')
            need({r[1] for r in results if r[0]==(playlist['path'] if batch8 else prefix+'PlaylistCatalogD2.java') and r[2]=='Tail' and r[1] in {'update','onApplyWindowInsets'}}=={'update','onApplyWindowInsets'},'current Tail layout source extraction')
            from verify_list_factories import verify as verify_lists
            verify_lists(ROOT,path,java[0],recipe6/'list-callbacks.json')
            print('PASS CodeQL actual nine list leaves, Mark and Tail current source and 25 captured list callbacks',flush=True)
        if successor:
            need({r[1] for r in results if r[0]==glyph['path']}==
                 {'draw','scratch','getIntrinsicHeight','getIntrinsicWidth','getOpacity','setAlpha','setColorFilter'},'actual scratch-cached glyph source')
            for name,methods in [('Anchor',{'clear','position','onLayoutChange'}),('State30',{'get','set'})]:
                need({r[1] for r in results if r[0]==selection['path'] and r[2]==name and r[1] in methods}==methods,'actual Selection '+name+' callable extraction')
            if glass_fix:
                need({r[1] for r in results if r[0]==glass['path']}=={'visible'},'actual related-list glass owner callable')
            if batch8:
                need({r[1] for r in results if r[0]==playlist['path'] and r[2]=='Tools' and r[1] in {'onMeasure','onLayout'}}=={'onMeasure','onLayout'},'actual Tools layout')
                need({r[1] for r in results if r[0]==lifecycle['path']}=={'onActivityCreated','onActivityStarted','onActivityResumed','onActivityPaused','onActivityStopped','onActivitySaveInstanceState','onActivityDestroyed'},'actual current lifecycle')
                expected_short={'date','firstIndex277','merge','prefs','label','applyOrder','sort'}
                if batch10:expected_short|={'attach','render','showOrder','dp','sortNames','text','round','showCounts','bindThumbnail'}
                need({r[1] for r in results if r[0]==current_card['path'] and r[2]=='ShortsBrowser'}==expected_short,'actual selected Shorts methods '+str(sorted({r[1] for r in results if r[0]==current_card['path'] and r[2]=='ShortsBrowser'})))
                cards_actual={(r[2],r[1]) for r in results if r[0]==current_card['path'] and r[1] in {'bind','onMeasure'}}
                need(cards_actual=={('Card','bind'),('Card','onMeasure'),('OrderRow','bind')},'actual Shorts Card/OrderRow '+str(sorted(cards_actual)))
                print('PASS combined source current three Card/OrderRow actual methods and earlier four adapter definitions',flush=True)
                from verify_shorts_current_ui import verify as verify_current_ui
                verify_current_ui(ROOT,path,java[0],(ROOT/'porting/revisions/v2.7.3-dev.107' if batch10 else recipe9 if batch9 else recipe8)/'shorts-trace.json')
                print('PASS actual Tools, lifecycle, Card/OrderRow, '+('sixteen declared current Shorts outer callables' if batch10 else 'seven selected outer methods')+' and thirteen successor leaves',flush=True)
                if batch9:
                    expected_names={sig.split('(')[0] for sig in header_doc['outer_methods']} - {'<init>'}
                    seen={r[1] for r in results if r[0]==selection['path'] and r[2]=='SelectionD4'}
                    need(expected_names<=seen and seen-expected_names in ({'SelectionD4'},{'<init>'}), 'actual complete SelectionD4 36 methods '+str(sorted(seen)))
                    expected_header={'cmd','lambda$0','lambda$1','onDetachedFromWindow','onVisibilityChanged','replace','restore','update'}
                    seen_header={r[1] for r in results if r[0]==selection['path'] and r[2]=='Header'}
                    need(expected_header<=seen_header and seen_header-expected_header in ({'Header'},{'<init>'}), 'actual complete Header 9 methods '+str(sorted(seen_header)))
                    need({r[1] for r in results if r[0]==retry['path']}=={'retryHome'},'actual historical source retryHome selection')
                    print('PASS actual complete SelectionD4 36/Header 9 callables, prior nested sources, retryHome and five new catalog/metadata leaves',flush=True)
            if batch12:
                expected_aliases={r['alias'] for r in modern_trace['aliases']}
                seen={r[1] for r in results if r[0]==modern_path and r[2]=='ModernShorts'}
                need(seen==expected_aliases,'complete actual ModernShorts declared trace aliases '+str(sorted(seen)))
                from verify_modern_complete_trace import verify as verify_modern_complete_trace
                verify_modern_complete_trace(ROOT,path,java[0],recipe12/'modern-complete-trace.json',recipe12/'modern-complete.json')
                print('PASS current ModernShorts 108/108 method source provenance, 35 natural source lambdas, zero retained uncovered methods',flush=True)
                if phase5:
                    p5=ROOT/'porting/revisions/v2.7.3-dev.110'
                    from verify_phase5_playback_trace import verify as verify_playback_trace
                    from verify_video_details_trace import verify as verify_details_trace
                    from verify_comment_phase5_trace import verify as verify_comment_trace
                    if phase5_next:
                        nextp=ROOT/'porting/revisions/v2.7.3-dev.111'
                        from verify_phase5_ui_current_trace import verify as verify_ui_current
                        from verify_comment_phase5_current_trace import verify as verify_comment_current
                        from verify_video_details_next_trace import verify as verify_details_next
                        ui=json.loads((nextp/'phase5-ui-ownership.json').read_text())
                        replacements={('porting/source-ownership/fragments/phase5-batch1-data/java/e/e/a/'+Path(r['path']).name):r for g in ui['groups'] for r in g['sources'] if Path(r['path']).name in {'QueueSession265.java','PlaybackPresentation.java'}}
                        need(len(replacements)==2,'exact approved queue and presentation extracted source succession')
                        if phase5_third:
                            third=ROOT/'porting/revisions/v2.7.3-dev.112'
                            current=json.loads((third/'playback-current.json').read_text())
                            replacements.update({('porting/source-ownership/fragments/phase5-batch1-data/java/e/e/a/'+Path(r['path']).name):r for r in current['sources'] if Path(r['path']).name in {'PlaybackTransfer221.java','PopupReturn244.java'}})
                            need(len(replacements)==4,'exact approved current playback state extracted source succession')
                        if phase5_fourth:
                            fourth=ROOT/'porting/revisions/v2.7.3-dev.114'
                            rr=json.loads((fourth/'playback-residual.json').read_text())
                            from zipfile import ZipFile
                            with ZipFile(java[0]/'src.zip') as z:
                                for g in rr['groups']:
                                    for r in g['sources']:
                                        if r['path']!=r['prior_path']:need(not any(n==r['prior_path'] or n.endswith('/'+r['prior_path']) for n in z.namelist()),'superseded duplicate playback source '+r['prior_path'])
                            replacements.update({('porting/source-ownership/fragments/phase5-batch1-data/java/e/e/a/'+Path(r['path']).name):r for g in rr['groups'] for r in g['sources'] if Path(r['path']).name in {'PopupReturn244.java','PlaybackPresentation.java'}})
                        if phase5_fifth:
                            fifth=ROOT/'porting/revisions/v2.7.3-dev.115'
                            new=json.loads((fifth/'mini-next-ownership.json').read_text())
                            with ZipFile(java[0]/'src.zip') as z:
                                for group in new['groups']:
                                    for r in group['sources']:
                                        oldpath=r['prior_path']
                                        need(not any(n==oldpath or n.endswith('/'+oldpath) for n in z.namelist()),'superseded duplicate current source '+oldpath)
                            replacements['porting/source-ownership/fragments/phase5-batch1-data/java/e/e/a/PlaybackPresentation.java']=next(g['sources'][0] for g in new['groups'] if g['id']=='presentation')
                            extra=json.loads((fifth/'insets-dialogs.json').read_text())
                            replacements['porting/revisions/v2.0.0-dev.1/java/e/e/a/NormalVideoInsets.java']=extra['sources'][0]
                            inline=json.loads((fifth/'inline-ownership.json').read_text())
                            if phase5_sixth:
                                sixth=ROOT/'porting/revisions/v2.7.3-dev.116'
                                if phase5_seventh:
                                    seventh=ROOT/'porting/revisions/v2.7.3-dev.117'
                                    if phase5_eighth:
                                        eighth=ROOT/'porting/revisions'/('v2.7.3-dev.119' if phase5_ninth else 'v2.7.3-dev.118')
                                        active=json.loads((eighth/'inline-final-ownership.json').read_text())
                                        replacements[inline['prior_source']['path']]=active['source']
                                        from verify_inline_final_trace import verify as verify_inline_current
                                        verify_inline_current(ROOT,path,java[0],eighth/'inline-final-ownership.json')
                                        updated=json.loads((eighth/'playback-remaining-ownership.json').read_text())
                                        for g in updated['groups']:
                                            for r in g['sources']:
                                                if Path(r['path']).stem in {'PlaybackTransfer221','PopupReturn244','PlaybackPresentation'}:
                                                    replacements['porting/source-ownership/fragments/phase5-batch1-data/java/e/e/a/'+Path(r['path']).name]=r
                                        with ZipFile(java[0]/'src.zip') as z:
                                            obsolete=[r['prior_path'] for g in updated['groups'] for r in g['sources'] if r['path']!=r['prior_path']]+[json.loads((eighth/('dialogs-complete-ownership.json' if phase5_ninth else 'dialogs-final-ownership.json')).read_text())['prior_source']['path']]
                                            for oldpath in obsolete:need(not any(n==oldpath or n.endswith('/'+oldpath) for n in z.namelist()),'superseded current source not extracted twice '+oldpath)
                                    else:
                                        active=json.loads((seventh/'inline-more-ownership.json').read_text())
                                        replacements[inline['prior_source']['path']]=active['source']
                                        from verify_inline_more_trace import verify as verify_inline_current
                                        verify_inline_current(ROOT,path,java[0],seventh/'inline-more-ownership.json')
                                        states=json.loads((seventh/'state-next-ownership.json').read_text())
                                        for r in states['sources']:
                                            if Path(r['path']).stem in {'PlaybackTransfer221','PopupReturn244'}:replacements['porting/source-ownership/fragments/phase5-batch1-data/java/e/e/a/'+Path(r['path']).name]=r
                                        with ZipFile(java[0]/'src.zip') as z:
                                            obsolete=[r['prior_path'] for r in states['sources']]+[json.loads((seventh/'dialogs-more-ownership.json').read_text())['prior_source']['path']]
                                            for oldpath in obsolete:need(not any(n==oldpath or n.endswith('/'+oldpath) for n in z.namelist()),'superseded current source not extracted twice '+oldpath)
                                else:
                                    active=json.loads((sixth/'inline-next-ownership.json').read_text())
                                    replacements[inline['prior_source']['path']]=active['source']
                                    from verify_inline_next_trace import verify as verify_inline_current
                                    verify_inline_current(ROOT,path,java[0],sixth/'inline-next-ownership.json')
                                with ZipFile(java[0]/'src.zip') as z:
                                    successor=json.loads((sixth/'mini-complete-ownership.json').read_text())
                                    obsolete=[r['prior_path'] for r in successor['sources']]+[extra['sources'][1]['path']]
                                    for oldpath in obsolete:need(not any(n==oldpath or n.endswith('/'+oldpath) for n in z.namelist()),'superseded source not extracted twice '+oldpath)
                            else:
                                replacements[inline['prior_source']['path']]=inline['sources'][0]
                                from verify_inline_trace import verify as verify_inline_current
                                verify_inline_current(ROOT,path,java[0],fifth/'inline-ownership.json')
                            from verify_insets_dialogs_trace import verify as verify_insets_dialogs_current
                            verify_insets_dialogs_current(ROOT,path,java[0],eighth/('dialogs-complete-trace.json' if phase5_ninth else 'dialogs-final-trace.json') if phase5_eighth else seventh/'dialogs-more-trace.json' if phase5_seventh else sixth/'dialogs-next-trace.json' if phase5_sixth else fifth/'insets-dialogs-trace.json')
                        verify_playback_trace(ROOT,path,java[0],p5/'playback-ownership.json',replacements)
                        verify_ui_current(ROOT,path,java[0],eighth/'ui-trace-successor.json' if phase5_eighth else seventh/'ui-trace-successor.json' if phase5_seventh else sixth/'ui-trace-successor.json' if phase5_sixth else fifth/'ui-trace-successor.json' if phase5_fifth else fourth/'ui-trace-successor.json' if phase5_fourth else nextp/'phase5-ui-ownership.json')
                        verify_comment_current(ROOT,path,java[0],nextp/'comment-current.json')
                        if phase5_third:
                            from verify_playback_current_trace import verify as verify_state_current
                            from verify_mini_background_trace import verify as verify_mini_background
                            from verify_video_details_complete_trace import verify as verify_details_complete
                            verify_state_current(ROOT,path,java[0],eighth/'state-trace-successor.json' if phase5_eighth else seventh/'state-trace-successor.json' if phase5_seventh else fourth/'state-trace-successor.json' if phase5_fourth else third/'playback-current.json')
                            verify_mini_background(ROOT,path,java[0],sixth/'mini-trace-successor.json' if phase5_sixth else fifth/'mini-trace-successor.json' if phase5_fifth else fourth/'mini-trace-successor.json' if phase5_fourth else third/'mini-background-ownership.json')
                            verify_details_complete(ROOT,path,java[0],third/'video-details-complete.json')
                            if phase5_ninth:
                                scope=json.loads((eighth/'phase5-scope.json').read_text());print('PASS actual Phase5 ninth source proof',scope['summary'],scope['priority_method_counts'],flush=True)
                            else:print('PASS actual Phase5 eighth source proof; 206 complete types, 1498 selected methods; 8 focused types remain' if phase5_eighth else 'PASS actual Phase5 seventh source proof; 202 complete types, 1422 selected methods; 12 focused types remain' if phase5_seventh else 'PASS actual Phase5 sixth source proof; 200 complete types, 1315 selected methods; 14 focused types remain' if phase5_sixth else 'PASS actual Phase5 fifth source proof; 193 complete types, 1038 selected methods; 21 focused types remain' if phase5_fifth else 'PASS actual Phase5 fourth source proof; 180 complete types, 927 selected methods; 34 focused types remain' if phase5_fourth else 'PASS actual Phase5 third source proof; 161 complete types, 785 selected methods; 53 focused types remain',flush=True)
                        else:
                            verify_details_next(ROOT,path,java[0],nextp/'video-details-next.json')
                            print('PASS actual Phase5 successor source proof; 105 complete types, 527 selected methods; 109 focused types remain',flush=True)
                    else:
                        verify_playback_trace(ROOT,path,java[0],p5/'playback-ownership.json')
                        verify_details_trace(ROOT,path,java[0],p5/'video-details.json')
                        verify_comment_trace(ROOT,path,java[0],p5/'comment-ownership.json')
                        print('PASS actual Phase5 current source proof; 67 complete types, 268 selected methods; 147 focused types remain',flush=True)

            elif batch11:
                names={sig.split('(',1)[0] for sig in modern_doc['methods'] if not sig.startswith(('lambda$','<'))}
                aliases={r['name']:r['alias'] for r in modern_trace['aliases']}
                need(set(aliases)=={'addMenu','cookie'} and set(aliases)<=names,'exact trace alias method set')
                names={aliases.get(n,n) for n in names}
                seen={r[1] for r in results if r[0]==modern_path and r[2]=='ModernShorts'}
                need(names<=seen and seen-names in ({'ModernShorts'},{'<init>'}),'actual selected ModernShorts declared callables '+str(sorted(seen)))
                from verify_modern_projection_trace import verify as verify_modern_trace
                verify_modern_trace(ROOT,path,java[0],recipe11/'modern-projection-trace.json',recipe11/'modern-projection.json')
                print('PASS current ModernShorts 84/108 source provenance including newly selected actual method declarations and typed lambdas; 24 retained',flush=True)
            from zipfile import ZipFile
            with ZipFile(java[0]/'src.zip') as z:
                for source_name,source_hash in new_sources.items():
                    raw=(ROOT/source_name).read_bytes()
                    need(hashlib.sha256(raw).hexdigest()==source_hash,'current source SHA '+source_name)
                    members=[n for n in z.namelist() if n==source_name or n.endswith('/'+source_name)]
                    need(len(members)==1 and z.read(members[0])==raw,'actual source archive bytes '+source_name)
            print('PASS actual 18 list/Shorts runtime leaf callables, Anchor/State30 and scratch-cached glyph source archive',flush=True)
            if glass_fix:print('PASS actual related-list glass selector callable and manifest-pinned source archive',flush=True)
        if integrated:
            from zipfile import ZipFile
            owner=json.loads((ROOT/('porting/revisions/v2.7.3-dev.113/scope.json' if cross_tab else 'porting/revisions/v2.7.3-dev.102/integration-ownership.json')).read_text())
            raw=(ROOT/playback_source).read_bytes()
            need(hashlib.sha256(raw).hexdigest()==owner['source_sha256'],'playback source owner SHA')
            with ZipFile(java[0]/'src.zip') as z:
                members=[n for n in z.namelist() if n==playback_source or n.endswith('/'+playback_source)]
                need(len(members)==1 and z.read(members[0])==raw,'actual playback source extraction bytes')
            names={'PlaybackTabReturn':{'started','destroyed','matches','install','isPassive'},
                   'Card':{'run','onClick','refreshArtwork','displayedThumbnail','cachedThumbnail','blurredCrop','boxBlur'}}
            if cross_tab:names['PlaybackTabReturn'].update({'protectsOther','explicitOther'})
            need({(r[2],r[1]) for r in results if r[0]==playback_source}=={(k,n) for k,v in names.items() for n in v},
                 'actual playback Java callable extraction')
            print('PASS actual playback owner and Card source archive and '+str(sum(map(len,names.values())))+' callables',flush=True)
        print('PASS CodeQL actual current Java UI/CommentSearch callables; earlier audit paths',len(values&older),flush=True)
    print('PASS CodeQL actual parse callables extracted from both authoritative current sources',flush=True)
