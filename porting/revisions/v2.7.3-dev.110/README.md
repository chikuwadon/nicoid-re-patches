# v2.7.3-dev.110 — Phase5 第1便

ユーザー実機承認 dev.109（2027-01-02 15:49 JST）を厳密な基準とする。原調査のPhase5高リスク移管を開始し、最初の便は再生/描画/通信動作を変更しない現在ソース証明に限定する。版表示以外の実行DEX、ABI、登録表、dev.102再生・dev.104関連Glass修正保持。正式公開なし。

## 母数と選定範囲
- dev.109 MPPの実DEX直接census：アプリpayload11,047型、外側Manager43型は別。実stock APK21,740型をMPPと足し合わせない。
- アプリpayloadを、広義named app候補3,423、stable library/SDK/third-party境界7,322、純正・vendorへの部分native hook263、既存内部歴史variant38、既存test名1に分離。これは所有権調査の母数であって全3,423型を今回Java化する宣言ではない。
- 原調査P3優先18家族130型（PlaybackTabGlass全家族を含む）に関連SessionOrder265 2型、CommentMotionRules 1型と既存再生helper83型を追加し、指名優先216型/1,560 methods/919 fields。PlaybackTabReturn2型は既証明、native20実型は部分hookとして別扱い。
- 現行全定義でPhase1-4確定267完全型、今回67完全型正本化、広義未分類2,942は将来所有権/到達可能性の確認対象。指名優先の未証明残214→147（うち11部分/136未着手）。1560方法中旧既証明36＋今回268（195完全型method＋73部分）を証明、未証明1,256。phase5-scope.jsonで全件固定。

## 実ソース証明
- 再生データ/queue/insets/icon：14完全型、4部分型、70実methods。SessionOrder265全2型raw一致、QueueSession265 State/Trip/Flight、PlaybackTransfer221 Transfer、PopupReturn244 Pending、VideoTabInlineController248 Parked/Request、PlaybackPresentation PortraitMode、PlayerIconsの既存3 SAM、NormalVideoInsets Alignment。7旧freeze実型のソース来歴を確定するが、既存raw/ABI/登録/元APKの部分hookは変更せず、将来実変更を行うときは型ごと安全性を再証明する。NormalInsets API30既存SDK guard、署名専用compile-only stubは配布しない。
- コメント：5完全型42 methods（MotionRules/Motion/Style Entry/Timeline Entry+FrameBudget）、4部分型14 methods。描画計測/フレーム時刻/同期monitor/catchを維持。未証明40 methods。
- VideoDetails：51型/201 methods中48完全型105実methods（40 SAM exact + 8現行手書き型25 methods）、3部分型37 methods（選定合計142 methods）、未証明59 methods、外側の旧実装を無条件置換しない。
- 8+14+11=33件の各負例/経路proofを実生成と承認実runtimeの間で検証、proof inputのouter/compile-only/annotationはいずれもruntime donorから除外。旧sourceは歴史証明として維持。
- dev.109の厳密raw/source checkpoint後、PatchVersion237版文字列とmanifest versionのみ変更。全7公式host/4 ART、全前段回帰、実CodeQL、代表stock実適用の合格を要求。

Phase5の完全終了を意味しない。通信security/Media3 lifecycle/Fragment/service/UiDialogsの高リスク本体は分けて扱う。実機、フレーム・電力・通信性能は別途実測が必要。
