# v2.7.3-dev.113 現行正本契約

基点は dev.112 `79df90814a1a6c51e53b113129d47607edd4fd7d`。公開親 v2.7.2 の SHA-256 `b617940948c72e23ea14cc536ff1400ea914a8967e928397958d550eac236c90` から dev.112 raw `a7366863593b2c5225db40193dbdc523133a822c7d3b0978f08b719292b1be6a` を厳密再現し、その後に2件の修正を適用する。2027-01-02 ユーザー実機承認済み。dev 統合対象。正式公開は別途承認が必要。非公開候補を GitHub にアップロードしない。

## 別動画タブ移動

同一動画の場合は dev.102 の Java `PlaybackTabReturn$Card` を完全同一DEX定義のまま維持する。別の動画では、静かな選択復帰 (`quietMountReturn`) かつ整合したサービス・明示的ハンドオフなし・Castでない時だけ `E0/G0` をクリアし、独自ローダーの初期化を続行する。サービスの Bundle/モデル/ローダーを別動画へ流用しない。フラグをクリアしない旧経路では native `onCreateView` の `E0`/`G0` 分岐から `PlaybackTransfer221.stopService` が呼ばれる。

別動画の quiet view のメディアボタン受信者クリアだけを抑止する。明示再生は既存 `explicitPlay248` の所有者・pending検査を通過してから、同一サービス実体に限り終了する。WeakHashMapの弱キー/弱値で古いfragment/別サービスの誤停止を抑止する。通常ロード、明示的な元動画への復帰、Cast、ネットワーク処理、miniの描画、承認済みカードの表示・ぼかし・ボタンは変更しない。

## 端末間設定バックアップ

`SettingsBackup.collect` の汎用Preferenceは型を文字列に仮登録し、`known` は受信端末の保存済み値から上書きしていた。Aにだけ値が保存されている整数・真偽値・集合はBの型と不一致になり `SettingsBackupData.decode` が `Invalid setting type` を投げる。v2.7.2およびdev.112実DEXをホストへ投影した再現試験で確認した。`comment_fetch_limit` などの実際の型付きSharedPreferencesアクセスに基づく明示表を `known` の最後で適用し、既存の登録済みキーだけ上書きする。未知キーを追加登録しない。

既存format/version=1、SAFのACTION_OPEN_DOCUMENT/CATEGORY_OPENABLE/ContentResolver入力、UTF-8、16 MiB制限、非移植キーの拒否、FeatureBackup272/PlaylistBackup213の既存検証、整数/浮動小数点/集合/文字列型チェックと列挙値検証、確認後復元は維持。端末IDによる暗号化/署名照合は対象パスにない。実際の報告者のファイル・端末BのSAFプロバイダは未取得なので、別原因の併存は断定しない。

## 所有権 / 検証

- Java正本: `java/e/e/a/PlaybackTabReturn.java`。当該外側型のみ置換。Cardは既存dev.102とバイト単位一致
- 既存のSmali現行型の限定差分: `VideoTabInlineController248.explicitPlay248`、`NicoidVideoFragment.a0`、`SettingsBackup.known` および版表示。Dotの既存Phase5ソース証明・nested型・その他のABIをそのまま保持する
- 実DEX全定義比較: 変更helper4、native1、型追加/削除0。新しい外側Java型のメソッド2・private field1のみ追加。他のメソッド、双方向登録、全413 incoming hooksは不変。1530 direct targets（従来1527）/835 unresolved or inherited keys。既存71 leaf、Phase5 785 selected証明を維持し、別のJava正本に2方法追加
- `candidate.json` / `scope.json` にraw/MPP/所有型・Java・全スコープのSHAを固定。`verify.py` は現行候補を使って全継承回帰、新しいバックアップ/タブ復帰の実DEXホスト試験、全DEX inventoryを実行する。Android実機試験とは区別する
- `test_current.sh` は既存ソース契約を継承する。独立ブランチの既存Private patch build/CodeQL全ジョブを有効化するが、リリースワークフローは変更しない。統合では独立ブランチ限定トリガーを除去し通常dev必須CIに戻す

## 実機受入

1. A動画をポップアップ/バックグラウンド/ミニの各モードで再生し、B動画タブへ移動してAの音声・再生を維持すること、Bの情報が正常で別動画カードが出ないことを確認する
2. BからAに戻って承認済み状態カードが表示され、通常再生復帰ボタンで従来どおり復帰することを確認する
3. Bで明示再生をしてAが終了しBのみ再生することを確認する。連続タブ移動、バック/再開、タブ閉じ、サービス終了/再開を確認する
4. v2.7.2のAで既存エクスポートを作成し、dev.113のBで新規/未設定状態からインポートする。逆方向は古いv2.7.2のインポート処理が未修正であるため保証しない。ローカル保存/クラウドSAF、破損ファイル、確認キャンセルを確認する
5. Android 8〜17のAPI範囲は変更なし。実機マトリクスを完了したと扱わない
