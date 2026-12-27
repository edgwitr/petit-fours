# 制作の手順を小さな部品にする

Petit Fours で mini.nvim から学ぶのは、よく使われている拡張が解決した問題を一つ選び、自分たちの道具だけで解ける最小単位に作り直すこと。使い手が一つだけ持ち帰れて、必要になったら短い設定で組み合わせられる形にする。

[Ableton Live の Clip Time Signature](https://www.ableton.com/en/live-manual/12/clip-view/#clip-time-signature) から、拍子表示と実際の発音位置を分ける考え方を Waffle に採用した。7/8 と 5/4 の先頭音を実機で数え、表示だけ変えても周期が変わらないことを [Lua](../tests/clip_meter.lua) で検査する。

## 採用の基準

- 最初に「どの曲で、何を選び、何が変わるか」を一文で書く。REAPER 標準の操作だけで十分なら、その手順を紹介する。
- 着想元の公開説明と使い方を調べる。実装コード、画像、文言は流用しない。自分たちで入出力と失敗時の動作を決め、標準 API から実装する。
- 単体で完結する操作は内蔵 Lua や JSFX だけで動かす。テーマ、常駐処理、パッケージ管理、他の Petit Fours 部品も必須にしない。組み合わせは呼び出し側で定義する。
- 空振りで現在の作業を失わない。選択、音、保存データのどこまで変えるかを明記する。外部製品の利用が有利な場合も記録する。

## 試作帳

着想元のリンクは機能説明。実装済みの範囲と、次に試す操作を分けて記録する。

| 着想元 | Petit Fours で試す一手 | 判定方法 |
| --- | --- | --- |
| [SWS ReaConsole](https://sws-extension.org/reaconsole.php) | **実装済み** [Track Search](../Actions/TrackSearch.lua) で名前・番号・挿入 FX を条件にトラックを選ぶ | CandyRush で `fx:glacerie` は 5〜8 番、`berry fx:glacerie` は 7 番。空振りで選択を保つ |
| [SWS Snapshots](https://sws-extension.org/snapshots.php) | **実装済み** [Track Sets](../Actions/TrackSets.lua) で選択だけを曲に保存する | `+Wet` で登録。並べ替えや改名後も `Wet` で同じトラックへ。音量や FX を巻き戻さない |
| [DSG Plugin Picker](https://reapertips.com/post/reaper-script-showcase) | [Favorite FX](../Actions/FavoriteFX.lua) で指定した FX を選択トラックに条件付きで追加する | 未導入、同名、対象なしなら挿さない。成功時は 1 回で Undo |
| [Paranormal FX Router](https://reapertips.com/post/advanced-fx-browsing-in-reaper) | [FX Flow](../Actions/FXFlow.lua) で複数トラックの直列・並列とバイパスを一覧し | REAPER 7.86 で二重コンテナを含む 6 件と並列 2 種を確認。読み取り前後でトラックの状態データとプロジェクト変更回数が一致 |
| [Reapertips Speed Trainer](https://reapertips.com/post/reaper-script-showcase) | 候補。難所を指定回数ループするたびに再生速度を上げる | 停止・中断時に元の速度に戻る。手動の速度変更を上書きしない |
| [Playtime 2](https://www.helgoboss.org/projects/playtime) | [Clip Lab で検証中](Waffle.md#クリップ再生の実験)。各パートの次の小節だけを予約する | 既存アイテムを増やさず、別パートの演奏を保つ。音声や異なる長さへの拡張は別途判断 |

## お気に入り FX の挿入案

単品を選ぶなら標準の FX ブラウザ、固定の組み合わせなら FX チェーンで足りる。トラックごとに不足する FX が違うとき、[Favorite FX](../Actions/README.md#足りない-fx-だけを追加する) なら各チェーンを開いて対象を選び直す必要がない。

[実機試験](../tests/favorite_fx_reaper.lua) では改名・バイパス済みの ReaEQ を保ち、残り 2 本にだけ追加した。重ねる条件は呼び出し側で変更できる。FX Flow を使う条件も別の Lua に置ける。

## FX の設定を一度だけ揃える

REAPER 7.86 の Main アクションを列挙。スロット別バイパス（50820〜50829）、最後に触ったパラメーターの変調（41143）、MIDI CC / OSC 操作（973）は本体に任せる。複数トラックで挿入位置の異なる同じ FX の一つの値を一度だけ揃える操作が見当たらず、[Set FX](../Actions/README.md#fx-のノブを揃える) に絞って追加した。Favorite FX と識別処理を共有する。

## 検索と記憶の使い分け

「今 Glacerie を使っている全パート」は毎回検索する。「昨日一緒に調整した 4 本」は選択を保存する。前者は FX を外すと結果が変わる。後者は同じトラックを追い続ける。[操作例とキー設定](../Actions/README.md#トラックを探して覚える) を参照。

アイテム名は Project Media/FX Bay、ノートの強さや長さは MIDI エディターの Filter で探せる。どちらも候補を見てから選択できるため専用アクションは増やさない。[標準操作の手順](../Actions/README.md#アイテムと-midi-ノートを探す) に沿って試し、複数テイクをまたぐ条件など具体的に足りない操作が出たら再検討する。

## 擦弦の独奏

[STK](https://github.com/thestk/stk) の [Bowed の公開説明](https://csound.com/docs/manual/STKBowed.html) と[ねじれ波の研究](https://phys.unsw.edu.au/jw/reprints/Bavuetal.pdf) を参照。外部コードを取り込まず、既存の導波路で弓圧・接点と発音直後の滑りを分けて比較した。Cello の開放弦と [Prelude](../Examples/Prelude.RPP) を同じ条件で繰り返し、低音の安定、離弦後の減衰、移弦を確認する。
