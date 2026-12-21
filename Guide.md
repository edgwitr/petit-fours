# Petit Fours 操作ガイド

REAPER 用のシンセ、エフェクト、変調モジュール、計測器全91種。Init を除く336種類の FACTORY プリセットと、11種類の共有ラックプリセットを収録。

[導入手順](#インストール)に沿って Effects ディレクトリをまとめて配置する。REAPER 7.35 で動作確認。JSFX の編集・使用に Python や事前ビルドは不要。

## 入口

| 入口 | 内容 |
| --- | --- |
| [Examples](Examples/README.md) | Glasshouse から聴くデモ曲と、目的別の操作例 |
| [Recipe](Effects/Recipe.md) | 単体版、共通ラック、Charlotte 発音部、Patisserie の対応と端子一覧 |
| [開発ロードマップ](ROADMAP.md) | 製品ごとの設計方針、開発順、完了条件、[実装記録](DEVELOPMENT-HISTORY.md) |
| [GUI 確認リスト](GUI-CHECKS.md) | REAPER で試す操作と期待する結果 |
| [エフェクト一覧と実装計画](Effects/FX.md) | 単体版、Assort、Charlotte の機能差と追加候補 |
| [Assort](#assort) | ひとつの JSFX 内で FX を組み合わせ、マクロ、LFO、ステップ、描画、演算で変調するステレオラック |
| [Themes](Themes/README.md) | REAPER 7 本体の Chocolat と Whipped Cream |
| [Actions](Actions/README.md) | Touch & Assign による LFO の割り当てと Flavours によるトラック配色 |
| [Effects](Effects/README.md) | JSFX の共通ライブラリと実装例 |

本体テーマ、アクション、音源とエフェクトは個別に導入できる。
各 JSFX は必要な共通部品と一緒に単体で使える。組み合わせには REAPER 標準の FX チェーンとパラメータリンクを使える。
キー割り当てや個人の編集操作は利用者側で管理する。

## 楽器とラック

| 系譜 | 現在の製品 | 音作りの出発点 |
| --- | --- | --- |
| モジュラーシンセ | [Patisserie](#patisserie) | 空のパネルに発振器を置き、出力につなぐ |
| ドラムマシン | Biscuit | MIDI や内蔵の 16 ステップでリズムを作る |
| 物理モデリング | [Pudding の合奏](#pudding-の合奏) | 8 つの楽器を 1 曲で聴き比べる |
| 物理モデリング | [Pudding Brass、Pudding Piano、Pudding Drum](#金管と打弦と膜鳴) | 金管の吹き方、弦や膜を叩く位置を変える |
| 物理モデリング | [Pudding Flute、Pudding Clarinet、Violin、Viola、Cello](#管と擦弦) | 息の強さや弓の動きを変えて持続音を作る |
| 物理モデリング | [Pudding Guitar、Pudding Mallet](#pudding-guitar-と-pudding-mallet) | 弦を弾く位置や打楽器の材質を変える |
| 専用シンセ | [Truffle、Torte](#truffle-と-torte) | FM の変調経路、加算合成の倍音を直接調整する |
| 減算シンセ | Scone、Cassata | それぞれの楽器に備わった発振器や変調機能で音色を作る |
| お菓子の詰め合わせ | Assort、Charlotte Preview | レーンにモジュールを並べ、信号の流れと変調を組み立てる |

共通 MIDI 発音部では、同じチャンネルの同じ鍵を重ねたとき、押した順に1音ずつ離鍵する。古い声が既に消えていても、その離鍵で新しい声は止まらない。ペダル中は離した声をペダル解除まで保持する。重なった音が従来より長く鳴る場合がある。

## Patisserie

[FirstKeys.RPP](Examples/FirstKeys.RPP) は、空の Init と 4 小節の MIDI から始まる。最初は Bowl と Plate だけがつながっていて無音。MIDI モードの Bowl で作り方を選ぼう。

- **+ Sugar and Salt** は 2 枠。Sugar → Salt → Bowl と MIDI Gate → Salt Control がつながる。再生または **Test A3** で試奏し、Salt の Control を Off にすると音が止まる。
- **+ Sugar only** は 1 枠。出力は未接続なので、右の Bowl で **Connect** を押して直結する。Tune が 0 st なら **Test A3** は 220 Hz。

### 音量と余韻を配線する

Velocity は接続先だけに効く。Plate につながる Yeast の余韻が終わるまで、直結音も含めて声が続く。離鍵で止めたい枝には MIDI Gate → Salt Control をつなぐ。従来の v2 もこの動作で読み込み、保存すると v4 になる。以前の自動ゲートと打鍵による音量補正は外れ、音が変わる場合がある。

[Madeleine.RPP](Examples/Madeleine.RPP) の冒頭は同じ鍵を弱く、強くの順に弾く。Bowl で **Salt B** だけを残すと、高い音は毎回同じ強さで短く鳴る。**Salt F** だけを残すと、低い音の余韻は打鍵の強さで変わる。**Ratio E** が Yeast D と Velocity を掛け合わせている。

### Cacao・Almond・Ice を鳴らす

**Patisserie** では Objects の **+ Add** から素材を選び、右の **Bowl → Connect** を押して **Test A3** で試す。Pitch を Off にすると鍵盤を追う。Tapioca などをつなぐと入力 CV が表す音程を使う。2 番目の入力に Yeast や Icing をつなぎ、CV amount で変化の向きと深さを決める。出力は Audio と CV の両方に使え、Level は Audio だけに効く。

**Charlotte** では GEN の **+ Add** でグループへ加えて鍵盤を弾く。Tune、Level、Pan と下の 2 つのノブはすべて **+ Mod** に対応する。

| 素材 | 音作りの例 | Patisserie の第 2 入力 |
| --- | --- | --- |
| Cacao | Depth を 0 から上げて正弦波に倍音を加え、Feedback でさらにざらつかせる。D → C → B → A の直列 4 段で周波数比は 5、3、2、1 | Depth |
| Almond | Even を 0 にして奇数倍音だけを残す。Damping を上げると高い倍音から早く消える | Even |
| Ice | Position で波形上の場所を選び、Size で粒の長さを 5〜500 ms に調整する。ゆっくりした LFO で位置を動かすと音の表情が変わる | Position |

Ice は内蔵の Ceramic Cup ですぐに鳴る。波形に WAV を落とすとその部品の素材が変わる。C4 が原速。ステレオは左右を平均してから粒にする。Oat と同じ 4 素材の枠を共有し、1 素材は最大 192,000 フレーム。音声は曲に保存される。

Charlotte で別々の発振器を組み合わせるなら Oscillator の Linear FM を使う。オペレーターの接続を編集するなら Truffle、16 倍音を個別に調整するなら Torte を選ぶ。

### 部品と配線

- **Objects** の + Add で Sugar（発振器）、Yeast（ADSR）、Salt（VCA）、Flour（ノイズ）、Cinnamon（ウェーブテーブル）、Sift（フィルター）、Ratio（変調演算）、Sesame（ステップ）、Icing（描画 LFO）、Fold（クロスフェード）、Tapioca（音階クオンタイザー）、Poppy（クロック）、Cutter（比較器）、Sprinkle（サンプル＆ホールド）、Oat（サンプラー）、Cacao（FM）、Almond（加算）、Ice（粒状合成）を合計 12 個まで自由に組み合わせる。7 個目から下のボタンでページを切り替える。文字 A〜L は部品の ID。Up / Down で並べ替えても音と配線は変わらない。
- **Parameters** は選択した部品の設定。ノブは Shift で微調整、ダブルクリックで初期値に戻す。
- **I/O** の入力名を押すと接続元を選べる。Off で切断する。送り手の **Route to...** からも複数の宛先に接続できる。チェック付きの項目を選び直すと切断、replace はその端子の接続元を置換する。循環する候補は表示されない。
- **Bowl** で各部品の送信を切り替える。部品側の Connect / Disconnect も同じ操作。Plate の Audio には Bowl または Audio 出力を持つ部品を選べる。Remove で部品を削除すると、その部品に関わる接続だけが消える。
- **MIDI / Keyboard** は 12 枠の外にある。Gate、Pitch、Velocity を選んで **Route to...** から配線する。Pitch は鍵盤の位置、Velocity は打鍵の強さを各音ごとに 0〜1 で送る。発振器の Note モードは配線なしでも鍵盤の音程を追う。

### マクロで演奏する

[PralineKeys.RPP](Examples/PralineKeys.RPP) を開いて **Macro 1** を上げると、Cinnamon の Position と Sift の Cutoff が一緒に動く。**Macro 2** は Yeast の Decay と Release を延ばす。Biscuit のリズムに合わせて音の長さを変えてみよう。

1. 下段のマクロの **Assign** を押し、部品のノブをクリックする。別の部品を選んでからでもよい。Cancel で中止できる。
2. 右下の **Depth** で変化量を設定する。初期値は +25%。負の値ならマクロを上げるほど対象の値は下がる。ノブの数字は基準値、橙の点はマクロを反映した位置。
3. 割り当て済みのノブをクリックすると Depth を再編集できる。**Unlink** でそのノブだけ解除する。1 つのマクロで複数のノブを動かせる。各ノブのマクロは 1 個まで。モード選択と配線は対象外。

**FACTORY** を選ぶと現在の配線とマクロを置き換え、MIDI モードに戻る。Plate の音量は維持する。

- **Init** は空のパネル。
- **Cup Keys** は Oat を MIDI Gate と MIDI Pitch につないで Bowl へ送る。Test A3 で陶器音を試せる。Macro 1 を上げ切ると 1 オクターブ上がる。
- **Praline Keys** は Yeast の出力を Salt と Sift で共有する鍵盤音。
- **Marble Swirl** は Sugar と Cinnamon を Fold で混ぜる。Macro 1 で混合比、Macro 2 で Icing による揺れの深さを調整する。

### 鍵盤なしで演奏する

[Clockwork.RPP](Examples/Clockwork.RPP) を再生すると、Sesame A がリズム、Sesame B が音程を決める。Patisserie のトラックには MIDI アイテムがない。Biscuit だけがドラム用の MIDI を読む。

- **Auto** は再生中に 1 声で動作する。停止中の **Run / Stop** はパッチだけの試聴用。モードは保存され、試聴状態は保存されない。MIDI に戻すと 8 声の鍵盤演奏になる。
- **Yeast の Gate** に Sesame を選ぶ。中央線より上で開き、中央以下で閉じる。正のステップを並べると音がつながる。間にゼロを置くと次の山で再発音する。Icing、Sugar、Ratio などの CV も使える。
- Auto では MIDI の 3 出力がゼロになる。Yeast の Gate や Salt の Control が MIDI Gate のままだと開かない。Note 発振の基準は A3（220 Hz）。デモでは Cinnamon C の Tune を −12 st、FM を 12 st にしている。

### 線を描いてメロディーにする

[TapiocaDrift.RPP](Examples/TapiocaDrift.RPP) の Sesame B を自由に描き替えてみよう。Tapioca A が A マイナーペンタトニックに合わせた音を Cinnamon D と 1 オクターブ下の Sugar E に送る。音程は 15 ステップ、発音は Sesame C の 16 ステップなので、同じリズムに別の音が重なる。

1. **Tapioca** の CV に Sesame や Icing をつなぐ。Center は中央の MIDI ノート番号（60 が C4）、Span は上下の幅（半音単位）。入力なしなら Center から固定音を作れる。
2. Root と音階を選ぶ。Chromatic は半音刻み、Major は長音階、Minor は自然短音階、Min pent は短調の五音音階。Root は使える音を決める。音域をずらすには Center を動かす。
3. Sugar または Cinnamon の **Pitch** に Tapioca を接続する。外すと元のモードに戻る。Tune は受け取った音からの移調量。MIDI Pitch を直接つなぐこともできる。

### 拍を間引いて音程を拾う

[SugarPulse.RPP](Examples/SugarPulse.RPP) を再生して **Cutter B** の Threshold を 30% から 70% に上げてみよう。ドラムはそのまま、シンセの音数が減る。0% まで下げると 16 分音符が全部通る。

- **Poppy A** は 0.25 拍ごとにパルスを送る。Cycle で間隔、Width で 1 周のうちゲートが開く割合を調整する。Song は曲の拍に同期し、Note は打鍵ごとに先頭から始まる。
- **Cutter B** は Signal と「Ref + Threshold」を比べる。Above は上回る間、Below は下回る間だけ 1 を出す。同値なら 0。Ref を外すと Threshold だけで判定する。デモでは Sesame C が Ref を動かす。
- **Sprinkle E** は Clock がゼロ以下から正に変わった瞬間に、Hold なら Input の値、Random なら新しい乱数を取り込む。デモでは Sugar D の三角波から拾った値を Tapioca F が D マイナーペンタトニックに合わせる。Random に替えるとリズムを保ったまま音程が変わる。

### 2 つの音をステップで混ぜる

[Marbling.RPP](Examples/Marbling.RPP) を再生し、Fold A の縦線を見てみよう。Sesame D の 8 ステップで Cinnamon B と Flour C の比率が変わる。Depth を 0% にすると比率が止まり、Blend を左右に回すと両端の音を確認できる。MIDI の Pitch は Sift E のカットオフ、Velocity は Cinnamon B の Position、Gate は Yeast F につながっている。

### ひとつの音を ADSR で鳴らす

1. Sugar A を追加する。すでに Bowl に直結していたら Disconnect で外す。
2. Yeast B と Salt C を追加する。Yeast の Gate は最初から MIDI Gate につながっている。
3. Salt C の Audio に Sugar A、Control に Yeast B を選び、Bowl を Connect。Test A3 を押し、Yeast B の Release を延ばして聴き比べる。

[Patisserie.RPP](Examples/Patisserie.RPP) では Salt C が Cinnamon A の余韻を、Salt F が Flour D の短い打鍵音を Bowl に送る。Bowl で C と F を交互に外して聴き比べよう。2 ページ目の Sugar G は 5 Hz で A の Position を 5〜75% の間で動かす。隣の **Sift H** は Cinnamon A と Salt C の間にある。**Ratio I** で Yeast B と Sesame J を掛け合わせ、Sift H の Cutoff を動かす。打鍵直後はフィルターの刻みが深く、音量とともに変化が小さくなる。Ratio I の Amount B を 0% にすると、Cinnamon の波形は動いたままカットオフが 1250 Hz に戻る。

- **Sugar と Cinnamon** は Note（鍵盤追従）、Free（Hz 指定）、Sync（1 周の拍数）を選べる。20 Hz 未満の Free / Sync は変調専用。Pitch 接続中は入力の音程を優先する。FM で音程の変調幅を半音単位で指定する。Sugar の Contour は 2 つ目の音程入力で初期値は 0 st。
- **Oat** は 1 台につき 1 素材。Trigger の立ち上がりで In〜Out の範囲を再生する。初期値は MIDI Gate。Auto では Poppy などをつなぐ。Pitch 未接続なら原速、MIDI Pitch なら C4 が原速。FM は変化幅を半音単位で指定する。出力はモノ。音量の形は Yeast と Salt で作れる。
- **Start** は発音時に読む開始位置。Once / Loop では先頭から、Reverse / Rev loop では末尾からの距離。**Scrub** では **Position** が読み取り位置そのものになる。Cup Keys を選び、Icing → Position をつないで鍵盤を押すと、描いた線に沿って波形をたどる。位置を止めると音も止まる。Start と Position の入力はノブに加算される。
- **素材の変更** は波形に WAV をドロップ。Cup で内蔵音に戻す。Patisserie、Charlotte とも各インスタンスで異なる WAV は最大 4 種類、各 192,000 フレームまで（48 kHz で 4 秒）。同じ音声は内部で共有し、RPP には使用中の素材だけを一度ずつ保存する。差し替えは選んだ Oat だけに効く。旧 A〜D 方式の Oat パッチは作り直しが必要。
- **Cinnamon** の Position は波形の位置。右の Position 入力で変調元を選び、Scan で深さと方向を調整する。デモでは Scan を 0% にすると波形が止まる。
- **Flour** は Soft、White、Air の 3 色。Soft と Air は Tone で帯域を調整できる。White は全帯域を通す。
- **Sift** の Audio に音声、Cutoff に変調元を選ぶ。Low pass / Band pass / High pass を切り替え、Depth で変調幅を ±4 オクターブまで指定できる。たとえば 600 Hz に Depth +2 で Yeast をつなぐと、最大 2400 Hz まで開く。曲線と右の周波数は発音中の 1 ボイスを表示する。
- **Ratio** は Input A と Input B に変調元を選び、Amount A / B でそれぞれの強さと向きを調整する。未接続の入力は 0。積、和、差、最小、最大、平均のいずれかを選び、結果を −100〜+100% に収める。A、B、Out のメーターは発音中の 1 ボイスを表示する。出力は変調専用で、別の Ratio にも送れる。
- **Sesame J** は Song で 2 拍を 16 ステップに分け、**Icing K** は Note で Cinnamon A の FM 入力で音程を打鍵ごとに揺らす。いずれも Cycle は 1 周の拍数。Song は全ボイスが同じ位置を共有し、再生中は曲の拍に合わせる。Note は鍵盤を押すたびにその音だけ先頭から始める。
- Sesame の段数は 1〜16、Icing は 64 点。グラフをドラッグして描き、ダブルクリックで 1 点、Clear で全体を中央の 0 に戻す。新しい接続先は **Route to...** から選ぶ。
- Sugar、Cinnamon、Flour は Level を下げても変調に使える。音量にエンベロープを付けるには Yeast と Salt を組み合わせる。

部品と配線はプロジェクトに保存する。旧固定枠のパッチは自動変換されない。REAPER から Plate、Voice mode、Macro 1〜8 を操作できる。[開発ロードマップ](ROADMAP.md)

## デモを聴く

[Cassata Rush](Examples/CassataRush.RPP) は低音とリードの掛け合い、
[Candy Rush](Examples/CandyRush.RPP) は同じ演奏をラックに通したときの変化を聴ける。
同梱の WAV は以前の演奏。新しい MIDI は各 RPP に埋め込んである。

開発用の譜面は [scores.py](tests/scores.py) にある。
`python3 tests/scores.py` で全曲を照合する。`--demo` を付けると各 RPP の MIDI を書き直す。

## 音源の探し方

鍵盤から弾く音源は REAPER の FX ブラウザで Scone（旧 Sprout）、Cassata（旧 Sorbet、Mint）、Puff（旧 Flour）、Churro（旧 Cinnamon）、Tart（旧 Slice）を探す。旧名が残る場合は FX → Scan for new plugins で更新する。

Charlotte と Patisserie の内部ではノイズは **Flour**、ウェーブテーブルは **Cinnamon**、サンプラーは **Oat**（旧 Slice）。単体 JSFX のファイル名と保存パラメーターは同じ。Waffle の設定で表示名をキーにしている場合は新しい名前に変更する。

## Pudding の合奏

[Octet.RPP](Examples/Octet.RPP) は Pudding のうち 8 種で演奏する 8 小節。FX ブラウザで `Pudding` を検索すると楽器別に並ぶ。旧名が残る場合は FX → Scan for new plugins で更新する。ファイル名とパラメーターの順序は従来どおり。

1〜3 番は Flute、Clarinet、Brass。順に旋律を受け渡し、後半では和音になる。4〜6 番は Piano、Guitar、Mallet。4 小節目でこの 3 本をソロにすると、下がるピアノと上がる撥弦、その上で鳴る木の打音を聴き分けられる。7 番の Cello と 8 番の Drum は低音とリズムを担当する。

### ペダルと弱奏を聴く

[Nocturne.RPP](Examples/Nocturne.RPP) の冒頭は同じピアノの音型を 2 回繰り返す。1 小節目はペダルなし。2 小節目だけペダルを踏むと、離鍵した音が伸び、ほかの弦の響きが重なる。3〜5 小節目は Flute、Clarinet、Brass の順に、弱い吹き出しから旋律が前に出るまでを聴き比べられる。

Piano は CC64 が 64 以上のチャンネルの音で、中音域 2 オクターブ分の 24 個の共振器を鳴らす。同じ Piano 内の全チャンネルで共振器と響板を共有する。管楽器はベロシティを下げるほど音の立ち上がりも柔らかくなる。ノブの追加はなく、保存済みの曲にもこれらの変化が反映される。

Piano は Level の後で Crown のピーク制御を使い、出力のサンプルピークを −1 dBFS に抑える。強い和音の直後は約 60 ms の時定数で音量が戻る。既存曲で強打の響きが詰まる場合は Level を少し下げ、トラック側で音量を調整する。

### 弦と胴の響きを聴く

Octet の 4 番（Piano）、5 番（Guitar）、7 番（Cello）を順にソロにする。Piano では和音が切れた直後の響板、Guitar では弦を弾いた直後の丸み、Cello では低音の胴鳴りが聴きどころ。Release を短くして少し間を空けて弾くと、弦の音が消えたあとに残る短い響きを聴き取りやすい。

各音源で全弦が一つの響板または胴を鳴らす。響きの中心は鍵盤の高さに追従しない。擦弦 3 種では Body で胴の大きさを変えられる。従来の曲にもこの響きが加わる。ノブと保存済みの値はそのまま使える。

## 金管と打弦と膜鳴

[Parade.RPP](Examples/Parade.RPP) は 108 BPM の 4 小節。冒頭は金管の合間に打弦の和音が入る。3 小節目の前半は打弦が旋律を引き継ぎ、最後は音程の違う太鼓を連打して全員で止まる。各音源は 8 音まで同時に演奏できる。

- **Pudding Brass**（1 番）は唇の振動と管から戻る波を使う。Fanfare で長い音を伸ばし、Breath で息の強さ、Lips で唇の閉じやすさを変える。Bell を下げると高域が丸くなる。
- **Pudding Piano**（2 番）は弦の振動を 12 成分に分けて鳴らす。Grand で Hammer を下げると柔らかい打音になる。Strike は弦を叩く位置。Stiffness を上げると弦の硬さに応じて高い成分ほど整数倍より上にずれる。
- **Pudding Drum**（3 番）は円い膜の 6 つの振動を重ねる。Tom で Rim を上げながら同じ鍵盤を繰り返し叩くと、中央から縁へ打点が移る。Mallet はばちの硬さ、Ring は高い成分の残り方。4 番の Biscuit をミュートすると聴き取りやすい。

打弦と膜は打鍵時に硬さと位置が決まる。Decay は押鍵中の減衰、Release は離鍵後の余韻を調整する。

## 管と擦弦

[Arco.RPP](Examples/Arco.RPP) は 1 小節目が **Pudding Cello**、2 小節目が **Pudding Viola**、3 小節目が **Pudding Violin**。それぞれ低・中・高音で同じ音型を弾き、4 小節目から重なる。楽器はトラックごとに選ぶ。音域での自動切り替えや発音制限はない。

Cello は太い弦の滑り出しを丸くし、Violin は弦の往復を 1 サンプルに 4 回計算して高域の減衰を抑える。Viola は従来の中音域の設定。各楽器の **Body** を上げると、その楽器の範囲で共鳴が低い帯域に移る。

旧 Pudding Strings はファイル名とノブの順序を維持して Viola に改名した。既存曲の旧 Cello 音色もそのまま Viola で開く。専用の Cello を試すには別トラックに追加し、Arco 音色で同じ MIDI を鳴らして比べる。

[Rosin.RPP](Examples/Rosin.RPP) の 1 小節目は Viola のまっすぐなロングトーン。2 小節目は同じ音を伸ばしながらモジュレーションホイール（CC1）を上げ、音を切る前に戻す。後半は Cello が別のタイミングで揺れる。自分で弾くときも、まずホイールを下げて弓が弦を捉える音を聴き、そこから少しずつ上げてみよう。

擦弦 3 種は弓に弦が付いて動く状態と、弓から滑る状態を行き来する。滑った直後は弦が弓に付きにくくなる。弦が駒を動かすと、胴の振動も駒を介して弦に戻る。

擦弦 3 種のビブラートはチャンネルごとに最大 ±28 セント。既存曲の CC1 にも反応する。弓の擦れは Pressure と音の立ち上がりに応じて変わり、同じ打鍵でも毎回少し違う。

[Serenade.RPP](Examples/Serenade.RPP) は 108 BPM の 4 小節。最初の旋律を 1 番の笛、次の小節で 2 番のシングルリードが同じ強弱で吹く。後半は二声に分かれる。3 番をソロにすると、弓の切り返しが聴き取りやすい。

- **Pudding Flute** は開管を一周する波に息を加える。Silver で Breath を上げ、Air で息のざらつき、Edge で高音の明るさを調整する。
- **Pudding Clarinet** は半周期で反転する波とリードの開き具合で奇数倍音を強調する。Cane を長く伸ばし、Breath を保ったまま Reed で音の詰まり方、Bore で管の高域の減衰を変える。
- **Violin、Viola、Cello** は弓の位置から駒と弦の端へ向かう二つの波を使う。Viola で Speed と Pressure を交互に動かす。Contact を下げるほど駒寄りになる。弓圧と速度の組み合わせによって音がかすれたり途切れたりする。

各 8 音。Attack は息や弓が立ち上がる時間、Release は離鍵後の余韻。実楽器の寸法を簡略化したモデルなので、極端な高音や弱い入力では音程や発音が不安定になることがある。

## Pudding Guitar と Pudding Mallet

[Dulcet.RPP](Examples/Dulcet.RPP) は 108 BPM の 4 小節。1 小節目の弦と 2 小節目の打音が同じフレーズを弾く。3 番のベースをミュートすると、旋律の余韻を比べやすい。どちらも外部サンプル不要の 8 音ポリフォニック音源。

**Pudding Guitar** は弦の振動を短いディレイに循環させる。Wire で Pick を端から中央へ動かして弾き直すと、倍音のバランスが変わる。Hardness で弾き始めの硬さ、Damping で高音の減衰を調整する。

**Pudding Mallet** は打撃で 4 つの振動を起こす。Maple から Metal を上げて同じ鍵盤を叩くと、木から金属へ響きが変わる。Strike は叩く位置、Hardness はばちの硬さ。高音では再生帯域を超える成分が減る。

両方とも Decay は鍵盤を押したままの減衰の目安。短いノートの余韻は Release で調整する。

## Truffle と Torte

[Counterpoint.RPP](Examples/Counterpoint.RPP) は 112 BPM の 4 小節。1 番の Truffle が短く跳ね、2 番の Torte が和音で応える。3 番のベースも Torte。どちらも MIDI で 8 音まで同時に演奏できる。下段の ADSR と Level が音全体に効く。

**Truffle** は正弦波 4 基の線形 FM。A は常に出力し、B・C・D は Out か自分より前の 1 基に送る。複数を同じ送り先にまとめられる。Ratio は鍵盤の周波数に対する倍率。Level は Out なら音量、それ以外は変調の強さ。Decay を右端の Hold にするとその発振器は減衰しない。Index は全体の変調の深さ、Feedback D は D 自身への戻し量。高音で深く変調すると折り返しが聞こえる場合がある。

**Torte** は 1〜16 倍の周波数の正弦波を足す。棒を上下にドラッグして各成分の強さを変える。1 が基音。Tilt で高次の倍音をまとめて増減し、Damp を上げると高い成分から早く消える。高音域では再生できない倍音を除く。Reed で偶数番を足すと音の空洞感が薄れる。

## Biscuit

[KitFlight.RPP](Examples/KitFlight.RPP) では同じ MIDI が 1 小節ずつ、粗い 8 ビットの **Crisp**、低音が長く残る **Deep**、木のように短く響く **Dry**、金属的な **Alloy** の順に鳴る。40 音すべてをコードで生成する。

[Glasshouse.RPP](Examples/Glasshouse.RPP) の 1 番をミュートすると、旧 Molasses と同じ Churro のベースと Biscuit の 4 小節を聴ける。Dry を軸にキックは Deep、クラップは Crisp、ハットとベルは Alloy。キックの減衰を延ばすと、ベースとの重なりが変わる。

- [Biscuit.RPP](Examples/Biscuit.RPP) では内蔵ビートを再生しながら左上でキットを替えられる。パッドを押し、ステップ上の **Kit** で追従、音色名で固定。下線が固定の目印。**All follow kit** で固定を一括解除する。
- **Kick / Snare / CH / OH** を選ぶと左上に調整バーが出る。左右ドラッグでキックの減衰、スネアの胴鳴り、開閉別のハットの明るさを調整し、ダブルクリックで 50% に戻す。次の打音から反映される。
- **Pattern** は REAPER のテンポに同期する。パッドを押して音を選び、下のステップをクリックすると通常、アクセント、休符の順に変わる。Shift + クリックでゴーストノート。ステップを編集すると自動で Pattern に切り替わる。
- **Load** で Four Floor、Pocket、Fill または Clear を選ぶと全パートを書き換える。FACTORY の音色変更では打ち込みを保持する。Swing は内蔵パターンにだけ効く。
- **MIDI** が新規挿入時の初期設定。パッドの左から順に 36、38、39、42、46、43、50、37、56、49。CH で OH の余韻を止められる。

## 帯域とステレオ

[GingerSnap.RPP](Examples/GingerSnap.RPP) は Biscuit のビートに Assort の **Ginger Snap** をかけたデモ。再生しながら Mix を 0% と 100% で切り替えて聴き比べる。Assort と Charlotte の **Factory presets** からも呼び出せる。

| マクロ | 上げるとどうなるか |
| --- | --- |
| 1 | Brittle が打音の立ち上がりを強める |
| 2 | Nougat の低域のしきい値が下がり、キックの胴鳴りを抑える |
| 3 | Sherbet がハイハットなどの強い高域を抑える |
| 4 | Fondant が 130 Hz を境に低域の左右差を減らす。広がりのある素材で試すと分かりやすい |

- Strudel は 1 次のクロスオーバー。Low と High が各 100% で原音になる。Assort で低域と高域を別々に加工するには、同じ Split の Strudel を並列 2 レーンの先頭に置く。等ウェイトの平均を補うため、片方は Low 200%、High 0%、もう片方は Low 0%、High 200% にする。
- Nougat は 2 帯域で独立に圧縮し、Ratio と Release は共有する。Quince は Frequency 付近がしきい値を超えたときに最大 Range だけ下げる。More で Q を調整できる。Sherbet は高域だけを同様に抑える。
- Domino は L/R と M/S を相互変換する。1 台目の First は Mid、Second は Side の出力ゲイン。2 台目ではそれぞれ L、R になる。両方を Init で直列にすると原音に戻る。
- Taffy は左右を個別に 0〜20 ms 遅らせる。広げた音はモノでも確認する。

## 空間と特殊処理

[CafeCreme.RPP](Examples/CafeCreme.RPP) は 100 BPM の 4 小節。ベースと Biscuit のビートを残し、Scone のコードだけを共有ラック **Cafe Creme** に通す。まず Macro 2 をゆっくり動かすと母音が変わる。Macro 1 はアンプの歪み、3 は回転速度、4 は残響の量。デモは内蔵 Room を使い、外部ファイルに依存しない。

- Chime は Root とその 1.5 倍、2 倍の周波数に共鳴する。短い打音で Focus を上げると余韻を聴き取りやすい。
- Eclair の Vowel は 0、25、50、75、100% で A、E、I、O、U を通る。Shift で 3 つの共鳴点をまとめて移動する。
- Roulade は Split の上下でドラムとホーンを別々の速度で回す。Depth は左右の音量と到達時間の揺れを変える。
- Brioche は 2 倍オーバーサンプリングのアンプ。Bias で非対称な歪みを加える。単体とラックの両方で 16 サンプルを遅延補償する。
- Chantilly は 12 帯域のボコーダー。Key 0% では入力 1/2 の音量変化で内蔵のノコギリ波を鳴らす。別トラックの声を 3/4 に送り、Key を 100% にすると、声で 1/2 のシンセを喋らせられる。ラックでは **More > Key** を使う。3/4 が無音のときは外部キーの処理音も無音になる。
- Ganache は初期状態で短いキャビネット IR（Cab）をコード生成する。外部 IR は File、残響を合成するときは Mousse を使う。モデルの変更時は残響をリセットする。ラックでは Model ボタンから選択し、変調先には Trim と Mix を使う。

### 音を測る、整える

[Soundcheck.RPP](Examples/Soundcheck.RPP) を再生すると Biscuit のドラムが 4 小節鳴る。キックは Deep、スネアは Crisp に固定し、ほかはキットに追従する。FX チェーンの Loupe と Scale を切り替えて確認する。どちらも音を変更しない単体メーターで、曲全体ならマスターの最後に挿す。

- **Loupe** は左右のパワーを平均したスペクトラム。グラフにカーソルを置いて周波数とレベルを読む。Hold で表示を止め、Live で戻る。下限は −120、−96、−60 dBFS から選ぶ。
- **Scale** は直近 400 ms、3 秒、積算の LUFS と左右の最大トゥルーピークを表示する。曲頭で Reset meter を押す。Target は目印で、音量は変わらない。積算には 0.1 LU 刻みの近似を使う。規格適合試験は未実施。
- **Skim** は直流や超低域をカットする。**Decaf** は電源ハムの基本波とその倍音を狙う。**Clarify** は左右を連動させた 8 帯域のエキスパンダーで、小さな音を抑える。余韻が途切れる場合は Range を下げる。3 種とも単体、Assort、Charlotte で使える。

[名前と役割の一覧](Effects/Names.md) ・ [FX の対応表](Effects/FX.md)

### Ganache で外部 IR を使う

単体版は波形表示、Assort と Charlotte は選択した Ganache の編集パネルに WAV をドロップする。Model が File に切り替わる。**Embedded** が表示されたら曲を保存する。元 WAV は再生に不要。ラック内の File は同じ IR を共有する。

差し替えは新しい WAV を再ドロップする。読み込み失敗時は直前の素材を保持し、素材がなければ原音を通す。**旧版でドロップした絶対パスは復元しない。** 旧曲は元の IR を再ドロップし、別名で保存する。

一覧から選ぶ場合はリソースフォルダの `Data/amp_models` に WAV を置く。埋め込み後は **List** で一覧を表示し、別の候補を選ぶ。同じ候補の再取り込みには **Read list** を使う。読み込みに成功するとその音も曲に保存される。

[Pantry.lua](Actions/Pantry.lua) は別の RPP から IR または Churro の編集点を取り出す任意のアクション。[手順](Actions/README.md) に従って新しいトラックに取り込むか、IR を WAV に書き出す。再生にスクリプトは不要。

プロジェクトのレートに変換後、393,216 フレームまで使える。48 kHz で 8.192 秒、96 kHz で 4.096 秒。長い素材は末尾を切り、単体で TRUNCATED、ラックで切り詰めたフレーム数を表示する。

**IR channels** は Stereo で左の反射を左入力に、右の反射を右入力に適用する。左右の音量差は保持する。以前の左右平均を使う場合は Mono sum を選ぶ。ラックではファイルとこの設定を共有する。取り込み時のステレオを保持し、レートを変更した場合は保存した PCM を線形補間して同じフレーム上限を適用する。埋め込みにより RPP と Undo が大きくなる。再読込時には古い残響が消え、長いファイルでは一瞬音が途切れることがある。

[Glasshouse.RPP](Examples/Glasshouse.RPP) は Churro の短い和音とベース、Biscuit のビートを使った 4 小節。1 トラック目の Ganache で Mix を 0% から 55% に上げ、和音の輪郭の変化を聴き比べる。

旧版の Room・Hall と音色 Parlour・Gallery は廃止した。単体版の Model は Cab = 0、File = 1。ラックは正規化値 0.5 以上で File になる。旧曲は Model とオートメーション、読み込む IR を確認する。

## 時間と音程

[SugarRush.RPP](Examples/SugarRush.RPP) は 120 BPM の 4 小節。Scone のリードだけが **Sugar Rush** を通る。Macro 1 で 3 本のタップ、2 で逆再生、3 で粒状の残響を増やす。音が鳴った直後に Macro 4 を 50% 以上にすると直前の 16 分音符を反復する。ダブルクリックで解除。デモではラックの Output を +12 dB にしている。

- Madeleine は ms 指定のディレイ。Millefeuille の More で 2、3 本目の時刻と左右の広がりを調整できる。Tatin は短い区間を逆向きに重ねる。Feedback は最大 92%。遅延の上限は 159998 サンプル、Tatin の Slice は最大 79998 サンプルなので、高いサンプルレートでは設定より短くなることがある。
- Macaron は単声、Opera は 2〜4 声の移調。各声は ±12 半音（単体版は 0.1 半音刻み）。声数を選び、共通の Window と Mix を調整する。ラックでは More に Window と追加声がある。旧 Balance は Voice C に変更。以前の 2 声は均等配分になるため、旧 Balance のオートメーションは見直す。短い窓を重ねる方式で、フォルマント補正や調性の自動判定は行わない。Fizz は各周波数に同じ Hz を足す。
- Bonbon は 1 拍を四分音符として区間を反復。Gelato は固定した断片を重ねて音を伸ばす。どちらも Hold が 50% 以上で録音済みの区間を保持する。履歴が短いときは必要な長さを待つ。長さの変更は次の捕捉時に反映。保持した音声はプロジェクトに保存されない。
- Confetti は入力を録音し続け、Lookback で指定した過去の位置から音の粒を取り出す。Scatter で読み出す時刻をばらつかせる。

## ダイナミクス

[SugarDip.RPP](Examples/SugarDip.RPP) を再生すると、Key の短い低音に合わせて Chords の和音が沈む。
Assort の Press を選び、REDUCTION で圧縮量を確認できる。Macro 1 を 0% から 100% へ上げると
原音に戻り、Macro 2 を上げると後段の Shard に強く入力する。REDUCTION は Mix で原音を戻す前の値。
ラックの **Factory presets → Sugar Dip (key 3/4)** にも同じ設定を収録した。

自分のトラックで試す手順

1. 和音を鳴らすトラックを 4 チャンネルにする。低音側の 1/2 から和音側の 3/4 に音声を送り、MIDI は送らない。
2. 単体の Press で **Duck** を選ぶ。Assort と Charlotte では Press の名前の右にある **Main** を **Key 3/4** に切り替える。
3. Threshold を下げて沈み込みを深くし、Release で戻る速さを決める。デモの単体 Press は比較用にバイパスしてある。試すときはラック側の Press をオフにする。

| モジュール | 使いどころ |
| --- | --- |
| Shell | Gate は小さい音を Range の分だけ下げる。Expand はしきい値を下回るほど Ratio に従って下げる。Hold で短い隙間をつなぐ |
| Crown | 左右連動でサンプルピークを Ceiling 以下に抑える。先読みなし。トゥルーピークは保証しない |
| Shard | 左右独立で波形をクリップする。Softness が 0% なら硬く、上げるほど早く丸め始める。オーバーサンプリングなし |

## 音色と動き

[HoneyTwist.RPP](Examples/HoneyTwist.RPP) は 100 BPM の 4 小節。3 本目の Biscuit と 4 本目の Churro がリズム隊。最初の 2 本を順にソロにすると、短いフレーズと和音で揺れの違いを聴き比べられる。
Assort と Charlotte の **Factory presets** からも両方のラックを呼び出せる。

| トラック | Macro 1 | Macro 2 | Macro 3 | Macro 4 |
| --- | --- | --- | --- | --- |
| Honey Twist | Palmier の Drive | Flan の Depth | Honeycomb の Frequency | Toffee の Drive |
| Reel Cream | Jelly の Depth | Blancmange の Wow | Blancmange の Flutter | Toffee の Drive |

Honey Twist は Palmier の後で Flan と Honeycomb に分岐する。Macro 3 をゆっくり上げると共鳴する音程が動く。
Reel Cream は Jelly → Blancmange → Toffee の直列。Macro 2 で緩いうねりを作り、Macro 3 で速い揺れを重ねる。

- Flan と Honeycomb は Feedback を負にすると帰還の極性が反転する。
- Jelly は Mix 100% でビブラート、原音を混ぜるとコーラスのように響く。Depth はセント単位の目安。遅延の振れ幅は最大 10 ms なので、低速で深く設定すると頭打ちになる。
- Palmier は Drive で波形を折り返し、Round で角を丸める。Toffee は高域を強調してから飽和させ、強調分を戻す。どちらも Tone で高域を調整できる。
- 単体画面のグラフは変調や波形変換の模式図。音声の実測波形とは異なる。

## Assort

[PralineSundae.RPP](Examples/PralineSundae.RPP) では Caramel で歪ませた音を Popcorn と Mousse に並列で送り、Spatula でステレオ幅を整える。2 番は Biscuit の Deep、3 番は Churro のベース。
**Factory presets → Praline Sundae** から同じラックを呼び出せる。マクロの位置はホスト側に残る。

| マクロ | 操作先 | デモの初期値 |
| --- | --- | --- |
| 1 | Caramel の Drive | 15% |
| 2 | Popcorn の Mix | 45% |
| 3 | Mousse の Mix | 35% |
| 4 | Spatula の Width | 12% |

Popcorn は音符ボタンで拍を選ぶ。ラック版では片側 159998 サンプルまで（48 kHz で約 3.33 秒）。
上限に達すると **Rack time limit** と実際の時間を表示する。長い反響には単体版を使える。
Spatula ではピークと相関を確認できる。Caramel の遅延は並列レーンと全体の Mix で自動補正する。

[Coulis.RPP](Examples/Coulis.RPP) では Cassata → 単体 EQ の Coulis → Assort の順に通す。
FX チェーンで Assort を選び、Macro 1 で低域を削り、Macro 2 で高域の明るさを調整できる。
Sift を選ぶと左下の名前の右にモードが出る。ここで **High pass** を選べる。
Coulis は Bell、Low shelf、High shelf、Notch を切り替えられる。複数帯域を調整するときは必要な数だけ並べる。
Turntable、Press、Twist、Popcorn、Mousse、Caramel、Shell、Flan、Palmier、Blancmange、Toffee、Nougat、Quince の追加パラメーターは **More >** から開く。
保存形式は v4。旧形式を読み込むと初期パッチに戻る。

[Assort.RPP](Examples/Assort.RPP) を再生すると Cassata の後段に Assort が入る。
初期設定の Peach Melba では Macro 1 を上げると Sift のフィルターが開き、
Macro 2 を上げるとフィルターの原音が混ざる。Ripple の Depth は LFO A で動く。
Factory presets で Carousel（A の後で B と C を並列処理）、Sugar Glass（リング変調）、Empty rack も選べる。
プリセットを切り替えても外部のノブと配色は維持する。

- **+ Add effect** で各レーンに最大 6 個の FX を追加する。Sift、Ripple、Swirl、Donut、Turntable、Pinch、Coulis、Salt、Crumb、Press、Twist、Spatula、Popcorn、Mousse、Caramel、Shell、Crown、Shard、Flan、Jelly、Honeycomb、Palmier、Blancmange、Toffee、Strudel、Nougat、Quince、Sherbet、Brittle、Domino、Fondant、Taffy、Madeleine、Millefeuille、Tatin、Macaron、Fizz、Opera、Bonbon、Gelato、Confetti、Chime、Eclair、Roulade、Brioche、Chantilly、Ganache、Skim、Decaf、Clarify の 50 種。同じ種類も複数挿せる。
- 行を選ぶと左下で調整できる。左下の FX 名で置き換え、On でバイパス、**Edit** で上下移動、別レーンの末尾への移動、削除。移動時は変調設定も保持する。
- A〜D の 4 レーンは左から右へ、各レーン内は上から下へ進む。上部の境界ボタンをクリックすると、その左右が **Serial**（直列）と **Parallel**（並列）で切り替わる。左下の SIGNAL FLOW で全体を確認できる。
- 並列で結んだレーンは同じ入力を受け、次の直列レーンの手前で合流する。たとえば B+C と C+D を選ぶと A の出力が B、C、D に分かれる。空のレーンは原音を通す。
- **Weight** は並列グループ内の混合比。100 と 100 は半々、100 と 50 は 2 対 1。全て 0 ならそのグループは無音。旧 2 レーン形式の内部設定は読み込めない。
- **+ Add mod** で LFO、Sesame、Icing、Ratio を合計 6 基まで追加できる。A〜F の空き枠を順に使う。x で削除すると、その枠を参照する FX と Ratio の接続も外れる。
- **LFO** は名前を押すと波形を拡大し、Hz / beats、Phase、Bi / Uni を編集できる。Charlotte の Global と同じ操作で、全レーンが同じタイミングで揺れる。
- **Sesame** は 1〜16 ステップ、**Icing** は 64 点の曲線。名前で編集画面を開き、ドラッグで描く。ダブルクリックで 1 点、Clear で全体を中央に戻す。beats を上下にドラッグして 1 周を 0.25〜16 拍に設定する。再生中は曲位置に同期し、停止中も進む。Done で一覧に戻る。
- **Ratio** の A と B は Zero、Macro 1〜8、自分より前の枠から選ぶ。掛け算、足し算、引き算、最小、最大、平均に対応。マクロは 0〜1、波形と演算結果は −1〜1。Ratio を重ねて複数の変調元を 1 つのノブに送れる。
- **+ Mod** で変調元を選び、深さの右の **+** で最大 4 つまで重ねる。**Edit** で一覧を開き、各行の深さを正負の両方向にドラッグする。**Del** はその行だけ解除する。短い縦線は変調後の値を示す。数値は上下ドラッグ、Shift で微調整、ダブルクリックで初期化。
- REAPER には Input、Output、Mix、Macro 1〜8 を公開。内部設定はプロジェクトまたは REAPER の FX プリセットに保存する。

### Mille Stripe で試す

Assort の **Factory presets** または Charlotte 右上の **FX + Mods presets** から **Mille Stripe** を選ぶ。音を通して Macro 1 をゆっくり上げる。Sesame A の 8 ステップと Macro 1 を Ratio B で掛けた値が Sift の Cutoff を動かす。Macro 1 を 0 に戻すとカットオフの動きだけが止まり、Icing C の曲線による Resonance の変化は残る。

## 変調を試す

Sesame は 1〜16 ステップ、Icing は 64 点を直接編集できる。単体版の Cycle は 1 周の拍数。Icing は波形名から基本 5 波形と Draw を切り替えられる。Phase は開始位置。Beats の Song は曲位置に追従し、Free は連続、Note は最後の打鍵でリセットする。Hz では Free と Note が使える。Out は 1 本で、0〜100% をブロック単位で更新する。ダブルクリックで 1 点、Clear で全体を中央（Out 50%）に戻す。点はプロジェクト内に保存する。旧版の各点のオートメーションは引き継がない。旧版からのリンクは新しい Out につなぎ直す。

[Sesame.RPP](Examples/Sesame.RPP) では Sesame が 2 拍を 8 ステップに分けて Churro の Position を動かす。
Milk は Fold の Blend を周期的に動かし、Caramel を通した音と原音を行き来する。
同じ接続を作るには、同一トラックの FX チェーンで Sesame を Churro の前に置く。Churro の Position を動かし、Param → Parameter modulation/MIDI link で前段の Sesame の Out を選ぶ。MIDI ノートを弾き、リンクの Scale で動きの幅を調整する。

並列処理には 3/4ch が空いている 4ch トラックを使う。Flake → Caramel → Fold の順に置くと、Flake が原音を 3/4ch に複製し、Caramel が 1/2ch を加工する。Fold の Blend で加工音と原音を混ぜる。独立した音量で足す場合は Fold の位置に Batter を置く。

## 録った音を弾く

[AfterDinner.RPP](Examples/AfterDinner.RPP) は **Tiramisu** の6小節。冒頭はカップを模した合成音の弱打と強打。MIDI 60 以上では強さ 90 から短い打音が重なる。3小節目から Scone と Biscuit が入る。

**保存形式は v4 のみ対応。** v1〜v3 のマップは初期音色 After Dinner に戻る。旧プロジェクトで作った音色を残す場合は、旧版で v4 に変換してから開く。

- **Factory / Map** で全域の Init、初期状態の After Dinner、左右に広がる Duet、交互発音の Carousel、奏法を重ねた Affogato を選ぶ。マップ全体が置き換わるので自作の楽器は先に保存する。
- 中央の行か左の矩形を選ぶ。重なる場所はクリックで順送り。鍵盤の上側ほど強く試奏できる。
- **MAP** の ＋ / − で最後に弾いた鍵を中心に最大8倍まで拡大できる。倍率を押すと全域に戻る。拡大中は左右ボタンで半画面、ホイールで1オクターブずつ移動する。
- 青い印で和音の各鍵と強さを確認できる。**Follow** をオンにすると、次の打鍵から実際に鳴った最後の層を選び、一覧とマップが追従する。離鍵音では移動しない。手でゾーンを選んだり、スクロールや編集を始めたりすると解除される。
- 右の **ZONE** で分割・追加・削除・範囲編集を行う。**SPLIT POINT** の数値を上下ドラッグし、隣の **Split key / Split velocity** を押すとその値から新しい範囲が始まる。打鍵やマップの位置は **Use last hit** で取り込む。**+ Layer** は同じ範囲を −12 dB で重ねる。
- 選択中の行に WAV をドロップするとその行だけ差し替わる。右の **Sources** からも中央の素材一覧を開ける。右の数値は上下ドラッグ。Start / End はフレーム単位。発音中の音は打鍵時の設定を使う。
- 8打鍵と試奏1音、各4層、32ゾーン。内蔵4素材と追加7素材。1素材576,000フレームまで（48 kHz で12秒）。モノは M、ステレオは ST と表示し、左右の波形を上下に分けて再生時も保持する。初期状態では共有素材を一度だけ RPP に埋め込む。
- 左下 **SAMPLE** の青い端を横ドラッグして IN / OUT を決める。Shift を押しながらで1論理ピクセルにつき1フレーム。ダブルクリックでその端をリセット。表示だけをピークに合わせて拡大する。上の Attack、Release、Output は上下ドラッグ。
- **Affogato** では MIDI 60 を弱く押すと Velvet、強く弾くと Sugar Glass と Ceramic Cup が響く。強く弾いたまま MIDI 56〜67 を順に試すとガラスから陶器へ音色が移る。離鍵で短い Walnut が鳴る。
- 右の **Gate** を押してゾーンごとの奏法を選ぶ。Gate は離鍵で減衰、One shot は離鍵後も末尾まで再生、Release は離鍵時に一度だけ再生。ペダル使用時はペダルを上げたときに離鍵扱いになる。Release も打鍵時の強さ、マクロ、RR と4層の枠を使う。Loop をオンにすると Gate に戻る。
- **CROSSFADE** で Key と Vel の低い側（in）と高い側（out）のフェード幅を上下ドラッグする。0 は無効。隣り合うゾーンを12鍵重ね、低音側の Key out と高音側の Key in を両方12にすると等電力でつながる。分割した軸では、新しい境界の幅を0にし、外端の幅を各ゾーンに収める。もう一方の軸は変わらない。
- 右の **Loop** で IN から OUT の手前までをリリース中も繰り返す。隣の数値で継ぎ目のフェードを 0〜200 ms から選ぶ。上限は区間の半分。重ねた冒頭は次の周回で飛ばす。
- **RR** を同じ番号（1〜8）にしたゾーンは、鍵と強さが合う再生可能な候補から順番に一つずつ鳴る。順番は鍵ごとに管理する。画面鍵盤と MIDI はそれぞれ独立して進み、Panic で両方が先頭に戻る。Off は毎回重なる。**Carousel** で同じ鍵を連打すると Ceramic Cup、Walnut、Sugar Glass が交代し、長押しすると Velvet が伸びる。
- 中央の **Sources** では **Play** で元の音を試聴し、素材名で選択ゾーンだけを差し替える。IN / OUT は全長に戻り、Root、鍵域、音量、マクロは維持される。**Refs** の数字で使用ゾーンを巡回する。参照数ゼロの追加素材は再利用や再読込で消える。
- **Factory** は Ceramic Cup（陶器）、Walnut（短い木の打音）、Sugar Glass（ガラスの響き）、Velvet（柔らかい持続音）。全て C4、48 kHz、1.2 秒の合成素材。プロジェクトには ID だけを保存する。
- 取り込み後に波形下の **Embedded** を押すと **Linked** になり、共有する全ゾーンが絶対パスで外部音声を参照する。配布時は埋め込み推奨。埋め込み保存後は元のファイル名だけを保持する。
- Tiramisu・Tart・Granita の保存方式は **Embedded**（初期値、曲に埋め込み）と **Linked**（外部参照）の 2 種類。旧 Relative は Linked と表示し、保存済みの相対名で読み込む。別の環境で使う場合は同じ Data 配下に素材を用意するか、元の環境で埋め込みに戻して保存する。
- リンク切れや長さ・レート・チャンネル数の変更時は該当素材だけ無音になる。**Relink all refs...** を押して同じフレーム数・レート・チャンネル数の WAV をドロップすると全参照を再接続する。内容の同一性は検査しない。通常のドロップは選択中の1ゾーンだけを新しい埋め込み素材に替える。
- 右の **Show macros** から Gain、Pan、Tune にそれぞれ M1〜M8 を一つ選び、右隣で変化量を指定する。下の M1〜M8 は全ゾーン共通で REAPER からも操作できる。次の打鍵から反映。

[Prism.RPP](Examples/Prism.RPP) は前半が Tart、後半が Granita。同じ短い弦の音を内蔵している。
Tart は In〜Out の範囲で Start から順再生・逆再生・反復できる。Scrub を選んで打鍵し、Position を動かすと波形を直接たどれる。Granita は Position 付近を 2 粒ずつ重ねる。
Grain は 1 粒の長さ、Root は録音した音の基準 MIDI 番号。両方とも 8 声。

音声ファイルを FX 画面にドロップすると先頭の 1 ファイルを取り込む。ステレオは左右を平均する。元のレートで先頭 768000 フレームまで（48 kHz で 16 秒）。上限を超えた場合は長さに trim と表示する。読み込めないファイルで差し替えた場合は元の音を維持する。

- **移動時の注意**　REAPER 7.35 の「Copy all media into project directory」で、Tart 専用のリンク素材はコピーされなかった。同じ WAV を通常アイテムでも使用している場合も Tart の参照は更新されない。持ち運ぶときは移動前に Embedded に戻して保存する。
- **Embedded** が初期設定。音をプロジェクトに埋め込むので、別の PC でも再生できる。再び開くと元のファイル名は残らない。
- **Embedded** を押すと **Linked** に切り替わり、音の代わりにファイルの絶対パスを保存する。再度押すと埋め込みに戻る。共有時はパスに含まれるユーザー名などに注意する。
- **Reload** で同じファイルを読み直す。Linked のままプロジェクトを開いて Missing file が出たら、元の場所に戻して Reload を押すか、新しいファイルをドロップする。差し替え後も Linked のまま。

入力音を録る場合は音源の後段に追加し、再生中に Capture を押す。
現在のサンプルを置き換えるので、残したい場合は先にプロジェクトを別名保存する。
Stop または最長 4 秒（上限 768000 サンプル）で録音が終わる。
録音中は原音を通し、終了後は新しい MIDI ノートで録音を鳴らす。
録音はモノラルで REAPER プロジェクトに保存する。Factory はノブだけを変更する。

## Churro で波形を動かす

[Churro](Examples/Churro.RPP) を再生すると、2 つの和音を伸ばしながら MIDI CC1 が波形を往復させる。
Classic の Position は Sine → Reed → Hollow → Glass を連続的に補間する。モジュレーションホイールを上げると
Position の設定値から 100% に向かう。全域を試すには Position を 0% にして弾く。

[Candles.RPP](Examples/Candles.RPP) では **TABLE → Petit Fours** を選んである。25 枚の波形を斜め上から見ると、二段のケーキと 3 本のろうそくになる。再生するとオレンジの線が CC1 に合わせて動く。線はその位置の波形を示し、高音域では発音時に倍音を減らす。

TABLE から Classic、Mille Crepe、Caramel、Rock Candy、Raspberry、Petit Fours を選べる。単体版で FACTORY を選ぶと Classic に戻る。Charlotte では Cinnamon の行ごとに選び、**Expand table** で拡大し、**Controls** でノブに戻る。Patisserie では各 Cinnamon の PARAMETERS 右上で選ぶ。

### 自分の波形を作る

Churro 単体版、Charlotte、Patisserie には、それぞれ内蔵 6 種とは別に編集用の **User** が 1 つある。ファクトリー波形はすべてコードで生成する。

- **描く**　内蔵波形を Position で選び、**Draw copy** でその一断面をコピーする。ドラッグして離すと音が変わる。ダブルクリックで 1 点をゼロに、Clear で 1 枚を消音。Duplicate は末尾に複製し、Delete は選択中の 1 枚を取り除く。Done で立体表示に戻る。
- **読み込む**　1 周期なら **Single cycle**（4〜4096 サンプル）。連結した波形なら 1 周期の長さを 32〜4096 の 2 の累乗から選び、モノ WAV を画面にドロップする。最大 25 枚、末尾の端数は unused に表示。たとえば 2,048 サンプル × 8 枚なら **2048 samples** を選ぶ。長い録音からの自動音程検出は行わない。
- **弾く**　Position または CC1 で先頭から末尾までを連続的に動かす。**Edit frames** の左右ボタンで描きたい波形を選ぶと Position も移動する。1 枚だけなら Position で音は変わらない。
- **単体版で切り替える**　**User > Factory** と **Return to User** で往復できる。新しい WAV の読み込み成功時と **Replace User** は、既存の User を置き換える。

**Charlotte と Patisserie** では Cinnamon の波形表示にモノ WAV（4〜4096 サンプル）を直接ドロップできる。拡大表示でも常に 1 周期として取り込み、成功するとその発振器が User に切り替わる。失敗時は元の波形を保ち、理由を短く表示する。複数周期の取り込みや描画には波形メニュー横の **Edit** を開く。Draw copy または WAV のドロップで User を作成すると、同じシンセ内の別の Cinnamon でも波形メニューから User を選べる。編集・差し替えは User を選んでいる全台に反映される。Position、変調、発振位相は個別。すべての Cinnamon を外しても User は曲に残る。別のトラックやシンセとは連動しない。

曲には 1 枚あたり 64 点を保存する。元 WAV は不要。発音には DC を除いた第 16 倍音までを使い、高音ではさらに倍音を減らす。元の音声をそのまま再生したいときは Tart を使う。

開発用の試奏版は `python3 -B tests/cinnamon.py --demo` で一時フォルダに生成できる。Candles の 4 小節を使い、Biscuit と一緒に自作波形 9 枚を走査する。オプションを `--hosts` に替えると、Charlotte で 2 台の Cinnamon が同じ波形を別の音域で鳴らす SorbetWaves と、Patisserie で Macro 1 を試せる PralineWaves を生成する。

## Milk で Churro の音色を動かす

[Praline](Examples/Praline.RPP) は 100 BPM の 4 小節。最初の小節は Churro 単体、次は Milk の Out で Churro の Position を動かす。最後の 2 小節では Puff が打鍵に短いノイズを重ねる。3 トラック目で Puff をバイパスして聴き比べられる。

## 単体 FX で音程とリズムを組む

[SugarKeys.RPP](Examples/SugarKeys.RPP) では 1 本の長い C4 を REAPER のパラメータリンクで演奏する。Sesame のステップを描き替えると、音程とリズムが一緒に変わる。Biscuit は別トラックでドラムを担当する。

- **Tapioca** は Input の 50% を Center とし、0〜100% を ±Span の範囲に変換して音階に合わせる。Out は MIDI ノート番号を 127 で割った値を百分率で出す。Tune は C4（60）からの差を ±24 半音に収めて Churro の Tune に送る。MIDI ノートは生成しない。
- **Poppy** の Cycle は拍単位。Song は再生位置に同期し、Free はテンポに合わせて位相を進め続ける。Width を上げると音が長くなる。
- **Cutter** は Signal と Ref + Threshold を比較し、条件を満たす間だけ Out が 100% になる。デモでは Poppy を Signal、Sesame を Ref に接続し、Out で Salt の Gain を開閉する。Threshold を 12% から 40% に上げると休符が増える。

3 つとも入力音はそのまま通す。Out の更新はオーディオブロック単位。ブロックより短いパルスは取りこぼすことがある。サンプル単位での配線には Patisserie を使える。

## Sugar と Yeast を変調に使う

[SugarYeast.RPP](Examples/SugarYeast.RPP) では Sugar の三角波が Churro の Position を動かし、MIDI で起動した Yeast が Fold の Blend を動かす。各変調元の Out は同じトラックの後段 FX から REAPER の Parameter Modulation/MIDI Link で選べる。

- Sugar（Y）は鍵盤や ADSR を持たない発振器。初期状態の Ctrl は入力音をそのまま通す。+ Audio を選び 20 Hz 以上にすると同じ波を左右に加算する。Level は音声だけに効く。A3 Tone は 220 Hz の連続音。旧 MIDI 音源版の設定とは互換性がない。
- Yeast（H）は各 MIDI ノートの ADSR を計算し、最大値を Out に送る。ノートごとに変調先を分けるなら Patisserie の Yeast を使う。
- 単体版の Out は 0〜100% で、オーディオブロックごとに更新する。速い変調には Patisserie の内部配線を使う。

## トラックから Cassata を操作する

[CassataGarden.RPP](Examples/CassataGarden.RPP) では、
FX ウィンドウを閉じたまま Tone、Blend、Width、Motion を上下にドラッグできる。
Shift で微調整、ダブルクリックで 0% に戻る。各マクロの効き方は音色の変調設定によって変わる。

自分のプロジェクトでは FX チェーンで Cassata を右クリックし、
Show embedded UI in TCP（トラック）または MCP（ミキサー）を有効にする。
表示が小さいときはトラックやミキサーの高さを広げる。枠に合わせて横一列、2 × 2、縦一列に切り替わる。

## Cassata を弾く

[音色ガイド](#音色ガイド)の 30 音色を Cassata 用に調整し、新たに Sugar Sky、Lime Fizz、Velvet Bass、Ice Halo を加えた。
[Cassata Rush](Examples/CassataRush.RPP) は 128 BPM の 4 小節。Sugar Sky のリード、
Lime Fizz のパルス波の和音、Velvet Bass の低音、Ice Halo の分散和音を重ねた。
[Cassata Garden](Examples/CassataGarden.RPP) では Pad、Pluck、Bass の組み合わせを試せる。

**MAIN** では 8 音ポリの各音に OSC A と B を重ねる。Voices を 2〜5 にすると
Detune で音程差、Width で左右の広がりを調整できる。Pulse のときだけ Pulse width が現れる。
Sub は鍵盤の 1 オクターブ下の正弦波。Drive はフィルターの手前にあり、
音をまとめた後に Ripple のコーラス、Popcorn のテンポ同期ディレイの順に通る。

**MODULATION** の縦が変調元、横が変調先。たとえば Lime Fizz で LFO A 行の A PW 列を
上下にドラッグするとパルス幅の揺れが変わる。Shift で微調整、ダブルクリックでゼロに戻る。
A/B st は音程、Wid はユニゾンの幅。Random は打鍵ごとに変わる。

両画面の下にある 4 本のマクロは REAPER からも操作できる。FACTORY の 34 音色にはすべて割り当て済み。
Tone は明るさ、Blend は A/B の混ざり方、Width は広がりを調整する。
Motion は専用の「4 Motion x B」行に設定した変調の深さを変える。通常の LFO B 行は独立して動く。
Init では全マスが空になる。音色を選び直すとマクロは 0 に戻り、変調表も置き換わる。

旧 Mint のラックを使ったデモは Charlotte に移した。旧形式のプロジェクトを Cassata に直接読み込む機能はない。

## Charlotte Preview を弾く

[Charlotte Ribbon](Examples/CharlotteRibbon.RPP) は Biscuit と組んだ 100 BPM の 4 小節。**MACROS → Macro 1** を 78% から 0% まで下げてみよう。Sesame A と Macro 1 を掛け合わせた Ratio B が、左の Cinnamon の Position、ボイスごとの Sift の Cutoff、右の FX の Sift の Cutoff を一緒に動かす。0% でも Icing C による共振の変化は残る。

左の音源を編集しながら、右の **FX LANES** で発音後のステレオ信号を処理する。**A / B** と **C / D** は表示する 2 列の切り替え。4 レーンすべてが動作し、境目ごとに **>**（直列）と **+**（並列）を選べる。FX Mix を 0% にすると原音を確認できる。

1. 右下の **GLOBAL + FX → + Slot** から LFO、Sesame、Icing、Ratio を最大 6 個置く。
2. 追加行と FX は各パラメータの **+ Mod** で同じ変調元を選ぶ。右隣の深さを上下にドラッグする。
3. Osc A・B、最初の Flour と Sift、Output には左下の **MOD MATRIX** で **G: Ratio B** などを選び、行ごとに変調先と Depth を指定する。

**開発版の互換性**　Charlotte は保存形式 v15 専用。v14 以前の曲や FX プリセットは当時の版で開き、上書きしないこと。旧 RACK の発振器や接続の自動変換は行わない。

GLOBAL と 8 個のマクロは音源と FX で共有する。RACK の変調器は音源側で使う。**FX + Mods presets** は FX と GLOBAL をまとめて交換し、音源から旧 GLOBAL への割り当ても解除する。音源のマクロ割り当ては残る。

[新作デモ Charlotte Parfait](Examples/CharlotteParfait.RPP) は 100 BPM の 8 小節。
1 トラック目の右側に Ripple がある。Macro 1 を上げると Petals のフィルターが開き、
同時に Ripple のコーラスが深くなる。Mix の表示は基準値の 8% で、M1 の変調で最大 70% になる。
Petals の和音に Orchard のステップ音型が応える。2 トラック目の Macro 5 で低音を調整できる。

[Charlotte Garden を開く](Examples/CharlotteGarden.RPP) · [旧録音 Garden](Examples/MintGarden.wav) · [旧録音 音色ガイド](Examples/MintAudition.wav)

Charlotte は 8 音のセミモジュラーシンセ。デモは Peppermint の和音、Lime のアルペジオ、Cocoa のベースを
Charlotte だけで演奏する。[Scone Sprig](Examples/SconeSprig.RPP) は Scone の音色 Mint Sprig のデモ。

### 最初のパッチ

1. FACTORY → Init は空のレーンから始まる。**+ Saw oscillator** を押して鍵盤を弾く。
2. **+ Add → Sift** でフィルターを加えて Cutoff を下げる。さらに **+ Add → Oscillator** で 2 基目を加える。
3. Osc B の **Up** を押すと B もフィルターを通る。**Down** で元に戻す。**x** はその行を削除する。
4. Sift の行を選び、中央の **+ LFO → Assign → Cutoff** を順に押す。下段の Cutoff の深さを +45% に上げる。

**+ Add → Flour** でノイズを重ねる。最初の Flour は White、2 台目以降は Air で始まる。Soft は高域を、Air は低域を削る。Tone で境目を調整すると右の周波数特性も変わる。White は全帯域を通すため Tone を表示しない。

[Cacao・Almond・Ice](#cacaoalmondice-を鳴らす) も **+ Add** から選べる。

**+ Add → Oat** でステレオサンプラーを追加する。波形に WAV を落とすとその行だけが切り替わる。C4 が原速で、素材全体を順再生・逆再生・反復できる。Tune・Level・Pan・Start・Position の **+ Mod** で変調元を選ぶ。打鍵ごとに頭出しを変えるなら Start、発音中に波形を往復するなら Scrub にして Position に LFO を割り当てる。

**+ Add → Palmier** は上の行の音をボイスごとに折り返す。Drive で倍音を増やし、Round で角を丸め、Tone で高域を抑える。Mix で原音を混ぜる。和音全体をまとめて加工する場合は Assort FX に Palmier を置く。

**+ Add → Cinnamon** でウェーブテーブルを追加する。Classic の Position で Sine → Reed → Hollow → Glass を連続的に移動する。Position を 25% にして **+ Mod → Macro 5** を選び、深さを +75% にすると、Macro 5 を回すにつれて波形が Glass まで変わる。Tune と Level にも別々のマクロを割り当てられる。Pan は手動で調整する。

### グループで音を重ねる

[CharlotteDuo.RPP](Examples/CharlotteDuo.RPP) では A の Oat を Sift に通し、短い陶器音にした。B の Cinnamon は 155 ms で立ち上がり、鍵を離しても余韻が続く。Biscuit がリズムを刻む。A は **Direct**、B は **To FX** で Mousse に送っている。A の Oat を選び、Pan の右の **Direct** を **To FX** に替えると陶器音にも残響が付く。B を選び **AMP / GROUP B** の Release を短くすると違いが分かる。Macro 1 で B の波形を動かせる。

- **+ Add** は選択中のグループ末尾へ追加。**+ Group** は音源を選んで別のグループを作る。全体で最大 16 行。各グループの Envelope Out は行数に含めない。
- 各行の左端の文字から移動先を選ぶ。移動先の末尾に入る。Up / Down で同じグループ内の順序を変える。最後の行を取り除くとグループが消える。6 行目以降はページを切り替える。
- フィルターは同じグループ内で上にある行だけを加工する。中央の **AMP** で選択グループの ADSR と Gain を編集する。Pan は上の数値を上下にドラッグ。隣の **+ ADSR** で打鍵ごとの変調器を追加できる。
- 変調元 **Amp A** はグループ A 用の ADSR を参照する。A に音源がなくても変調用に動作する。全グループに共通の Output が掛かる。
- **To FX** はグループの音をまとめて FX に送る初期設定。**Direct** は FX と FX Mix を通らず、FX の遅延に合わせて最後に合流する。どちらも各グループの Gain と Pan が効く。
- **Mod only** はグループの音を出力から外す。別のグループの Oscillator で Audio in に指定した発振器は引き続き変調に使える。すでに FX に入った残響は自然に減衰する。

### 変調を割り当てる

右下の一覧から変調元を選ぶと、左下の編集欄が切り替わる。**Charlotte Duo** の Cinnamon を選び、中央の **+ ADSR → Assign → Position** を順に押す。Macro 1 に Env C が加わる。下段の A を上げると、和音でも鍵を押した時点からゆっくり音色が変わる。同じ変調元をもう一度 Assign するとその接続だけ外れる。

- **SYNTH** は Amp A と演奏情報。**RACK** の空き枠から LFO、ADSR などを追加する。中央の追加ボタンは最初の空き枠を使う。Step と Draw は中央で描き、Done で戻る。
- **GLOBAL + FX** と **MACROS** は FX にも使える。Assign の後に FX の + Mod または変調元名を押す。音源専用の変調元は全声を合算した後の FX には送れない。
- Global を名前付きのノブへ Assign すると MOD MATRIX の空き行を使う。4 行とも使用中なら既存の接続は保持される。

変調表は Osc A・B、最初の Flour（Noise）と Sift、Output に対応する。Osc A・B の Tune・Level・Pan、最初の Flour の Level、最初の Sift の Cutoff・Reso は、追加行と同じくノブ下の **+ Mod** から接続できる。専用枠の **Edit** は変調表と MATRIX の接続をまとめて表示し、元の値を直接編集する。最初の Flour の Tone と Sift の Mix は **+ Mod** で最大 4 個の変調元を重ねられる。White にしても Tone の接続は残り、Soft または Air に戻すと再び効く。変調表では深さ 0 で接続が消える。

1. **+ Add → Sift** で 2 台目を置き、Cutoff の **+ Mod → Macro 5** を選ぶ。下の **MACROS** で Macro 5 を選んで **Assign → Cutoff** でも接続できる。
2. M5 の右の数字を上下にドラッグして深さを調整する。初期値の +25% では Macro 5 を 0 から 100% にすると 2 台目の Cutoff が 1 オクターブ上がる。負の値なら下がる。
3. M5 をクリックして **None** で解除する。追加行を削除するとその行の接続も消える。

追加 Oscillator は Tune・Level・Pan、Flour は Level・Tone、Palmier は Drive・Round・Mix、Sift は Cutoff・Reso・Mix、Coulis は Frequency・Gain・Q に対応する。Notch では Gain を使わない。追加行の各項目には異なる変調元を最大 4 個まで重ねられる。

深さの右の **+** から 2 本目を追加する。接続が複数ある場合は **Edit** で一覧を開く。各行の深さは上下ドラッグで変更、ダブルクリックで 0、**Del** で解除。**Assign** で同じ変調元をもう一度割り当てるとその接続だけ外れる。4 本あるときに別の変調元を追加しようとすると、一覧が開いて既存の接続を選び直せる。

行を移動しても変調先は変わらない。Oscillator・Flour・Sift は行を削除するとその行の変調だけが外れる。置き直すと初期値から始まり、Undo なら接続ごと戻る。REAPER のオートメーションは専用枠に残り、置き直した行にも効く。

[Charlotte Prism](Examples/CharlottePrism.RPP) は 120 BPM、24 小節のエレクトロファンク。Charlotte の主旋律に Popcorn の付点 8 分ディレイをかけ、Scone のベースとコード、Biscuit のビートを重ねた。13 小節目の **Half time** から 17 小節目の **Full band** に戻るところで、4 本目をミュートするとタムのフィルが作る勢いを聴き比べられる。

1 本目の Charlotte で **MACROS → Macro 1** を上げると、04 のローパスと 05 のハイパスが逆方向に開く。04 の Cutoff で **Edit** を押すと Macro 1（+62%）と Env C（+15%）を個別に調整できる。05 の Cutoff は Macro 1（−55%）だけを受ける。

**Macro 2** を上げると、左に Osc A、右に 1 オクターブ上の Osc B が広がり、Flour のノイズが混ざる。**Macro 2 targets** から 5 本の接続を選んで各行へ移動できる。


オレンジの弧は変調できる範囲の目安。外側の点は直近に発音したボイスの値を示す。
MOD MATRIX の 4 本には演奏情報、Amp A、Global を選べる。複数のルートが同じ対象を動かすときは加算してから範囲を制限する。
Off で接続を休止し、負の Depth で向きを反転できる。Volume は元の音量を上限にするため、
Velocity や Wheel で音を絞る場合は負の値を使う。

| パート | 使い方 |
| --- | --- |
| OSC A / B | Off、正弦波、三角波、ノコギリ波、矩形波。Tune は半音、Spread はセント。Unison を 2 以上にして広げる |
| FILTER | Low、Band、High を切り替える。Noise は両発振器が Off でも使える |
| AMP / Env | AMP はグループの音量、追加した ADSR は任意の変調先用。どちらもサステインペダルに追従し、発音枠を再利用するときはゼロから始まる |
| RACK LFO | Hz と拍を切り替えられる。Free が初期値。Voice / Note で打鍵ごとに開始 |
| SOURCES | Amp A、Velocity、Wheel、打鍵ごとの Random、中央 C 基準の Key |
| 変調先 | Cutoff、Resonance、各発振器の Tune・Level・Pan、Noise、Volume |

### Factory の Macro を弾く

Charlotte Garden の最初のトラックで MACROS を開き、和音を伸ばしながら 1 Tone をゆっくり上げる。
Peppermint のフィルターが開いたところで 2 Blend を上げると、上のオクターブの三角波が前に出る。
最後に 3 Width で左右を広げ、4 Fade を上げ切ると音が消える。

| Macro | 通常の音色 | Rain / Steam |
| --- | --- | --- |
| 1 | Tone でカットオフと共鳴を連動。音色によって明るくも暗くもなる | Cutoff で帯域を移動 |
| 2 | Blend で A と B の音量を逆方向に動かす | Reso で共鳴を調整 |
| 3 | Width で A を左、B を右に広げる | Noise でノイズを絞る |
| 4 | Fade で消音まで絞る | 同左 |

30 音色とも初期値はすべて 0%。5〜8 は自由に割り当てられる。Init は 8 個すべて空。

### Macro で音色をまとめて動かす

1. Init に Oscillator を 2 個と Sift をこの順に追加し、下部の MACROS を開いて Macro 1 をクリックする。
2. Assign を押し、上の Cutoff をクリックする。下段の Cutoff に +25% と表示される。
3. 下段の B level を下にドラッグして −40% にする。鍵盤を押しながら Macro 1 を上げると、フィルターが開きながら OSC B が引っ込む。
4. REAPER の FX パラメータ一覧から Macro 1 を選んでオートメーションを描く。Macro 1〜8 はそれぞれ独立して制御できる。

SOURCES では Velocity などを選んで同じ手順で割り当てる。各変調元と各 Macro に対して 10 個の行き先を同時に使える。
選択中の接続先はオレンジの輪で示す。下段の各値は上下ドラッグで調整、ダブルクリックで解除。
Assign は 1 回ごとに解除され、接続済みのノブを指定するとその接続を外す。
MOD MATRIX の 4 本は独立しており、同じ組み合わせを追加すると深さが加算される。

追加の割り当てと深さはプロジェクトや REAPER の FX プリセットに保存される。
FACTORY の音色を選ぶと追加分と Macro の値はリセットされるので、自作の設定は先に保存しておく。

### 揺れの深さを演奏する

[Charlotte Expression](Examples/CharlotteExpression.RPP) を再生すると、4 つの長い音がそれぞれまっすぐ伸びてから
ビブラートが深くなる。MIDI のモジュレーションホイールで LFO C から両方の Tune に送る量を変えている。
MACROS の 5 Depth を上げると、今度は拍に合わせてフィルターも開閉する。

- RACK で LFO C を選ぶ。A tune、B tune の深さをそれぞれ +3% にすると最大 ±36 セント。
- 各深さの下の Direct をクリックして Wheel を選ぶ。代わりに Macro 5 などを選べば REAPER から深さを自動化できる。
- Direct に戻すには制御元のメニューから Direct を選ぶ。深さを 0 に戻すと制御元も解除される。
- LFO グラフ下の波形名から Sine、Triangle、Rise、Fall、Square を選ぶ。

深さを制御できるのは SOURCES の 50 接続と RACK の 60 接続。変調元 × 深さ × 制御元を各ボイスで加算する。
LFO など負の値も出す制御元は、負の区間で変調方向が反転する。

### 発振器を選ぶ

どの Oscillator も Tune の変調量は 100% で 12 半音。基準値と変調の合計は ±24 半音で止まる。以前の Osc A・B でこの範囲を超えていた音色は音程が変わる。

**GEN → + Add → Oscillator** で選択グループに加わり、すぐ弾ける。2 台目も同じグループに足せる。別の余韻で鳴らすときは **+ Group**。

[Charlotte Pollen](Examples/CharlottePollen.RPP) では、01 の Osc A を 02 と 03 が共有する。まず 02 の **Phase / from 01** の右の 100% を下げ、左の音が素直な正弦波に戻るのを聴く。03 の Ring を下げると右の音は掛け算前の音に戻る。

1. 受け側の **Audio in / Direct** から方式と送り側の行番号を選ぶ。グループを越えても、順番を入れ替えても接続は同じ発振器を追う。循環する候補は出ない。解除は **Direct**。
2. Phase は位相を最大 ±0.5 周期ずらす。Ring は波形同士を掛け、Linear FM は周波数を線形に変える。右の % を上下にドラッグして量を決める。Sync は送り側の先頭の Unison が一周した時点で位相をリセットし、音量にも変調量にも依存しない。
3. 送り側の **Mix** を **Mod only** にすると、行名に * が付き、変調だけが残る。変調信号は打鍵ごとに Level の後、Pan・グループ処理の前で分岐する。送り側を削除すると受け側は Direct に戻る。

[Charlotte Parfait](Examples/CharlotteParfait.RPP) の **Orchard** では、Osc A の Tune を Step D、Level を Env F、Pan を Draw E が動かす。Macro 5 を上げると、1 オクターブ下の Osc B が前に出る。両方の音を Sift に通した後に FX も重ねている。

### RACK で変調を組み合わせる

[Charlotte Mosaic](Examples/CharlotteMosaic.RPP) を開き、再生中に **Step D** を選ぶ。上の編集欄をドラッグして
フィルターのリズムを変えたら、**Draw E** を選んで長いカーブを描いてみよう。
**Math F** が D と E の平均を Cutoff に送る。MACROS の左から 5 番目（**5 Depth**）を
0% から 100% まで上げると、Step D の正のステップで音全体がリズミカルに途切れる。
最大のステップでは完全に音が引っ込む。同時に Math H が F の動きを OSC B の音量に加える。
この 2 経路は間接的な割り当てなので、ノブを選択すると上部に表示される。

C〜H の空き枠で **+ More...** を押すと 次の 4 種類を選べる。空きがないときは編集を保存してから Init で試せる。

| モジュール | 操作 |
| --- | --- |
| Random / Sample and Hold | Noise で周期ごとに新しい乱数を生成。Noise をクリックして入力を選ぶと、その値を一定間隔で取り込み、次の更新まで保持する |
| Step Sequencer | 1〜16 ステップ。左の steps で長さを選び、上下に描く。速度は 1 ステップ単位。音程やフィルターなどを動かす変調用で、ノートは生成しない |
| Draw LFO | 64 点の間を直線で補間し、最後から先頭へつなぐ。速度は波形 1 周単位 |
| Math | 上下の入力と中央の演算を選ぶ。乗算、加算、上から下を引く減算、最小、最大、平均。出力を −1〜+1 に制限する |

Step と双極の Draw では中央線が 0。ダブルクリックで 1 点を 0 に戻し、Clear で全体を消す。
ほかの枠やタブを選ぶと編集欄が切り替わる。速度の単位をクリックすると Hz と beats を切り替えられる。
テンポ同期は周期を合わせる方式で、再生位置には追従しない。

Math と Hold は既存の変調元、Macro、自分より左の枠を入力にできる。
入力に使っていた枠を削除すると Math は Zero、Hold は Disconnected になり、同じ枠を追加しても再接続されない。
各モジュールの出力は Assign からノブへ送るほか、ほかの接続の Direct から深さの制御にも使える。

### RACK で音ごとに表情をつける

[Charlotte Parfait](Examples/CharlotteParfait.RPP) の **Petals** をソロにして、和音の響きを聴いてみよう。
Env C が打鍵から 220 ms でフィルターを開き、Env D が 870 ms かけてビブラートを深くする。
後から弾いた音は、先に鳴っている音のエンベロープに影響しない。

1. 空き枠で **+ ADSR** を押す。C〜H の 6 枠には 6 種類のモジュールを混在できる。
2. A（Attack）、D（Decay）、R（Release）はミリ秒、S（Sustain）は %。数値を上下にドラッグして変更する。
   Shift で微調整、ダブルクリックで初期値に戻す。
3. **Assign** から Cutoff などを選ぶ。別の変調の深さを動かすには、その接続の **Direct** から Env C などを選ぶ。
   Petals では RACK の LFO E を選ぶと A tune と B tune に Env D が表示される。

サステインペダルを踏んでいる間は離鍵後も保持される。音の長さは左側の ADSR が決めるので、長い変化を聴くには左側の Release も延ばす。
Del でモジュールを削除すると、そのモジュールが深さを制御する接続も外れる。

### LFO の選び方

| 変調元 | 周期・同期 | 波形 | 位相・極性 | 打鍵時の動き | 送れる先 |
| --- | --- | --- | --- | --- | --- |
| RACK C〜H | 0.01〜32 Hz または 0.125〜16 拍 | 基本 5 種と Draw | Phase、Bi / Uni | Free または Voice / Note | 音源 |
| GLOBAL + FX A〜F | 0.05〜20 Hz または 0.25〜16 拍 | 基本 5 種 | 同上 | Global。全声で連続 | 音源と合算後の FX |

右下の一覧で LFO を選ぶ。速さは上下ドラッグ、波形は名前をクリック。単位を押すと Hz と beats が切り替わる。切り替え後は表示された値で周期を調整する。

**Free** は全声が同じタイミングで揺れる。**Voice / Note** は和音をずらして弾くと音ごとに揺れ始める。**Global** は打鍵でリセットせず、同じ波形で音源と FX の両方を動かせる。どの LFO も beats はテンポに追従し、曲位置には固定しない。

[CharlotteGlaze.RPP](Examples/CharlotteGlaze.RPP) は 100 BPM の 4 小節。Oat の **Position → 4 mods / Edit** で Global LFO A、Env C、Macro 1、Velocity の深さを調整できる。LFO A は FX の Sift Cutoff にも接続している。Macro 1 を上げると Oat の読み取り位置が手前へ移り、Sift が開く。Env C の深さを 0 にすると、各打鍵で始まる動きだけを止められる。Cinnamon が和音を、Biscuit がリズムを担当する。

**LFO IN** は RACK の LFO / Draw ごとに 1 入力。変調したい側を選び、**+ Source** から別の LFO、Draw、Step、ランダム Hold を選ぶ。Voice / Note なら Env や声別の LFO / Draw も使える。自己参照と循環する候補は表示しない。

- **Rate** は Hz・拍ともに速度を変える。深さ +100% で入力が −1 なら ¼ 倍、0 なら等速、+1 なら 4 倍。負の深さで反転する。0% は接続を残し、None で外す。
- **Restart** は入力が 0 以下から正になるたびに設定した開始位相へ戻る。最初から正なら初回も発火する。

[CharlotteSorbet.RPP](Examples/CharlotteSorbet.RPP) は Biscuit に合わせて低音を伸ばし、上の音をずらして重ねる 4 小節。4 拍の LFO D が Draw C の速度を揺らし、C が Cinnamon の Position と Sift の Cutoff を動かす。C の **Rate** を 0% にすると一定の 1.5 拍に戻る。**Voice / Note** を **Free** に切り替えると和音の揺れがそろう。

- **Phase** を上下にドラッグすると、波形の読み始めを 0〜359 度でずらせる。Voice / Note は打鍵ごとにその位置から開始する。
- **Bi** は −1〜1、**Uni** は 0〜1。Draw の中央線は Bi で 0、Uni で 0.5 に相当する。
- 波形名で **Draw** を初めて選ぶと現在の形を 64 点に写す。基本波形に戻しても描画は残る。**Done** で SOURCES に戻る。編集時は右下から Draw を選び直す。


[Charlotte Rack](Examples/CharlotteRack.RPP) では、LFO C の三角波が 1 拍ごとに Cutoff を動かす。
C の深さを 8 拍周期の E が制御するので、揺れが強まったり弱まったりしながら向きも入れ替わる。
H はテンポと無関係に 0.33 Hz で 2 つの発振器を左右逆に振る。

1. RACK で空き枠の **+ LFO** を押す。C〜H の 6 枠を自由に使える。
2. 波形名で形を選ぶ。数字の上下ドラッグで速度を調整し、Shift で微調整する。ダブルクリックで 1 に戻る。
   単位を押すと Hz（0.01〜32）と beats（1 周期あたり 0.125〜16 拍）が切り替わる。
3. **Assign** を押して光ったノブをクリックする。下段の深さを上下にドラッグし、必要なら Direct から別の制御元を選ぶ。
4. **Del** で削除を確定すると、その LFO の接続と、その LFO が深さを制御していた接続が外れる。他の枠の名前や設定は変わらない。

FACTORY で音色を選び直すとラックも初期化される。自作の構成は先にプロジェクトか FX プリセットに保存する。
追加 LFO の速度は音色に保存される。REAPER で深さを自動化する場合は Direct で Macro を選ぶ。

### 音色ガイド

[試聴 WAV](Examples/MintAudition.wav) は旧版の録音で、最初の 3 秒が旧 Init。現行の Init は無音。以後は各音色を 3 秒ずつ同じリズムで鳴らす。
REAPER からステレオで出力し、試聴用に 16 bit に変換した。音色間の音量差はそのまま残している。

| 開始 | 種類 | 再生順 |
| --- | --- | --- |
| 0:03 | Pad | Peppermint、Glacier、Linen、Lanterns、Haze |
| 0:18 | Bass | Cocoa、Rubber、Sub、Bark、Night Bus |
| 0:33 | Keys | Creme、Tines、Felt、Reed、Organ |
| 0:48 | Pluck | Lime、Bell、Droplet、Koto、Ice |
| 1:03 | Lead | Neon、Flute、Brass、Arcade、Ribbon |
| 1:18 | FX | Rain、Steam、Radar、Drift、Spark |

### 開発と検証

Effects ディレクトリをまとめて導入する。各機種の依存関係は JSFX 冒頭の import を参照する。
音色は [charlotte-bank.jsfx-inc](Effects/charlotte-bank.jsfx-inc) で定義する。
次の手順で保存値と実際の発音を検査できる。試聴プロジェクトの出力先には未使用の名前を指定する。

```sh
python3 tests/charlotte.py --audition /tmp/CharlotteTest.RPP
# REAPER で全体を Master mix、48 kHz、24 bit PCM、Tail なしで書き出す
python3 tests/charlotte.py --check-wav /tmp/CharlotteTest.wav
```

## インストール

1. REAPER の Options → Show REAPER resource path in explorer/finder でリソースフォルダを開く。
2. その中に `Effects/petit-fours` を作り、配布元の `Effects` の中身をまとめてコピーする。例として `Effects/petit-fours/cinnamon.jsfx` と `Effects/petit-fours/panel.jsfx-inc` が同じ階層に並ぶ。開発時は `petit-fours` を配布元の `Effects` へのシンボリックリンクにしてもよい。
3. FX ブラウザを更新し、`Petit Fours` で検索する。デモはこのフォルダ名で FX を参照する。
4. `Examples` は任意の場所にフォルダごと置く。[Glasshouse.RPP](Examples/Glasshouse.RPP) で Churro、Ganache、Biscuit を試せる。編集した曲は別名で保存する。
5. 任意で [テーマ連動](Actions/README.md#テーマ連動) を有効にする。配布元の `Actions/Theme Setup.lua` を REAPER のアクション一覧から一度実行し、Yes を選んで再起動する。Effects だけを導入すると JSFX は Chocolat 表示になる。

[FXCheck.RPP](Examples/FXCheck.RPP) では同じフォルダの [Sprout.wav](Examples/Sprout.wav) を使い、曲全体でエフェクトを試せる。
最初は原音に近い設定。Crumb の FACTORY から Arcade を選んで比較する。

## FACTORY プリセット

Assort 左下の Factory presets と Charlotte 右上の FX + Mods presets から Peach Melba、Carousel、Sugar Glass、Praline Sundae、Sugar Dip、Honey Twist、Reel Cream、Ginger Snap、Sugar Rush、Cafe Creme、Mille Stripe を選べる。Empty rack は全レーンを空にする。

FACTORY から音色を選ぶと、その製品の設定が切り替わる。Patisserie では配線も入れ替わる。
音色名が表示される製品では、現在の設定と一致するプリセット名をボタンに表示し、メニューではチェックを付ける。どれにも一致しないときは Custom と表示する。Init は初期値に戻す。現在の設定を残したいときは先に REAPER のプリセットとして保存する。
更新前の画面が残っている場合は JSFX を再読み込みする。Midnight Send は残響のみのセンド用。

| FX | プリセット |
| --- | --- |
| Biscuit | Arcade, Neon Room, Deep Pocket, Night Drive |

| Sugar | Ramp, Pulse, A3 Tone |
| Yeast | Snap, Rise |
| Syrup | Snap, Silk |
| Peel | Double, Swell |
| Tart | Low, Skip |
| Granita | Cloud, Frost |
| Tiramisu | After Dinner, Duet, Carousel, Affogato |
| Sprinkle | Scatter, Sample |
| Sesame | Ramp, Gate |
| Icing | Ramp, Gate |
| Ratio | Sum, Average |
| Tapioca | Rose Major, Black Sesame |
| Poppy | Quick Whip, Slow Fold |
| Cutter | High Shelf, Low Slice |
| Salt | Silence, Half |
| Flake | Dry, Light |
| Batter | Dry, Parallel |
| Fold | Center, Branch B |
| Churro | Opal, Porcelain, Obsidian |
| Patisserie | Praline Keys, Marble Swirl, Cup Keys |
| Puff | Brush, Fizz, Mist |
| Milk | Breath, Tide, Chop |
| Donut | Pulse, Copper, Glass |
| Glaze | Mist, Lagoon |
| Press | Glue, Snap, Parallel, Duck |
| Shell | Tight Kit, Soft Room, Breath |
| Crown | Catch, Velvet Bus, Loud Bite |
| Flan | Lemon Jet, Hollow Sweep, Quick Whip |
| Jelly | Silk Bow, Wiggle, Slow Bend |
| Honeycomb | Amber Strings, Glass Teeth, Hollow Key |
| Palmier | Butter Fold, Origami, Brass Leaf |
| Blancmange | Porch Radio, Loose Reel, Frost |
| Strudel | Bass Only, Air Only, Warm Shelf |
| Nougat | Kick Tamer, Silky Tops, Bus Glue |
| Quince | Box Control, Pick Edge, Ring Out |
| Sherbet | Soft S, Dark Hats, Silk Air |
| Brittle | Snap, Round, Short Room |
| Domino | Mid Focus, Side Lift, Narrow |
| Fondant | Sub Lock, Club, Soft Center |
| Taffy | Early Left, Early Right, Fine Align |
| Madeleine | Slap, Dotted, Last Train |
| Millefeuille | Triplet, Pan Parade, Courtyard |
| Tatin | Turn Back, Glass Rain, Inhale |
| Macaron | Octave, Velvet Bass, Double |
| Fizz | Slow Spin, Tin Roof, Low Orbit |
| Opera | Minor, Open Fifth, Wide, Seventh, Velvet |
| Bonbon | Flutter, Skip, Bar Half |
| Gelato | Ice Bell, Snow, Deep Frost |
| Confetti | Sparks, Paper Sky, Dust |
| Chime | Porcelain, Bronze, Tinkle |
| Eclair | Ah, Icy, Ooh |
| Roulade | Chorale, Fast, Wobble |
| Brioche | Clean, Crust, Char |
| Chantilly | Choir, Robot, Key 3+4 |
| Ganache | Full Cab |
| Skim | Offset, Subsonic, Rumble |
| Decaf | East Japan, West Japan, Fundamental |
| Clarify | Room Tone, Amp Hiss, Short Tails |
| Toffee | Honey Reel, Hot Print, Soft Cassette |
| Shard | Sugar Glass, Round Edge, Crackle |
| Coulis | Body, Clear, Glisten, Hollow |
| Sift | Velvet, Radio, Air |
| Swirl | Lean Left, Lean Right, Side / Mid |
| Crumb | Dust, Pocket Radio, Arcade, Broken Clock |
| Mousse | Drum Booth, Velvet Room, Silver Plate, Long Chapel, Midnight Send |
| Twist | Slow Orbit, Funk Keys, Low Tide, Laser Sweep |
| Cassata | [30 音色の再調整版と新作 4 音色](#cassata-を弾く) |
| Charlotte | [6 種類 × 5 音色](#音色ガイド) |
| Turntable | Slow Drift, Eighth Pulse, Hard Switch, Soft Shuffle |
| Ripple | Silk Doubler, Sea Glass, Worn Cassette, Deep Water |
| Caramel | Silk Bus, Warm Keys, Bass Ember, Drum Edge |
| Popcorn | Slapback, Triplet Run, Dotted Tape, Wide Quarter, Half Note Mist |
| Pudding Brass | Horn, Fanfare, Cup |
| Pudding Piano | Felt, Grand, Tack |
| Pudding Drum | Tom, Skin, Kettle |
| Pudding Flute | Silver, Bamboo, Fife |
| Pudding Clarinet | Cane, Velvet, Bite |
| Pudding Violin | Cantabile, Sul Tasto, Detache |
| Pudding Viola | Viola, Spiccato |
| Pudding Cello | Arco, Dolce, Marcato |
| Pudding Mallet | Maple, Bronze, Felt |
| Pudding Guitar | Nylon, Wire, Mute |
| Torte | Reed, Halo, Pluck |
| Truffle | Bonfire, Chimes, Silk |
| Scone | Glass, Reed, Root, Cloud Choir, Porcelain, Rubber Bass, Neon Lead, Reverse Bloom, Pistachio Tide, Sugar Pulse, Mint Sprig, Slow Blossom, Candy Rush, Fizzy Keys, Berry Wobble, Sugar Shards, Acid Peel, Prism Stack, Cocoa Drop |
| Pinch | Soft Trim, Half Level, Headroom, Quiet Check |
| Spatula | Mono Check, Side Check, Wide Glass, Narrow Bass, Swap LR |

## Milk

Milk は独立した LFO。音声はそのまま通し、Out をブロックごとに 0〜100% で更新する。
Free は Rate（Hz）、Sync は Cycle（拍数）で周期を決める。再生中の Sync は曲の拍位置に追従する。
Sine は正弦波、Tri は三角波、Gate は矩形波。REAPER のパラメータリンクから Out を選べる。

## Swirl と Donut

Swirl は左右の信号を回転させ、モノの素材なら正の角度で右へ寄せる。
Mix は回転角の割合。Side / Mid は左に差、右に和を出す。左右の二乗和は保たれるが、
片側のピークは最大約 3 dB 上がり得る。モノに畳んだときの音も確認する。

Donut は左右に同じ正弦波を掛けるリングモジュレーター。
Pulse は毎秒 4 回の音量変化、Glass は原音を残さず金属的な響きに変える。
高域の素材では和周波数がナイキスト周波数を超えると折り返しが生じる。

## 共通パネル

[テーマ連動](Actions/README.md#テーマ連動)を起動すると、REAPER が Petit Fours - Whipped Cream のときだけ全製品がライト表示になる。
それ以外のテーマや連動を使わない環境では Chocolat 表示。旧プロジェクトの FX 別 Theme 値とそのオートメーションは無効。音色やマクロの番号は維持している。
手動でコピーするときは [共通パネル](Effects/panel.jsfx-inc) など、各 JSFX の import と include が参照するファイルも同じフォルダに置く。
更新前から開いている FX は再読み込みする。

- ノブを上にドラッグすると値が増え、下にドラッグすると減る。Shift を押しながら動かすと変化量が 1/10 になる。
- 選択肢はクリックで直接切り替える。同じノブや選択肢をダブルクリック（0.4 秒以内）するとその項目だけ初期値に戻る。
- Scone の折れ線は ADSR の概形。VOICES の数字は MIDI ノート番号で、青はリリース中の音。
- Ripple、Turntable、Twist の線は左右の変調の概形で、色付きが左、灰色が右。Crumb は正弦波を処理した模式図。

新しい JSFX では [Recipe](Effects/README.md#単体-jsfx-の生成) の control と knob でスライダーと GUI の値域を共有する。最小構成は [pinch.jsfx](Effects/pinch.jsfx) を参照。

## Petit Fours - Spatula

FX ブラウザで `Petit Fours - Spatula` を検索する。見つからない場合は FX 一覧を更新する。
初期状態はゲイン 0 dB、幅 100%、左右とも正極性で入力をそのまま通す。

- Width は中央の音を保ちながら左右の差を調整する。0% でモノ、100% で原音、200% で差成分が 2 倍になる。
- Monitor を Mono にすると Width の値を保ったまま左右の平均を聴ける。Stereo に戻すと元の幅に戻る。モノ化は出力にも反映される。
- Left / Right polarity は入力の極性を個別に反転する。片側だけ反転して Mono にすると左右の差を聴ける。Channels で左右を交換できる。
- PEAK は出力のサンプルピーク。0 dBFS 以上で数値が約 1 秒赤くなる。リミッターは入っていないので、幅を広げた際は Gain で調整する。
- CORRELATION は出力の左右相関。+1 は同相、-1 に近いほどモノ化で打ち消しやすい。無音や片側のみのときは「--」を表示する。

## Petit Fours - Caramel

波形の曲線を表示するステレオ用の歪みエフェクト。Drive で入力を押し込み、Mix で原音と混ぜる。
Compensation は −12 dBFS の基準信号に対するレベル補正で、素材ごとの聴感音量を揃える機能ではない。
2 倍オーバーサンプリングで折り返しを軽減し、16 サンプルの処理遅延をホストに通知する。
リミッターは内蔵していないので、赤い表示が出たら Output を下げる。

| Curve | 効果 | 試し始めの値 |
| --- | --- | --- |
| Silk | ピークを滑らかに丸める | Drive 6 dB、Mix 35% |
| Ember | 非対称の歪みで偶数次倍音を加える | Drive 11 dB、Mix 56% |
| Edge | 強い入力で波形の頂点を平らにする | Drive 15 dB、Mix 25% |

## Petit Fours - Scone

鍵盤を弾きながら一画面で音色を決める 8 音ポリシンセ。まず Init で和音を伸ばし、
Motion の Amount を 70% ほどに上げてボタンを切り替える。Rate は変化にかける拍数で、
値を大きくするとゆっくり動く。Amount を 0% にすると Motion が止まる。

| Motion | 動き | 試せる音色 |
| --- | --- | --- |
| Breeze | ピッチと 2 波の間隔が少しずれて揺れる | Neon Lead |
| Sway | フィルターが開閉する | Pistachio Tide |
| Pulse | 音量が下がると同時に高域がやわらぐ | Sugar Pulse |
| Drift | 各音の 2 波がそれぞれ違う目標音程へ滑らかに揺れる | Cloud Choir |

[CandyRush.RPP](Examples/CandyRush.RPP) は 128 BPM、15 秒の比較デモ。
前半は Scone 単体、7.5 秒から同じ 4 小節を Assort のフィルターとコーラスに通す。
1〜4 と 5〜8 のトラックは同じ順で並ぶ。ベースは低域の芯を残すため Assort の Mix を 32% に抑えた。

| FACTORY | 弾き方 |
| --- | --- |
| Candy Rush | 高音域でメロディーを弾く。Spread を下げると輪郭が締まる |
| Fizzy Keys | 和音を伸ばす。Pulse の Rate を 1 拍から半拍にすると刻みが倍になる |
| Berry Wobble | 低音を伸ばす。Sway の Rate を半拍から 1 拍にするとゆったりうねる |
| Sugar Shards | 高い音を短く刻んで三角波のアタックを聴く |
| Acid Peel | 短いベースフレーズを反復しながら Cutoff を上げる |
| Cocoa Drop | Sugar Dip のキー信号に使った短い三角波のベース |
| Prism Stack | 和音を長く伸ばし、Drift の Amount で揺れを調整する |

中央の線は動きの模式図。Drift の Rate は次のランダムな目標へ向かう時間の目安。
[SconeSprig.RPP](Examples/SconeSprig.RPP) は同じ和音を 2 回再生する。Mint Sprig の短い立ち上がりと、
20 秒からの Slow Blossom のゆっくり開く音を比較できる。
[Tide.RPP](Examples/Tide.RPP) の 1、2 トラックを交互にソロにすると 4 拍の Sway と半拍の Pulse を聴き比べられる。

旧版の独立フィルター ADSR と個別 LFO 設定は引き継がない。音色は更新済みの RPP か FACTORY から呼び出す。
既存の WAV 試聴例は旧版で収録したもの。

[Scone.RPP](Examples/Scone.RPP) を開くと、108 BPM の 8 小節を聴ける。MIDI はプロジェクト内に保存され、外部音源やサンプルは不要。
各トラックをソロにして FX の先頭にある Scone を開く。気に入った音色はそのままトラックテンプレートとして保存できる。

| トラック | 音作り |
| --- | --- |
| Glass | 三角波のコード。Attack を長くして Spatula で幅を 125% に広げた音 |
| Reed | パルス波のアルペジオ。Decay を短くして Silk で軽く歪ませた音 |
| Root | ノコギリ波と 1 オクターブ下の正弦波。Ember を通してモノにまとめたベース |

8 音ポリフォニックで、各音につき主発振器 2 基とサブ 1 基を使う。
Spread は主発振器間の音程差、Sub はサブの混合量。Cutoff を下げ、Filter envelope をプラスにすると、
打鍵時に明るくその後に落ち着く。マイナスにすると逆に動く。音量とフィルターは同じ ADSR を使う。強く弾くと音量と明るさが増す。
MIDI ベロシティ、サステインペダル、ピッチベンド（上下 2 半音）に対応。音が重なる場合は Level を下げる。
FX ブラウザに見当たらない場合は、一覧を更新して Petit Fours で検索する。

### Scone でビブラートをかける

Reed をソロにし、MIDI エディタの CC レーンで「01 Mod Wheel」を選び、値を 0 → 127 → 0 と描く。
ノートと同じ MIDI チャンネルにだけビブラートがかかる。ホイールが 0 のときは元の音程に戻る。

ビブラートは Motion と独立しており、5 Hz、ホイール最大で ±30 セント。

## Petit Fours - Popcorn

[原音](Examples/Sprout.wav) と [Popcorn を通した音](Examples/Popcorn.wav) をヘッドホンで聴き比べる。
試聴版は Scone のステレオミックスに初期設定の処理を C に移して適用し、末尾に 4 秒の余韻を加えたもの。
REAPER で同じ設定を試すには [Scone.RPP](Examples/Scone.RPP) の Master FX に Popcorn を追加する。
アルペジオだけを跳ねさせたいときは、代わりに Reed の Caramel の後ろに置く。

| 操作 | 初期値 | 効果 |
| --- | --- | --- |
| Sync | 1/8 dotted | 付点8分。108 BPM では約 417 ms ごとに反響する。最大 8 秒 |
| Feedback | 42% | 上げるほど長く残る。0% で反響は 1 回 |
| Tone | 4200 Hz | 繰り返すたびに高域を削る。低いほど柔らかい音 |
| Ping-pong | 100% | 100% で左右の平均を左から交互に返す。0% で左右独立 |
| Mix | 24% | 0% で原音のみ。センド先では 100% で反響のみ |

下のグラフは中央の単発音に対する最初の 8 回の反響の目安。上段の水色が左、下段のオレンジが右。
Sync やテンポが変わると、25 ms かけて新しい間隔に切り替わる。

## Scone で聴く 4 つのエフェクト

[FourFX.wav](Examples/FourFX.wav) では、Scone の冒頭 2 小節を 5 回繰り返す。
各区間の間には 0.25 秒の無音が入る。音量の自動補正はしていない。
試聴音源は各 JSFX の処理を C に移し、初期値で原音に一つずつ適用したもの。

| 開始 | FX ブラウザで検索 | 聴きどころ |
| --- | --- | --- |
| 0.00 秒 | 原音 | Glass の伸びる和音と Reed の短い音 |
| 4.69 秒 | Petit Fours - Ripple | 左右でタイミングをずらしたコーラス。Depth を上げると音程の揺れが深くなる |
| 9.39 秒 | Petit Fours - Twist | 4 段のフェイザー。Mix 50% で最も深く音が削れ、Center でその帯域が動く |
| 14.08 秒 | Petit Fours - Turntable | 2 拍で左右を一往復する。Stereo phase を 0 度にすると両側が同時に脈打つ |
| 18.78 秒 | Petit Fours - Crumb | 7 ビット、6.4 kHz 相当の粗い粒立ち。Sample rate を下げると折り返し音が目立つ |

[Scone.RPP](Examples/Scone.RPP) で試すときは、Glass に Ripple、Reed に Turntable を挿すと、
ベースを中央に残したまま上のパートだけが動く。Turntable の Cycle は 4 分音符を 1 拍とした周期。
テンポに速度が追従し、位相はエフェクトの初期化時に始まる。
Crumb の Sample rate はプロジェクトのサンプルレートが上限。Mix を 0%（Turntable は Depth を 0%）にすると原音に戻る。

## Petit Fours - Mousse

[Mousse.RPP](Examples/Mousse.RPP) では Glass にだけ残響を加える。[試聴版](Examples/Mousse.wav) は
Scone のミックス全体に同じ初期値の処理を C で適用したもの。8 本の遅延を混ぜて左右に返す。
Pre-delay は反響までの追加時間。Decay は低域の残響時間の目安で、Damping の周波数を下げると
高音が早く消える。センド先では Mix を 100% にする。

## 共通 DSP — LFO

Scone、Ripple、Twist、Turntable は [lfo.jsfx-inc](Effects/lfo.jsfx-inc) も読み込む。
手動で導入する場合は Effects 内のすべての jsfx-inc を同じ場所に置く。
位相は呼び出し側で 0 以上 1 未満の周期として保持し、1 サンプルにつき一度だけ進める。
下の例では右が左より 1/4 周期進む。

```eel
import lfo.jsfx-inc

@init
phase = 0;

@block
step = pf_lfo_sync(tempo, 2); // 2 拍で一周。固定速度なら pf_lfo_step(0.5) で 0.5 Hz

@sample
phase = pf_lfo_tick(phase, step);
mod_l = pf_lfo_sine(phase, 0);
mod_r = pf_lfo_cosine(phase);
```

pf_lfo_sine の第 2 引数はラジアン。pf_lfo_shape は振幅 ±1 を保ちながら正弦波を矩形波に近づける。
