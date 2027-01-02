# Phase 4 第11便 — v2.7.3-dev.108

実機承認済み dev.107 の固定rawを公開v2.7.2から直接再構築し、現在の真正Java由来を拡張する。実行時の互換定義は全て保持し、版表示だけを昇格する。新規helper/型/登録/依存変更なし。

- CatalogReorder98の全46方法を証明。先行32方法に加え、constructor/attach/並び替え/選択/drag/save/tag/count等の残14方法を現在の実DEXに合わせて再構成。411有限/ループカット経路、全順序付き外部効果・分岐・状態・ABIを照合。旧API24未満のdrag分岐はサポート範囲API26以上で到達不能であることを限定確認し、実バイナリは削らない。
- PlaylistCatalogD2の全28方法を証明。残constructor/rowも含め1,697有限/ループカット経路、213参照、ABI、既存11 nestedの全source span・生成定義・runtime hashを照合。両方合わせ74方法、2,108 symbolic経路、25新負例を拒否。
- ModernShortsは実108方法のうち84方法のsource provenanceを確定（今回45 unique method、既存との重複を除く）。17自然callback出力は系統16実型とcapture/forwarder/ABI同値。143有限/帰納経路・22 catch経路・6負例を検証。再生/通信/常駐等を含む24方法は未証明として維持し、shell/生成proofを配布しない。
- 新旧全71 runtime leaf bridge、73先行typed/captured callback、全既存owner/登録、Booleanバックアップ、関連動画のGlass、再生モード修正を維持。現行CodeQLでは新真正ownerと選択されたModernShorts実sourceの実抽出・archive hashを確認し、compile-only宣言を正本方法として数えない。
- 既存のresource/VM異常(OOMなど)及び実機性能をsymbolic/host証拠で代替しない。候補は旧承認済みruntime完全定義を再利用する。

## 残1の境界

ModernShorts外側のみ24未証明方法を残す。modern-projection.json の実方法台帳に対象を明示。既存高リスク再生・通信・UI/lifecycleを無証明で置換しない。Phase5は別工程、サービス/Fragment/controllerを最後に独立して検証する。全アプリSmali移管完了とはしない。

dev102承認再生の103実型、413 incoming（dev104の関連一覧Glass例外を含む）、1,527 direct target、835参照、20両registryを維持。main/正式v2.7.2/tag/Morphe feedは変更しない。
