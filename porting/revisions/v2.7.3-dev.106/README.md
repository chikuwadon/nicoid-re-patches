# Phase 4 第9便 — v2.7.3-dev.106

基準は実機承認済み dev.105、MPP SHA-256 `ffda053327d71158eae4c2235fdd86fe1c81638a1db888e508b972b469663171`。公開v2.7.2を唯一の配布入力とし、dev.8/102/103/104/105 の同一 raw checkpoint を再構築する。

- SelectionD4全36メソッド及びHeader全9メソッドを現在の正本Javaとして実ECJ/D8で同等証明。旧3 nested、全8+2 callback定義、両型実rawと164外部member参照を維持し、証明クラスはruntime donorへ入れない。26非debug exact、7 CFG exact、17 acyclic symbolic paths、Header最終field読込・合成flagsの限定同等、16 negativeを検証する。既存SelectionLogic280 bridgeを明示参照する。
- CatalogData281：既存の `CatalogReorder98.reorder/commitCatalog` の順序/ID・group移動・失敗時処理と `PlaylistCatalogD2.index` のfilter/count/playable/thumbnail選択をJavaへ移管。公開親実DEXから実候補の既存ABI橋/実helperを72,000比較（期待例外12,355試行）、操作順、状態、保存内容差0。Entry実型の欠けていたコンパイル時InnerClasses metadataのみを既存Java生成クラスから補完、既存ABI jarを出力に入れない。
- ShortsMetadata281：date metadata（既存commentCount277 prehook厳密保持）とresponse診断（既存HTTP応答status呼出/IOException catch/length回数/log）をJavaへ移管。実DEX15,600比較。新しい通信/再試行はない。
- ModernShorts.retryHomeは既存真正Java→既存実D8→旧親/現行実型の同一実行命令を証明（debug情報のみ差）。重複コンパイルを行わず既存callback証明を再利用。
- 旧66 + 新5 = 71実ABI橋。新規2 helperのみJVM/Manager登録を増やす。旧関数署名/no unrelated class change/いずれの既存callback/ガラス関連/integration scope保全。

CodeQL current はSelectionD4/Headerと旧3 nestedを単一の実現行Javaとしてjavacする（旧空殻をtrace-only除外）。ショート現行の単一traceは前便の正本由来ソースを再利用し、dateの正確な既存prehookと新helper delegateだけを現在の処理へ更新する。実コードの新helper/全選択callable/9自然lambda/実source archiveを確認する。追加依存なし。

## 残る明示した境界

対象210型中の残5（4部分owner + SelectionSurface263歴史複合）。今回で全アプリSmali移行完了とはしない。

- CatalogReorder98 outerは旧順序/選択/描画ABI橋と今回の実データ処理を正本化したが、ドラッグ、保存の非同期状態、constructor/イベント本体の正本化は未完。
- PlaylistCatalogD2 outerは既存表示/選択/文字列/レイアウト橋と今回の実indexをJava化したが、複雑なconstructor/apply/row/rules/toolsのUI本体は未完。
- ModernShorts outerは実108 methods、真正旧Java99 common、非debug一致29、raw一致16。うちcompiler glue12、callback wrapper15、通常2。retryHomeのみ追加の実正本証明、openVideosは再生入口なので変更しない。18従前葉・既存32 callbacks維持。
- ShortsBrowser outerは実43 methods、25→26実処理/既存部分証明（dateは既存部分と重複計上しない）。6 compiler accessor/1薄いdp/10 stateful UI/controlを保持。
- SelectionSurface263は実旧Java19→現実22方法、13同比、6変更/3追加、offsetX/offsetY/refreshPending/swipeSource追加。invalidate/bitmap cache/attach/visibility/root/pendingInfo312の実ライフサイクル・例外・端末Glass等価を証明せず全Java化しない。既存三段の歴史複合正本としてrawを完全再現する。残件を形式的にPhase5へ移さない。

再生のサービス/Fragment/controllerの高リスクPhase5は別工程。dev102承認再生修正とdev104承認ガラス修正の10 family実103型、413 incoming、1527直接target、835参照、20両registryを維持。公開版・main・release/tag・Morphe feedは変更しない。
