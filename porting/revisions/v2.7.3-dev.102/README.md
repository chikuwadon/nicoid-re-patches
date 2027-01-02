# 再生タブ状態表示の余白・背景修正（独立検証）

v2.7.3-dev.101 を固定親とする。通常再生復帰ボタンは背景 Drawable の適用後に左右24dp、上下8dpの余白を指定し、アイコン間隔8dp、wrap_content、折り返し可能、48dp以上の操作高さ（上下4dpの外側インセットにより視覚高さ40dp以上）を維持する。既存の Filled Tonal 相当の軽量 View、配色、文言、押下状態を維持する。

動画情報の所有者・動画ID・画像タグを一致確認した表示済みサムネイルを優先し、次に純正動画情報のメモリーキャッシュ、最後に既存の通知用画像キャッシュを利用する。実APKで確認した動画情報の所有経路と同期メモリー検索を用いる。通知用画像が先に利用できても動画情報側が取得済みになった時点で置き換える。ガラス設定の有無に依存しない。最大32pxのアスペクト維持センタークロップと二段の静的ボックスぼかし、テーマ面のコントラスト用半透明レイヤーを使用する。既存の650msポーリングで最大32回、サイズ変更時は再評価する。画像未取得時は中立テーマ面を維持し、新規通信・ディスク読み込み・画面キャプチャ・共有Bitmapの破棄は行わない。

正本は `java/e/e/a/PlaybackTabReturn.java` と `reproduce_ui.py`。公開親から dev.8、dev.100、dev.101 を独立の固定SHAで照合し、Cardと版表示の2型だけを置換する。全他型、再生所有者、run、復帰操作、attach/detach、資源、登録表の一致を検査する。Java/Kotlin解析は実Javaソースを使用する。

実機での明暗、ガラスON/OFF、3再生モード、文字拡大、狭幅、サムネイル取得前後の見た目は検証版で確認する。独立検証段階では未統合・未公開。実機承認後の現行統合は下記の通りであり、正式公開は行わない。

## 現行 dev 統合

実機承認済みの同一バイトを現行 canonical 契約で再現する。公開 v2.7.2 の固定入力から第6バッチの全所有者を照合し、承認済み最終再生UI Javaと既存の限定hookを直接合成する。dev.100/101の非公開MPPの取得・圧縮・再構築は不要。元の検証版の固定SHAは変更しない。

- Java正本: PlaybackTabReturn と Card (2実型)
- 既存Smali正本 + 限定hook: VideoTabInlineController248、PopupReturn244、NicoidVideoFragment、a0 callback、NicoidPopupViewService
- 既存Smali/実効入力を保持: PlaybackTransfer221、MiniSession225、DirectBackground235、TabKeepD7、QueueSession265、上記の未変更nested型
- 版数: PatchVersion237、既存メタデータ生成
- 第6バッチの全所有者、73生成adapter、35独立メソッドは不変

`integration-ownership.json` は実機承認済み候補の全103再生関連型、ABI、incoming/direct-outgoing参照、両登録、実native overlayの独立固定証拠を保持する。全累積回帰、実Java/Kotlin抽出、Patcherホスト検証を現行入口で行う。次の移管では、凍結ではなく当該正本境界を基準に個別の実型・ABI・作用を比較する。正式公開は別途明示承認が必要。
