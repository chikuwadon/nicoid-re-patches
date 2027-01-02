# v2.7.3-dev.112 現行正本契約 / Phase5 第3便

公開親 v2.7.2 から v2.7.3-dev.111 の全履歴・現行 source checkpoint を厳密再現し、最新の source provenance を追加して版表示のみを更新する。dev.111 は継続承認であり個別実機検証済みとは扱わない。

- VideoDetails 全51型201実メソッド（既存40 callback、8 handwritten full と3外側の残12を含む）の現行 Java 同等性を検証する。同期中の例外、反射の配列評価順、HTTPの許可境界、認証 epoch、応答サイズ制限、cancel/close、Throwable/suppressed、ループ帰納を維持し、ネットワークへ実アクセスしない
- MiniSession225/DirectBackground235: 45完全型（17自然λから既存30 adapter実定義を再現、13歴史的duplicate含む）、6部分型、185/215実メソッド。target不在の既存孤立adapter1は未証明であり削除しない
- PlaybackTransfer221/PopupReturn244/TabKeepD7: 10完全型のうち8新規、3部分型、63実メソッド（既証明2を含む）。Popupの2自然factoryから4実adapterを strict binding、収録された弱参照・初期化/状態・例外・ABIを保全。生成されたcompiler shellは所有対象に含めない。実native method-deltaの宣言とnested Cast内のPlaybackStateの実定義を固定
- 指名216型/1,560 methods/919 fields。累積161完全・17部分、残53（未着手36＋部分17）/739方法未証明。先行2完全型36方法は別。今回新56完全型・258方法、累積785方法。全アプリ言語率とは異なる。top-level 11,090 definitions、nested Cast 9,018、3 overlay重複、20,105 combined distinct、native playback partial20を分離
- 証明を目的とするJava生成と現行実バイナリのABI/登録/全rawを照合し、proof-only classpath・実生成programは配布へ流入させない。再生のdev102修正/関連一覧Glassのdev104修正・71実ABI橋を保全する

`compose.py` は exact raw111 鎖の後、今回の実ECJ/D8/baksmaliソース証明を実行し、バージョン限定overlayを構築する。 `verify.py` は実MPP/回帰/実登録/累積所有範囲を検証、`trace_current.py` は同じ現行真正ソース・厳密な位置/アーカイブを検証し旧compile shellの重複を排除する。旧版正本検証・セキュリティ検証は維持する。正式公開を行わない。
