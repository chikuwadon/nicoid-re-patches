"""Count actual declared DEX types/methods, not Java-file lines or APK language."""
import json,importlib.util,hashlib,collections
from pathlib import Path
H=Path(__file__).resolve().parent;REV=H.parent
spec=importlib.util.spec_from_file_location('actual_dex_inventory',REV/'v2.7.3-dev.110/phase5_scope.py')
base=importlib.util.module_from_spec(spec);spec.loader.exec_module(base)
need=base.need

def coverage(candidate, parent, scope):
    rows,members,categories=base.census(candidate); prior,_,_=base.census(parent)
    def counts(types):
        return {'types':len(types),'methods':sum(rows[t]['methods'] for t in types),'fields':sum(rows[t]['fields'] for t in types)}
    full=set(scope['prior_complete_source_types'])|set(scope['phase5_complete_types']);focus=set(scope['priority_types']);partial=set(scope['phase5_partial_types']);named={t for t,r in rows.items() if r['category']=='named-app-provisional'}
    broad=named-(focus|full);remaining=focus-full
    need(full<=named and focus<=named and partial<=remaining,'exact complete/partial provenance classification')
    need(len(broad)==scope['summary']['broader_unclassified_app_pool'],'unclassified broader app pool')
    added=set(rows)-set(prior);removed=set(prior)-set(rows)
    migration={f'Le/e/a/{n};' for n in ('CatalogData281','CatalogLogic275','CatalogOrder276','ListLayout279','ModernShortsLogic279','ModernShortsMenu280','RuntimeLogic274','SelectionLogic280','ShortsFlow276','ShortsList278','ShortsLogic275','ShortsMetadata281','ShortsViewLogic277','ShortsPostedTime272Kt')}
    feature={'Le/e/a/PlaybackTabReturn;','Le/e/a/PlaybackTabReturn$Card;','Le/e/a/RelatedTabGlass280;'}
    need(added==migration|feature and not removed,'actual post-parent added type inventory')
    selected=sum(map(len,scope['phase5_partial_selected_methods'].values()))
    unproven=sum(rows[t]['methods'] for t in remaining)-selected
    need(unproven==scope['priority_method_counts']['unproven_remaining'] and counts(focus)['methods']==scope['priority_method_counts']['total']+2,'actual partial and residual method count with approved dev113 two added methods')
    by_family=collections.defaultdict(set)
    for t in broad:by_family[base.key(t)].add(t)
    return {'top_level':counts(set(rows)), 'top_level_categories':{c:counts({t for t,r in rows.items() if r['category']==c}) for c in sorted(categories)},
            'complete_type_provenance':counts(full),'partial_type_provenance':{**counts(partial),'selected_methods':selected},
            'priority':{**counts(focus),'normalized_original_methods':scope['priority_method_counts']['total'],'approved_dev113_extra_methods':2,'complete_types':len(focus&full),'unproven_methods':unproven,'remaining_types':sorted(remaining)},
            'broader_named_app_unclassified':counts(broad),'larger_unclassified_families':{f:counts(ts) for f,ts in sorted(by_family.items(),key=lambda p:(-len(p[1]),p[0]))[:25]},
            'public_parent_difference':{'migration_new_emitted_types':counts(migration),'java_runtime_helper_types':13,'kotlin_runtime_types':1,'feature_fix_new_types':counts(feature),'migration_descriptors':sorted(migration),'fix_descriptors':sorted(feature),'removed_types':0,'prior_exact_runtime_bridges':71,
            'note':'New emitted migration types and retained source-provenance types overlap. Counts do not identify all historical Java/Kotlin-compiled types or all modified historical runtime types. Phase5 source proofs are not runtime donors.'},
            'nested_cast':scope['nested_cast_layer'],'limitations':'Provisional app namespace classification, not proven Smali/Java/Kotlin language partition. Native partial method-delta definitions are not whole-stock class owners. Actual patched APK includes retained stock, SDK copies and pruning. No APK language percentage is asserted.'}

def verify(candidate,parent,scope):
    result=coverage(candidate,parent,scope);lock=json.loads((H/'coverage-audit.json').read_text());need(result==lock,'exact independent declared-source coverage census');print('PASS exact declared source provenance coverage, new emitted owner scope, separate broader/native/SDK boundaries',flush=True)
