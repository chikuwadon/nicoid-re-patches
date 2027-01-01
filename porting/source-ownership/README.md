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
