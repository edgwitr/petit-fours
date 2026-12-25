# Patisserie の初期配線と発音管理

## 新しいパッチでの役割分担

| 項目 | 担当 | 編集したときの約束 |
| --- | --- | --- |
| 鍵盤追従 | [端子の共通仕様](../Effects/Recipe.md#patisserie-の端子と信号) | Pitch は絶対音程、FM は相対変調。Pitch を外すと Butter・Cream は Note / Free / Sync に戻る |
| 音量と余韻 | Cream Puff の Control と Piping Bag の Gate | 追加時の MIDI Gate は通常の接続として表示する。外した入力は無信号のまま。別の CV に差し替えたらその信号に従う |
| 強弱 | MIDI Velocity 端子 | 配線したところにだけ打鍵の強さが掛かる |
| 声の確保と解放 | ホスト | MIDI 8 声と Auto 1 声、ペダル、ボイスの再利用、停止時のクリック防止を管理する。離鍵後に有効な Release を切らず、余韻のない声は速やかに解放する |

## 実装済みの初期配線

[FirstKeys](https://github.com/edgwitr/petit-fours/blob/f6a902889fac7b0cdc084d57cfeef6dfe137808c/Examples/FirstKeys.RPP) は空の Init から始まる。MIDI モードで部品がなく Plate が Bowl を受けているときだけ、Bowl に 2 枠の選択肢を出す。Butter → Cream Puff → Bowl と MIDI Gate → Cream Puff Control を通常の配線として一度に作り、Cream Puff を選択する。Butter だけの追加は 1 枠で、出力をつながない。

## 声の終わりと経路の終わり

Patisserie は Cream Puff の Control に端子の値をそのまま渡す。Kitchen Scale で合成した CV、Hand Mixer の各入力、Bowl の送りにも経路ごとのゲートを加えない。Velocity は打鍵値 ÷ 127。音量を作るには [Millefeuille](https://github.com/edgwitr/petit-fours/blob/f6a902889fac7b0cdc084d57cfeef6dfe137808c/Examples/Madeleine.RPP) のように Piping Bag と掛け合わせて Cream Puff へ送る。

このため、直結音と長い Release を混ぜたときは直結音も残る。直結音だけを離鍵で止めるには、短い枝にもう一つ Cream Puff を置き、Control に MIDI Gate をつなぐ。外せば無音になる。

[配線をコンパイルするとき](../Effects/patisserie-plan.jsfx-inc)、Plate から依存順を逆にたどり、Bowl の送信と各入力を経由して届く部品を記録する。Audio と CV の経路を別々のビットで追う。CV にだけ届く Piping Bag や Decorating Pen は、音声のフェードを延ばさず制御値だけを最後まで更新する。離鍵後は Piping Bag の再発音を止め、最後の有効な Release が終わってから声全体を短くフェードする。Auto はトランスポート停止時のフェードを使う。

## 保存

保存形式は v6 に統一した。Plate の Audio、CV、Gate を常に保存する。音源 7 種の出力 1 は Out（Level 後）、2 は Raw（Level 前）。接続先から出力を推定しない。v2〜5 を含む未対応版と枠数超過のデータは 8192 セルまで元のまま退避する。破損や退避不能の警告が出た場合は上書きしない。

## 第二期の設計案 Notes 端子

2026-12-24。以下は設計と[動作例による検査](../tests/notes.py)の段階。現行の [Recipe](../Effects/Recipe.md#patisserie-の端子と信号) と保存形式はまだ変更しない。

### MIDI と Notes の比較

**推奨案は、入力キューを既存の MIDI のまま使い、加工区間だけに発音 ID を添える方式。** 配線で選ぶ端子は Notes 一種類。入出力は押鍵・離鍵に限るため、任意の MIDI メッセージを加工できると誤解させない。Gate は引き続き Voices が作る声別の出力。REAPER 同梱 FX をパッチ内部で実行できるわけではない。

| 方式 | 再利用できるもの | 追加の状態と限界 |
| --- | --- | --- |
| MIDI のまま | 既存の時刻・status・data1・data2 とチャンネルごとの離鍵処理 | 音を変える部品には押鍵時の変換先の記録が要る。同じ ch・音高に重なると、後段はどの入力由来か判別できない。先入れ順や同音集約でよい用途には十分 |
| 全経路を Notes に変換 | 既存の発音枠の選択と声別 DSP | 直結も ID の付与と照合が必要。外部ですでに区別できない同音には効果がない。CC・ベンドの扱いも別に定める必要がある |
| 直結は MIDI、加工時だけ ID を付与 | 既存の受信・Thru・直結・CC・声別 DSP | 加工時に限り、入力の押鍵と生成した子の対応、出力 ID と声の世代を管理する。経路切替時には両方式の状態をリセットする |

[参照モデル](../tests/notes.py)で、同時に押した別々の 3 鍵を離す順番を各 6 通り検査した。変換済みの同一イベント列を使い、既存の [先入れ順](../Effects/voice.jsfx-inc) と発音 ID で、各離鍵が元の押鍵に対応したかを比較。打鍵の強さを識別用の目印にした。離鍵側は強さを照合に使わない。

| 条件 | MIDI の先入れ順 | ID で照合 |
| --- | ---: | ---: |
| 変換なし、音高は別々 | 6/6 | 6/6 |
| 同じ音高、チャンネルは別々 | 6/6 | 6/6 |
| 和音の 1 音が別の鍵と重なる | 3/6 | 6/6 |
| 3 鍵を同じ ch・音高に変換 | 1/6 | 6/6 |

全条件で最後に残った押鍵はゼロ。差が出るのは途中でどの声を残すか。例えば弱く押したドから作ったミと、後から強く押したミが重なり、後者を先に離す場合、先入れ順では強いミが残る。入力の時点で同じ ch・同じ鍵の重複は両方式とも押鍵順に解釈する。これは有限のテストケースであり、実曲での発生率、聴感、実機の負荷を示す数値ではない。

### 和音をどこで扱うか

最初の用途は、一つの鍵から作った和音を、発音前にまとめて分散和音へ変えること。鍵盤で押さえた和音も同じ入力に渡せる。生成した和音をそのまま鳴らしたければ、分散処理を外して Voices へ送る。

| 境界 | 端子 | 役割 |
| --- | --- | --- |
| Keyboard | Notes 出力 | REAPER から届いた押鍵・離鍵を入力順に渡す。発音枠を使わない |
| 和音生成・分散・確率など | Notes 入力と Notes 出力 | 声に分ける前にパッチ全体で一度だけ処理。各部品が必要な押鍵状態だけを持つ |
| Voices | Notes 入力、Gate・Pitch・Velocity 出力 | 最終結果だけを既存の 8 声に割り当てる。出力はこれまでと同じ声別の値 |
| 音源と制御部品 | 既存端子 | 例として Voices の Pitch を Butter、Gate を Piping Bag、Velocity を Kitchen Scale に送れる |

新規パッチの初期配線は Keyboard → Voices。外すと新しい鍵盤発音は止まる。両者は固定で 12 枠を消費しない。既存の MIDI ノードを Voices として使い、出力 1〜3 の意味を保つ。Keyboard は別の起点にする。同一ノードに入出力を置くと Keyboard → 和音生成 → Voices が循環と判定されるため。最初はパッチ全体で Voices 一つ。別々の和音を複数の音源群で独立して鳴らすには、声の割り当てを分ける追加設計が要る。

### 信号と時刻

- Notes はマスク 8。Audio 1、CV 2、Gate 4 と相互に直結できない。入力 1 本、出力は複数へ分岐可。複数列の合流は後日専用部品で扱う。空の列は変化なし、配線解除は保持状態の解放を意味する。
- 1 件はサンプル位置、On / Off、発音 ID、チャンネル、ノート番号、ベロシティ。位置はブロック先頭からの整数、チャンネルは内部で 0〜15、音高は 0〜127。On の強さ 0 は Off。音域外に生成した音は捨てる。同じ時刻の外部入力は到着順、同じ入力からの出力は端子内の生成順。全入力を適用してから同時刻のクロックを評価する。再発音では旧音の Off を先に出す。
- 和音は同一時刻に複数の On を持てる。別時刻から押さえ続けている音も分散対象に含める。時刻ごとに全鍵の状態を複製せず、変化だけを送る。分岐先は元の列を変更しない。
- 外部の同一チャンネル・同一鍵は押した順に離す。変換後は音高だけでは元の鍵を特定できない。和音生成は子音ごとに別 ID を発行し、親 ID に対応する子だけを離す。設定変更後も押鍵時の結果を使う。確率判定は On 時に一度行い、棄却した音の Off も捨てる。同音の自動集約は行わない。
- ペダル、ベンド、CC は元の順で一度だけホストが扱う。和音生成で複製しない。初版の分散対象は物理的に押さえている鍵。ペダルは発音後の持続に効く。CC123 は該当チャンネルを離鍵、CC120 は即時消音し、両方で生成予約を取り消す。REAPER への MIDI Thru は元の入力を維持する。

### 実装の順序と検査条件

1. [配線](../Effects/patisserie-patch.jsfx-inc)の型検査と循環検査を共用。Keyboard 用の所有者を追加し、Voices の入力は固定端子用に確保する。現在の通常行に固定 ID を書き込まない。候補配線・削除・スナップショットの全経路で同じ入力を扱う。[保存](../Effects/patisserie-file.jsfx-inc)は次版で Keyboard の固定参照と Voices の接続先を記録。未接続と直結を区別し、表示順・12/64 枠間の復元を確認。実行中の ID と押鍵状態は保存しない。
2. [MIDI 受信](../Effects/midi.jsfx-inc)の既存キューから、[pastry_tick](../Effects/patisserie-voice.jsfx-inc) が声を巡回する前に処理する。直結時は現行経路を使う。変換時は [共通の声管理](../Effects/voice.jsfx-inc) の割り当てを再利用し、出力 ID と発音枠・世代 p[3] の対応を確認する。ID 指定で解放する経路は、共通の押鍵数と p[11] の先入れ順をそのまま減らすと別の声を止めてしまう。発音枠の選択だけを共用し、加工時は p[11] を押鍵中の印として扱い、ペダル解放と全離鍵の条件を保つ。盗まれた声の古い Off は無視する。変換後の同音を入力用の先入れ順だけで離さない。
3. まず直結と和音生成を実機比較する。無入力時は声数分の探索を増やさない。バッファは初期化時に確保し、上限と負荷を測定。容量超過・経路差し替え・Auto 切替・シークでは予約と対応表を一緒に破棄し、旧音が残らないことを確認する。停止中の鍵盤試奏は可能に保つ。
4. 次に分散と確率を試す。初版のクロックは曲同期を使う。Kitchen Timer の Song は共通位相を使うが、Pie Divider の Note は声ごとに進む。声別の出力をそのまま Voices の手前に戻すと発音前に打点が来ない。声に依存しないクロック経路だけを一度評価できるようにし、声別の出力からの逆流は拒否する。Auto の 1 声試聴、外部 CV / Gate 出力、既存の音声経路は独立に確認する。

## Gate と CV の統合を判断する

2026-12-24 の調査。**Gate 用の伝送処理は増やさない。Gate の名前と配線候補の区別は当面残す。** 現在も CV と Gate は同じ数値配列を使う。配線候補の絞り込み、値の読み方、発音の管理は個別に変更できる。Kitchen Scale の A・B に限り MIDI Gate を追加した。

### 数値の運び方と端子の役割

**採用方針。** 声内の数値は引き続き一つの配列で運ぶ。Audio・CV・Gate は配線候補を決める役割として残す。Kitchen Scale の入力は両方とも CV と Gate、出力は CV とする。

- **出力**が値を決める。Butter Out は Level 後、Raw は Level 前。分岐先ごとに値を変えない。MIDI Gate の平滑化は Cream Puff の音量にも使われる。演算後の数値から Note On の順序や再打鍵を復元しない。
- **入力**が値の読み方を決める。Cream Puff は連続量、Cookie Scoop は立ち上がり、Measuring Spoon は指定した基準との比較を使う。鍵盤直結時の Chocolate や Piping Bag が参照する発音状態と、加工した信号の正値判定を分ける。未接続の Pitch と接続された 0 も区別する。
- **Plate** が声と時間をまとめる。[声別処理](../Effects/patisserie-voice.jsfx-inc)と[ホスト](../Effects/patisserie.jsfx)では Audio は各声の和、CV はブロック末の優先声（保持優先、次に新しさ）、Gate はブロック中に一度でも保持声で正値を見たか。ここを同じ読み方にすると短いパルスや和音の結果が変わる。REAPER との連携は引き続き CV Out / Gate Out のパラメーターリンクを使う。

[無音比較](../tests/gate_design.py)は各種類を一つずつ置き、自己接続を除いた端子候補を数えた。循環検査や枠数の制限を加える前の値。

| 案 | 候補 | 現行との差と判断 |
| --- | ---: | --- |
| Kitchen Scale 変更前の v6 | 1,233 | 基準。Kitchen Timer や Measuring Spoon は既に Gate と CV の両方に使える |
| Kitchen Scale の A・B を 2 から 6 にする | 1,235 | MIDI Gate × Velocity を直接計算できる。出力は CV のまま。採用。保存形式は v6 を維持 |
| MIDI Gate の出力を 4 から 6 にする | 1,256 | Pitch、Chiffon Cake Audio などにも届く。数学演算を試す目的には範囲が広い |
| Gate と CV を統合 | 1,282 | さらに Plate Gate の入力が 26 組増える。しきい値の選択は残る |
| すべての数値を開放 | 1,516 | 音声による論理制御も可能。Raw → Plate Audio の直結や、旧形式の復元も考慮が必要 |

**反例。** 1 声を保持し、0.001 の上に 1 サンプルだけ 1 を置く。128 サンプルずつ 3 ブロックの中央ブロック先頭にパルスを置くと、Plate Gate に直結できた場合は 3 ブロックともオン。Measuring Spoon の Above 50% を挟むと中央だけオンになる。一方で 0.25 のパルスはこれで消える。しきい値は使い手が選ぶ。現行でも Funnel で連続値を渡せるため、型だけで常時オンは防げない。

**音声と保存。** Raw → Plate Audio を禁じても Raw → Chiffon Cake → Plate Audio は通る。型の制限だけで直流を除去できない。実機では Chiffon Cake の Dry と Low pass で定常値と配線切替時の隣接サンプル差を調べる。

**実機での確認項目。** MIDI Gate × Velocity → Cream Puff Control と、MIDI Gate → Cream Puff Control を同じ発振器で比較する。保持中の定常値、5 ms 間隔の再打鍵、CC64、離鍵後の余韻を分けて確認。A・B の両側で入力メニュー、Route to、循環拒否、保存再読込、Undo / Redo を検査する。専用の変換部品や新しい保存形式は追加しない。

### 既存の方式から学べること

| 参照した一次資料 | 確認したこと | Patisserie への示唆 |
| --- | --- | --- |
| [Bitwig Grid の信号](https://www.bitwig.com/userguide/latest/on_grid_signals/) | 配線は自由でも端子の意味を色とヘルプで示す。Logic 入力は 0.5 以上を高と読み、立ち上がりをトリガーに使う | 自由に接続できることと、入力に何を期待するかを分ける。しきい値をそのまま移すと既存の弱い入力が変わる |
| [VCV Rack の多声音](https://vcvrack.com/manual/Polyphony)・[電圧規約](https://vcvrack.com/manual/VoltageStandards)・[MidiParser の公開実装](https://vcvrack.com/docs-v2/dsp_2midi_8hpp_source) | 複数声の電圧を同じケーブルで運び、トリガー判定には上下で異なるしきい値を推奨。MIDI 解析は声ごとの Gate と再打鍵パルスを別管理 | 既に高い Gate からは新しい打鍵を判別できない。まず既存の声の世代を使う。専用パルス端子は用途待ち |
| [REAPER の JSFX MIDI](https://www.reaper.fm/sdk/js/midi.php)・[CLAP のイベント定義](https://github.com/free-audio/clap/blob/main/include/clap/events.h) | JSFX の通常受信はサンプル位置と MIDI メッセージ。バスは別途扱う。CLAP のノートには任意の識別子がある | 識別子は生成元を追うための内部情報。JSFX の受信で外部の ID が得られる前提を置かない。現行の受信対象を維持し、将来複数バスを扱う場合はバスも照合する |

### 型を消す場合と残す場合

[宣言](../Effects/recipe-pastry.jsfx-inc)を[比較スクリプト](../tests/gate_design.py)で集計。各種類を一つずつ置いたと仮定し、自己接続を除いた出力と入力の型の組み合わせを比較した。枠数、循環、既存配線の制約を加える前の候補数で、同時配線数ではない。

- Kitchen Scale 変更後は 1,235 組。Kitchen Timer・Measuring Spoon・Pie Divider・Sieve・Funnel は既に CV と Gate の両方に接続できる。Kitchen Timer → Butter Pitch も許可される。型を残すだけで極端な値や誤配線を防げるわけではない。
- Gate と CV を統合すると 1,282 組。追加のうち 21 組は MIDI Gate を CV 入力へ送る経路。Pitch では 0 と 1 がノート 0 と 127 に相当する。残り 26 組は Plate Gate への入力。Velocity や正のオフセットを持つ CV でオンが続き得る。Funnel は既に連続値を通せるため、現在もこの問題は起こり得る。
- MIDI Gate → Kitchen Scale を追加した。連続 CV → Plate Gate は Measuring Spoon でしきい値を明示する手順と比較する。配線候補を増やす場合も、入力側メニュー・出力側メニュー・接続検査・保存復元が同じ判定を使うこと。両方を全面開放しても必要な区別が残らなければ、その段階で型ビット 4 の廃止を検討する。

### 時間方向の反例

[声別処理](../Effects/patisserie-voice.jsfx-inc)の MIDI Gate は平滑化している。十分に開いた 1 から同じ声の処理が続く条件で、時定数 1 ms、0.00001 未満でゼロとする式を再現すると、48 kHz で 553、96 kHz で 1106 サンプル（約 11.52 ms）後にゼロになる。5 ms だけ下げて戻すと正のままなので、[正値への立ち上がり](../Effects/trigger.jsfx-inc)は再検出できない。これは連続値を読む経路のモデル。Chocolate の MIDI 直結や Piping Bag は内部状態も参照し、Plate は声の保持状態も判定する。全端子が 11.52 ms 遅れるという意味ではない。

| 入力例 | 現行の正値判定 | 0.5 以上 | 0.5 超で開始・0.1 以下で解除 |
| --- | ---: | ---: | ---: |
| 0 → 0.001 → 0 → 0.001 | 2 回 | 0 回 | 0 回 |
| 0 → 0.25 → 0 | 1 回 | 0 回 | 0 回 |
| 0 → 0.51 → 0.49 → 0.51 | 1 回 | 2 回 | 1 回 |

しきい値は一律変更しない。再打鍵は同一サンプルに Off と On が並ぶと、生の Gate でも最終値だけでは失う。Notes は順序を維持し、声別の再開には世代を使う。ペダル中の鍵の解放と声の保持も別々に観察する。音量に使う平滑化を突然取り除くとクリックを生じ得るため、Cream Puff の音声出力と制御先の立ち上がりを同じ試験で比較する。

## Patisserie 全体の再設計調査

v6 で下記の試案 1 と 3 の一部を実装。Out と Raw を別端子にし、Chiffon Cake は同じ信号を音声と変調に使える。Insert Chiffon Cake は候補をコンパイルしてから一度で反映する。以下の現状と集計値は変更前の記録。

2026-12-24。Bitwig The Grid と REAKTOR 6 の公開資料、現行の JSFX と宣言表を照合した。製品の内部コードや CPU 特性は推定しない。以下は候補であり、現行仕様は [Recipe](../Effects/Recipe.md) を参照。

### どの層を参考にするか

| 参照先 | 公開されている仕組み | 採り入れたい点と留保 |
| --- | --- | --- |
| [The Grid の信号](https://www.bitwig.com/userguide/latest/on_grid_signals/) | 自由につながる数値に Logic や Pitch などの読み方を与える。制御もステレオで動く | 端子名に役割、範囲、単位を示す。全信号のステレオ化は保留。現在の Patisserie は左右に同じ値を出す |
| [Grid Editor](https://www.bitwig.com/userguide/latest/welcome_to_the_grid/) | ケーブルへの挿入、モジュール置換時の対応する設定・配線・変調の引き継ぎ | 最初は配線の途中に 1 部品を挿す。既存メニューでも同じ操作ができるよう、画面と編集処理を分ける |
| [Grid の特殊接続](https://www.bitwig.com/userguide/latest/special_connections/) | 直結の循環を禁止し、Long Delay を経由すると帰還可能。初期接続を解除できる | 現行の循環拒否を維持。遅延を明示する部品を用意できる段階で再評価。既存の初期配線は引き続き見えて外せるようにする |
| [REAKTOR Blocks Framework](https://docs.native-instruments.com/pdf-guides/REAKTOR_Blocks_Framework_Manual_English.pdf#page=21) | 部品間の信号をオーディオレートに統一し、高速な変調と相互接続を可能にする | 現在も声別の制御は毎サンプル評価できる。最初に試すのはフィルター出力からの変調と LFO のフィルター処理 |
| [REAKTOR Primary](https://docs.native-instruments.com/pdf-guides/REAKTOR_6_Building_in_Primary_English_0419.pdf) | Audio と Event、Mono と Poly を区別し、Voice Combiner で声をまとめる。Macro は入出力を持つ部分回路 | 共通処理・声別処理・合算後の境界を明示する。既存の Macro ノブとは別に、部分回路の保存を検討。Primary の Event と本案の Notes は別概念 |

### 声の範囲と部品交換の境界

2026-12-24 の設計判断。声の処理は現状維持。交換操作は以下の方針で実装した。[比較スクリプト](../tests/gate_design.py)で途中参加のモデルと端子の集計を再現できる。

#### どの時点で誰が処理するか

| 時点 | 現行の責務 | 提案 |
| --- | --- | --- |
| 編集時 | [配線候補](../Effects/patisserie-patch.jsfx-inc)を trial で検査し、model に反映 | 交換でも同じ検査を使う。候補を作る段階で素材や発音状態を消さない |
| ブロック境界 | [plan](../Effects/patisserie-plan.jsfx-inc) が snapshot を作り、状態初期化、係数準備、依存順と余韻経路の決定を行う | 配線変更と再初期化の理由を区別。並べ替えで位相を消さず、同じ ID の交換では edits を更新する |
| 1 サンプルに 1 回 | [tick](../Effects/patisserie-voice.jsfx-inc) が MIDI を処理し、係数、平滑化、Song 位相を進める | Pie Divider の曲同期はこの位置。発音数が 0 でも進め、8 声でも 1 回だけ進める |
| 発音中の各声 | 入力、発振器、フィルター、エンベロープ、声の世代、離鍵後の余韻 | 共有の値を読む処理と、声ごとに進める状態を分ける。残響など全声を合算した後の処理は REAPER の後段 FX に任せる |

**共有する基準は入力と履歴。** Cream Puff、Kitchen Scale、Hand Mixer、Measuring Spoon、Sieve、Funnel は宣言上の声別状態が 0 セルでも、MIDI Velocity や声別の発振器が入れば結果は声ごとに違う。例えば 2 声の信号と音量が (1, 1) と (−1, 0) なら、各声で Cream Puff を通して足すと 1、先に信号を足すと 0 になる。メーター用の c[8] は声ごとに上書きされ得る。共有出力の置き場として流用しない。

**同じクロックでも打点は別。** Kitchen Timer、Muffin Tin、Pastry Brush の Song は [cycle_coefficients](../Effects/recipe-pastry-map.jsfx-inc) が既に共有値 c[7] を計算する。Pie Divider の Note は声の世代が変わると [pf_millet](../Effects/trigger.jsfx-inc) の前回入力とカウンターを初期化する。8 分割 3 打、回転 0、Reset なし、1 番から数えると次の差が出る。

| 2 番目のパルスで打鍵 | その声で出る打点 |
| --- | --- |
| Pie Divider の Note | 2・5・8 |
| Pie Divider の Follow（Song の Kitchen Timer 直結） | 4・7 |

新規追加は Kitchen Timer、Muffin Tin、Pastry Brush が Song、Pie Divider が Follow。既存の Pie Divider は未使用だった設定 8 が 0 のため Note のまま。曲同期は Song の Kitchen Timer 直結かつ Reset 未接続に限る。加工したクロックや外部 Reset の履歴は曲位置から復元できないため、実際の入力を各声で数える。

再生中はブロック先頭の REAPER の beat_position を Kitchen Timer の周期で割り、整数部と周期内の位置を同じ時点から進める。Pie Divider は整数部を Steps で折り返し、pf_euclid の判定と Kitchen Timer のゲートから共有値 c[7] を作る。発音前も打点を計算する。Plate の出力条件は変えない。途中再生、ループ、停止・再開、0 / 1 / 8 声での実機確認は未完了。

#### 交換で守るもの

[登録表](../Effects/recipe-pastry.jsfx-inc)の追加可能な 24 種、方向を区別した 552 通りを調べた。入力番号が同じで型ビットが重なる 486 組のうち、表示名一致は 38 組、異なるものは 448 組。別の位置に同名入力がある例も 20 組ある。これは端子の組数で、交換の成功率ではない。実際の接続可否は元の出力と新しい入力で判定する。

- Butter → Cream では Pitch、FM、Out、Raw を候補にする。Contour → Position は外す。ノブは Level、Tune、同期方式、Rate、Beats、FM が候補。セル 5 の波形選択と Position、セル 11 の Contour と Scan は継承しない。
- Butter → Chocolate では Pitch が 1 → 3、FM が 3 → 2、Tune が 6 → 5 に移る。FM の深さは範囲と刻みが違う。端子の配線とノブ・マクロの移行を別に判定する。
- 表示名だけを恒久的なキーにしない。まず既存の voice_dial の共通定義を使い、複数部品で共有する意味だけを登録表に明記する。交換ペアごとの処理や、別の登録表を作らない。新規部品には既存の adapter、prepare、smooth、per_sample を優先する。

**確定までの順序。** 同じ ID と表示順で新しい部品の既定値を作る。入力、他部品と Plate への出力、Bowl 送り、マクロ、素材について、維持・解除の差分を表示する。未接続と既定の MIDI Gate を混同しない。実際の候補で型と循環を検査し、キャンセルや失敗なら元のモデルを保つ。成功時だけ変更通知を一度送り、交換先の状態を初期化する。下流の Cookie Scoop、Pie Divider などは入力 ID が同じでも信号源が変わるので、保持値とエッジ履歴を残すか個別に試験する。

**実装。** [配線と交換](../Effects/patisserie-patch.jsfx-inc)では候補のヘッダーと 1 枠のリンクだけを仮置きする。通常追加と Chiffon Cake 挿入も同じ手順で検査し、パターンは確定後の model にだけ初期化する。入力と設定は [Recipe](../Effects/recipe-pastry.jsfx-inc) の共有キーで照合し、移行先のない項目は既定値に戻す。クリップは Chocolate と Rice の相互交換で維持する。出口は Out と Raw の番号を維持し、Bowl、Plate、各部品の入力を個別に再検査する。確認画面には外れる送りの総数と最大 6 件を表示。表示順、ID、v6 保存形式は変更しない。

**実機確認待ち。** [通常版と 64 枠の検査](../tests/patisserie_gui.py)で満杯時の交換、キャンセル、マクロ移動、素材解除を検査する。通常版のメニューは Butter → Cream を試す。[保存試験](../tests/patisserie_file.py)には交換後の形を表すパッチを追加。実際に交換した直後の Undo / Redo と復元、再生中の下流の保持値、両配色・2 幅の表示を別に確認する。

### 最初に試す回路

**1. 同じ波を聴きながら変調にも使う。** Butter を Chiffon Cake と Cream FM に分岐し、Butter の Level を下げる。現状では Chiffon Cake 側だけ小さくなる。[声別処理](../Effects/patisserie-voice.jsfx-inc)は音源 7 種で変調用と音声用に異なる値を持つ。波形 0.8、安定後の Level 25% なら順に 0.8 と 0.2。Butter と Cream の低周波設定では、[係数計算](../Effects/recipe-pastry-map.jsfx-inc)で聴取用だけを止める場合もある。この区別を廃止すると既存の変調量か音量が変わる。

検査版で Level 前の Raw と Level 後の Out を明示し、1 本の線は分岐先によらず同じ値を運ぶ案を試す。現在の 1 出力からの移行では接続先の旧入力種別に応じて線を振り分ける。Raw の直流や低周波を Plate に流す危険、Kitchen Scale の ±1 制限、Chiffon Cake の出力範囲、余韻判定も確認する。音量コントロールが不要な部品に一律で出力を増やさない。

[候補の集計](../tests/gate_design.py)では各種類を 1 個とした Raw 分離前の 924 組、CV と Gate の統合で 964 組、全数値を開放すると 1,218 組。最後の差 254 組のうち 101 組は音声入力へ、153 組は制御系入力へ向かう。端子数を変える前の比較で、Notes は含めない。型だけ開放すると Pastry Brush → Chiffon Cake は Pastry Brush の音声用セルがゼロのため無音。データの読み出しと配線の許可は一緒に試す。

**2. 鍵盤を弾く前から同じリズムが走る。** [Kitchen Timer の Song 位相](../Effects/recipe-pastry-map.jsfx-inc)は既に全声で共有される。[pastry_tick](../Effects/patisserie-voice.jsfx-inc) では MIDI 処理の後に係数を進め、各声でその値を読む。Pie Divider は打鍵ごとにカウンターを初期化する。Song → Pie Divider → 分散和音の経路だけを声に依存せず進め、Note 同期は各声に残す。打鍵なしからの開始、途中参加、停止・シーク、同時刻の打鍵を検査し、同じ拍の二重評価を防ぐ。声の合算は現在 Bowl が声ごとの素材を混ぜ、最後にホストが各声を加算する。合算後のリバーブ等は REAPER の後段 FX で足りる間はそこに置く。

**3. 配線したまま部品を入れ替える。** まず Butter → Cream Puff の間に Chiffon Cake を挿し、Butter から別の変調先への分岐は維持する。次に Butter を Cream へ交換する。Pitch と FM は引き継げるが、双方の第 2 入力は Contour と Position で役割が異なる。番号一致だけで転送しない。端子の役割とノブの単位・範囲、マクロ割当を照合し、失う配線を事前表示する。枠不足、キャンセル、循環時は元の状態を保つ。複数の配線変更を一つの候補にまとめ、[既存のコンパイル](../Effects/patisserie-patch.jsfx-inc)に通して一度で確定する。

### 画面と再利用

- 現在の 6 行ずつの一覧と端子メニューを比較対象にする。試作は同じ JSFX 内で、部品、端子、線、選択部品の設定を一画面で追える形。配置だけの変更で DSP 順や音を変えない。狭い幅でもメニューから接続でき、キーボード操作を妨げないこと。
- まず部分回路の複製と再展開を試す。出入口と公開ノブだけを残す折り畳みはその次。ボイス管理や DSP をグループ単位で複製しない。12 枠の拡大、入れ子保存、新しいエディターの外部依存は実例と計測を待つ。
- 比較は同じ 3 回路を作る際の操作数、誤配線からの復帰、Undo / Redo、再読込、1 / 8 声の処理時間で行う。配線数だけで採否を決めない。旧形式の移行を採用する場合は PF Clocked Steps と外部 CV / Gate を含むパッチも照合する。
