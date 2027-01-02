# Phase 4 第8便 — v2.7.3-dev.105

基準は実機承認済み dev.104（SHA-256 `b9ce082a1576c08bf650d237ea4f4dbc8e305aa92e44f359e476e624603ac7ff`）。公開 v2.7.2 を唯一の配布物入力として、承認済み dev.8、dev.102、dev.103、dev.104 の raw MPP を順に厳密再現する。過去の MPP や APK をリポジトリへ保存しない。

- PlaylistCatalogD2.Tools: 既存Java断片の追加として自然なJavaソースから現在の7メソッド・112有限経路及びコンストラクターの同等性を証明し、承認済み実定義を維持する
- ShortsBrowser.Card/OrderRow: 2型の自然なJavaソースと既存4 adapter、外側14メソッド（一部のみ）と既存5 adapter を独立した実ECJ/D8から同等と証明する。既存Card.onMeasure及びOrderRow.bindの正本bridgeを明示検証する。未移管の外側メソッド及び既存Cardsはコンパイル専用の殻であり、証明用外側・殻・D8 debug注釈は配布しない
- ModernShorts.2: 8メソッド、607有限経路及び公開親/現承認実型の一致を証明する。ライフサイクル本体の配布命令は変えない。実投影10,500比較、12負例を追加
- SelectionLogic280: 12個の狭い既存ABI bridge（SelectionD4、Header、PlaylistCatalogD2）、実DEX72,000比較、期待例外15,140件を維持する
- ModernShortsMenu280: addMenuRow 1件の既存ABI bridge、実DEX1,680比較。6引数の唯一の厳密range bridge。従前leafと重ならない
- 既存53 bridge + 新13 = 66。歴史73生成adapter、Kotlin日時解析、インポート11、関連一覧Glass 2,460/2,460 assertions、再生103凍結型/413現行incoming/1527直接target/835参照/20登録を保持する

新出力の定義・raw/MPP pinは `candidate.json`、各使用する実ソースと生成pinは隣接manifestに固定される。証明用のclass、殻、factory、追加runtime libraryは出力しない。CodeQLは既存DB上でソース・実callable及び自然な9 lambda各位置を証明する。

対象210型の残りは、6部分Smali型（ModernShorts、ShortsBrowser、CatalogReorder98、PlaylistCatalogD2、SelectionD4、SelectionD4.Header）とSelectionSurface263の歴史3段複合型1。これらを全Java化済みと数えない。再生/通信/表示ライフサイクルの危険な置換を避ける。SelectionSurface263は既存Root guard、dirty/invalidate/cache、Glassの既存動作を維持する。Phase5再生凍結10群は別の証明境界とする。

CodeQL の現行 ShortsBrowser は旧 fragment と今回の両実Javaから、旧 Card/OrderRow 空殻と新 Cards 空殻を除いた単一派生ソースを SHA 固定で生成して1回だけ javac 抽出する。両実ソースの保持対象本文を正確に再利用し、既存4 adapter、今回2型、14選定メソッド、9 lambda の抽出を取りこぼさない。派生ソースはビルド入力・配布物ではなく、Gitにも重複保存しない。
