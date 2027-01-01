# v2.7.2-dev.1 設定バックアップ修正候補

## 原因と変更
`SettingsBackup.known` の既存設定型推定において、boolean分岐が直前の用途で
文字列型に上書きされたレジスタを参照していた。これにより
`tab_switch_keep_playing` の正常なbooleanバックアップがdecode時に拒否された。
boolean型の明示的な登録に置き換える。既存の型・値・容量検証、認証情報除外、
ファイル形式version=1、復元先、既存UI、他の機能を変更しない。

## ローカル検証
- 公開v2.7.1 MPPのSHA-256を照合し、実配布DEXの2型のみを置換
- 4,279 helper DEX型の逆アセンブル差分で2型（設定修正、版表示）のみ変更、型増減なし
- 156 MPP memberのうち実データ変更はhelpers.mpeとMANIFEST.MFのみ
- 実配布DEX由来の匿名化ホスト試験で修正前のBoolean registry失敗、修正後11項目合格
- 実入力の125項目は修正前124項目、修正後125項目成功、全体decode/validate成功
- 実入力は非公開。ホストで設定画面の型登録を模擬し、known/prepareImport/実DEX validatorを実行
- Morphe CLIによるnicoid v6.49への適用成功（18.4秒）。APK ZIP CRC正常
- MPP構造検証成功、独立再ビルドのSHA一致
- Android実機のSAFと永続化、全ホストCI、CodeQL、現行canonical統合は未実施

## 再現
`python reproduce.py PUBLIC_V271_MPP VERIFIED_CACHE OUT_MPP`

`python tests/run.py CANDIDATE_MPP ENJARIFY_ROOT VERIFIED_CACHE`

キャッシュは既存v2.6.3-dev.4の固定入力（Smali/ECJ/API28）と照合する。
Enjarifyは既存プロジェクト検証用の実DEXホスト投影ツールを使用する。
ローカル候補はPython ZIP圧縮を使用し、正規の最適化圧縮とcanonical統合は未実施。
候補SHA-256: `541b1c5658991a5e1e5b435a1bc147fddb957d6e38839056c408ef8ee5279224`

正式版公開、main/dev反映、リリース/タグの変更は行わない。
