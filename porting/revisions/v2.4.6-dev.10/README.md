# v2.4.6-dev.10 開発記録

dev.9 の設定・メニュー変更と、Android 17 実機で確認済みのパッチ適用警告解消を維持し、ログインとニコニ広告のWebViewに共通の最小権限ポリシーを適用する。ログインに必要な JavaScript、DOM Storage、Niconico の認証 Cookie は変更しない。

## WebView ポリシー

- ログイン WebView の最初の URL 読み込みと Cookie リセットより前にポリシーを適用する。ニコニ広告 WebView でもページ表示前に同じポリシーを使う。
- file / content URL のアクセスを禁止し、file URL からのアクセスも禁止する。
- API 21 以上は混在コンテンツを禁止し、API 26 以上は Safe Browsing を有効にする。
- TLS 証明書検証、ログイン先 URL、JavaScript、DOM Storage、サードパーティ Cookie の動作を変更しない。
- API ごとの呼び出しをガードし、API 14 以上で既存互換性を維持する。ニコニ広告 WebView の混在コンテンツ設定は API 21 以上に限定する。

## 回帰検証

`WebViewSecurityPolicyTest.java` は API 14 / 15 / 16 / 20 / 21 / 25 / 26 / 37 のフラグ設定と API ガードを確認する。`tests/test_login_security.py` と `tests/test_webview_security.py` は既存 Smali の挿入箇所、API 21 ガード、API 14 以上の互換性、監査対象クラスの一覧を検証する。生成後の `check_ui.py` は実際の MPP DEX を逆アセンブルし、両WebViewに共通ポリシーが一度適用され、混在コンテンツ設定がAPIガード内にあることを確認する。設定、言語、バックアップ、メニュー、再生、コメント、画面分割の dev.9 回帰検証を継続する。

## 実機確認

検証用 MPP のインストール後、通常ログイン、Cookie セッションの保存、アプリ再起動後の再生、ログアウト後の再ログインを確認する。問題時は `adb logcat -b crash -d` と Morphe のパッチ適用ログを取得する。

ビルド、MPP SHA-256、CI / CodeQL の結果は生成後に追記する。正式リリースは行わない。
