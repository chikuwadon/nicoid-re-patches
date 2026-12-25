# 診断と比較測定

これらは開発者向けのローカル補助であり、必須検証・実機測定の代替ではない。Morphe の標準出力や logcat の原本は非公開で保持し、共有用には認証情報、URL、個人情報を除く。ツールは自動匿名化しない。パスを渡してローカルで実行する。

## ログとキャッシュ

- `python3 porting/quality-audit/compact_log.py sample.log --limit 20`。threadtime/brief のレベル E/W/F と本文の異常語を別々に判定する。本文中の単独文字 w/e はレベルではない。例示数は分類を変えない。trace は同じ PID/TID/タグの親へ結び、孤立行と退避した文脈を明示する。パースできない形式で発生元が不明なら、親子の対応は確証にならない。
- 件数: デフォルト/最大 10,000 診断キー、最大512個の発生元、例示ごとのtraceは8行・各500文字まで。長いキーを SHA-256 化し、異なるキーの上限超過は下限と未追跡行数で返す。デフォルト出力の上限は例示20件。raw SHA/総バイト数/行数は原本の全バイトから計算する。
- 65,536 B（LFを除く）を超える行は本文判定せず `unclassified_oversize_lines` に数える。この場合 `matched_lines` は観測できた件数であり、0件でも異常なしとは言えない。UTF-8不正行は別計上し `classification_complete=false`。表示と種類数は処理可能だった表現に対する値である。
- `DiagnosticCache.report(path, full_commit_sha, limit=20, max_distinct=10000)` は (report, hit) を返す。RAM 限定、デフォルト16件＋シリアライズ結果4 MiB合計。Pythonオブジェクト/キーの管理領域はこのbyte値に含めず、件数制限も併用する。大きすぎる結果は保持しない。返却 JSON の変更は以降の結果に波及しない。
- 同じ入力 SHA・完全コミット SHA・設定・Python・読み込み済みツール識別子のみ再利用する。ヒット時も原本のハッシュを検証するので一定時間ではない。設定初回のミスは1回の読み取り、同設定で内容が変わった場合は同じ開いたファイルから最大2回読む。書換え・置換が観測されたら結果を登録しない。外部永続化、mtimeだけのヒット判定は行わない。

## patch/device の比較

`python3 porting/quality-audit/device_metrics.py patch --diagnostics run.log`。patch は1ファイル1回の成功ログ。patch/compile/total（ms）、最大ヒープ（ログ中のMB）が必須。任意指標が含まれる場合もグループ内で揃える。原バイトの SHA・trial 数・単位・format_version=2 を保存し、診断の有無で計測の合否は変えない。行をまたぐ成功/ヒープ/Source マーカーの直後の継続行に対応する。異なるパッチ版を同じグループに混ぜない。**失敗または巨大行で完全性を検証できない入力は測定失敗**とする。

比較条件はオペレーターが実際に確認し、JSONで明示する（各値は非空文字列）。比較に必要な条件を記録していない旧JSONは表示専用であり、合否を推測しない。

- patch: `host, os, patcher, stock_apk_sha256, cache, signing, build_kind`。例えばhostは機種/CPU、signingは同一署名条件を示す非秘密ラベル。鍵や個人名は渡さない。
- device: `device, os, refresh_rate, thermal, power, network, cache, compilation, dataset, procedure`。スクロールは同じ起点・スワイプ、コメントは同じ素材・密度・再生時刻を使う。実行時の対象コンポーネント・スワイプ/観測窓を照合する。起動やgfxinfoは動画ドロップ数・電力量の測定ではない。
- 例: `python3 porting/quality-audit/device_metrics.py --environment env.json --output baseline.json patch A1.log A2.log A3.log`。同条件で `python3 porting/quality-audit/device_metrics.py --environment env.json --baseline baseline.json --max-regression-percent 5 patch B1.log B2.log B3.log`。オプションは patch/device より前、ログ用の --diagnostics は patch の後に置く。
- 形式・環境・シナリオ・試行数・全指標・単位が一致したときのみ比較する。基準0は絶対差を示し率はnull。より悪い方向への0からの変化は正の閾値でも要確認とする。保存するp95はnearest-rank; 少数trialでは分位推定の証明ではない。診断例示が必要な時だけ --diagnostics を使う。

## 再現と負荷試験

```sh
python3 -m unittest discover -s porting/quality-audit -p 'test_*.py'
python3 porting/quality-audit/benchmark_diagnostics.py
# 大規模比較は手動のみ。Aは信頼済みの固定コミットから3ファイルだけ別ディレクトリへ。
A=$(mktemp -d)
for f in compact_log.py diagnostic_cache.py device_metrics.py; do
  git show "534d5d8a752a1b9699e7c34581ee6106a5fb1ce9:porting/quality-audit/$f" > "$A/$f" || exit 1
done
python3 porting/quality-audit/benchmark_diagnostics.py --baseline-tools "$A" --matrix --runs 5
python3 porting/quality-audit/benchmark_diagnostics.py --baseline-tools "$A" --metrics --runs 5
```

--matrixは1/10/100 MB（十進）×反復/多種類/単一巨大行。--metricsは1/10 MBのManager形式合成入力。既に匿名化した許可済みのログのみ --anonymized-log で追加できる。各アームをウォームアップ後、新規プロセスで順序を交互にし、試行数・範囲・中央値・原バイトSHAとメトリクス同一性を記録する。時間・Python割当の別実行・プロセスRSS・JSONバイト・cacheの初回/ヒットを区別する。デフォルトは候補のみの小さなsmokeで、旧版比を主張しない。CIの既存テスト入口を維持し、最大入力を通常pushに追加しない。

## 規則対応表（AGENTS.md の整理）

| 旧入口の範囲（534d5d8） | 現在の根拠 |
|---|---|
| 1–7, 19–20, 38–41, 45–62, 64–66 | 現行入口・実効入力・引き継ぎ・検証。固定資材/再現、Cast段階別、semantic-release、未完了棄却の規則を維持 |
| 9, 13–15, 21–37, 43, 48, 55, 63, 134 | [版別履歴](history-through-v2.6.3.md) に原文移管。48/55/63 の現行条件は入口・本書にも残す |
| 68–85, 98–112 | [UI 必須規則](ui-rules.md) にブロック単位で原文移管。AGENTSが編集前の参照を要求 |
| 87–96, 114–132, 137–153, 155–159 | AGENTS の更新/公開文面・WebView・リリース・Skills・v2.6.3固定経路と実機範囲を維持 |
