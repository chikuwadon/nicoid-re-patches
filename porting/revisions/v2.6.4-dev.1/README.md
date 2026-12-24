# v2.6.4-dev.1 非公開検証

公開 v2.6.3 の固定MPPを基点とする独立した候補である。通常起動時の初期化、従来モード、既存記録・本体設定、通信・動画再生の実装は変更しない。配布フィード、タグ、main/devの版は更新しない。

## 再現

JDK 21、Python 3、Linuxで次を実行する。ツールはv2.6.3-dev.4の inputs.json にある固定URL/ダイジェストを使用し、必要な項目のみを同じ相対パスに用意する。完全なチェックアウトでは過去revisionのOverlayDex9とRegistry9も必要である。ビルド時に署名用の鍵、アカウント、元アプリ、ネットワークは使用しない。

~~~sh
r=porting/revisions/v2.6.4-dev.1
python3 "$r/host_tests.py" --sdk "$tools/deps/api28.jar"
python3 "$r/build.py" "$stable_mpp" "$tools" "$out"
python3 .github/scripts/verify_android_mpp.py "$out" 2.6.4-dev.1
~~~

Android版Managerの外側DEXは038、ヘルパーは039のまま維持する。Desktop/Managerの必須型を同じ集合に拡張し、テスト用ABIやAndroidスタブを含めない。実アプリへの適用はローカルの正規nicoid 6.49とMorphe Desktop 2.8.0/Patcher 2.9.1を使用する。原本と適用したAPKは同梱しない。シード付きJVM試験では機能・停止・上限を検証するが、端末の描画時間や消費電力は測定できない。
