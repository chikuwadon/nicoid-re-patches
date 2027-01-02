# v2.7.3-dev.111 — Phase5 第2便

ユーザー継続承認dev.110（2027-01-02 16:29 JST）を厳密な入力とする。前便の実機承認とは断定しない。既存実行物を変更せず現行Javaの実生成・同等性を追加確認する。公開は行わない。

## 優先母数・現行正本
- 指名優先216実型/1,560メソッド/919 fields。既存PlaybackTabReturn 2型36方法を別にし、今回38完全型・259新メソッドを証明（重複先行method除外）。Phase5累積105完全型＋11部分型、527証明methods、残109型（11部分/98未着手）・997 methods。全アプリ移管完了ではない。
- コメント10型96/96全method（前4部分＋1 adapter解消、新5完全/40 methods）。同期・描画フレーム/例外・listener/待ちループの6 induction cut groups、432 ordered/5,156 caught paths、17厳格負例。既存コメント実行物とAPI26+互換性保持。API35 signature専用compile-onlyは配布しない。
- QueueSession265全5型46方法（2新型41方法）、旧BookPlayback/SeriesProgress hook・状態/owner/世代/例外を残す。実ECJ/D8 rawは許可合成名alias後全定義一致。
- const/geometry/UI：PlaybackTabGlass316本体/Search2型6方法（30順序/cutpoint paths）、Review181/Nicolive 24完全型（16 generated adaptersを含む）＋4部分型、PlaybackPresentation RankingButton＋2 natural adapters完全・外側16方法部分（旧PortraitMode既証明）、PlayerIcons PlaybackWatcher/ConstantState完全＋外側/Drawable部分。上記44 ownerの179選定proof rows中、37完全（4既証明、33新）/7部分。167 ordered/214 caught、12変異拒否。異なるruntimeは配布しない。旧source内の未証明メソッドは正本化扱いとしない。
- VideoDetailsは48完全型を維持、外側3 real owner 84/96 methods（旧37→新84、47追加）。40自然SAMと8手書き型・各ABI同一、273 normal/167 caught、7負例。外側残12（通信/同期/複雑UI等）を明示し、最新承認定義を保全。

## 全体DEXとCast境界
前回11,090定義は外側Manager43＋top-level application payload11,047の台帳である。別の `nicoid/cast-sdk.zip` には4 DEX/9,018定義/59,918 methods/26,955 fields、top-levelとのoverlay同名3型、合算 distinct20,105。これはlayer上の定義数であり純正retained/pruning込みの実APK型数と同一ではない。nested sdk3 の PlayerActions281 は実定義を確認した。Cast内の独自wrapper等は別に所有権/到達性調査し、既存priority216の母数には算入しない。広義候補3,423、未分類2,942、native部分hook263、旧再生native部分20も別。旧保全103/413/1527/835/20と許可Glass逆変換を維持、旧freeze helperの完全source証明は9→11型。

## 再現と抽出
正規canonicalはdev110のexact raw/source checkpoint経由、第2便の各新実sourceを独立ECJ/D8で証明した後、PatchVersion237とmanifest version文字列のみ更新する。MPP class数/ABI/登録/他payload全一致を要求。CodeQLは旧Queue/Presentation compile-only断片を新現行sourceに置換し、コメント旧4とVideoDetails旧currentは後継の包括証明へ、先行source証明を欠落させない。既存Media3 compiler ABIを再利用、actual callable/lambda/member-reference/statement位置・manifest archive SHAを検証。Dev139の既存throws署名用stubはclass path限定。71 ABI橋・Boolean import11・関連Glass2460×2/132/112、全先行回帰、7 Patcher host/4 ARTを継続する。実機性能の改善を主張しない。
