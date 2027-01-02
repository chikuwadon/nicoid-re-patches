# Phase 4 第10便 — v2.7.3-dev.107

実機承認済み dev.106 の固定MPPとrawに対して、現在の真正Java正本を広げる。公開v2.7.2から全既存checkpointを直接再現し、新候補は版表示だけを変更する。新しい実行時helper、DEX型追加・削除、登録変更、外部依存変更はない。

- SelectionSurface263は旧三段の歴史複合を**現行全22メソッドの真正Java**で同等性証明する。13非debug命令完全一致、9の全5,249 symbolic経路（配列/field/描画演算/呼出/分岐/例外cleanup）同一、13負例拒否。旧実定義rawは完全保持し、歴史再現は変更しない。
- ShortsBrowserは全43メソッドのsource provenanceを閉じる。従前14 source証明、今回11（render/attach/showOrder家族＋dp）、既存14 ABI橋、6自然Java8 compiler accessor、重複2を除く。7自然callbackは従来登録済みであり追加型なし。現在の実外側全rawと既存ABIは保持（whole-class D8置換ではない）。
- CatalogReorder98は32/46、PlaylistCatalogD2は26/28の選択済み現行真Java方法を確定。全58、378 finite/loop-cut symbolic paths、9負例。11先行nested source span・実生成・実rawを保全。部分outerの未証明methodは所有証明から明示除外し、compile-only殻は配布しない。
- 新しい現行CodeQL traceはSelectionSurface完全体、自然Shorts単一ソース、Catalog/Playlist実nested+CatalogData281をそれぞれ1回抽出。以前の殻・歴史複合の重複抽出は除外し、全先行実抽出/監査は維持する。
- 先行71 Runtime bridge、73 captured callback、承認済みBoolean import、関連Glass/再生の全scope回帰を維持する。

## 残3の境界

CatalogReorder98（32/46方法）、PlaylistCatalogD2（26/28方法）、ModernShorts（実108方法、既存部分正本）を未完として保持する。未証明なconstructor/row、ドラッグ・保存・非同期/再生/通信/常駐状態の置換は行わない。今回のShortsBrowserは全方法のsource provenance成立であり、既存binaryの厳密互換形を保つ。全アプリSmali移行完了とはしない。

dev102承認再生修正の103実型、413 incoming（dev104許可済みUI hook含む）、1527 direct target、835参照、20両registryを維持する。サービス/Fragment/controllerのPhase5は別工程。公開正式v2.7.2、main、タグ、Morphe feedは変更しない。
