# v2.6.4-dev.2 非公開検証

公開 v2.6.3 の固定MPPを基点とする独立した候補である。通常起動時の初期化、従来モード、旧記録の保存形式、本体設定、通信・動画再生の実装は変更しない。配布フィード、タグ、main/devの版は更新しない。

## 再現

JDK 21、Python 3、Linuxで次を実行する。ツールはv2.6.3-dev.4の inputs.json にある固定URL/ダイジェストを使用し、必要な項目のみを同じ相対パスに用意する。完全なチェックアウトでは過去revisionのOverlayDex9とRegistry9も必要である。ビルド時に署名用の鍵、アカウント、元アプリ、ネットワークは使用しない。

~~~sh
r=porting/revisions/v2.6.4-dev.2
python3 "$r/host_tests.py" --sdk "$tools/deps/api28.jar"
python3 "$r/build.py" "$stable_mpp" "$tools" "$out"
python3 .github/scripts/verify_android_mpp.py "$out" 2.6.4-dev.2
~~~

Android版Managerの外側DEXは038、ヘルパーは039のまま維持する。Desktop/Managerの必須型を同じ集合に拡張し、テスト用ABIやAndroidスタブを含めない。実アプリへの適用はローカルの正規nicoid 6.49とMorphe Desktop 2.8.0/Patcher 2.9.1を使用する。原本と適用したAPKは同梱しない。シード付きJVM試験では機能・停止・上限を検証するが、端末の描画時間や消費電力は測定できない。

### 候補の監査

対象の作業基点は `ab879fd6a3ac5ab13260607c73f13c2febdc6269`。固定正式MPPのSHA-256は `1483abb8db01e9bd3f6eb45b4a0722ecb2379659855be1d5312ed8dd5027ea69`。ホスト試験では仕様定義、到達可能性、表示とゲーム状態の分離、継続動作と停止を区別する。対象画面に至る導線は適用済みAPKの選択ハンドラでも照合する。

`tests/package_gate.py` は同一原本に同じ MPP 適用/圧縮条件で生成した正式版基準と候補を比較する。APK総差500,000バイト以下、全外部エントリーと既存型の変更範囲、DEXの型/フィールド/メソッド参照数を検査する。比較は未署名同士。上限はMPP差では判定しない。端末起動・フレーム時間・電池・フォーカスはホスト検査の対象外である。
