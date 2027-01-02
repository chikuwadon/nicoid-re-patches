# アプリ独自実装のソース所有権

フェーズ1は CommentSearch268 一族の既存 Java 正本を移管する。機能、ABI、Morphe
互換性、依存関係、版番号、公開済み資産は変更しない。過去の revision のソースと
ロックは履歴再現用として残すが、現行 canonical ビルドのプログラム入力には使用しない。

- [現行の型宣言](../canonical/2.7.1/ownership.json): 完全型名、DEX領域、公開親と最終定義の
  SHA-256、ABI宣言、既存登録、外部フック、正本、compile-only ABI、検証入口
- [現行 Java 正本](java/e/e/a/CommentSearch268.java): 稼働済みロジックをバイト単位で移管
- [所有権検査](owner.py): 同一 canonical manifest をビルドと実ソース CodeQL trace が選択。
  累積作業ビューにある履歴ソースを照合後除外し、指定した Java のみを従来の ECJ/D8
  経路へ渡す。未宣言の型、ABIドリフト、重複 donor、stub 混入、競合 overlay は失敗とする。
- [否定テスト](test_owner.py): 現行 canonical verify の追加ゲート。既存 DEX、Patcher、
  コメント検索回帰はそのまま残す。

正式版と同じバージョンの一時出力を従来 canonical ビルドと SHA-256/全バイトで照合する。
このフェーズでは実装を翻訳せず、歴史的な固定入力、既存公開ロック、app-side Kotlin
runtime、SDK、資材登録を変更しない。依存ライブラリや Kotlin への移行は別フェーズとし、
実 DEX の参照閉包、Android 8以降のABI、独立再構築および実機回帰を確認するまで完了扱いにしない。

## フェーズ2 / 混合 Java・Kotlin

v2.7.3-dev.1 は正式 v2.7.2 を親とし、実機承認済みインポート修正と既存 Java
正本を維持する。Shorts の日時解析を Kotlin 1型へ独立させ、既存 Java の静的 ABI と
その他のメソッド・3 nested 型は保持する。
[現行混合ソースの所有境界・固定入力・検証入口](../revisions/v2.7.3-dev.1/README.md)
および [型宣言](../revisions/v2.7.3-dev.1/ownership.json) を参照。

コンパイラ/stdlib と ABI はホスト・compile-only のみに限定する。実親の定数値を
照合してから対象の ConstantValue を投影し、既定の履歴ビルド挙動は変更しない。
新ソースの実D8、両登録表、独立再構築、全回帰試験、CodeQL の実ソース抽出を
確認するまで完了扱いにしない。端末実測は別に記録する。

## フェーズ3 / 既存UIのJava正本統合

[v2.7.3-dev.2 の宣言・検証入口](../revisions/v2.7.3-dev.2/README.md)。
既存の最新 Java 5ファミリー（16実DEX型）を選択し、`java_families.py` で入力/実生成/親/最終定義を照合する。現行正本以外の競合 donor は拒否。過去の再現用 Java は残すが、現行の重複トレースは置換する。以前の独立したセキュリティ監査の抽出は維持する。今回の型は生成結果が同一であるため親DEX内の定義をそのまま保持し、将来変更には明示の置換型宣言が必要。動作・配色・モーション・ガラス・新規機能は変更しない。

## フェーズ4 / 既存実装の段階移管（第1バッチ）

[v2.7.3-dev.3](../revisions/v2.7.3-dev.3/README.md) は実機承認済みdev.2を基準とする。NG共通UIおよびシリーズの最新Java正本3ファイル（61実型）は過去Javaへ実後段の修正を厳密反映し、親・生成・最終の全定義が完全一致するまで所有権を認めない。5独立のShorts/選択・カタログ計算は新Java正本へ移管し、既存SmaliのABI橋のみを維持。全旧method pin、限定差分、両登録、実DEX比較、独立行動試験、実CodeQL抽出を必須とする。大量の依存・未移管typeを無断再コンパイルしない。今回の対象外は別段階で実装と端末回帰を行う。

## Phase 4 batch 2 — composite sources and real nested data fragments

A schema-3 Java family can retain an exact historical Smali patch only when
its source, pre-patch generated definition, patch file, post-patch text and
canonicalized final definition are pinned. The generated patch cannot
touch another owner. Register-only normalization also requires its pinned
independent semantic proof (all local conditional paths and suffix live-in
checks for the Bookmark Cell); this is not a general permission to change
registers or replace the current definition. Compilation-only supplementary
sources are separately compiled, inventory-checked and excluded from the
program. Historical motion overlays on CommentSearchUi268 Glyph/State
remain explicitly composite rather than being represented as pure Java.

The fragment contract deliberately owns only the selected nested classes,
not the enclosing classes still implemented in Smali. The enclosing
Java shells are compiled for genuine InnerClass/EnclosingClass metadata
and immediately removed before program packing, with exact inventories.
Line-table differences only and the one existing Feed synthetic constructor
flag are normalized on comparison; all other instructions, ABI and
annotations must match the accepted parent, and its final raw definition
is retained. No additional runtime registration, libraries or classes
are allowed. Future modifications require new reviewed ownership/definition
pins, not disabling the existing comparisons.

## Phase 4 batch 3 — disjoint leaf succession and nested owners

[v2.7.3-dev.5](../revisions/v2.7.3-dev.5/README.md) extends the exact nested
fragment declarations with the three Shorts data types and moves Glyph
to a Java-only owner while retaining the explicitly pinned State patch.
The current source paths replace the prior current owners rather than
introduce duplicate traces. Independently owned pure leaf stages may
share a surrounding Smali class only with disjoint method signatures,
the exact preceding whole-class hash, and verification of every
inherited/current method and final class. The compiler-only ABI for
Shorts is limited to its four declared actual parent types, checked
against the generated class references; it is never included in the
program. The current build and actual CodeQL extraction consume the
same reviewed owner contracts.

## Phase 4 batch 4 — real nested adapters and generated callback provenance

[Current dev.6](../revisions/v2.7.3-dev.6/README.md) gives the five actual
nested UI/adapter definitions current Java ownership. Compare the exact
old/generated class and member definitions and the approved small acyclic
adapter call/field/branch/return traces. The narrowly reviewed anonymous
capture access/signature metadata and Collections.emptyList D8 rewrite are
compiler normalization boundaries only; preserve the accepted final raw
definitions and reject any other runtime or ABI difference. Explicit outer,
Card and OrderRow shells are excluded from shipping and never replace
their live implementation.

Thirty-two ModernShorts callback types are reproducible D8-generated
adapters from the real historical lambda captures. This owns generation of
those adapter classes only: neither the old enclosing implementation nor
its compile-only support classes/debug annotation is a current runtime
owner. Require exact parent/generated/final class bytes after the single
verified synthetic alias and D8 debugger metadata projection, verify the
actual target methods and reject foreign donor replacement. Existing
canonical Gradle Java extraction already covers those lambda expressions;
do not compile the historical source twice for CodeQL.

The two additional explicit leaf sources extend the existing disjoint
method succession. The actual old returned results, state and boundary
call order are verified against both the new bridge and current helper.
All source, parent, generated, and emitted definitions remain pinned.

## Phase 4 batch 5 — exact UI effects, historical chain, typed factories

[Current dev.7](../revisions/v2.7.3-dev.7/README.md) extends actual nested
Java ownership and replaces the historical CommentSearch UI State behavior
patch with current Java and an explicitly proved register-only normalization.
The SelectionSurface owner is intentionally composite: replay the original
three checked historical transformations in their real dependency order,
rather than duplicate historical patch lines in a new cumulative patch.
The original accepted definition is retained. All remaining generated
ShortsBrowser adapters now have reviewed typed lambda factories; only the
real D8-generated adapter output is compared/accepted, not the compile-only
factory or target stubs. Every target method still has its exact live owner.
The view leaf path extends the original disjoint method sequence; all
previous and new runtime and registration pins remain enforced.

## Phase 4 batch 6 — exact Mark/Tail, generated list adapters and list leaves

[Current dev.8](../revisions/v2.7.3-dev.8/README.md) keeps runtime playback
and tab/session ownership frozen while the independent fix is under review.
The selection Mark drawing and playlist Tail layout/insets are accepted
only by their whole accepted definition and scoped behavioral proof.
The existing 25 numeric synthetic callback definitions, identified by
actual D8 metadata rather than their names alone, now have typed Java
factory provenance. Their existing target implementations and registration
remain unchanged. The new list helper adds nine presentation leaves to the
disjoint existing owner sequence; all previous and new method bridges
and whole-definition transitions remain pinned.


## Integrated playback tab return — v2.7.3-dev.102

The accepted batch-6 owners remain authoritative without re-migration. The
approved playback fix is the current source recipe, with the exact same
candidate hash. See [integration contract](../revisions/v2.7.3-dev.102/README.md)
and its `integration-ownership.json`. `PlaybackTabReturn` and Card are
actual Java owners; the controller/PopupReturn and native fragment/service
hooks remain their existing effective source plus reviewed anchored edits.
The former frozen families and the additional service/bridge types now have
a reviewed final definition/ABI/incoming/outgoing reference boundary.
Future staged migration may proceed from this boundary after CI verification;
retain the passive mount, exclusive service ownership and explicit return
invariants, and re-pin each changed owner independently. Historical
batch-6 reserved-scope tests remain unchanged.

## Phase 4 batch 7 — integrated playback baseline and list presentation

[Current dev.103](../revisions/v2.7.3-dev.103/README.md) resumes the
migration on the device-approved, integrated dev.102 playback correction.
Canonical composition first reproduces the dev.8 and dev.102 raw checkpoints
exactly, then applies only the new reviewed runtime leaves. It never downloads
or compresses a historical private MPP. Anchor, State30 and the existing
ModernShorts scratch-cached Drawable receive current Java provenance with
the original accepted complete emitted definitions retained. The 18 new
list/Shorts presentation leaves preserve the original binary ABI and
cumulative 35 prior leaves. The integrated 103-definition playback, native
Fragment/service, direct reference and registry boundary remains pinned
exactly; the already-authoritative PlaybackTabReturn Java is not duplicated.


## Phase 4 batch 10 — full surface and Shorts method provenance

[Current dev.107](../revisions/v2.7.3-dev.107/README.md) retains the entire
device-approved dev.106 binary, changing the version literal only. The
historical SelectionSurface composite remains reproducible, but all 22
current methods now have real current Java source and exact instruction
or exhaustive symbolic proofs. All 43 ShortsBrowser methods are covered
by the actual prior/new source definitions, pinned helper bridges and
six naturally compiled Java accessors. The complete approved binary
definitions remain the runtime compatibility form; the proof-only
compiler outputs are not duplicate MPP donors. The two catalog enclosing
owners remain explicitly partial (32/46 and 26/28 methods), with unchanged
11 real nested source bodies; ModernShorts remains partial. Current
CodeQL traces each combined source once, not the superseded enclosing
stubs. No frozen playback, related glass hook, registration or dependency
change is introduced.

## Phase 4 batch 11 — complete catalog provenance and ModernShorts projection

[Current dev.108](../revisions/v2.7.3-dev.108/README.md) preserves the
device-approved dev.107 runtime, with the version literal as the sole
runtime change. All 46 CatalogReorder98 and all 28 PlaylistCatalogD2
methods now have exact current source provenance, including constructor
initialization, nested loop invariants, drag state and catalog row effects.
All eleven predecessor nested source bodies remain exact. The outer
ModernShorts projection proves 45 actual selected methods and 16 existing
typed callback definitions; 84/108 actual outer methods are covered across
the reviewed source and prior bridges/glue, with 24 methods explicitly
unproved. No proof-only shell or generated definition is packaged. The
approved binary compatibility form, playback/Glass scope, registrations
and all previous regressions remain unchanged; Phase 5 is separate.

[Current dev.109](../revisions/v2.7.3-dev.109/README.md) completes the selected Phase4 method-source provenance (ModernShorts 108/108, all 32 existing SAMs, no proof-only donor). Prior approved runtime definitions remain byte-exact apart from the patch version. Phase5 high-risk native, controller, service and Fragment owners are intentionally deferred.

[Prior dev.110 Phase5 first batch](../revisions/v2.7.3-dev.110/README.md) pins the complete MPP inventory, 67 current complete types and 11 explicitly partial types (268 actual methods). The selected high-risk priority scope still has 147 types to complete. Runtime DEX ownership is preserved; source proof and future actual runtime replacement are distinct.

[Current dev.111 Phase5 second batch](../revisions/v2.7.3-dev.111/README.md) records 38 newly complete types and 259 additionally proven actual methods, cumulative 105 complete types and 11 partial types (527 methods), 109 focused remaining. Queue and comment current sources close their full declared scopes; VideoDetails preserves 12 explicitly unproven enclosing methods. Separate nested Cast DEX census is pinned, not combined with the effective APK count. No runtime definition beyond the version string is changed.

[Current dev.112 Phase5 third batch](../revisions/v2.7.3-dev.112/README.md) records 56 newly complete types and 258 additionally proven actual methods, cumulative 161 complete and 17 partial types (785 methods), 53 focused remaining. VideoDetails is complete; Mini/Direct/transfer/popup/tab state have explicit selected source and remaining method scopes. Runtime DEX and registrations are retained except the version literal.


[Device-approved dev.113 corrective successor](../revisions/v2.7.3-dev.113/README.md): preserves dev.112 proofs and the complete approved Card definition; the new Java outer PlaybackTabReturn owner supersedes the dev.102 outer only. The current Smali controller, native fragment and backup method are narrowly patched; their nested/source-proof owners are unchanged. Device approval recorded 2027-01-02; normal dev validation applies after integration. Phase5 proof-only sources remain distinct from emitted runtime; successor migrations must preserve the new cross-tab and portable-backup invariants.

[Current dev.114 Phase5 fourth batch](../revisions/v2.7.3-dev.114/README.md) adds 19 complete selected types and 142 unique methods; cumulative 180 complete and 18 partial (927 methods), 34 focused remaining. Exact device-approved dev.113 playback/backup fixes, ABI and runtime raw are retained except version; no generated proof-only class is distributed.

[Current dev.115 Phase5 fifth batch](../revisions/v2.7.3-dev.115/README.md) adds 13 complete selected types and 111 unique actual methods; cumulative 193 complete and 15 partial (1,038 methods), 21 focused remaining (486 methods). Current Mini/Direct outer sources, material UI, nested controller/dialog listeners and complete inset source are proved through actual Java/D8; selected UiDialogs methods remain partial. Approved dev.113 corrective runtime, registries and Glass are retained byte-exact except the version literal; no proof-only compiler output is distributed.

## フェーズ5 / 第9便

[v2.7.3-dev.119 正本契約](../revisions/v2.7.3-dev.119/README.md)。既存承認済み実行定義を保持したまま6型23方法を追加証明。優先216型の残は生存1方法と歴史孤立adapter2方法のまま保持する。全DEX型・方法のcoverageと実生成された新runtime ownerを分離した実台帳を追加し、広義未分類母数は未調査のまま区別する。
