# Petit Fours 操作ガイド

FX 追加画面では全製品が `Petit Fours 機能名 - 採用名` の順で並びます。例えば `Petit Fours Compressor - Fudge`、`Petit Fours Poly synth - Shortcake` です。古い名前が残るときは FX 追加画面で F5 を押して一覧を更新してください。ファイル名も採用名に揃えました。以前の曲や FX チェーンは旧ファイル名を参照しているため、[対応表](DEVELOPMENT-HISTORY.md#ファイル名を採用名に統一2026-12-26)を見て差し替えてください。[表示名とファイル名の対応表](Effects/Recipe.md) から確認できます。

旧 Fold からの移行では、旧 Batter の A・B を Hand Mixer の A + B モードの第 2・第 3 パラメーターに設定し直します。

REAPER 用のシンセ、エフェクト、変調モジュール、計測器全103種。Init を除く336種類の FACTORY プリセットと、18種類の共有ラックプリセットを収録。

[導入手順](#インストール)に沿って Effects ディレクトリをまとめて配置する。標準プリセットの取り込みは REAPER 7.86（macOS）で確認。JSFX の編集・使用に Python や事前ビルドは不要。

## 入口

| 入口 | 内容 |
| --- | --- |
| [Examples](Examples/README.md) | Macaron や Bonbon のデモ曲と、目的別の操作例 |
| [Recipe](Effects/Recipe.md) | 単体版、Glacerie、Confiserie 発音部、Patisserie の対応と端子一覧 |
| [開発ロードマップ](ROADMAP.md) | 製品ごとの設計方針、開発順、完了条件、[実装記録](DEVELOPMENT-HISTORY.md) |
| [GUI 確認リスト](GUI-CHECKS.md) | REAPER で試す操作と期待する結果 |
| [エフェクト一覧と実装計画](Effects/FX.md) | 単体版、Glacerie、Confiserie の機能差と追加候補 |
| [Glacerie](#glacerie) | ひとつの JSFX 内で FX を組み合わせ、マクロ、LFO、ステップ、描画、演算で変調するステレオラック |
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
| ドラムマシン | Macaron | MIDI や内蔵の 16 ステップでリズムを作る |
| 物理モデリング | [Bonbon の合奏](#bonbon-の合奏) | 8 つの楽器を 1 曲で聴き比べる |
| 物理モデリング | [Bonbon Brass、Bonbon Piano、Bonbon Drum](#金管と打弦と膜鳴) | 金管の吹き方、弦や膜を叩く位置を変える |
| 物理モデリング | [Bonbon Flute、Bonbon Reed、Bonbon Strings](#管と擦弦) | 息の強さや弓の動きを変えて持続音を作る |
| 物理モデリング | [Bonbon Guitar、Electric、Bass、Mallet](#bonbon-guitar-と-bonbon-mallet) | 弦を弾く位置や打楽器の材質を変える |
| 物理モデリング | [Bonbon Harpsichord](#bonbon-harpsichord) | 爪で弦を弾く鍵盤。弦の組を切り替える |
| 物理モデリング | [Bonbon EPiano](#bonbon-epiano) | 槌で叩いた金属棒をピックアップで拾う電気ピアノ。Tine と Reed |
| 物理モデリング | [Bonbon Harp](#bonbon-harp) | 指で弾き、離鍵後も鳴り続ける弦。グリッサンドとハーモニクス |
| 物理モデリング | [Bonbon Strings](#bonbon-strings) | 1 人の独奏から 16 人の合奏まで。Violin、Viola、Cello、Contrabass を選ぶ |
| 専用シンセ | [Sugar Plum、Baklava](#sugar-plum-と-baklava) | FM の変調経路、加算合成の倍音を直接調整する |
| 減算シンセ | Shortcake、Palmier | それぞれの楽器に備わった発振器や変調機能で音色を作る |
| ラックシンセ | [Confiserie](#confiserie) | 音源を行に並べ、変調を割り当てる |
| ラックエフェクト | [Glacerie](#glacerie) | レーンに FX を並べ、信号の流れと変調を組み立てる |

共通 MIDI 発音部では、同じチャンネルの同じ鍵を重ねたとき、押した順に1音ずつ離鍵する。古い声が既に消えていても、その離鍵で新しい声は止まらない。ペダル中は離した声をペダル解除まで保持する。重なった音が従来より長く鳴る場合がある。

## Patisserie

空の状態から始める。最初に音を出すには次のどちらかを選ぶ。

- **+ Butter and Cream Puff** は 2 枠。Butter → Cream Puff → Bowl と MIDI Gate → Cream Puff Control がつながる。再生または **Test A3** で試奏し、Cream Puff の Control を Off にすると音が止まる。
- **+ Butter only** は 1 枠。出力は未接続なので、右の Bowl で **Connect** を押して直結する。Tune が 0 st なら **Test A3** は 220 Hz。

### 音量と余韻を配線する

Velocity は接続先だけに効く。Plate につながる Piping Bag の余韻が終わるまで、直結音も含めて声が続く。離鍵で止めたい枝には MIDI Gate → Cream Puff Control をつなぐ。保存形式は v6 のみ。v2〜5 の音色は開けない。未対応版の警告が出たら元のプロジェクトを上書きせず、旧版で開く。Factory を押すと退避した音色も置き換わる。

### Sugar・Filo・Rice を鳴らす

**Patisserie** では Objects の **+ Add** から素材を選び、右の **Bowl → Connect** を押して **Test A3** で試す。Pitch を Off にすると鍵盤を追う。Cookie Cutter などをつなぐと入力 CV が表す音程を使う。2 番目の入力に Piping Bag や Pastry Brush をつなぎ、CV amount で変化の向きと深さを決める。Out は Level 後の信号を音声にも変調にも送る。Level と独立して変調するには Raw を使う。

**Confiserie** では GEN の **+ Add** でグループへ加えて鍵盤を弾く。Tune、Level、Pan と下の 2 つのノブはすべて **+ Mod** に対応する。

| 素材 | 音作りの例 | Patisserie の第 2 入力 |
| --- | --- | --- |
| Sugar | Depth を 0 から上げて正弦波に倍音を加え、Feedback でさらにざらつかせる。左で直列、C と D を B に送る分岐、B・C・D で A を変調する並列を選ぶ。右の周波数比は A〜D 順。初期値は 1:2:3:5。金属的な響きには 1:1.41:2.71:4.07 を試す | Depth |
| Filo | 左で全倍音、オクターブ強調、3 の倍数の倍音強調を選ぶ。右は高域の傾きで、−3 dB/oct は明るく、−12 dB/oct は柔らかい。Even は偶数倍音の量、Damping は高い倍音が消える速さを調整する | Even |
| Rice | Position で波形上の場所を選び、Size で粒の長さを 5〜500 ms に調整する。ゆっくりした LFO で位置を動かすと音の表情が変わる | Position |

Rice は内蔵の Ceramic Cup ですぐに鳴る。波形に WAV を落とすとその部品の素材が変わる。C4 が原速。ステレオは左右を平均してから粒にする。Chocolate と同じ 4 素材の枠を共有し、1 素材は最大 192,000 フレーム。ドロップ時の保存方法は Chocolate と共通。

Confiserie で別々の発振器を組み合わせるなら Butter の Linear FM を使う。オペレーターの接続を編集するなら Sugar Plum、16 倍音を個別に調整するなら Baklava を選ぶ。

### 部品と配線

音色を文字で組み立てるには [Lua の書き方](Actions/README.md#patisserie-を-lua-で組む) を参照。画面で作った音色も Lua に書き出せる。

**PF Clocked Steps** を FX 上部のプリセット欄で選び、Auto の Run を押す。Pie Divider が 8 分割の 1・4・7 番目で Funnel を切り替え、Butter の三角波が C3 と C4 の間を滑る。Macro 1 は打数、Macro 2 は上下の移動時間。プリセットを選ぶと配線ごと入れ替わるので、編集中のパッチは先に別名で保存しておく。

**+ Add** で次の 4 列が開く。部品を押すとその設定画面に戻る。Cancel で追加せずに閉じる。

| Oscillators | Audio & Level | Rhythm & Logic | Modulation |
| --- | --- | --- | --- |
| Butter（発振器） | Piping Bag（ADSR） | Muffin Tin（ステップ） | Kitchen Scale（演算） |
| Coconut（ノイズ） | Cream Puff（VCA） | Kitchen Timer（クロック） | Pastry Brush（描画 LFO） |
| Cream（ウェーブテーブル） | Custard（フィルター） | Measuring Spoon（比較器） | Cookie Cutter（音階補正） |
| Sugar（FM） | Hand Mixer（クロスフェード） | Pie Divider（ユークリッドリズムと分周） | Sugar Shaker（サンプル＆ホールド） |
| Filo（加算） | Chocolate（サンプラー） | Sieve（論理演算） | Spatula（変化速度の制限） |
| Rice（粒状合成） | Thermometer（音量追従） | Funnel（切替） | Decorating Pen（多段エンベロープ） |

- **Objects** では部品を合計 12 個まで自由に組み合わせる。7 個目から下のボタンでページを切り替える。文字 A〜L は部品の ID。Up / Down で並べ替えても音と配線は変わらない。
- **Replace...** で選択中の部品を同じ ID のまま交換する。12 枠すべて使っていても空きは不要。右上の I/O から交換先を選ぶと、外れる入力、送りの総数と先頭 6 件、解除するマクロ、素材の扱いが表示される。**Cancel** で元に戻り、**Replace** で確定する。MIDI・Bowl・Plate は固定。
  - Butter → Cream は Pitch、FM、Out、Raw を維持する。Contour は外れ、Position と Scan は初期値になる。Butter → Chocolate は Pitch と FM の入力位置、Tune とそのマクロの位置も移る。Chocolate の Trigger には既定の MIDI Gate が入る。
  - 引き継ぎ対象外の設定は初期値に戻る。Chocolate と Rice の間ではサンプルを維持する。それ以外への交換はサンプルの割り当てを解除する。元の音声ファイルは削除しない。Muffin Tin と Pastry Brush の交換では新しいパターンから始まる。
- **Parameters** は選択した部品の設定。ノブは Shift で微調整、ダブルクリックで初期値に戻す。
- **I/O** の入力名を押すと接続元を選べる。Off で切断する。送り手の **Route to...** からも複数の宛先に接続できる。チェック付きの項目を選び直すと切断、replace はその端子の接続元を置換する。循環する候補は表示されない。
- **Bowl** で各部品の送信を切り替える。部品側の Connect / Disconnect も同じ操作。Plate の Audio には Bowl または Audio 出力を持つ部品を選べる。Remove で部品を削除すると、その部品に関わる接続だけが消える。
- **MIDI / Keyboard** は 12 枠の外にある。Gate、Pitch、Velocity を選んで **Route to...** から配線する。Pitch は鍵盤の位置、Velocity は打鍵の強さを各音ごとに 0〜1 で送る。発振器の Note モードは配線なしでも鍵盤の音程を追う。

### マクロで演奏する

1. 下段のマクロの **Assign** を押し、部品のノブをクリックする。別の部品を選んでからでもよい。Cancel で中止できる。
2. 右下の **Depth** で変化量を設定する。初期値は +25%。負の値ならマクロを上げるほど対象の値は下がる。ノブの数字は基準値、橙の点はマクロを反映した位置。
3. 割り当て済みのノブをクリックすると Depth を再編集できる。**Unlink** でそのノブだけ解除する。1 つのマクロで複数のノブを動かせる。各ノブのマクロは 1 個まで。モード選択と配線は対象外。

**Reset patch → Clear patch** で配線とマクロを初期化して MIDI モードに戻す。Plate の音量は維持する。

### CV と Gate を後段の FX に送る

1. 同じトラックに Patisserie → Angel Cake の順で追加し、Patisserie で **PF Clocked Steps** を選ぶ。
2. **Plate / Output** の右で **CV → Spatula F**、**Gate → Pie Divider B** を選ぶ。送り手の **Route to...** から Plate の端子を選んでもよい。変調だけを使う場合は Audio を Off にする。
3. Angel Cake の Decay を触り、**Param → Parameter modulation/MIDI link → Link from MIDI or FX parameter** で Patisserie の **CV Out (%)** を選ぶ。Mix には同じ手順で **Gate Out (%)** を選ぶ。再生すると音程の滑りに沿って残響時間が動き、打点ごとに Mix が切り替わる。深さはリンク先の Scale で調整する。

CV と Gate は同時に各 1 本。1 本を複数の FX で受けられる。どちらも Plate の音量から独立し、音声ブロックごとに更新する。

- **CV Out** はブロック末尾の −100〜+100%。REAPER のリンクでは 0% が中央。和音では最後に押した鍵を優先し、離すと残った鍵に戻る。全鍵を離した後はつないだエンベロープの余韻も出力する。
- **Gate Out** は発音中のどれかの声で Gate が一度でも正になると、そのブロックを 100% にする。それ以外は 0%。同じブロック内の複数の打点は区別できない。正確なサンプル位置が必要な接続はパッチ内に置く。

### 鍵盤なしで演奏する

Muffin Tin を 2 台追加し、リズムと音程を別々に決める。

- **Auto** は再生中に 1 声で動作する。停止中の **Run / Stop** はパッチだけの試聴用。モードは保存され、試聴状態は保存されない。MIDI に戻すと 8 声の鍵盤演奏になる。
- **Piping Bag の Gate** に Muffin Tin を選ぶ。中央線より上で開き、中央以下で閉じる。正のステップを並べると音がつながる。間にゼロを置くと次の山で再発音する。Pastry Brush、Butter、Kitchen Scale などの CV も使える。
- Auto では MIDI の 3 出力がゼロになる。Piping Bag の Gate や Cream Puff の Control が MIDI Gate のままだと開かない。Note 発振の基準は A3（220 Hz）。使用例では Cream C の Tune を −12 st、FM を 12 st にしている。

### 線を描いてメロディーにする

1. **Cookie Cutter** の CV に Muffin Tin や Pastry Brush をつなぐ。Center は中央の MIDI ノート番号（60 が C4）、Span は上下の幅（半音単位）。入力なしなら Center から固定音を作れる。
2. Root と音階を選ぶ。Chromatic は半音刻み、Major は長音階、Minor は自然短音階、Min pent は短調の五音音階。Root は使える音を決める。音域をずらすには Center を動かす。
3. Butter または Cream の **Pitch** に Cookie Cutter を接続する。外すと元のモードに戻る。Tune は受け取った音からの移調量。MIDI Pitch を直接つなぐこともできる。

### 拍を間引いて音程を拾う

- **Kitchen Timer A** は 0.25 拍ごとにパルスを送る。Cycle で間隔、Width で 1 周のうちゲートが開く割合を調整する。Song は曲の拍に同期し、Note は打鍵ごとに先頭から始まる。
- **Measuring Spoon B** は Signal と「Ref + Threshold」を比べる。Above は上回る間、Below は下回る間だけ 1 を出す。同値なら 0。Ref を外すと Threshold だけで判定する。使用例では Muffin Tin C が Ref を動かす。
- **Sugar Shaker E** は Clock がゼロ以下から正に変わった瞬間に、Hold なら Input の値、Random なら新しい乱数を取り込む。使用例では Butter D の三角波から拾った値を Cookie Cutter F が D マイナーペンタトニックに合わせる。Random に替えるとリズムを保ったまま音程が変わる。

### 同じクロックから 2 つのリズムを作る

1. Auto で Kitchen Timer を Song、Cycle 0.5 拍、Width 50% にする。Out を 2 台の Pie Divider の Clock につなぐ。
2. どちらも Rotation 0 にする。1 台目は Steps 8、Hits 3 で 1・4・7 番目に、2 台目は Steps 4、Hits 1 で 1・5 番目にゲートが開く。Hits 1 なら Steps がそのまま分周数になる。
3. Sieve の A に 1 台目、B に 2 台目をつなぐ。XOR なら重なる先頭が消えて 4・5・7 番目、AND なら先頭だけが残る。Out を素材の入った Chocolate の Trigger につなぎ、Chocolate を Bowl に送る。

Pie Divider の Steps は 1 周の分割数（1〜128）。Hits 0 は全休符、Steps 以上は全打。Rotation は正で右、負で左にずれる。通ったゲートの長さは Clock と同じ。

- **Follow**（新規追加時）は Song の Kitchen Timer を Clock に直結し、Reset を空けると曲の位置に合わせる。上の 1 台目なら 2 番目で鍵を押しても次の打点は 4 番目。曲の途中からの再生やループでも同じ位置で鳴る。停止中は Kitchen Timer の進みに従う。
- **Note** は鍵ごとに最初に受けたパルスを 1 番目として数える。以前のパッチはこちら。Follow でも Kitchen Timer が Note のとき、別の部品から Clock を受けるとき、Reset をつないだときはこの数え方になる。Reset が立ち上がると出力を閉じ、次の Clock から先頭に戻る。両方が同時に立ち上がればその場で先頭を演奏する。

### 好きな打点を描き、音程を切り替える

1. Auto で Muffin Tin を Song、8 ステップ、Cycle 4 拍にして、鳴らす位置だけ中央線より上に描く。Kitchen Timer は Song、Cycle 0.5 拍、Width 50%。Sieve の A に Muffin Tin、B に Kitchen Timer をつなぎ AND を選ぶ。連続する打点の間にも休みが入り、1 打ずつトリガーできる。分割数を変えたら Muffin Tin の Cycle を Kitchen Timer の Cycle × ステップ数に合わせる。
2. 2 台の Cookie Cutter の Center を 60 と 72 にして Funnel の A と B に送る。Select に Sieve をつなぐと、正の間だけ B、ほかは A になる。未接続の Select は A を選ぶ。
3. Funnel → Spatula → Butter の Pitch とつなぎ、Butter を Bowl に送る。Spatula の Rise と Fall はそれぞれ CV が 100% 変わるのにかかる時間。1 オクターブの移動なら設定値の 12/127 なので、Rise 1,000 ms で約 94 ms。最初の入力値から始まり、上昇と下降の速さを別々に決められる。
4. 音声を切り替える場合は、2 音を Hand Mixer の Audio A・B に入れ、Blend 0%、Depth 100% で Sieve を Blend 端子へ送る。切替時のクリックが気になるときは間に Spatula を挟む。

### 音量や打点で音色を動かす

- **Thermometer** の Audio に Chocolate をつなぎ、Out で別の音源のフィルターを動かす。各声で Level 適用後の音量を読み、Boost で感度、Attack と Release で追従の速さを調整する。
- **Decorating Pen** の Trigger は初期状態で MIDI Gate。Auto なら Sieve などにつなぐ。立ち上がるたびにゼロから始まり、Rise・Fall・Lift・Tail の時間をかけて Point 0〜3 に順に移動する。離鍵後も進行中のカーブは最後まで進み、終了するとゼロに戻る。音量に使うなら Point 3 は 0% にすると滑らかに終わる。

### 2 つの音をステップで混ぜる

Hand Mixer の入力に Butter と Cream をつなぎ、Muffin Tin の出力で混合比を動かす。

### ひとつの音を ADSR で鳴らす

1. Butter A を追加する。すでに Bowl に直結していたら Disconnect で外す。
2. Piping Bag B と Cream Puff C を追加する。Piping Bag の Gate は最初から MIDI Gate につながっている。
3. Cream Puff C の Audio に Butter A、Control に Piping Bag B を選び、Bowl を Connect。Test A3 を押し、Piping Bag B の Release を延ばして聴き比べる。

- **Butter と Cream** は Note（鍵盤追従）、Free（Hz 指定）、Sync（1 周の拍数）を選べる。20 Hz 未満の Free / Sync は変調専用。Pitch 接続中は入力の音程を優先する。FM で音程の変調幅を半音単位で指定する。Butter の Contour は 2 つ目の音程入力で初期値は 0 st。
- **Chocolate** は 1 台につき 1 素材。Trigger の立ち上がりで In〜Out の範囲を再生する。初期値は MIDI Gate。Auto では Kitchen Timer などをつなぐ。Pitch 未接続なら原速、MIDI Pitch なら C4 が原速。FM は変化幅を半音単位で指定する。出力はモノ。音量の形は Piping Bag と Cream Puff で作れる。
- **Start** は発音時に読む開始位置。Once / Loop では先頭から、Reverse / Rev loop では末尾からの距離。**Scrub** では **Position** が読み取り位置そのものになる。Cup Keys を選び、Pastry Brush → Position をつないで鍵盤を押すと、描いた線に沿って波形をたどる。位置を止めると音も止まる。Start と Position の入力はノブに加算される。
- **素材の変更** は波形に WAV をドロップ。Cup で内蔵音に戻す。Patisserie、Confiserie とも各インスタンスで異なる WAV は最大 4 種類、各 192,000 フレームまで（48 kHz で 4 秒）。同じ音声は内部で共有する。[Pantry Sync](Actions/README.md#pantry) が有効なら Samples に取り込み、曲の保存後に Media/Samples へもコピーする。同期停止中や失敗時は元ファイルが必要。既存の埋め込み素材はそのまま開ける。差し替えは選んだ Chocolate だけに効く。旧 A〜D 方式の Chocolate パッチは作り直しが必要。
- **Cream** の Position は波形の位置。右の Position 入力で変調元を選び、Scan で深さと方向を調整する。使用例では Scan を 0% にすると波形が止まる。
- **Coconut** は Soft、White、Air の 3 色。Soft と Air は Tone で帯域を調整できる。White は全帯域を通す。
- 接続済みの入力名を押して **Insert Custard** を選ぶと、その入力の手前だけにフィルターが入る。他の分岐は残る。空き枠があり、接続できるときだけ表示される。
- **Custard** の Audio に音声または CV、Cutoff に変調元を選ぶ。Low pass / Band pass / High pass を切り替え、Depth で変調幅を ±4 オクターブまで指定できる。たとえば 600 Hz に Depth +2 で Piping Bag をつなぐと、最大 2400 Hz まで開く。曲線と右の周波数は発音中の 1 ボイスを表示する。Pastry Brush → Custard → Cream FM のように変調にも使える。低域通過では直流も通るので、CV を処理した出力を Plate の Audio に送るときは注意する。
- **Kitchen Scale** は Input A と Input B に CV または Gate を選び、Amount A / B でそれぞれの強さと向きを調整する。未接続の入力は 0。積、和、差、最小、最大、平均のいずれかを選び、結果を −100〜+100% に収める。A、B、Out のメーターは発音中の 1 ボイスを表示する。出力は変調専用で、別の Kitchen Scale にも送れる。
  - 打鍵の強さで音量を変えるには、Butter Out → Cream Puff Audio、Cream Puff → Bowl をつなぐ。Kitchen Scale の Input A に MIDI Gate、Input B に MIDI Velocity を選び、A × B、両方 100% で Kitchen Scale Out → Cream Puff Control をつなぐ。A と B は交換できる。MIDI Gate は約 1 ms の時定数で滑らかに変化する。離鍵後に長い余韻が欲しい場合は Gate の代わりに Piping Bag Out を使う。
  - MIDI Gate を Kitchen Scale に直結したパッチは、この接続に対応する版で開く。以前の版では配線検査で拒否される。
- **Muffin Tin J** は Song で 2 拍を 16 ステップに分け、**Pastry Brush K** は Note で Cream A の FM 入力で音程を打鍵ごとに揺らす。新しく追加した Muffin Tin、Pastry Brush、Kitchen Timer は Song で始まる。Cycle は 1 周の拍数。Song は全ボイスが同じ位置を共有し、再生中は曲の拍に合わせる。Note は鍵盤を押すたびにその音だけ先頭から始める。
- Muffin Tin の段数は 1〜16、Pastry Brush は 64 点。グラフをドラッグして描き、ダブルクリックで 1 点、Clear で全体を中央の 0 に戻す。新しい接続先は **Route to...** から選ぶ。
- Butter、Cream、Coconut、Chocolate、Sugar、Filo、Rice の **Raw** は Level をゼロにしても変調に使える。音量にエンベロープを付けるには Piping Bag と Cream Puff を組み合わせる。

部品と配線はプロジェクトに保存する。旧固定枠のパッチは自動変換されない。REAPER から Plate、Voice mode、Macro 1〜8 を操作できる。[開発ロードマップ](ROADMAP.md)

## デモを聴く

### Macaron とラック

[Macaron](Examples/Macaron.RPP) ・ [KitFlight](Examples/KitFlight.RPP) ・ [GingerSnap](Examples/GingerSnap.RPP) ・ [Soundcheck](Examples/Soundcheck.RPP) ・ [FXCheck](Examples/FXCheck.RPP)

### 単体モジュールの接続

[SugarKeys](Examples/SugarKeys.RPP) ・ [Muffin Tin](Examples/Sesame.RPP) ・ [SugarYeast](Examples/SugarYeast.RPP)

### Bonbon の合奏

[Octet](Examples/Octet.RPP) ・ [Arco](Examples/Arco.RPP) ・ [Rosin](Examples/Rosin.RPP) ・ [Nocturne](Examples/Nocturne.RPP) ・ [Inlay](Examples/Inlay.RPP) ・ [Dulcet](Examples/Dulcet.RPP) ・ [Serenade](Examples/Serenade.RPP) ・ [Romance](Examples/Romance.RPP) ・ [Voliere](Examples/Voliere.RPP) ・ [Jubilee](Examples/Jubilee.RPP) ・ [Parade](Examples/Parade.RPP)

## 負荷を減らす

REAPER には、無音になった FX の処理を休ませる機能がある。Petit Fours の主な音源とエフェクトは対応済み。新しいプロジェクトでは切れているので、次の手順で入れる。同梱デモでは入れてある。

1. **File > Project settings > Advanced** を開く。
2. **Auto-bypass FX that report tail length or have auto-tail set, threshold:** にチェックを入れ、-90 dB にする。
3. 今後のプロジェクトにも使うなら、同じ画面の **Save as default project settings** を押す。

入力と出力の両方が無音の間だけ休み、次の音で戻る。FX の画面を開いている間は休まない。Bonbon の合奏は人数を減らすのも効く。

## 音源の探し方

鍵盤から弾く音源は REAPER の FX ブラウザで Shortcake（旧 Sprout）、Palmier（旧 Sorbet、Mint）、Lamington（旧 Coconut）、Cream Horn（旧 Cream）、Truffle（旧 Slice）を探す。旧名が残る場合は FX → Scan for new plugins で更新する。

Confiserie と Patisserie の内部ではノイズは **Coconut**、ウェーブテーブルは **Cream**、サンプラーは **Chocolate**（旧 Slice）。保存パラメーターは同じ。

## Bonbon の合奏

[Octet.RPP](Examples/Octet.RPP) は Bonbon のうち 8 種で演奏する 8 小節。FX ブラウザで `Bonbon` を検索すると楽器別に並ぶ。旧名が残る場合は FX → Scan for new plugins で更新する。パラメーターの順序は従来どおり。

1〜3 番は Flute、Clarinet、Brass。順に旋律を受け渡し、後半では和音になる。4〜6 番は Piano、Guitar、Mallet。4 小節目でこの 3 本をソロにすると、下がるピアノと上がる撥弦、その上で鳴る木の打音を聴き分けられる。7 番の Cello と 8 番の Drum は低音とリズムを担当する。

### ペダルと弱奏を聴く

[Nocturne.RPP](Examples/Nocturne.RPP) の冒頭は同じピアノの音型を 2 回繰り返す。1 小節目はペダルなし。2 小節目だけペダルを踏むと、離鍵した音が伸び、ほかの弦の響きが重なる。3〜5 小節目は Flute、Clarinet、Brass の順に、弱い吹き出しから旋律が前に出るまでを聴き比べられる。

[Compass.RPP](Examples/Compass.RPP) は Bonbon Piano の音域別試奏。1〜8 小節は A0 から A7 まで毎小節 1 オクターブずつ上がる。ラを弱く、強く弾き、シ、ドへ進む。最高音は C8。9 小節目は和音に戻り、最後だけペダルを踏む。音域を代表する 24 鍵の比較で、全鍵の検査は別に行う。

Piano は全 88 鍵を同じ式で鳴らし、一枚の響板を共有する。強く打つほどフェルトが硬くなり、高い倍音が増える。CC64 が 64 以上の間は離鍵しても音が残り、ほかの弦も響く。MIDI 88（E6）以上はダンパーがなく、離鍵後も自然に消え、ほかの鍵を弾いた時にも響く。Release は MIDI 87 以下に効き、低い弦ほどゆっくり止まる。

[WinterWind.RPP](Examples/WinterWind.RPP) はショパンのエチュード Op. 25-11《木枯らし》全曲。同時に最大 56 鍵が響く。冒頭の静かな旋律、右手の速い下降、左手の主題の順に聴くと、弱音、高音の粒立ち、低音の太さを確かめられる。

生楽器の音源に部屋の響きは入っていない。残響は Angel Cake などのエフェクトで足す。

管楽器はベロシティを下げるほど音の立ち上がりも柔らかくなる。

### 弦と胴の響きを聴く

Octet の 4 番（Piano）、5 番（Guitar）、7 番（Cello）を順にソロにする。Piano では和音が切れた直後に残る響き、Guitar では弦を弾いた直後の丸み、Cello では低音の胴鳴りが聴きどころ。Release を短くして少し間を空けて弾くと、弦の音が消えたあとに残る短い響きを聴き取りやすい。

各音源で全弦が一つの響板または胴を鳴らす。響きの中心は鍵盤の高さに追従しない。擦弦 3 種では Body で胴の大きさを変えられる。従来の曲にもこの響きが加わる。ノブと保存済みの値はそのまま使える。

## 金管と打弦と膜鳴

[Parade.RPP](Examples/Parade.RPP) は 108 BPM の 4 小節。冒頭は金管の合間に打弦の和音が入る。3 小節目の前半は打弦が旋律を引き継ぎ、最後は音程の違う太鼓を連打して全員で止まる。Piano 以外は 8 音まで同時に演奏できる。

- **Bonbon Brass**（1 番）は唇の振動と管から戻る波を使う。Fanfare で長い音を伸ばし、Breath で息の強さ、Lips で唇の閉じやすさを変える。Bell を下げると高域が丸くなる。
- **Bonbon Piano**（2 番）はすべてのノブが中央のままで標準のグランド。**Hammer** はフェルトの硬さで、下げると丸く、上げると鋭くなる。**Strike** は弦を叩く位置。**Decay** は余韻の長さ。**Stiffness** を上げるほど高い倍音が上にずれ、鐘や古いアップライトに近づく。**Resonance** はペダル中にほかの弦が響く量、**Width** は左右の広がり。同時に 64 音まで鳴る。音色は Grand、柔らかい Felt、硬い Tack の 3 種。
- **Bonbon Drum**（3 番）は、ばちが円い膜に沈み、跳ね返される太鼓。上のボタンで太鼓を選ぶ。上の段はばちで叩く Kick、Snare、Tom、Timpani、下の段は手で叩く Conga、Bongos、Darbuka、Djembe、Frame Drum、Cajon。1 台で 1 つの太鼓を受け持つので、ドラムセットはトラックを分けて組む。どの太鼓も、鳴っている膜を打ち直すと、その揺れの上に次の音が乗る。
  - 共通のつまみは、ばちや手の硬さ **Hardness**、中央から縁への打点 **Rim**、高さ **Tune**（半音）、余韻を抑える **Muffle**。残る 2 つは太鼓に合わせて役割が変わる。太鼓のボタンを押すと、つまみもその太鼓の標準の値になる。
  - **Kick** は 36（C2）で鳴る。35（B1）はビーターを膜に押し付けたまま止める短い音。強く踏むとフェルトがつぶれ、奥の芯が膜を突いてカツッと鳴る。**Front** は前の膜の響き、**Punch** は踏んだ瞬間の突き。
  - **Snare** は 38（D2）で鳴る。弱いとかすかに触れるだけで、強く叩くと縁にも当たって胴が鳴る。40（E2）はいつも縁に当てるオープンリムショット、37（C#2）は膜にスティックを置いて肩で縁を打つクローズドリムショット。**Wires** は裏の膜の下に張った線の量、**Tension** はその張り。Snare の **Rim** は、強く叩いたときに縁へ当たる量。
  - **Tom** と **Timpani** は鍵が音程になり、鍵ごとに 1 つの太鼓が鳴る。Tom は鍵を離しても鳴り続ける。**Bottom** は裏の膜の響き、**Glide** は強打で音程が上がる幅。
  - **Timpani** は鍵を離すと手で止める。CC64 のペダルで伸ばせる。**Kettle** を上げると釜の空気で振動の比が 2:3:4 に近づき、音程がはっきりする。
  - **手で叩く太鼓** は、鍵が叩き方になる。C が中央を手のひらで叩く低い音（Bass）、D が縁寄りの伸びる音（Open）、E が縁を鋭く叩く音（Slap）、F から B が手を膜に残して止める音（Muted）。36（C2）からのオクターブが基準の太鼓で、1 オクターブ上は同じ種類の小さい太鼓、下は大きい太鼓。Conga は低いほうと Quinto、Bongos は低いほうと高いほうになる。**Air** は胴や枠の中の空気が鳴らす低い音の量、**Rim** は打点を中央か縁へずらす量で、50% が普段の位置。Djembe だけは録音と比べず、公表されている音の高さを目安に作った。
  - **Cajon** は膜の代わりに四角い板を叩く箱。鍵と叩き方は手で叩く太鼓と同じで、箱は 1 台だけなのでオクターブを変えても同じ音になる。**Wires** は板の裏に触れる線の量、**Tension** はその張り。0 にすると線のないペルー式の箱になる。
- **Bonbon Hat** はドラムセットのハイハット。上下 2 枚の合金の板があり、上の板を叩く。鳴らすのは 42（F#2）がクローズ、46（A#2）がオープン、44（G#2）がフットクローズ。踏み込むと 2 枚がこすれて短く鳴り、間に閉じ込めた空気がコツッと低く響く。少し緩めると上の板が揺れるたびに下の板へ当たってジャーッと続き、離しきると長く響く。オープンのあとに 42 か 44 を鳴らすと響きが止まる。**Closed** と **Open** はそれぞれのキーで開く量。Closed は 50 が軽く閉じた標準で、25 より下は固く踏み込んだキチキチの音になる。**CC4** を送ると 46 の開き具合を足の動きどおりに変えられ、0 で全開、127 で踏み込みになる。44 と 42 は CC4 に関係なく踏んだ状態で鳴る。**Size** は直径で、小さいほど高く、銅鑼のような低い響きが減る。**Ring** は余韻の長さ、**Stick** はチップの硬さと高音の量、**Edge** は強く叩いたときにスティックのショルダーでエッジを叩く量、**Air** は閉じた 2 枚の間にこもる低い音の量。**Wash** は板の中で低い響きが高い響きへ移る速さ。**Tone** は 2 kHz を中心に暗くも明るくもでき、**Body** は 1 kHz より下の太さ、**Pitched** は決まった高さの響きがどれだけ目立つか（下げると雑音に近く、上げると音程感が出る）。8 分や 16 分の裏は 40〜60、表は 75〜100、アクセントは 110 以上のベロシティが目安。
- **Bonbon Cymbal** はスタンドに載せた 1 枚のシンバル。同じ板のどこを叩くかで音が変わり、49（C#3）がエッジ、51（D#3）がボウ、53（F3）がベル。前の響きの上に次の一打が重なる。低い揺れは 10 秒以上、高い揺れは 1 秒ほどで消える。大きく揺れるほど、低い揺れの力が速く高い揺れへ移るので、エッジの強打は叩いた少しあとに高音が開き、強いほど音程が崩れて割れるように鳴る。**Wash** は力の移る速さで、上げるほど刻みのあとのシャーが増え、クラッシュは明るく早く割れて早く消える。シンバル本体もスタンドの上で揺れ、余韻がゆっくりうねる。強く打つほど、また縁に近いほど大きく揺れる。**Size** は直径、**Ring** は余韻の長さ、**Stick** はチップの硬さ。**Tone** は 2 kHz を中心に暗くも明るくもでき、**Body** は 1 kHz より下の太さ、**Pitched** は決まった高さの響きがどれだけ目立つか（下げると雑音に近く、上げると音程感が出る）。チャンネルまたは鍵ごとのアフタータッチは板を手で握る強さで、クラッシュのチョークに使う。ライドのレガートは表を 90〜105、裏を 60〜80 のベロシティが目安。ライドとクラッシュは別々のトラックに 1 台ずつ置く。

独奏は、[Ragtime.RPP](Examples/Ragtime.RPP) がマリンバ、[Timpani.RPP](Examples/Timpani.RPP) がティンパニ 4 台、[Etude.RPP](Examples/Etude.RPP) がギター。表情はすべて打鍵の強さだけで付けてある。Ragtime は左手の低音と右手の旋律の分かれ方、Timpani は弱い連打が膨らむところと 19 小節目のロール、Etude は同じ弦の速い連打を聴く。

打弦と膜は打鍵時に硬さと位置が決まる。Decay は押鍵中の減衰、Release は離鍵後の余韻を調整する。

## 管と擦弦

[Prelude.RPP](Examples/Prelude.RPP) は J. S. Bach の無伴奏チェロ組曲第 1 番 BWV 1007〈プレリュード〉全 42 小節を Bonbon Strings の Cello 1 人だけで演奏する（約 2 分 40 秒）。スラーは MIDI の音の重なり、抑揚・ビブラート・噛み・弓圧・弓の位置は CC で書いてある。テンポの揺れは音符の位置に含まれるので、小節線とは揃わない。22 小節のフェルマータ、31 小節からの長い高まり、39 小節以降の頂点を聴く。Angel Cake の Mix で響きの量を変えられる。[PreludePlain.RPP](Examples/PreludePlain.RPP) は同じ音符を同じ強さ・一定のテンポで並べ、CC を一つも書かない版。聴き比べると、音源の自動の表情と CC で書いた表情の違いが分かる。

[Csardas.RPP](Examples/Csardas.RPP) と [Bourree.RPP](Examples/Bourree.RPP) は Violin、[Sarabande.RPP](Examples/Sarabande.RPP) は Viola の独奏。Bourree では和音から速い動きへ移るところと、最も高い弦に上がったときの音量を聴く。Sarabande では長い音の膨らみと、3〜4 音の和音を崩さずに鳴らせているかを聴く。どちらも抑揚、ビブラート、噛み、弓圧、弓の位置を CC で書いてある。

Violin・Viola・Cello・Contrabass は CC を書かなくても弾き方から表情を付ける。CC を書くと、その項目だけ自動をやめて値どおりに動く。書いた値は次の値まで続き、CC121 で全項目が自動に戻る。

| CC | 項目 | 書かないとき | 0 | 127 |
|---|---|---|---|---|
| 1 | ビブラート | 伸ばした音に少し遅れて入る | 揺れなし | 約 ±36 セント |
| 11 | 弓の速さと重さ | フレーズの頭は弱く入り、高い音ほど強く、ふだんより長い音は抜けていく | 弓が止まる | 打鍵どおり |
| 16 | 噛み | Bite のつまみと、実際の音の強さ。重ねた音には付かない | 滑らかに始まる | 弾き始めに弦をひっかく雑音が出る |
| 17 | 弓圧 | Pressure のつまみ | 丸く暗い音 | 鋭く明るい音 |
| 18 | 弓の位置 | Contact のつまみ | 駒寄り。強く鋭い | 指板寄り。弱く柔らかい |

まずは音符を重ねるか離すかと、打鍵の強さだけで試す。**Bite** は弾き始めに弓の毛が擦れる音の量。CC16 を書いた音では Bite は働かない。

前の音を押したまま次の音を弾くとスラーになり、弓の動きを保つ。1 人のときは、同じ弦の上なら前の音から移り、別の弦なら前の音も押している間は鳴り続ける。弦は、開放音が弾く音以下のうち最も高いものを使う。音を離してから弾くと弓を返す。

**Play** は奏法。演奏中は低い白鍵でも切り替えられる。鍵は音を鳴らさず、次に弾く音から効き、別の鍵を押すまで続く。C2 より低い鍵（MIDI 36 未満）は発音しない。低い黒鍵は[胴を叩く](#bonbon-guitar-と-bonbon-mallet)。

| 鍵（MIDI） | 奏法 | 弾き方 |
|---|---|---|
| C1（24） | Arco | 普通に弓で弾く |
| D1（26） | Spiccato | 弓を弦に落として弾ませる。毛が擦れて胴が鳴り、弓が離れたあとは弦が自由に響いて消える。鍵の長さは関係ない |
| E1（28） | Tremolo | 弓を細かく往復させる |
| F1（29） | Pizzicato | 指ではじく。弓の CC は効かず、打鍵の強さで決まる。離した瞬間に胴が鳴り、鍵の長さに関係なく自然に消える |
| G1（31） | Harmonic | 鍵の高さで鳴る笛のような音。最も低い開放弦の 2 オクターブ上から使う |
| A1（33） | Glide | 音を重ねると、同じ弦の上を滑って移る |

再生を始めるか Play のボタンを変えると、ボタンの奏法に戻る。曲の途中から再生すると手前の切り替え鍵は読まれないので、曲全体で使う奏法はボタンで選ぶ。鍵とボタンが違う間は、使用中の奏法に印が付く。鍵の名前は REAPER の表示（中央のド = C4）に合わせた。

[Tango.RPP](Examples/Tango.RPP) は Viola と Piano のためのオリジナル。冒頭でヴィオラが低い弦で弾くテーマが、形を変えて全曲を通る。0:02 は胴を叩く返事、0:24 からは 1 オクターブ上のテーマ、0:40 からは歌、1:04 はテーマがゆっくり戻る頂点。1:17 からはピアノが低音で受け継ぎ、1:33 からは全音上の調で速い弓になる。弓の量、圧力、位置、揺れは CC11・17・18・1 に細かく書いてある。

[Variations.RPP](Examples/Variations.RPP) は 1 つの主題を Violin の奏法で変奏する。順に弓、ピチカート、スピッカート、グライド、ハーモニクス、トレモロ、速いスピッカート、弓。

**Vibrato** は押さえた音に自動で付く揺れの深さ。小さな揺れが胴の多数の共鳴を横切り、倍音ごとに強弱が動く。この動きが音色を作るので、0 にすると電子音に近づく。CC1 を書くと自動の揺れと入れ替わる。

[Arco.RPP](Examples/Arco.RPP) は **Bonbon Strings** を 1 人にして、1 小節目が Cello、2 小節目が Viola、3 小節目が Violin。それぞれ低・中・高音で同じ音型を弾き、4 小節目から重なる。楽器はトラックごとに選ぶ。音域での自動切り替えや発音制限はない。

**Contrabass** は E1・A1・D2・G2 の 4 度調弦。譜面ではなく実際に鳴る高さで弾く。最低音の E1 が Cello の奏法の鍵と重なるので、奏法と胴の鍵は 1 オクターブ下の C0（12）から始まる。[Walk.RPP](Examples/Walk.RPP) は Pizz で弾くウォーキングベース。2 小節はベースだけで、3 小節目からドラムとピアノが加わり、最後の 3 音だけ弓に持ち替える。

4 つの楽器は同じ規則で鳴り、最低弦の高さ、胴の放射、余韻の長さだけが違う。鍵を離すと弓が弦を離れ、胴の響きが短く残って消える。左右の音も異なる。**Body** を上げると胴が大きくなったように共鳴が下がる。

[Rosin.RPP](Examples/Rosin.RPP) の 1 小節目は Viola のまっすぐなロングトーン。2 小節目は同じ音を伸ばしながらモジュレーションホイール（CC1）を上げ、音を切る前に戻す。後半は Cello が別のタイミングで揺れる。自分で弾くときも、まずホイールを下げて弓が弦を捉える音を聴き、そこから少しずつ上げてみよう。

弓で弾かれた弦は、1 周期に 1 回りする折れ目として動く。折れ目が弓を通る短い間だけ弦が滑り、毛が擦れる。この動きを直接作るので、弓圧や速度を極端にしても音は途切れない。

管の独奏は 3 曲。[Allemande.RPP](Examples/Allemande.RPP) は Flute で、低い音から高い音への跳躍と息継ぎを聴く。[Capriccio.RPP](Examples/Capriccio.RPP) は Bonbon Reed の Clarinet で、低音域と高音域を素早く行き来してもスラーがつながるかを聴く。[Napolitaine.RPP](Examples/Napolitaine.RPP) は Brass の Trumpet で、弱く軽い舌の切り方から最後の強い速吹きまでを聴く。[Quatuor.RPP](Examples/Quatuor.RPP) は金管 4 種の四重奏で、Trumpet、Horn、Trombone の順に主役が移り、最後に全員で締める。[Promenade.RPP](Examples/Promenade.RPP) は Trumpet のフォルテの独奏で始まり、金管五重奏が答える。強く吹いたときの輝きを聴く。[Triomphe.RPP](Examples/Triomphe.RPP) はフォルティシモの合奏。強さ 90 を超えるあたりから、音量だけでなく音色が割れるように明るくなる。CC11 も最大近くまで上げると、さらに高い帯域が煌めく。CC11 が息、CC1 が揺れ、CC16 が舌の強さ。

[Dusk.RPP](Examples/Dusk.RPP) は Bonbon Reed の Saxophone のためのバラード。前半はアルトで、しゃくり上げる長い音と音の終わりの落としを聴く。後半はテナーが低い音域から入り、0:21 と 0:29 からのフレーズに CC18 でうなりを通してかける。最後の 2 小節は二声。

[Strut.RPP](Examples/Strut.RPP) は 3 本の Saxophone のためのファンク。0:02 からバリトンのリフ、0:11 からアルト、0:21 から CC18 でうなるテナーを聴く。0:30 からは 3 本が重なる。奏者が 1 つの部屋に並ぶミックスで、響きは全員で共有する Room の Angel Cake だけ。奥行きは送る量、左右はパンで決める。同じ伴奏を 2 回弾いたギターが両端、ドラムとベースが中央。ソロを吹く人は中央に立ち、バリトンは伴奏に回ると反対側へ寄る。サックスのトラックをソロにすると、CC11 の息、CC1 のビブラート、ピッチベンドのしゃくり上げを 1 本ずつ確かめられる。

[Serenade.RPP](Examples/Serenade.RPP) は 108 BPM の 4 小節。最初の旋律を 1 番の笛、次の小節で 2 番のシングルリードが同じ強弱で吹く。後半は二声に分かれる。3 番をソロにすると、弓の切り返しが聴き取りやすい。

- **Bonbon Flute** は縁に当てた息で鳴る笛。Flute、Recorder、Ocarina、Shakuhachi、Pan Flute を選べる。Recorder は澄んで息が少なく、Ocarina はほぼ基音だけ、Shakuhachi は息の音が濃く、Pan Flute は奇数倍音が目立ち、高い音ほど基音が薄く、息が擦れる。ボタンで選ぶと Attack・Vibrato・Tongue もその楽器の値になる。Piccolo は Flute の高い音域で弾く。**Air** は息のざらつき、**Edge** は息の当て方のずれで、上げると偶数倍音が増える。
- **Bonbon Reed** はリードで鳴る管。Clarinet、Oboe、English Horn、Bassoon と、Alto・Tenor・Baritone の Saxophone を選べる。口で押した息がリードの隙間を通り、管から戻る波が隙間を開け閉めして、音が自分で育つ。管の形だけで性格が分かれ、筒の Clarinet は奇数倍音が目立ち、円錐のほかの楽器は全倍音が鳴る。ボタンで選ぶと Attack・Vibrato・Tongue もその楽器の値になる。**Reed** はリードの閉じやすさ、**Growl** はのどを震わせて音を荒らすうなりで、CC18 でも動かせる。音の頭からフレーズの終わりまでかけ続けると自然に聞こえる。Saxophone は弱く吹くと丸く、強く吹くとリードが叩きつけられて上の倍音が急に増える。**Vibrato** は音程より音の明るさが大きく揺れる。音が変わるとタンポの音が小さく混ざる。しゃくりと音の終わりの落としはピッチベンドで書く。最低音は Clarinet D3（50）、Oboe A♯3（58）、English Horn E3（52）、Bassoon A♯1（34）、Alto C♯3（49）、Tenor G♯2（44）、Baritone C2（36）。
- **Bonbon Brass** は唇の震えで鳴る楽器。Trumpet、Trombone、Horn、Tuba、Conch（法螺貝）、Didgeridoo を選べる。唇が 1 周期に 1 回だけ息を通し、元の波はいつも最強奏の明るさで、弱く吹くほど上の倍音から閉じる。**Lips** はその開き具合、**Bell** は管の明るさ。Conch は唇で無理に絞り出す荒い音で、音程が震え、スラーは引きずるように動く。息の音も多い。低い音域は A2–D3–A2、高い音域は C4–F4–C4 のように 4 度で動かし、頭の 2 音を 16 分で駆け抜けると、らしくなる。Didgeridoo は奏者の口の響きが音に重なり、700〜2800 Hz の共鳴が動く。**Bell** の代わりの **Vowel**（CC18）がその中心、**Tongue** が音の頭の動き、**Vibrato** がゆっくりした上下を決める。CC18 を書くと自動の動きは止まり、口は書いた値どおりに動く。音域は C1〜F♯2 あたり。
- **Bonbon Strings** は **Contact** を下げるほど駒寄りになり、強く明るい。**Pressure** は音色の明るさ、CC11 は音量と明るさを動かす。

管の 3 台も CC を書かなくても表情が付く。打鍵の強さが息の強さになり、音量と音色が一緒に変わる。前の鍵を押したまま次を弾くとスラー、離して弾くと舌で切り直す。音の間がふだんより空くと、次の音から新しいフレーズとして弱く入り直す。Vibrato を上げた音は遅れて揺れる。CC を書いた項目だけが値どおりに動き、CC121 で自動に戻る。

| CC | 管の項目 | 書かないとき |
|---|---|---|
| 1 | ビブラート | Vibrato のつまみ。伸ばした音に少し遅れて入る |
| 11 | 息の強さ | フレーズの頭は弱く入り、高い音ほど強く、ふだんより長い音は抜けていく |
| 16 | 舌の強さ | Tongue のつまみと、実際の音の強さ（打鍵と CC11） |
| 17 | 2 番目のつまみ | Air / Reed / Lips |
| 18 | 3 番目のつまみ | Edge / Growl / Bell |

擦弦は 16 人まで、管は 8 音まで。同時に押した鍵は和音として別々に鳴る。Attack は息や弓が立ち上がる時間、Release は離鍵後の余韻。

## Bonbon EPiano

槌で叩いた金属の棒を、すぐ横のピックアップで拾う電気ピアノ。棒はほぼ単純に揺れるだけで、倍音はピックアップの前を通り過ぎるときに生まれる。強く弾くほど揺れが広がり、丸い音から割れた音へ変わる。同時に 32 音まで鳴る。

- 上のボタンで **Tine**（Rhodes 型、鈴のような細い棒とコイル）と **Reed**（Wurlitzer 型、平たいリードと帯電した板）を選ぶ。
- **Hardness** は槌先の硬さ。上げると打った瞬間の金属音が増える。
- **Offset** は棒とピックアップの中心のずれ。0% に近いほど 1 オクターブ上の音が目立ち、上げると基音が太くなる。
- **Closeness** はピックアップの近さ。上げると弱く弾いても音が割れる。
- **Depth** と **Speed** はトレモロ。Tine は左右に揺れ、Reed は音量が揺れる。CC1 を書くと Depth の代わりになる。
- アンプの歪みやコーラスは付けていない。後ろにほかの FX を挿す。

[Amber.RPP](Examples/Amber.RPP) は Tine を主役にした短いオリジナル（92 BPM、約 48 秒）。0:00 から Tine だけの旋律、0:05 からベースとドラム、0:16 から右に **Reed** の相づち。0:26 のブレイクは低い音を強く弾き、音が割れる様子を聴ける。0:31 で旋律が戻り、0:42 の長い和音では CC1 でトレモロが深くなる。

## Bonbon Guitar と Bonbon Mallet

[Dulcet.RPP](Examples/Dulcet.RPP) は 108 BPM の 4 小節。1 小節目の弦と 2 小節目の打音が同じフレーズを弾く。3 番のベースをミュートすると、旋律の余韻を比べやすい。どちらも外部サンプル不要。Guitar は 12 音、Mallet は 16 音まで重なる。

**Bonbon Guitar** は指が弦を離した瞬間に全部の倍音が鳴り、1 つの胴が応える。音はフレットが最も少ない弦で鳴り、6 本の弦はそれぞれ硬さと減り方が違う。上のボタンで **Nylon** と **Steel** の弦を選ぶ。Steel は Nylon より高い倍音が多く、長く残る。Decay・Damping・Body は 50% が実際のギターに近い値。

- **Play** は弾き方。演奏中は低い白鍵でも切り替えられる。鍵は音を鳴らさず、次に弾く音から効き、別の鍵を押すまで続く。C2 より低い鍵（MIDI 36 未満）は発音しない。

| 鍵（MIDI） | 弾き方 | 音 |
|---|---|---|
| C1（24） | Finger | 指で弾く |
| D1（26） | Pick | ピックで弾く。音量は指と同じで、高い倍音が増える。もっと硬い音は Hardness を上げる |
| E1（28） | Slap | 弦を強く弾き、フレットに当てて鳴らす。強さ 64 を超えると、弦がバチンと鳴る音が加わる |
| F1（29） | Mute | 手の付け根を弦に置いて、すぐに止める。弱く弾くほど早く止まり、強さ 50 以下では音程のほとんどない短い音になる。強く弾くと Slap と同じくバチンと鳴る |
| G1（31） | Harmonic | 弦に軽く触れて弾く、鐘のように澄んだ音。弾いた鍵の高さで鳴る |
| A1（33） | Legato | 弾き直さずに左手だけで次の音へつなぐ。高い音へはハンマリング、低い音へはプリング |
| B1（35） | Slide | 押さえた指を滑らせて次の音へつなぐ。前の音がなければ 2 フレット下から滑り込む |

再生を始めるか Play のボタンを変えると、ボタンの弾き方に戻る。鍵とボタンが違う間は、使用中の弾き方に印が付く。[Reel.RPP](Examples/Reel.RPP) は Pick で和音をかき鳴らし、続けて速い単音とアルペジオを弾く。[Slap.RPP](Examples/Slap.RPP) は低音の鍵で Slap と Mute を行き来する。3 小節目まではギターだけ、4 小節目の終わりからドラムが入る。

Harmonic は、開放弦の 12・7・5 フレットで出せる高さならその弦で鳴り、余韻が長い。ほかの高さは、1 オクターブ下を押さえた弦に触れて鳴らす。強さ 100 を超えると、指で叩いて鳴らしたようにバチンという音が少し混じる。

低い黒鍵は胴を手で叩く。Violin、Viola、Cello も同じ配置（Contrabass は 1 オクターブ下）で、音は胴の大きさに合わせて変わる。弦の奏法や鳴っている音はそのまま続くので、弾きながら叩ける。

| 鍵（MIDI） | 叩き方 | ドラムに例えると |
|---|---|---|
| C#1（25） | Palm。手の付け根で表板を叩く | バスドラム |
| D#1（27） | Thumb。親指の横で駒の近くを叩く | 低いタム |
| F#1（30） | Fingers。3 本の指で表板の上の方を叩く | スネア |
| G#1（32） | Knuckle。指の関節で側面を叩く | リムショット |
| A#1（34） | Nail。爪で軽く叩く | ハイハット |

Legato と Slide は、同じチャンネルで鳴っている音のうち、1 オクターブ以内でいちばん近い音から続ける。前の音が消えきらないうちに次の音を弾く。

CC1 は弦を押さえた指の揺れで、上げるほど幅が広がり、少し速くなる。揺れは押さえた高さから上へ、チョーキング中は下へ動く。ピッチホイールは上下 2 半音のチョーキング。Electric と Bass でも同じように使える。

**Bonbon Electric** と **Bonbon Bass** は、同じ弦と弾き方にピックアップを組み合わせたエレキギターとエレキベース。単体では素の弦の音だけが出る。後ろに [Lava Cake](#lava-cake) を挿すとアンプを通した音になる。胴はほとんど鳴らないので、胴を叩く鍵はない。

- **Pickup** は弦のどこを拾うか。Neck は太く、Bridge は細く硬い。Both は両方を混ぜる。**Tone** を下げると高域が丸くなる。
- **Level** はギター本体の音量つまみにあたる。上げるほどアンプが強く歪む。
- Electric の奏法の鍵は Guitar と同じ C1（24）から。Bass は最低音の E1 と重なるため、1 オクターブ下の C0（12）から始まる。

[Volt.RPP](Examples/Volt.RPP) は、左右で別々に弾いた歪んだギターのリフで始まる。リフは 1 音目を次の音まで伸ばし、続く短い音は同じ弦に手を置いた Mute で弱く弾いている。5 小節目からクリーンギターとスラップベースの上でソロが入り、Legato、Slide、チョーキング、CC1 の揺れを試せる。どのギターとベースにも Lava Cake を挿した。リフとクリーンは強めの歪みに Trifle のコーラス、Millefeuille のディレイ、長い残響を重ね、リードはディレイと短い残響だけにしている。最後の和音にはハーモニクスが重なる。

強く叩くほど大きく、多くは明るくなる。叩く場所は毎回わずかにずれる。[Porch.RPP](Examples/Porch.RPP) は弦と胴を同時に使うギター 1 本の曲で、冒頭と 10・11 小節目、最後の音は Harmonic の和音、8・9 小節目は胴が中心になる。

- **Position** は弾く位置。開放弦の長さに対する割合で、小さいほど駒寄りで細く硬い音、50% は中央で丸い音。高いフレットを押さえても手の位置は動かない。
- **Hardness** は指やピックの硬さ。50% がそれぞれの弾き方の標準。上げると音量はほぼそのままで高い倍音が増え、下げると丸くなる。強く弾くほど弦を離すのも速くなり、音量と一緒に明るさが増す。
- **Decay** は余韻、**Damping** は高い倍音の消える速さ。弦を押さえた短い音は Play の Mute で出す。
- **Body** を上げると胴が大きくなったように響きが下がる。

**Bonbon Mallet** の [Inlay.RPP](Examples/Inlay.RPP) は 6 小節。1〜4 小節は同じ旋律をシロフォン、マリンバ（1 オクターブ下）、ヴィブラフォン、グロッケン（2 オクターブ上）の順に弾き、最後に 4 台が合流する。

[Facets.RPP](Examples/Facets.RPP) は同じ旋律でばちの硬さを比べる。1〜2 小節目は Xylophone（50 → 95%）、3〜4 小節目は Glockenspiel（50 → 95%、C6〜E7）。Hard プリセットでは接触が短くなり、打撃直後だけ高い振動が加わる。

上のボタンは音板と、その楽器に合う Play と Tube を切り替える。ばちや余韻も一緒に変えるには同名の REAPER プリセットを選ぶ。Felt Mallet はマリンバを柔らかいばちで弾く設定。

- **Hardness** はばちの硬さ。50% が標準。硬いほど、また強く叩くほど、ばちが早く離れて高い振動が加わる。弱く叩いた音はほとんど基音だけになる。打点は毎回わずかにずれる。
- **Play** は鳴らし方。ギターと同じく低い白鍵でも切り替えられ、その鍵は音を出さない。

| 鍵（MIDI） | 鳴らし方 | 音 |
|---|---|---|
| C1（24） | Ring | 鍵を離しても自然に消えるまで鳴る。ヴィブラフォンならペダルを踏んだまま |
| D1（26） | Damp | 鍵を離すと止まる。CC64 のペダルを踏んでいる間は鳴り続ける。押した瞬間に、離した鍵の余韻も止まる |
| E1（28） | Dead stroke | ばちを音板に押し付けたままにする。高い倍音はすぐ止まり、共鳴管の丸い響きが少し残る |

- ヴィブラフォンのプリセットは Damp、ほかは Ring。Ring で弾き、和音の変わり目で D1、続けて C1 を押すと、ペダルを踏み替えた音になる。
- **Decay** は 50% でそれぞれの楽器らしい長さ。**Release** は Damp で音が止まるまでの時間。
- **Strike** は打点。50% が音板の中央。
- **Tube** は共鳴管。上げると基音が太くなり、早く消える。管のないグロッケンは 0%。上げると実物にはない管が付く。
- **Width** は鍵盤の低音を左、高音を右へ広げる幅。
- ヴィブラフォンは CC1 で、共鳴管の羽根のモーターが回る。羽根が管を開け閉めし、基音だけがワウワウと揺れる。0 で止まり、上げるほど速い（1 秒に 1〜9 回、64 で 5 回）。止めると、羽根はその回転を終えて開いた位置で止まる。

## Bonbon Harpsichord

[Praeludium.RPP](Examples/Praeludium.RPP) は J. S. Bach の平均律第 1 巻、ハ短調の前奏曲。32 音ポリフォニックのチェンバロ。鍵を押すと爪が弦を引っかけて離す。強く弾いても音量はわずかしか変わらないので、鍵を押さえる長さとテンポで表情を付ける。

- 上のボタンは鳴らす弦の組。**8'** は 1 組、**8' + 8'** は同じ高さの 2 組、**8' + 8' + 4'** は 1 オクターブ上を加える。**Lute** は弦をフェルトで押さえた短い音。
- **Quill** は爪の硬さ。上げると高い倍音が増える。**Decay** は 50% が実際のチェンバロに近い余韻。
- **Release** は離鍵後に弦が止まるまでの時間。

## Bonbon Harp

[Fontaine.RPP](Examples/Fontaine.RPP) は変ニ長調の短いオリジナル。分散和音、グリッサンドと続き、最後はハーモニクスが主題を返す。32 音ポリフォニックのコンサートハープ。実際のハープには弦を止めるダンパーがないので、鍵を離しても音はゆっくり消える。CC を書かなくても、ベロシティだけで音量と明るさが変わる。

- **Open** はふつうの弾き方。**Harmonic** は弦の真ん中に手を触れ、1 オクターブ低い弦から弾いた鍵の高さの澄んだ音を出す。
- **Position** は弾く位置。右端が弦の中央、下げると響板の近くを弾く硬い音になる。**Hardness** は指先の硬さ。
- **Decay** は 50% が実際のハープに近い余韻。**Release** は離鍵後に消えるまでの時間。短くすると、弾いてすぐ手で止める音になる。
- **Resonance** は、弾いていない弦が一緒に鳴る量。
- 和音が変わるところで響きが濁るときは Release を下げる。CC64（ペダル）を踏むと、離した音も自然に消えるまで残る。

## Bonbon Strings

[Romance.RPP](Examples/Romance.RPP) は弦楽合奏のための短いオリジナル。5 台で第 1・第 2 Violin、Viola、Cello、Contrabass を受け持つ。1 台が 1 つのパートで、中に 1〜16 人の奏者がいる。それぞれが自分の弓を持ち、音程、ビブラート、弾き始めが少しずつ違う。CC を書かなくても合奏になり、CC1 と CC11 を書けばビブラートと弓の強さを動かせる。

- **Instrument** はパート。最低音は Violin が G3、Viola が C3、Cello が C2、Contrabass が E1。
- **Players** は人数。1 は独奏で、重音も 1 人で鳴らす。Looseness と Width は 2 人以上で効く。音量はほぼ変わらず、増やすほど厚く滑らかになる。負荷も人数に応じて増える。
- 和音は奏者が分け合う。10 人で 3 音を弾くと 3〜4 人ずつになる。人数より多い鍵は一部が鳴らない。
- 前の鍵を少し重ねて次を弾くとスラーでつながる。間を空けると弓を返す。
- **Looseness** は弾き始め、スラーで指を替える時刻、音程のばらつき。0% は全員が揃い、上げると大人数の緩い合奏になる。弾き始めは Arco より Spiccato、Tremolo、Pizzicato の方が揃う。
- **Width** は席の広がり。合奏は響きの中で自然に混ざる。乾いた音のままだと奏者どうしの似た音色が目立つので、後ろに Angel Cake（目安は Mix 20〜30%、Decay 2 秒前後）を足す。管の合奏も同じ。
- **Attack** はゆっくりした弓の立ち上がり。パッドは 500 ms 以上が合う。速い刻みは **Spiccato** を使う。
- **Tremolo** はトレモロで弓を返す回数。初期値の 12 回／秒が録音に近い速さ。合奏では全員がほぼ同じ速さで返す。
- **Play** は奏法。最低音より下の白鍵でも選べる。残りのつまみは[管と擦弦](#管と擦弦)を参照。

合奏に Players を 1 にした 1 台を重ねると、首席奏者のように旋律が前に出る。

## 金管の合奏

[Jubilee.RPP](Examples/Jubilee.RPP) は金管とティンパニのための短いオリジナル。0:00 から Trumpet 3 人のファンファーレ、0:09 から Horn 4 人の歌、0:18 から全員。**Bonbon Brass** を 1 パートに 1 台使う。全員が 1 つのホールに座るミックスで、響きは Hall トラックの Angel Cake だけ。左右はパン、奥行きは Hall へ送る量で決める。後ろの壁へ吹く Horn と奥の Timpani を多めに送ってある。響き全体の量は Hall のフェーダーで変える。

- **Players** は人数。1 はソロ、2〜8 は合奏。奏者ごとに唇と管を持ち、音程、息の揺れ、ビブラート、吹き始め、音の明るさが少しずつ違う。ベルから先の響きは共有する。負荷は 1 人増えるごとに 1 コアの約 2〜3%。
- 和音は奏者が分け合う。3 人で 3 音を弾くと 1 人ずつになる。人数より鍵が多いときは、足りない分だけ奏者が増える。
- 前の鍵を少し重ねて次を弾くと、全員がスラーで移る。間を空けると舌を突く。
- 舌を突いた直後は、たまった息が抜けて明るくなる。強い音ほど大きく、弱い音ではほとんど変わらない。強さは打鍵だけでなく CC11 でも決まり、量は **Tongue** か CC16 で変える。ソロでも同じ。
- **Looseness** は吹き始めと音程のばらつき、**Width** は席の広がり。どちらも 2 人以上で効く。
- Trumpet と Trombone は 3 人、Horn は 4 人、Tuba は 1 人がオーケストラの標準に近い。

## 木管の合奏

**Bonbon Flute** と **Bonbon Reed** にも Players・Looseness・Width がある。使い方は[金管の合奏](#金管の合奏)と同じで、1 がソロ、2〜8 が合奏。

[Voliere.RPP](Examples/Voliere.RPP) は木管だけの短いオリジナル。0:00 から Oboe の独奏、0:08 から Flute 3 人、0:17 から Clarinet 3 人が最低音域で歌う。0:23 の音階は Clarinet から Oboe、Flute へ切れ目なく渡り、0:25 から全員。CC11 は中間部の歌と、その後の盛り上がりにだけ書き、CC121 で自動に戻している。ほかは音符とベロシティだけで、CC1 はどこにも書いていない。

- オーケストラなら Flute、Oboe、Clarinet は 2〜3 人、吹奏楽の Clarinet は 8 人に近い。Saxophone は 2〜3 人にするとユニゾンのリフが厚くなる。
- Saxophone の Growl と息の雑音も奏者ごとに揺れる。
- 1 人増えるごとの負荷は 1 コアの約 1〜3%。

## Sugar Plum と Baklava

**Sugar Plum** は正弦波 4 基の線形 FM。A は常に出力し、B・C・D は Out か自分より前の 1 基に送る。複数を同じ送り先にまとめられる。Ratio は鍵盤の周波数に対する倍率。Level は Out なら音量、それ以外は変調の強さ。Decay を右端の Hold にするとその発振器は減衰しない。Index は全体の変調の深さ、Feedback D は D 自身への戻し量。高音で深く変調すると折り返しが聞こえる場合がある。

**Baklava** は 1〜16 倍の周波数の正弦波を足す。棒を上下にドラッグして各成分の強さを変える。1 が基音。Tilt で高次の倍音をまとめて増減し、Damp を上げると高い成分から早く消える。高音域では再生できない倍音を除く。Reed で偶数番を足すと音の空洞感が薄れる。

## Macaron

[KitFlight.RPP](Examples/KitFlight.RPP) では同じ MIDI が 1 小節ずつ、粗い 8 ビットの **Crisp**、低音が長く残る **Deep**、木のように短く響く **Dry**、金属的な **Alloy** の順に鳴る。40 音すべてをコードで生成する。

- [Macaron.RPP](Examples/Macaron.RPP) では内蔵ビートを再生しながら左上でキットを替えられる。パッドを押し、ステップ上の **Kit** で追従、音色名で固定。下線が固定の目印。**All follow kit** で固定を一括解除する。
- **Kick / Snare / CH / OH** を選ぶと左上に調整バーが出る。左右ドラッグでキックの減衰、スネアの胴鳴り、開閉別のハットの明るさを調整し、ダブルクリックで 50% に戻す。次の打音から反映される。
- **Pattern** は REAPER のテンポに同期する。パッドを押して音を選び、下のステップをクリックすると通常、アクセント、休符の順に変わる。Shift + クリックでゴーストノート。ステップを編集すると自動で Pattern に切り替わる。
- **Load** で Four Floor、Pocket、Fill または Clear を選ぶと全パートを書き換える。FACTORY の音色変更では打ち込みを保持する。Swing は内蔵パターンにだけ効く。
- **MIDI** が新規挿入時の初期設定。パッドの左から順に 36、38、39、42、46、43、50、37、56、49。CH で OH の余韻を止められる。

## 帯域とステレオ

[GingerSnap.RPP](Examples/GingerSnap.RPP) は Macaron のビートに Glacerie の **Drum Punch** をかけたデモ。再生しながら Mix を 0% と 100% で切り替えて聴き比べる。Glacerie の **Factory presets** からも呼び出せる。

| マクロ | 上げるとどうなるか |
| --- | --- |
| 1 | Gingersnap が打音の立ち上がりを強める |
| 2 | Whoopie Pie の低域のしきい値が下がり、キックの胴鳴りを抑える |
| 3 | Mousse がハイハットなどの強い高域を抑える |
| 4 | Mud Pie が 130 Hz を境に低域の左右差を減らす。広がりのある素材で試すと分かりやすい |

- Banana Split は 1 次のクロスオーバー。Low と High が各 100% で原音になる。Glacerie で低域と高域を別々に加工するには、同じ Split の Banana Split を並列 2 レーンの先頭に置く。等ウェイトの平均を補うため、片方は Low 200%、High 0%、もう片方は Low 0%、High 200% にする。
- Whoopie Pie は 2 帯域で独立に圧縮し、Ratio と Release は共有する。Souffle は Frequency 付近がしきい値を超えたときに最大 Range だけ下げる。More で Q を調整できる。Mousse は高域だけを同様に抑える。
- Battenberg は L/R と M/S を相互変換する。1 台目の First は Mid、Second は Side の出力ゲイン。2 台目ではそれぞれ L、R になる。両方を Init で直列にすると原音に戻る。
- Sandwich Cookie は左右を個別に 0〜20 ms 遅らせる。広げた音はモノでも確認する。

## 空間と特殊処理

- Canele は Root とその 1.5 倍、2 倍の周波数に共鳴する。短い打音で Focus を上げると余韻を聴き取りやすい。
- Langue de Chat の Vowel は 0、25、50、75、100% で A、E、I、O、U を通る。Shift で 3 つの共鳴点をまとめて移動する。
- Cinnamon Roll は Split の上下でドラムとホーンを別々の速度で回す。Depth は左右の音量と到達時間の揺れを変える。
- <a id="lava-cake"></a>Lava Cake はギターとベースのアンプ。真空管 2 段と電力段を順に歪ませ、スピーカーを通す。**Drive** を上げるほど音が伸び、和音が濁る。歪ませるときは 2 音か 3 音の和音が合う。**Speaker** で Guitar と Bass を選び、**Tone** でスピーカーの高域の上限、**Bias** で偶数倍音の量を決める。単体とラックの両方で 48 サンプルを遅延補償する。
- Conversation Tart は 12 帯域のボコーダー。Key 0% では入力 1/2 の音量変化で内蔵のノコギリ波を鳴らす。別トラックの声を 3/4 に送り、Key を 100% にすると、声で 1/2 のシンセを喋らせられる。ラックでは **More > Key** を使う。3/4 が無音のときは外部キーの処理音も無音になる。
- Madeleine は初期状態で短いキャビネット IR（Cab）をコード生成する。外部 IR は File、残響を合成するときは Angel Cake を使う。モデルの変更時は残響をリセットする。ラックでは Model ボタンから選択し、変調先には Trim と Mix を使う。

### 音を測る、整える

[Soundcheck.RPP](Examples/Soundcheck.RPP) を再生すると Macaron のドラムが 4 小節鳴る。キックは Deep、スネアは Crisp に固定し、ほかはキットに追従する。FX チェーンの Rainbow Cake と REAPER 同梱の Loudness Meter を切り替えて確認する。どちらも音を変更しない単体メーターで、曲全体ならマスターの最後に挿す。

- **Rainbow Cake** は左右のパワーを平均したスペクトラム。グラフにカーソルを置いて周波数とレベルを読む。Hold で表示を止め、Live で戻る。下限は −120、−96、−60 dBFS から選ぶ。
- **Loudness Meter Peak/RMS/LUFS (Cockos)** で True Peak、LUFS-M・S・I を確認する。Soundcheck は再生開始時にリセットする設定。旧 Scale を使った曲では Scale をこの標準 FX に差し替え、Peak を true peak にする。
- **Shortbread** は直流や超低域をカットする。**Hummingbird Cake** は電源ハムの基本波とその倍音を狙う。**Blancmange** は左右を連動させた 8 帯域のエキスパンダーで、小さな音を抑える。余韻が途切れる場合は Range を下げる。3 種とも単体と Glacerie で使える。

[名前と役割の一覧](Effects/Names.md) ・ [FX の対応表](Effects/FX.md)

### お気に入りを別の曲で使う

Madeleine の IR、Truffle のサンプル、Cream Horn の編集波形は、単体版で音色設定と一緒に保存できる。

素材の保存方式は自動で決まる。**Pantry** は共有素材庫、**Linked** は元ファイル、**Embedded** は FX 内に保存した音声を示す。表示を押して方式を変更する操作はない。

1. FX の上部で **＋ → Save preset…** を選び、名前を付ける。
2. 次の曲で同じ FX を追加し、上部のプリセット欄からその名前を選ぶ。ノブの設定も切り替わる。
3. 曲を保存する。Pantry の素材は同期後に RPP と Media を一緒に渡せる。プリセットを別の環境へ渡す場合は [Pantry Bank](Actions/README.md#pantry) で配布用 RPL を作る。Linked の場合は先に同期を有効にして取り込み直す。

元の曲も Extract Media も開く必要はない。プリセットに残していなかった素材や、設定を含めず素材だけを取り出したい場合は [Extract Media](Actions/README.md#extract-media) を使う。

### Madeleine で外部 IR を使う

単体版は波形表示、Glacerie は選択した Madeleine の編集パネルに WAV をドロップする。Model が File に切り替わる。[Pantry Sync](Actions/README.md#pantry) が動いていれば、取り込んだ IR を Pantry に保存して、曲の保存後に Media にもコピーする。同期停止中や取り込み失敗時は元の WAV が必要。ラック内の File は同じ IR を共有する。

差し替えは新しい WAV を再ドロップする。読み込み失敗時は直前の素材を保持し、素材がなければ原音を通す。既存の埋め込み IR はそのまま開ける。Pantry に移すには同期を有効にして再ドロップする。

一覧から選ぶ場合はリソースフォルダの `Data/amp_models` に WAV を置く。取り込み後は **List** で一覧を表示し、別の候補を選ぶ。同じ候補の再取り込みには **Read list** を使う。ドロップと同様に Pantry へ取り込む。一覧からの読み込みが終わり、Pantry が受信している間に保存すると、曲に IR 本体が入る。取り込み成功後にもう一度保存すれば短い参照に戻る。同期停止中や取り込み失敗時は Data からの相対パスを保存する。元の WAV はその場所に残す。

プロジェクトのレートに変換後、393,216 フレームまで使える。48 kHz で 8.192 秒、96 kHz で 4.096 秒。長い素材は末尾を切り、単体で TRUNCATED、ラックで切り詰めたフレーム数を表示する。

**IR channels** は Stereo で左の反射を左入力に、右の反射を右入力に適用する。左右の音量差は保持する。以前の左右平均を使う場合は Mono sum を選ぶ。ラックではファイルとこの設定を共有する。取り込み時のステレオを保持し、レートを変更した場合は保存した PCM を線形補間して同じフレーム上限を適用する。再読込時には古い残響が消え、長いファイルでは一瞬音が途切れることがある。

旧版の Room・Hall と音色 Parlour・Gallery は廃止した。単体版の Model は Cab = 0、File = 1。ラックは正規化値 0.5 以上で File になる。旧曲は Model とオートメーション、読み込む IR を確認する。

## Waveshaper - Churro

開発版で曲線の保存順を A、1、2、B に統一した。旧版で保存した Churro は単体・ラックとも作り直す。旧 4 枚形式は順序が変わり、旧 1〜2 枚形式ではラック内で後続の素材まで正しく読めない場合がある。

**A → 1 → 2 → B** の順に 4 枚の曲線を使う。**Morph** を 0%、約 33%、約 67%、100% にするとそれぞれの曲線を確認できる。途中では隣り合う 2 枚の出力を線形補間する。上のボタンで編集先を選んでも Morph は動かない。初期値は A が Soft、B が Fold。1 と 2 はその中間。

**Shape** で Linear、Soft、Fold、Asymmetric を選び、グラフをドラッグして歪み方を描く。横軸は Drive をかけた入力、縦軸は出力で、どちらも −1〜1。範囲を超えた入力には両端の値を使う。Linear でも強く押し込むとクリップする。

- 65 点の間は直線でつながる。中央は無音を保つため 0 に固定。ダブルクリックでその点を 0 に戻す。**Mirror right to left** で右半分の符号を反転して左半分に写す。
- **Drive**（+6 dB）で入力を調整し、**Mix**（100%）で原音と混ぜ、**Output**（−6 dB）で全体の音量を合わせる。曲線の変更は 5 ms で切り替える。4 倍オーバーサンプリングと直流除去を使用し、原音も含めて 16 サンプル遅れる。
- Glacerie では **Shaper - Churro** を追加し、**Draw >** で描画、**< Main** でつまみに戻る。曲線はスロットごとに保存される。
- **Shape → Copy A here / Copy B here** は選んだ 1 枚を端の曲線で上書きする。端を描き直しても 1、2 は変わらない。**Rebuild 1 and 2 from A and B** を選ぶと 1 と 2 の編集内容を捨て、現在の両端から作り直す。
- **Curve Sweep** は Macro 1 を上げると Soft、Asymmetric、Linear、Fold を順に通る。
- **Soft to Fold** は Macro 1 に Morph を割り当てたプリセット。0% から 100% へ上げると Soft から Fold へ移る。独自に割り当てる場合は **Draw >** の Morph の下の **+ Mod** からマクロや LFO を選ぶ。
- **High Band Drive** は 3 Band の C（高域）に Soft を Mix 40% でかける。A、B、D は空。まず高側の分割点（初期値 3600 Hz）と Mix で加工の範囲と量を調整する。

## 時間と音程

- Millefeuille は ms 指定のディレイ。Croquembouche の More で 2、3 本目の時刻と左右の広がりを調整できる。Tarte Tatin は短い区間を逆向きに重ねる。Feedback は最大 92%。遅延の上限は 159998 サンプル、Tarte Tatin の Slice は最大 79998 サンプルなので、高いサンプルレートでは設定より短くなることがある。
- Floating Island は単声、Neapolitan は 2〜4 声の移調。各声は ±12 半音（単体版は 0.1 半音刻み）。声数を選び、共通の Window と Mix を調整する。ラックでは More に Window と追加声がある。旧 Balance は Voice C に変更。以前の 2 声は均等配分になるため、旧 Balance のオートメーションは見直す。短い窓を重ねる方式で、フォルマント補正や調性の自動判定は行わない。Lemon Drop は各周波数に同じ Hz を足す。
- **Tape Stop - Taffy** の **Stop** を押すと Brake（初期値 360 ms）で減速し、**Live** で Start（120 ms）をかけて現在の入力へ戻る。どちらも 20〜750 ms。画面上部で速度を確認できる。停止中も録音は続き、停止前の位置から続きを再生する機能はない。完全に無音にするには Mix を 100% にする。
- ラックの Taffy は **Stop** を 50% 以上にすると減速し、下げると再始動する。**More >** で Start を調整できる。Stop をマクロに割り当てると、オートメーションで繰り返し操作できる。単体の Stop ボタンに比べてラックではつまみの平滑化が入る。
- Baumkuchen は 1 拍を四分音符として区間を反復。Sorbet は固定した断片を重ねて音を伸ばす。どちらも Hold が 50% 以上で録音済みの区間を保持する。履歴が短いときは必要な長さを待つ。長さの変更は次の捕捉時に反映。保持した音声はプロジェクトに保存されない。
- Granita は入力を録音し続け、Lookback で指定した過去の位置から音の粒を取り出す。Scatter で読み出す時刻をばらつかせる。

## ダイナミクス

Fudge・Fortune Cookie・Fondant・Brownie の単体版は、画面の Reduction と同じ減衰量を REAPER 7 のゲインリダクションメーターにも送る。Fortune Cookie はゲートが閉じると無音でも減衰を示す。

Glacerie の Fudge を選び、REDUCTION で圧縮量を確認できる。Macro 1 を 0% から 100% へ上げると
原音に戻り、Macro 2 を上げると後段の Brownie に強く入力する。REDUCTION は Mix で原音を戻す前の値。
ラックの **Factory presets → Sidechain Duck (key 3/4)** にもこの設定を収録した。

自分のトラックで試す手順

1. 和音を鳴らすトラックを 4 チャンネルにする。低音側の 1/2 から和音側の 3/4 に音声を送り、MIDI は送らない。
2. 単体の Fudge で **Duck** を選ぶ。Glacerie では Fudge の名前の右にある **Main** を **Key 3/4** に切り替える。
3. Threshold を下げて沈み込みを深くし、Release で戻る速さを決める。デモの単体 Fudge は比較用にバイパスしてある。試すときはラック側の Fudge をオフにする。

キックの頭からベースを下げるには、キックをベース側の 3/4 に送り、Fudge で **Instant 3/4** を選ぶ。単体では Duck を読み込んだ後で切り替える。ラックでは Fudge の検出メニューから選ぶ。キーの左右で大きい方のピークを使い、先読みなしでそのサンプルから両チャンネルを同じ量だけ下げる。

Instant では Attack の設定を保持したまま無効にする。Release は戻りの時定数で、指定時間後にも減衰量の約 37% が dB 値で残る。下がり方が急すぎる場合は Mix を下げるか、単体の External 3/4、ラックの Key 3/4 に戻して Attack を調整する。

| モジュール | 使いどころ |
| --- | --- |
| Fortune Cookie | Gate は小さい音を Range の分だけ下げる。Expand はしきい値を下回るほど Ratio に従って下げる。Hold で短い隙間をつなぐ |
| Fondant | 左右連動でサンプルピークを Ceiling 以下に抑える。先読みなし。トゥルーピークは保証しない |
| Brownie | 左右独立で波形をクリップする。Softness が 0% なら硬く、上げるほど早く丸め始める。オーバーサンプリングなし |

## 音色と動き

Glacerie の **Factory presets** からも両方のラックを呼び出せる。

| トラック | Macro 1 | Macro 2 | Macro 3 | Macro 4 |
| --- | --- | --- | --- | --- |
| Folded Resonance | Crepe Suzette の Drive | Ribbon Candy の Depth | Honeycomb Toffee の Frequency | Swiss Roll の Drive |
| Worn Reel | Jelly の Depth | Flan の Wow | Flan の Flutter | Swiss Roll の Drive |

Folded Resonance は Crepe Suzette の後で Ribbon Candy と Honeycomb Toffee に分岐する。Macro 3 をゆっくり上げると共鳴する音程が動く。
Worn Reel は Jelly → Flan → Swiss Roll の直列。Macro 2 で緩いうねりを作り、Macro 3 で速い揺れを重ねる。

- Ribbon Candy と Honeycomb Toffee は Feedback を負にすると帰還の極性が反転する。
- Jelly は Mix 100% でビブラート、原音を混ぜるとコーラスのように響く。Depth はセント単位の目安。遅延の振れ幅は最大 10 ms なので、低速で深く設定すると頭打ちになる。
- Crepe Suzette は Drive で波形を折り返し、Round で角を丸める。Swiss Roll は高域を強調してから飽和させ、強調分を戻す。どちらも Tone で高域を調整できる。
- 単体画面のグラフは変調や波形変換の模式図。音声の実測波形とは異なる。

## Up-Down Compressor - Marshmallow

Low より小さな音を Upward で持ち上げ、High より大きな音を Downward で抑える。片側だけ使うときはもう片方を 0% にする。負の値で伸張に切り替わる。例えば Upward を負にすると小さな音がさらに小さくなる。上部のメーターは左右共通のゲイン変化を示す。

## OTT-style 3-Band Compressor - Nanaimo Bar

120 Hz と 2.5 kHz で 3 帯域に分け、それぞれ −36 dB 以下を持ち上げ、−18 dB 以上を抑える。Depth は初期値 40%。余韻やノイズが目立つ場合は Upward を下げる。Tone を上げると低域が下がり高域が上がる。Depth 0% で Tone も無効になり、Output 0 dB なら原音に戻る。

どちらも Time を上げると反応と戻りが遅くなる。Output は最後の音量調整に使う。Glacerie では **Up-down comp - Marshmallow** と **OTT comp - Nanaimo Bar** を選ぶ。

## Cotton Candy

キックの立ち上がりやベースの輪郭を変える位相分散 FX。単体と Glacerie で使える。**Center** で遅らせたい周波数を選び、**Q** を上げるとその周辺の遅れが長くなる。単体版の下段には中心周波数での群遅延を表示する。上限はサンプルレートの 45%。

初期値は 600 Hz、Q 1。まず原音を混ぜずに試す。設定が一定なら周波数ごとの振幅は保たれるが、波形のピークは変わる。並列で原音を足すと位相差で一部の帯域が弱まる。低域で余韻が長すぎる場合は Q を下げる。

## Glacerie

**Factory presets → Warm Echo** からラックを呼び出せる。マクロの位置はホスト側に残る。

| マクロ | 操作先 | 設定例 |
| --- | --- | --- |
| 1 | Creme Brulee の Drive | 15% |
| 2 | Checkerboard Cookie の Mix | 45% |
| 3 | Angel Cake の Mix | 35% |
| 4 | Lunettes の Width | 12% |

Checkerboard Cookie は音符ボタンで拍を選ぶ。ラック版では片側 159998 サンプルまで。48 kHz で約 3.33 秒、96 kHz で約 1.67 秒。たとえば 96 kHz・60 BPM の 1/2 は単体で 2 秒、ラックで約 1.67 秒になる。通常幅では上限に達すると Rack time limit と表示する。
上限に達すると **Rack time limit** と実際の時間を表示する。長い反響には単体版を使える。
Lunettes ではピークと相関を確認できる。Creme Brulee の遅延は並列レーンと全体の Mix で自動補正する。

FX チェーンで Glacerie を選び、Macro 1 で低域を削り、Macro 2 で高域の明るさを調整できる。
Custard を選ぶと左下の名前の右にモードが出る。ここで **High pass** を選べる。
Financier は Bell、Low shelf、High shelf、Notch を切り替えられる。複数帯域を調整するときは必要な数だけ並べる。
Panna Cotta、Fudge、Marble Cake、Checkerboard Cookie、Angel Cake、Creme Brulee、Fortune Cookie、Ribbon Candy、Crepe Suzette、Flan、Swiss Roll、Whoopie Pie、Souffle の追加パラメーターは **More >** から開く。
保存形式は v4。旧形式を読み込むと初期パッチに戻る。

初期設定の Filter Bloom では Macro 1 を上げると Custard のフィルターが開き、
Macro 2 を上げるとフィルターの原音が混ざる。Trifle の Depth は LFO A で動く。
Factory presets で Parallel Swings（A の後で B と C を並列処理）、Glass Ring（リング変調）、Empty rack も選べる。
プリセットを切り替えても外部のノブと配色は維持する。

- **+ Add effect** で各レーンに最大 6 個の FX を追加する。[用途と操作の一覧](Effects/FX.md)から選べる。同じ種類も複数挿せる。
- 行を選ぶと左下で調整できる。左下の FX 名で置き換え、On でバイパス、**Edit** で上下移動、別レーンの末尾への移動、削除。移動時は変調設定も保持する。
- A〜D の 4 レーンは左から右へ、各レーン内は上から下へ進む。上部の境界ボタンをクリックすると、その左右が **Serial**（直列）と **Parallel**（並列）で切り替わる。左下の SIGNAL FLOW で全体を確認できる。
- 並列で結んだレーンは同じ入力を受け、次の直列レーンの手前で合流する。たとえば B+C と C+D を選ぶと A の出力が B、C、D に分かれる。空のレーンは原音を通す。
- **Weight** は並列グループ内の混合比。100 と 100 は半々、100 と 50 は 2 対 1。全て 0 ならそのグループは無音。旧 2 レーン形式の内部設定は読み込めない。
- **3 Band** では A が低域、B が中域、C が高域を受け持つ。3 つの出力を足し、D（Post）で全体を処理する。例えば A に Fudge、C に Creme Brulee、D に Fondant を置くと、低域を圧縮し、高域だけ歪ませ、最後に全体のピークを抑えられる。空の B は中域をそのまま通す。
- 上部の **200 Hz** と **3600 Hz** を上下にドラッグして分割点を動かす。低側は 40〜1000 Hz、高側は 1200〜10800 Hz。緩やかに分けるので境界付近の音は隣の帯域にも入る。各レーン下の **Low / Mid / High** は 0〜200% の音量。0% でその帯域を消し、100% で等倍。ダブルクリックで初期値に戻る。
- **3 Band** をオフにすると以前の Serial / Parallel と Weight に戻る。どちらのモードでも同じ FX を使う。分割点、各帯域の音量、モードはプロジェクトに保存される。Factory presets からラックを読み込むとその設定に切り替わる。
- **+ Add mod** で Whisk（LFO）、Muffin Tin、Pastry Brush、Kitchen Scale を合計 6 基まで追加できる。A〜F の空き枠を順に使う。x で削除すると、その枠を参照する FX と Kitchen Scale の接続も外れる。
- **LFO** は名前を押すと波形を拡大し、Hz / beats、Phase、Bi / Uni を編集できる。全レーンが同じタイミングで揺れる。
- **Muffin Tin** は 1〜16 ステップ、**Pastry Brush** は 64 点の曲線。名前で編集画面を開き、ドラッグで描く。ダブルクリックで 1 点、Clear で全体を中央に戻す。beats を上下にドラッグして 1 周を 0.25〜16 拍に設定する。初期設定の Song では再生中は曲位置に同期し、停止中も進む。Done で一覧に戻る。
- **Kitchen Scale** の A と B は Zero、Macro 1〜8、自分より前の枠から選ぶ。掛け算、足し算、引き算、最小、最大、平均に対応。マクロは 0〜1、波形と演算結果は −1〜1。Kitchen Scale を重ねて複数の変調元を 1 つのノブに送れる。
- **+ Mod** で変調元を選び、深さの右の **+** で最大 4 つまで重ねる。**Edit** で一覧を開き、各行の深さを正負の両方向にドラッグする。**Del** はその行だけ解除する。短い縦線は変調後の値を示す。数値は上下ドラッグ、Shift で微調整、ダブルクリックで初期化。
- REAPER には Input、Output、Mix、Macro 1〜8 を公開。内部設定はプロジェクトまたは REAPER の FX プリセットに保存する。

### Beat Pump と Half Beat Gate

Glacerie の **Factory presets** で選ぶ。どちらも外部キーを使わず、曲の拍に合わせて Cream Puff の Gain を動かす。初期周期は四分音符 1 拍。

- **Beat Pump** は拍頭で音量を約 10% まで下げ、拍の 4 分の 3 をかけて元に戻す。Pastry Brush A の曲線を描き替えると戻り方が変わる。下がりすぎる場合は Cream Puff の変調量を −90% から 0% に近づける。
- **Half Beat Gate** は拍の前半を通し、後半を閉じる。Muffin Tin A の 2 ステップを編集して開閉のパターンを変えられる。

### Key Pump と MIDI Pump

不規則なキックに合わせるときは、次のプリセットを使える。Pastry Brush A を開くと左上で **Song / Key 3/4 / MIDI** を選べる。外部入力の場合、指定した拍数だけ曲線を 1 回読み、変調量 0 で待つ。途中で次の入力を受けると先頭からやり直す。深さは Cream Puff の変調量で調整する。

- **Key Pump** はキックのトラックからラックのあるトラックへ音声 1/2 → 3/4 のセンドを作る。左右どちらかのピークが −24 dBFS に達すると開始。両方が −40 dBFS 未満で 30 ms 続くと再び検出できる。長い余韻で次のキックを拾えない場合は短いキー信号か MIDI を使う。
- **MIDI Pump** は全チャンネルのベロシティが正のノートオンで開始。MIDI は後段にも渡す。音源と同じトラックなら、弾いたノートがそのままトリガーになる。トリガーだけを別系統にしたいときは Key Pump を使う。

### Stepped Filter で試す

Glacerie の **Factory presets** から **Stepped Filter** を選ぶ。音を通して Macro 1 をゆっくり上げる。Muffin Tin A の 8 ステップと Macro 1 を Kitchen Scale B で掛けた値が Custard の Cutoff を動かす。Macro 1 を 0 に戻すとカットオフの動きだけが止まり、Pastry Brush C の曲線による Resonance の変化は残る。

## 変調を試す

Muffin Tin は 1〜16 ステップ、Pastry Brush は 64 点を直接編集できる。単体版の Cycle は 1 周の拍数。Pastry Brush は波形名から基本 5 波形と Draw を切り替えられる。Phase は開始位置。Beats の Song は曲位置に追従し、Free は連続、Note は最後の打鍵でリセットする。Hz では Free と Note が使える。Out は 1 本で、0〜100% をブロック単位で更新する。ダブルクリックで 1 点、Clear で全体を中央（Out 50%）に戻す。点はプロジェクト内に保存する。旧版の各点のオートメーションは引き継がない。旧版からのリンクは新しい Out につなぎ直す。

[Sesame.RPP](Examples/Sesame.RPP) では Muffin Tin が 2 拍を 8 ステップに分けて Cream Horn の Position を動かす。
Whisk は Hand Mixer の Blend を周期的に動かし、Creme Brulee を通した音と原音を行き来する。
同じ接続を作るには、同一トラックの FX チェーンで Muffin Tin を Cream Horn の前に置く。Cream Horn の Position を動かし、Param → Parameter modulation/MIDI link で前段の Muffin Tin の Out を選ぶ。MIDI ノートを弾き、リンクの Scale で動きの幅を調整する。

並列処理には 3/4ch が空いている 4ch トラックを使う。Egg Separator → Creme Brulee → Hand Mixer の順に置くと、Egg Separator が原音を 3/4ch に複製し、Creme Brulee が 1/2ch を加工する。Hand Mixer の Blend で加工音と原音を混ぜる。独立した音量で足す場合は A + B に切り替え、A と B をそれぞれ調整する。モードごとに直前の設定を保持する。

## 録った音を弾く

**保存形式は v4 のみ対応。** v1〜v3 のマップは初期音色 After Hours に戻る。旧プロジェクトで作った音色を残す場合は、旧版で v4 に変換してから開く。

- **Factory / Map** で全域の Init、初期状態の After Hours、左右に広がる Duet、交互発音の Carousel、奏法を重ねた Velocity Layers を選ぶ。マップ全体が置き換わるので自作の楽器は先に保存する。
- 中央の行か左の矩形を選ぶ。重なる場所はクリックで順送り。鍵盤の上側ほど強く試奏できる。
- **MAP** の ＋ / − で最後に弾いた鍵を中心に最大8倍まで拡大できる。倍率を押すと全域に戻る。拡大中は左右ボタンで半画面、ホイールで1オクターブずつ移動する。
- 青い印で和音の各鍵と強さを確認できる。**Follow** をオンにすると、次の打鍵から実際に鳴った最後の層を選び、一覧とマップが追従する。離鍵音では移動しない。手でゾーンを選んだり、スクロールや編集を始めたりすると解除される。
- 右の **ZONE** で分割・追加・削除・範囲編集を行う。**SPLIT POINT** の数値を上下ドラッグし、隣の **Split key / Split velocity** を押すとその値から新しい範囲が始まる。打鍵やマップの位置は **Use last hit** で取り込む。**+ Layer** は同じ範囲を −12 dB で重ねる。
- 選択中の行に WAV をドロップするとその行だけ差し替わる。右の **Sources** からも中央の素材一覧を開ける。右の数値は上下ドラッグ。Start / End はフレーム単位。発音中の音は打鍵時の設定を使う。
- 8打鍵と試奏1音、各4層、32ゾーン。内蔵4素材と追加7素材。1素材576,000フレームまで（48 kHz で12秒）。モノは M、ステレオは ST と表示し、左右の波形を上下に分けて再生時も保持する。
- 左下 **SAMPLE** の青い端を横ドラッグして IN / OUT を決める。Shift を押しながらで1論理ピクセルにつき1フレーム。ダブルクリックでその端をリセット。表示だけをピークに合わせて拡大する。上の Attack、Release、Output は上下ドラッグ。
- **Velocity Layers** では MIDI 60 を弱く押すと Velvet、強く弾くと Glass Chime と Ceramic Cup が響く。強く弾いたまま MIDI 56〜67 を順に試すとガラスから陶器へ音色が移る。離鍵で短い Walnut が鳴る。
- 右の **Gate** を押してゾーンごとの奏法を選ぶ。Gate は離鍵で減衰、One shot は離鍵後も末尾まで再生、Release は離鍵時に一度だけ再生。ペダル使用時はペダルを上げたときに離鍵扱いになる。Release も打鍵時の強さ、マクロ、RR と4層の枠を使う。Loop をオンにすると Gate に戻る。
- **CROSSFADE** で Key と Vel の低い側（in）と高い側（out）のフェード幅を上下ドラッグする。0 は無効。隣り合うゾーンを12鍵重ね、低音側の Key out と高音側の Key in を両方12にすると等電力でつながる。分割した軸では、新しい境界の幅を0にし、外端の幅を各ゾーンに収める。もう一方の軸は変わらない。
- 右の **Loop** で IN から OUT の手前までをリリース中も繰り返す。隣の数値で継ぎ目のフェードを 0〜200 ms から選ぶ。上限は区間の半分。重ねた冒頭は次の周回で飛ばす。
- **RR** を同じ番号（1〜8）にしたゾーンは、鍵と強さが合う再生可能な候補から順番に一つずつ鳴る。順番は鍵ごとに管理する。画面鍵盤と MIDI はそれぞれ独立して進み、Panic で両方が先頭に戻る。Off は毎回重なる。**Carousel** で同じ鍵を連打すると Ceramic Cup、Walnut、Glass Chime が交代し、長押しすると Velvet が伸びる。
- 中央の **Sources** では **Play** で元の音を試聴し、素材名で選択ゾーンだけを差し替える。IN / OUT は全長に戻り、Root、鍵域、音量、マクロは維持される。**Refs** の数字で使用ゾーンを巡回する。参照数ゼロの追加素材は再利用や再読込で消える。
- **Factory** は Ceramic Cup（陶器）、Walnut（短い木の打音）、Glass Chime（ガラスの響き）、Velvet（柔らかい持続音）。全て C4、48 kHz、1.2 秒の合成素材。プロジェクトには ID だけを保存する。
- [Pantry Sync](Actions/README.md#pantry) が取り込みに成功すると、共有できる WAV への短い参照を保存する。同期がない場合や失敗時は元ファイルが必要。
- リンク切れや長さ・レート・チャンネル数の変更時は該当素材だけ無音になる。**Relink all refs...** を押して同じフレーム数・レート・チャンネル数の WAV をドロップすると全参照を再接続する。内容の同一性は検査しない。通常のドロップは選択中の1ゾーンだけを新しい素材に替える。
- 右の **Show macros** から Gain、Pan、Tune にそれぞれ M1〜M8 を一つ選び、右隣で変化量を指定する。下の M1〜M8 は全ゾーン共通で REAPER からも操作できる。次の打鍵から反映。

Truffle は In〜Out の範囲で Start から順再生・逆再生・反復できる。Scrub を選んで打鍵し、Position を動かすと波形を直接たどれる。Rice Pudding は Position 付近を 2 粒ずつ重ねる。
Grain は 1 粒の長さ、Root は録音した音の基準 MIDI 番号。両方とも 8 声。

音声ファイルを FX 画面にドロップすると先頭の 1 ファイルを取り込む。ステレオは左右を平均する。元のレートで先頭 768000 フレームまで（48 kHz で 16 秒）。上限を超えた場合は長さに trim と表示する。読み込めないファイルで差し替えた場合は元の音を維持する。

- [Pantry Sync](Actions/README.md#pantry) で取り込むと、保存後に曲の隣の Media にも WAV をコピーする。同期を待って RPP と Media を一緒に渡す。
- **移動時の注意**　同期がない場合や取り込み失敗時は元ファイルの絶対パスを保存する。REAPER の「Copy all media into project directory」ではこの参照は更新されない。同期を有効にして再ドロップする。
- **Reload** で同じファイルを読み直す。Linked のままプロジェクトを開いて Missing file が出たら、元の場所に戻して Reload を押すか、新しいファイルをドロップする。

入力音を録る場合は音源の後段に追加し、再生中に Capture を押す。
現在のサンプルを置き換えるので、残したい場合は先にプロジェクトを別名保存する。
Stop または最長 4 秒（上限 768000 サンプル）で録音が終わる。
録音中は原音を通し、終了後は新しい MIDI ノートで録音を鳴らす。
録音はモノラルで REAPER プロジェクトに保存する。

## Cream Horn で波形を動かす

Cream Horn で和音を伸ばし、MIDI CC1 を動かすと波形が変わる。
Classic の Position は Sine → Reed → Hollow → Glass を連続的に補間する。モジュレーションホイールを上げると
Position の設定値から 100% に向かう。全域を試すには Position を 0% にして弾く。

TABLE から Classic、Harmonic Rise、Sine Bloom、Odd Harmonics、Peak Sweep、Tiered Pulse を選べる。

### 自分の波形を作る

Cream Horn 単体版、Confiserie、Patisserie には、それぞれ内蔵 6 種とは別に編集用の **User** が 1 つある。ファクトリー波形はすべてコードで生成する。

- **描く**　内蔵波形を Position で選び、**Draw copy** でその一断面をコピーする。ドラッグして離すと音が変わる。ダブルクリックで 1 点をゼロに、Clear で 1 枚を消音。Duplicate は末尾に複製し、Delete は選択中の 1 枚を取り除く。Done で立体表示に戻る。
- **読み込む**　1 周期なら **Single cycle**（4〜4096 サンプル）。連結した波形なら 1 周期の長さを 32〜4096 の 2 の累乗から選び、モノ WAV を画面にドロップする。最大 25 枚、末尾の端数は unused に表示。たとえば 2,048 サンプル × 8 枚なら **2048 samples** を選ぶ。長い録音からの自動音程検出は行わない。
- **弾く**　Position または CC1 で先頭から末尾までを連続的に動かす。**Edit frames** の左右ボタンで描きたい波形を選ぶと Position も移動する。1 枚だけなら Position で音は変わらない。
- **単体版で切り替える**　**User > Factory** と **Return to User** で往復できる。新しい WAV の読み込み成功時と **Replace User** は、既存の User を置き換える。

**Confiserie と Patisserie** では Cream の波形表示にモノ WAV（4〜4096 サンプル）を直接ドロップできる。拡大表示でも常に 1 周期として取り込み、成功するとその発振器が User に切り替わる。失敗時は元の波形を保ち、理由を短く表示する。複数周期の取り込みや描画には波形メニュー横の **Edit** を開く。Draw copy または WAV のドロップで User を作成すると、同じシンセ内の別の Cream でも波形メニューから User を選べる。編集・差し替えは User を選んでいる全台に反映される。Position、変調、発振位相は個別。すべての Cream を外しても User は曲に残る。別のトラックやシンセとは連動しない。

曲には 1 枚あたり 64 点を保存する。元 WAV は不要。発音には DC を除いた第 16 倍音までを使い、高音ではさらに倍音を減らす。元の音声をそのまま再生したいときは Truffle を使う。

## Whisk で Cream Horn の音色を動かす

Whisk を Cream Horn の前に置き、REAPER のパラメーターリンクで Whisk の Out を Cream Horn の Position につなぐ。

## 単体 FX で音程とリズムを組む

[SugarKeys.RPP](Examples/SugarKeys.RPP) では 1 本の長い C4 を REAPER のパラメータリンクで演奏する。Muffin Tin のステップを描き替えると、音程とリズムが一緒に変わる。Macaron は別トラックでドラムを担当する。

- **Cookie Cutter** は Input の 50% を Center とし、0〜100% を ±Span の範囲に変換して音階に合わせる。Out は MIDI ノート番号を 127 で割った値を百分率で出す。Tune は C4（60）からの差を ±24 半音に収めて Cream Horn の Tune に送る。
  - MIDI を補正するときは音源の前に単体 Cookie Cutter を置き、上部の **Thru**（初期値）を **MIDI Snap** に切り替え、Scale と Root を選ぶ。最寄りの音へ移し、同距離なら高い方を選ぶ。Center・Span は CV 専用。Patisserie 内では従来どおり CV を補正する。
  - 同じバス・チャンネルで同じ音に重なると、最初の強さで鳴り、最後の離鍵で止まる。例として C Major で C♯ と D を押すと D が一つ鳴る。押したまま設定を変えても離鍵先は変わらない。
- **Kitchen Timer** の Cycle は拍単位。Song は再生位置に同期し、Free はテンポに合わせて位相を進め続ける。Width を上げると音が長くなる。
- **Pie Divider** は REAPER のパラメータリンクで Kitchen Timer の Out を Clock に受け、打点を均等に散らす。単体版のリンクはブロック単位なので、短いパルスを取りこぼす場合はサンプル単位で処理する Patisserie を使う。
- **Funnel** は Select が正なら B、それ以外は A を Out に送る。**Spatula** は Input の上昇と下降の速さを別々に制限する。単体版は 0〜100% を REAPER のパラメータリンクでブロックごとに受け渡す。負の値やサンプル単位の制御には Patisserie を使う。
- **Sieve** は正の入力をオンとする。AND は両方、OR は少なくとも片方、XOR は片方だけ、A without B は A だけがオンのときに 100% を出す。NOT A は B に関係なく A がオフの間に 100% を出す。

- **Measuring Spoon** は Signal と Ref + Threshold を比較し、条件を満たす間だけ Out が 100% になる。使用例では Kitchen Timer を Signal、Muffin Tin を Ref に接続し、Out で Cream Puff の Gain を開閉する。Threshold を 12% から 40% に上げると休符が増える。

3 つとも入力音はそのまま通す。Out の更新はオーディオブロック単位。ブロックより短いパルスは取りこぼすことがある。サンプル単位での配線には Patisserie を使える。

## Butter と Piping Bag を変調に使う

[SugarYeast.RPP](Examples/SugarYeast.RPP) では Butter の三角波が Cream Horn の Position を動かし、MIDI で起動した Piping Bag が Hand Mixer の Blend を動かす。各変調元の Out は同じトラックの後段 FX から REAPER の Parameter Modulation/MIDI Link で選べる。

- Butter（Y）は鍵盤や ADSR を持たない発振器。初期状態の Ctrl は入力音をそのまま通す。+ Audio を選び 20 Hz 以上にすると同じ波を左右に加算する。Level は音声だけに効く。A3 Tone は 220 Hz の連続音。旧 MIDI 音源版の設定とは互換性がない。
- Piping Bag（H）は各 MIDI ノートの ADSR を計算し、最大値を Out に送る。ノートごとに変調先を分けるなら Patisserie の Piping Bag を使う。
- 単体版の Out は 0〜100% で、オーディオブロックごとに更新する。速い変調には Patisserie の内部配線を使う。

## トラックから Palmier を操作する

FX ウィンドウを閉じたまま Tone、Blend、Width、Motion を上下にドラッグできる。
Shift で微調整、ダブルクリックで 0% に戻る。各マクロの効き方は音色の変調設定によって変わる。

自分のプロジェクトでは FX チェーンで Palmier を右クリックし、
Show embedded UI in TCP（トラック）または MCP（ミキサー）を有効にする。
表示が小さいときはトラックやミキサーの高さを広げる。枠に合わせて横一列、2 × 2、縦一列に切り替わる。

## Palmier を弾く

**MAIN** では 8 音ポリの各音に OSC A と B を重ねる。Voices を 2〜5 にすると
Detune で音程差、Width で左右の広がりを調整できる。Pulse のときだけ Pulse width が現れる。
Sub は鍵盤の 1 オクターブ下の正弦波。Drive はフィルターの手前にあり、
音をまとめた後に Trifle のコーラス、Checkerboard Cookie のテンポ同期ディレイの順に通る。

**MODULATION** の縦が変調元、横が変調先。たとえば OSC A を Pulse にして LFO A 行の A PW 列を
上下にドラッグするとパルス幅の揺れが変わる。Shift で微調整、ダブルクリックでゼロに戻る。
A/B st は音程、Wid はユニゾンの幅。Random は打鍵ごとに変わる。

両画面の下にある 4 本のマクロは REAPER からも操作できる。
Tone は明るさ、Blend は A/B の混ざり方、Width は広がりを調整する。
Motion は専用の「4 Motion x B」行に設定した変調の深さを変える。通常の LFO B 行は独立して動く。

## Confiserie を弾く

新規インスタンスは空。**GEN → + Add** で Butter を追加し、鍵盤を弾く。16 行のどこに置いても、同じ種類の部品には同じノブと変調入力がある。旧版のパッチとオートメーションは引き継がない。

### 発振器を選ぶ

1. Cream を追加し、行を選んで **Mix** を **Mod only** に切り替える。行名の * は変調専用の印。
2. Sugar を追加し、**Audio in** で Cream からの **Linear FM** を選ぶ。右の割合で深さを調整する。Cream の Position を動かすと変調波形が変わる。
3. 同じ Cream を別の行にも送れる。各行が受け取れる音声入力は 1 本。自身と循環する候補は表示しない。接続元を消すとその入力は Direct に戻る。

Butter、Cream、Sugar、Filo、Rice の間では Ring と Linear FM を使える。Phase の受け手は Butter、Sync は Butter 同士に限る。音声は各発振器の Level の後、Pan とグループ処理の前から取り出す。

### グループで音を重ねる

**+ Group** で新しいグループを作る。行頭の文字で所属を変え、Up / Down で同じグループ内を並べ替える。Custard、Financier、Crepe Suzette は同じグループ内で上にある音源にかかる。発振器の接続は別のグループに移しても残る。グループごとに ADSR、Gain、Pan と出力先を設定できる。**Out 1/2** と **Out 3/4** は別々の出力で、片方だけにエフェクトをかけられる。**Mod only** は音を出さず変調にだけ使う。

### エフェクトをかける

Confiserie は音源だけを担当する。エフェクトは FX チェーンで Confiserie の後ろに **Glacerie** か単体の FX を挿す。Confiserie のマクロでエフェクトも動かすには、両方のマクロをつなぐ。

1. Glacerie の Macro 1 を少し動かし、**Param → Parameter modulation/MIDI link** を開く。
2. **Link from MIDI or FX parameter** で Confiserie の **Macro 1** を選ぶ。
3. Confiserie の Macro 1 を回すと、音源のノブと Glacerie のノブが一緒に動く。

組み合わせを保存するには FX Browser の **Save FX chain** を使う。リンクも一緒に入る。

Out 3/4 はトラックを 4 チャンネルにすると使える。Glacerie は 1/2 だけを加工して 3/4 をそのまま通すので、原音のまま残したいグループを 3/4 に出し、別のトラックへセンドして混ぜる。

### 変調を割り当てる

GEN のノブ下の **+ Mod** から変調元を選ぶ。リンクは各ノブ 4 本まで。編集画面で符号付きの深さを決め、Direct を別の変調元に変えると、その値で深さを調節できる。下段で変調元を選び **Assign** からノブを指定してもよい。Macros の targets で割り当て先に移動できる。

REAPER からは Output、グループ A の ADSR、Macro 1〜8 を操作できる。行のパラメーターを自動化する場合はマクロに割り当てる。

### LFO の選び方

| 変調元 | 周期・同期 | 波形 | 位相・極性 | 打鍵時の動き | 送れる先 |
| --- | --- | --- | --- | --- | --- |
| RACK C〜H | 0.01〜32 Hz または 0.125〜16 拍 | 基本 5 種と Draw | Phase、Bi / Uni | Free または Voice / Note | 音源 |

右下の一覧で LFO を選ぶ。速さは上下ドラッグ、波形は名前をクリック。単位を押すと Hz と beats が切り替わる。切り替え後は表示された値で周期を調整する。

**Free** は全声が同じタイミングで揺れる。**Voice / Note** は和音をずらして弾くと音ごとに揺れ始める。合算後のエフェクトを揺らすには Glacerie の Whisk を使う。どの LFO も beats はテンポに追従し、曲位置には固定しない。

**LFO IN** は RACK の LFO / Draw ごとに 1 入力。変調したい側を選び、**+ Source** から別の LFO、Draw、Step、ランダム Hold を選ぶ。Voice / Note なら Env や声別の LFO / Draw も使える。自己参照と循環する候補は表示しない。

- **Rate** は Hz・拍ともに速度を変える。深さ +100% で入力が −1 なら ¼ 倍、0 なら等速、+1 なら 4 倍。負の深さで反転する。0% は接続を残し、None で外す。
- **Restart** は入力が 0 以下から正になるたびに設定した開始位相へ戻る。最初から正なら初回も発火する。

- **Phase** を上下にドラッグすると、波形の読み始めを 0〜359 度でずらせる。Voice / Note は打鍵ごとにその位置から開始する。
- **Bi** は −1〜1、**Uni** は 0〜1。Draw の中央線は Bi で 0、Uni で 0.5 に相当する。
- 波形名で **Draw** を初めて選ぶと現在の形を 64 点に写す。基本波形に戻しても描画は残る。**Done** で SOURCES に戻る。編集時は右下から Draw を選び直す。

1. RACK で空き枠の **+ LFO** を押す。C〜H の 6 枠を自由に使える。
2. 波形名で形を選ぶ。数字の上下ドラッグで速度を調整し、Shift で微調整する。ダブルクリックで 1 に戻る。
   単位を押すと Hz（0.01〜32）と beats（1 周期あたり 0.125〜16 拍）が切り替わる。
3. **Assign** を押して光ったノブをクリックする。下段の深さを上下にドラッグし、必要なら Direct から別の制御元を選ぶ。
4. **Del** で削除を確定すると、その LFO の接続と、その LFO が深さを制御していた接続が外れる。他の枠の名前や設定は変わらない。

追加 LFO の速度は音色に保存される。REAPER で深さを自動化する場合は Direct で Macro を選ぶ。

## インストール

1. REAPER の Options → Show REAPER resource path in explorer/finder でリソースフォルダを開く。
2. その中に `Effects/petit-fours` を作り、配布元の `Effects` の中身を `.jsfx.rpl` も含めてまとめてコピーする。例として `Effects/petit-fours/cream-horn.jsfx` と `Effects/petit-fours/panel.jsfx-inc` が同じ階層に並ぶ。開発時は `petit-fours` を配布元の `Effects` へのシンボリックリンクにしてもよい。
3. FX ブラウザを更新し、`Petit Fours` で検索する。デモはこのフォルダ名で FX を参照する。
4. Examples は任意の場所にフォルダごと置く。
5. 任意で [テーマ連動](Actions/README.md#テーマ連動) を有効にする。配布元の `Actions/Theme Setup.lua` を REAPER のアクション一覧から一度実行し、Yes を選んで再起動する。Effects だけを導入すると JSFX は Chocolat 表示になる。

[FXCheck.RPP](Examples/FXCheck.RPP) では同じフォルダの [Sprout.wav](Examples/Sprout.wav) を使い、曲全体でエフェクトを試せる。
最初は原音に近い設定。Peanut Brittle の FX 画面上部で PF Arcade を選んで比較する。

## FACTORY プリセット

開発中のシンセは初期値から音を作り、REAPER の FX プリセットかプロジェクトに保存する。Confiserie v17 はエフェクトを持たず、以前のパッチは読み込まない。全体の音量は Output を直接自動化する。

Glacerie 左下の Factory presets から Filter Bloom、Parallel Swings、Glass Ring、Warm Echo、Sidechain Duck、Folded Resonance、Worn Reel、Drum Punch、Reverse Scatter、Rotary Vowels、Stepped Filter、Beat Pump、Half Beat Gate、High Band Drive、Soft to Fold、Key Pump、MIDI Pump、Curve Sweep を選べる。Empty rack は全レーンを空にする。

**78 製品・264 音色**は REAPER の FX 画面上部のプリセット欄から選ぶ。一覧の名前には `PF ` が付く。初期値に戻すには Reset to factory default を選ぶ。編集した音色は「+」の Save preset で別名保存しておくと、配布音色の更新と区別できる。

音色が表示されないときは JSFX と同じ場所に対応するファイル（例 `peanut-brittle.jsfx.rpl`）があるか確認し、「+」の Import preset library から読み込む。同名の自作音色を残すには Import with new name を選ぶ。

**部分変更用の 13 種**は各製品内から選ぶ。Macaron のキットは打ち込みを保持し、Madeleine の設定は取り込んだ IR データを保持する。Muffin Tin・Pastry Brush はパターンや描画、Rocky Road はマップを切り替える。以下の表では標準音色の `PF ` を省略した。

更新前の画面が残っている場合は JSFX を再読み込みする。Midnight Send は残響のみのセンド用。

| FX | プリセット |
| --- | --- |
| Patisserie | Clocked Steps |
| Macaron | Arcade Kit, Neon Room, Deep Pocket, Night Drive |
| Butter | Ramp, Pulse, A3 Tone |
| Piping Bag | Quick Pluck, Rise |
| Thermometer | Fast Trace, Silk |
| Decorating Pen | Double, Swell |
| Rocky Road | After Hours, Duet, Carousel, Velocity Layers |
| Sugar Shaker | Scatter, Sample |
| Muffin Tin | Step Ramp, Step Gate |
| Pastry Brush | Drawn Ramp, Drawn Gate |
| Kitchen Scale | Sum, Average |
| Cookie Cutter | C Major, A Minor Pentatonic |
| Kitchen Timer | Synced Sixteenths, Free Half Notes |
| Measuring Spoon | High Shelf, Low Slice |
| Cream Puff | Silence, Half |
| Egg Separator | Clean Split, Light |
| Hand Mixer | Direct A, Parallel, Center, Branch B |
| Whisk | Breath, Tide, Chop |
| Doughnut | Ring Pulse, Copper, Glass |
| Rolling Pin | Mist, Lagoon |
| Fudge | Glue, Drum Snap, Parallel Punch, Duck |
| Fortune Cookie | Tight Kit, Soft Room, Vocal Breath |
| Fondant | Catch, Velvet Bus, Loud Bite |
| Ribbon Candy | Bright Jet, Hollow Sweep, Jet Sweep |
| Jelly | Silk Bow, Wiggle, Slow Bend |
| Honeycomb Toffee | Amber Strings, Glass Teeth, Hollow Key |
| Crepe Suzette | Soft Fold, Origami, Brass Leaf |
| Flan | Porch Radio, Loose Reel, Frost |
| Banana Split | Bass Only, Air Only, Warm Shelf |
| Whoopie Pie | Kick Tamer, Silky Tops, Bus Glue |
| Souffle | Box Control, Pick Edge, Ring Out |
| Mousse | Soft S, Dark Hats, Silk Air |
| Gingersnap | Snap, Round, Short Room |
| Battenberg | Mid Focus, Side Lift, Narrow |
| Mud Pie | Sub Lock, Club, Soft Center |
| Sandwich Cookie | Early Left, Early Right, Fine Align |
| Millefeuille | Slap, Dotted, Last Train |
| Croquembouche | Triplet, Pan Parade, Courtyard |
| Tarte Tatin | Turn Back, Glass Rain, Inhale |
| Floating Island | Octave, Velvet Bass, Pitch Double |
| Lemon Drop | Slow Spin, Tin Roof, Low Orbit |
| Neapolitan | Minor, Open Fifth, Wide, Seventh, Velvet Choir |
| Baumkuchen | Flutter, Skip, Bar Half |
| Sorbet | Ice Bell, Snow, Deep Frost |
| Granita | Sparks, Paper Sky, Dust |
| Canele | Porcelain, Bronze, Tinkle |
| Langue de Chat | Ah, Icy, Ooh |
| Cinnamon Roll | Chorale, Fast, Wobble |
| Lava Cake | Clean, Crunch, Char, Bass Growl |
| Conversation Tart | Choir, Robot, Key 3+4 |
| Madeleine | Full Cab |
| Shortbread | Offset, Subsonic, Rumble |
| Hummingbird Cake | East Japan, West Japan, Fundamental |
| Blancmange | Room Tone, Amp Hiss, Short Tails |
| Swiss Roll | Warm Reel, Hot Print, Soft Cassette |
| Brownie | Hard Clip, Round Edge, Crackle |
| Financier | Body, Clear, Glisten, Hollow |
| Custard | Velvet Cutoff, Radio, Air |
| Pinwheel Cookie | Lean Left, Lean Right, Side / Mid |
| Peanut Brittle | Bit Dust, Pocket Radio, Arcade, Broken Clock |
| Angel Cake | Drum Booth, Velvet Room, Silver Plate, Long Chapel, Midnight Send |
| Marble Cake | Slow Orbit, Funk Keys, Low Tide, Laser Sweep |
| Panna Cotta | Slow Drift, Eighth Pulse, Hard Switch, Soft Shuffle |
| Trifle | Silk Doubler, Sea Glass, Worn Cassette, Deep Water |
| Creme Brulee | Silk Bus, Warm Keys, Bass Ember, Drum Edge |
| Checkerboard Cookie | Slapback, Triplet Run, Dotted Tape, Wide Quarter, Half Note Mist |
| Bonbon Brass | Trumpet, Fanfare, Cup, Trombone, Horn, Tuba, Conch, Conch Call, Didgeridoo, Didgeridoo Growl, Trumpets, Trombones, Horns, Full Brass, Brass Swell |
| Bonbon Piano | Felt, Grand, Tack |
| Bonbon EPiano | Tine, Suitcase, Bell Tine, Barking Tine, Reed, Reed Tremolo, Growling Reed |
| Bonbon Drum | Funk Kick, Jazz Kick, Pop Kick, Funk Snare, Jazz Snare, Pop Snare, Deep Snare, Tom, Timpani, Conga, Bongos, Darbuka, Djembe, High Djembe, Frame Drum, Cajon |
| Bonbon Hat | Funk Hat, Jazz Hat, Pop Hat, Dark Hat |
| Bonbon Cymbal | Jazz Ride, Rock Ride, Dark Ride, Dry Ride, Crash, Dark Crash, Short Crash |
| Bonbon Flute | Silver, Fife, Recorder, Recorder Consort, Ocarina, Shakuhachi, Muraiki, Pan Flute, Flutes, Flute Choir |
| Bonbon Reed | Clarinet, Velvet Clarinet, Biting Clarinet, Oboe, Pastoral, Musette, English Horn, Bassoon, Alto, Tenor, Baritone, Subtone, Growl, Clarinets, Clarinet Choir, Oboes, Bassoons, Altos, Tenors, Bari Pack |
| Bonbon Mallet | Xylophone, Marimba, Vibraphone, Glockenspiel, Felt Mallet, Xylophone Hard, Glockenspiel Hard |
| Bonbon Electric | Bright Clean, Hollow Jazz, Crunch Chord, Singing Lead |
| Bonbon Bass | Finger Groove, Pick Drive, Thumb Slap |
| Bonbon Guitar | Nylon, Wire, Mute, Flatpick, Slap String |
| Bonbon Harpsichord | Single Eight, Double Eight, Full Stops, Lute Stop |
| Bonbon Harp | Concert Harp, Near Table, Harmonics, Damped |
| Bonbon Strings | Violins, Violas, Cellos, Basses, Slow Pad, Section Spiccato, Section Tremolo, Section Pizzicato, Chamber, Cantabile, Sul Tasto, Detache, Solo Viola, Spiccato, Solo Cello, Dolce, Marcato, Solo Bass, Walking Line, Heavy Rosin |
| Pound Cake | Soft Trim, Half Level, Headroom, Quiet Check |
| Lunettes | Mono Check, Side Check, Wide Glass, Narrow Bass, Swap LR |

## Whisk

Whisk は独立した LFO。音声はそのまま通し、Out をブロックごとに 0〜100% で更新する。
Free は Rate（Hz）、Sync は Cycle（拍数）で周期を決める。再生中の Sync は曲の拍位置に追従する。
Sine は正弦波、Tri は三角波、Gate は矩形波。REAPER のパラメータリンクから Out を選べる。

## Pinwheel Cookie と Doughnut

Pinwheel Cookie は左右の信号を回転させ、モノの素材なら正の角度で右へ寄せる。
Mix は回転角の割合。Side / Mid は左に差、右に和を出す。左右の二乗和は保たれるが、
片側のピークは最大約 3 dB 上がり得る。モノに畳んだときの音も確認する。

Doughnut は左右に同じ正弦波を掛けるリングモジュレーター。
Ring Pulse は毎秒 4 回の音量変化、Glass は原音を残さず金属的な響きに変える。
高域の素材では和周波数がナイキスト周波数を超えると折り返しが生じる。

## 共通パネル

[テーマ連動](Actions/README.md#テーマ連動)を起動すると、REAPER が Petit Fours - Whipped Cream のときだけ全製品がライト表示になる。
それ以外のテーマや連動を使わない環境では Chocolat 表示。旧プロジェクトの FX 別 Theme 値とそのオートメーションは無効。音色やマクロの番号は維持している。
手動でコピーするときは [共通パネル](Effects/panel.jsfx-inc) など、各 JSFX の import と include が参照するファイルも同じフォルダに置く。
更新前から開いている FX は再読み込みする。

- ノブを上にドラッグすると値が増え、下にドラッグすると減る。Shift を押しながら動かすと変化量が 1/10 になる。
- 選択肢はクリックで直接切り替える。同じノブや選択肢をダブルクリック（0.4 秒以内）するとその項目だけ初期値に戻る。
- Shortcake の折れ線は ADSR の概形。VOICES の数字は MIDI ノート番号で、青はリリース中の音。
- Trifle、Panna Cotta、Marble Cake の線は左右の変調の概形で、色付きが左、灰色が右。Peanut Brittle は正弦波を処理した模式図。

新しい JSFX では [Recipe](Effects/README.md#単体-jsfx-の生成) の control と knob でスライダーと GUI の値域を共有する。最小構成は [pound-cake.jsfx](Effects/pound-cake.jsfx) を参照。

## Petit Fours Stereo Meter - Lunettes

FX ブラウザで `Petit Fours Stereo Meter - Lunettes` を検索する。見つからない場合は FX 一覧を更新する。
初期状態はゲイン 0 dB、幅 100%、左右とも正極性で入力をそのまま通す。

- Width は中央の音を保ちながら左右の差を調整する。0% でモノ、100% で原音、200% で差成分が 2 倍になる。
- Monitor を Mono にすると Width の値を保ったまま左右の平均を聴ける。Stereo に戻すと元の幅に戻る。モノ化は出力にも反映される。
- Left / Right polarity は入力の極性を個別に反転する。片側だけ反転して Mono にすると左右の差を聴ける。Channels で左右を交換できる。
- PEAK は出力のサンプルピーク。0 dBFS 以上で数値が約 1 秒赤くなる。リミッターは入っていないので、幅を広げた際は Gain で調整する。
- CORRELATION は出力の左右相関。+1 は同相、-1 に近いほどモノ化で打ち消しやすい。無音や片側のみのときは「--」を表示する。

## Petit Fours Drive - Creme Brulee

波形の曲線を表示するステレオ用の歪みエフェクト。Drive で入力を押し込み、Mix で原音と混ぜる。
Compensation は −12 dBFS の基準信号に対するレベル補正で、素材ごとの聴感音量を揃える機能ではない。
4 倍オーバーサンプリングで折り返しを軽減し、16 サンプルの処理遅延をホストに通知する。
リミッターは内蔵していないので、赤い表示が出たら Output を下げる。

| Curve | 効果 | 試し始めの値 |
| --- | --- | --- |
| Silk | ピークを滑らかに丸める | Drive 6 dB、Mix 35% |
| Ember | 非対称の歪みで偶数次倍音を加える | Drive 11 dB、Mix 56% |
| Edge | 強い入力で波形の頂点を平らにする | Drive 15 dB、Mix 25% |

## Petit Fours Poly synth - Shortcake

鍵盤を弾きながら一画面で音色を決める 8 音ポリシンセ。まず初期値で和音を伸ばし、
Motion の Amount を 70% ほどに上げてボタンを切り替える。Rate は変化にかける拍数で、
値を大きくするとゆっくり動く。Amount を 0% にすると Motion が止まる。

| Motion | 動き |
| --- | --- |
| Breeze | ピッチと 2 波の間隔が少しずれて揺れる |
| Sway | フィルターが開閉する |
| Pulse | 音量が下がると同時に高域がやわらぐ |
| Drift | 各音の 2 波がそれぞれ違う目標音程へ滑らかに揺れる |

8 音ポリフォニックで、各音につき主発振器 2 基とサブ 1 基を使う。
Spread は主発振器間の音程差、Sub はサブの混合量。Cutoff を下げ、Filter envelope をプラスにすると、
打鍵時に明るくその後に落ち着く。マイナスにすると逆に動く。音量とフィルターは同じ ADSR を使う。強く弾くと音量と明るさが増す。
MIDI ベロシティ、サステインペダル、ピッチベンド（上下 2 半音）に対応。音が重なる場合は Level を下げる。
FX ブラウザに見当たらない場合は、一覧を更新して Petit Fours で検索する。

### Shortcake でビブラートをかける

MIDI エディタの CC レーンで「01 Mod Wheel」を選び、値を 0 → 127 → 0 と描く。
ノートと同じ MIDI チャンネルにだけビブラートがかかる。ホイールが 0 のときは元の音程に戻る。

ビブラートは Motion と独立しており、5 Hz、ホイール最大で ±30 セント。

## Petit Fours Sync delay - Checkerboard Cookie

[原音](Examples/Sprout.wav) と [Checkerboard Cookie を通した音](Examples/Popcorn.wav) をヘッドホンで聴き比べる。
試聴版は Shortcake のステレオミックスに初期設定の処理を C に移して適用し、末尾に 4 秒の余韻を加えたもの。
REAPER で同じ設定を試すには Master FX に Checkerboard Cookie を追加する。
アルペジオだけを跳ねさせたいときは、代わりに Reed の Creme Brulee の後ろに置く。

| 操作 | 初期値 | 効果 |
| --- | --- | --- |
| Sync | 1/8 dotted | 付点8分。108 BPM では約 417 ms ごとに反響する。最大 8 秒 |
| Feedback | 42% | 上げるほど長く残る。0% で反響は 1 回 |
| Tone | 4200 Hz | 繰り返すたびに高域を削る。低いほど柔らかい音 |
| Ping-pong | 100% | 100% で左右の平均を左から交互に返す。0% で左右独立 |
| Mix | 24% | 0% で原音のみ。センド先では 100% で反響のみ |

下のグラフは中央の単発音に対する最初の 8 回の反響の目安。上段の水色が左、下段のオレンジが右。
Sync やテンポが変わると、25 ms かけて新しい間隔に切り替わる。

## Petit Fours Reverb - Angel Cake

8 本の遅延を混ぜて左右に返す。
Pre-delay は反響までの追加時間。Decay は低域の残響時間の目安で、Damping の周波数を下げると
高音が早く消える。センド先では Mix を 100% にする。

## 共通 DSP — LFO

Shortcake、Trifle、Marble Cake、Panna Cotta は [lfo.jsfx-inc](Effects/lfo.jsfx-inc) も読み込む。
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
