# Petit Fours 操作ガイド

FX 追加画面では「機能名 - お菓子名 (Petit Fours)」の順で表示する。`Petit Fours comp` でコンプレッサーを絞り込み、`OTT` で Trifle を探せる。古い名前が残るときは FX 追加画面で F5 を押し、チェーンを開き直す。ファイル名と既存のラック ID は変更していない。表示名を直接指定するスクリプトでは新しい名前を使う。

REAPER 用のシンセ、エフェクト、変調モジュール、計測器全100種。Init を除く239種類の FACTORY プリセットと、18種類の共有ラックプリセットを収録。

[導入手順](#インストール)に沿って Effects ディレクトリをまとめて配置する。標準プリセットの取り込みは REAPER 7.86（macOS）で確認。JSFX の編集・使用に Python や事前ビルドは不要。

## 入口

| 入口 | 内容 |
| --- | --- |
| [Examples](Examples/README.md) | Biscuit や Pudding のデモ曲と、目的別の操作例 |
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
| お菓子の詰め合わせ | Assort、Charlotte | レーンにモジュールを並べ、信号の流れと変調を組み立てる |

共通 MIDI 発音部では、同じチャンネルの同じ鍵を重ねたとき、押した順に1音ずつ離鍵する。古い声が既に消えていても、その離鍵で新しい声は止まらない。ペダル中は離した声をペダル解除まで保持する。重なった音が従来より長く鳴る場合がある。

## Patisserie

空の状態から始める。最初に音を出すには次のどちらかを選ぶ。

- **+ Sugar and Salt** は 2 枠。Sugar → Salt → Bowl と MIDI Gate → Salt Control がつながる。再生または **Test A3** で試奏し、Salt の Control を Off にすると音が止まる。
- **+ Sugar only** は 1 枠。出力は未接続なので、右の Bowl で **Connect** を押して直結する。Tune が 0 st なら **Test A3** は 220 Hz。

### 音量と余韻を配線する

Velocity は接続先だけに効く。Plate につながる Yeast の余韻が終わるまで、直結音も含めて声が続く。離鍵で止めたい枝には MIDI Gate → Salt Control をつなぐ。従来の v2 もこの動作で読み込み、保存すると v6 になる。以前の自動ゲートと打鍵による音量補正は外れ、音が変わる場合がある。

### Cacao・Almond・Ice を鳴らす

**Patisserie** では Objects の **+ Add** から素材を選び、右の **Bowl → Connect** を押して **Test A3** で試す。Pitch を Off にすると鍵盤を追う。Tapioca などをつなぐと入力 CV が表す音程を使う。2 番目の入力に Yeast や Icing をつなぎ、CV amount で変化の向きと深さを決める。Out は Level 後の信号を音声にも変調にも送る。Level と独立して変調するには Raw を使う。

**Charlotte** では GEN の **+ Add** でグループへ加えて鍵盤を弾く。Tune、Level、Pan と下の 2 つのノブはすべて **+ Mod** に対応する。

| 素材 | 音作りの例 | Patisserie の第 2 入力 |
| --- | --- | --- |
| Cacao | Depth を 0 から上げて正弦波に倍音を加え、Feedback でさらにざらつかせる。左で直列、C と D を B に送る分岐、B・C・D で A を変調する並列を選ぶ。右の周波数比は A〜D 順。初期値は 1:2:3:5。金属的な響きには 1:1.41:2.71:4.07 を試す | Depth |
| Almond | 左で全倍音、オクターブ強調、3 の倍数の倍音強調を選ぶ。右は高域の傾きで、−3 dB/oct は明るく、−12 dB/oct は柔らかい。Even は偶数倍音の量、Damping は高い倍音が消える速さを調整する | Even |
| Ice | Position で波形上の場所を選び、Size で粒の長さを 5〜500 ms に調整する。ゆっくりした LFO で位置を動かすと音の表情が変わる | Position |

Ice は内蔵の Ceramic Cup ですぐに鳴る。波形に WAV を落とすとその部品の素材が変わる。C4 が原速。ステレオは左右を平均してから粒にする。Oat と同じ 4 素材の枠を共有し、1 素材は最大 192,000 フレーム。ドロップ時の保存方法は Oat と共通。

Charlotte で別々の発振器を組み合わせるなら Oscillator の Linear FM を使う。オペレーターの接続を編集するなら Truffle、16 倍音を個別に調整するなら Torte を選ぶ。

### 部品と配線

**PF Honey Steps** を FX 上部のプリセット欄で選び、Auto の Run を押す。Millet が 8 分割の 1・4・7 番目で Scoop を切り替え、Sugar の三角波が C3 と C4 の間を滑る。Macro 1 は打数、Macro 2 は上下の移動時間。プリセットを選ぶと配線ごと入れ替わるので、編集中のパッチは先に別名で保存しておく。

**+ Add** で次の 4 列が開く。部品を押すとその設定画面に戻る。Cancel で追加せずに閉じる。

| Oscillators | Audio & Level | Rhythm & Logic | Modulation |
| --- | --- | --- | --- |
| Sugar（発振器） | Yeast（ADSR） | Sesame（ステップ） | Ratio（演算） |
| Flour（ノイズ） | Salt（VCA） | Poppy（クロック） | Icing（描画 LFO） |
| Cinnamon（ウェーブテーブル） | Sift（フィルター） | Cutter（比較器） | Tapioca（音階補正） |
| Cacao（FM） | Fold（クロスフェード） | Millet（ユークリッドリズムと分周） | Sprinkle（サンプル＆ホールド） |
| Almond（加算） | Oat（サンプラー） | Sieve（論理演算） | Molasses（変化速度の制限） |
| Ice（粒状合成） | Syrup（音量追従） | Scoop（切替） | Peel（多段エンベロープ） |

- **Objects** では部品を合計 12 個まで自由に組み合わせる。7 個目から下のボタンでページを切り替える。文字 A〜L は部品の ID。Up / Down で並べ替えても音と配線は変わらない。
- **Replace...** で選択中の部品を同じ ID のまま交換する。12 枠すべて使っていても空きは不要。右上の I/O から交換先を選ぶと、外れる入力、送りの総数と先頭 6 件、解除するマクロ、素材の扱いが表示される。**Cancel** で元に戻り、**Replace** で確定する。MIDI・Bowl・Plate は固定。
  - Sugar → Cinnamon は Pitch、FM、Out、Raw を維持する。Contour は外れ、Position と Scan は初期値になる。Sugar → Oat は Pitch と FM の入力位置、Tune とそのマクロの位置も移る。Oat の Trigger には既定の MIDI Gate が入る。
  - 引き継ぎ対象外の設定は初期値に戻る。Oat と Ice の間ではサンプルを維持する。それ以外への交換はサンプルの割り当てを解除する。元の音声ファイルは削除しない。Sesame と Icing の交換では新しいパターンから始まる。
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

1. 同じトラックに Patisserie → Mousse の順で追加し、Patisserie で **PF Honey Steps** を選ぶ。
2. **Plate / Output** の右で **CV → Molasses F**、**Gate → Millet B** を選ぶ。送り手の **Route to...** から Plate の端子を選んでもよい。変調だけを使う場合は Audio を Off にする。
3. Mousse の Decay を触り、**Param → Parameter modulation/MIDI link → Link from MIDI or FX parameter** で Patisserie の **CV Out (%)** を選ぶ。Mix には同じ手順で **Gate Out (%)** を選ぶ。再生すると音程の滑りに沿って残響時間が動き、打点ごとに Mix が切り替わる。深さはリンク先の Scale で調整する。

CV と Gate は同時に各 1 本。1 本を複数の FX で受けられる。どちらも Plate の音量から独立し、音声ブロックごとに更新する。

- **CV Out** はブロック末尾の −100〜+100%。REAPER のリンクでは 0% が中央。和音では最後に押した鍵を優先し、離すと残った鍵に戻る。全鍵を離した後はつないだエンベロープの余韻も出力する。
- **Gate Out** は発音中のどれかの声で Gate が一度でも正になると、そのブロックを 100% にする。それ以外は 0%。同じブロック内の複数の打点は区別できない。正確なサンプル位置が必要な接続はパッチ内に置く。

### 鍵盤なしで演奏する

Sesame を 2 台追加し、リズムと音程を別々に決める。

- **Auto** は再生中に 1 声で動作する。停止中の **Run / Stop** はパッチだけの試聴用。モードは保存され、試聴状態は保存されない。MIDI に戻すと 8 声の鍵盤演奏になる。
- **Yeast の Gate** に Sesame を選ぶ。中央線より上で開き、中央以下で閉じる。正のステップを並べると音がつながる。間にゼロを置くと次の山で再発音する。Icing、Sugar、Ratio などの CV も使える。
- Auto では MIDI の 3 出力がゼロになる。Yeast の Gate や Salt の Control が MIDI Gate のままだと開かない。Note 発振の基準は A3（220 Hz）。使用例では Cinnamon C の Tune を −12 st、FM を 12 st にしている。

### 線を描いてメロディーにする

1. **Tapioca** の CV に Sesame や Icing をつなぐ。Center は中央の MIDI ノート番号（60 が C4）、Span は上下の幅（半音単位）。入力なしなら Center から固定音を作れる。
2. Root と音階を選ぶ。Chromatic は半音刻み、Major は長音階、Minor は自然短音階、Min pent は短調の五音音階。Root は使える音を決める。音域をずらすには Center を動かす。
3. Sugar または Cinnamon の **Pitch** に Tapioca を接続する。外すと元のモードに戻る。Tune は受け取った音からの移調量。MIDI Pitch を直接つなぐこともできる。

### 拍を間引いて音程を拾う

- **Poppy A** は 0.25 拍ごとにパルスを送る。Cycle で間隔、Width で 1 周のうちゲートが開く割合を調整する。Song は曲の拍に同期し、Note は打鍵ごとに先頭から始まる。
- **Cutter B** は Signal と「Ref + Threshold」を比べる。Above は上回る間、Below は下回る間だけ 1 を出す。同値なら 0。Ref を外すと Threshold だけで判定する。使用例では Sesame C が Ref を動かす。
- **Sprinkle E** は Clock がゼロ以下から正に変わった瞬間に、Hold なら Input の値、Random なら新しい乱数を取り込む。使用例では Sugar D の三角波から拾った値を Tapioca F が D マイナーペンタトニックに合わせる。Random に替えるとリズムを保ったまま音程が変わる。

### 同じクロックから 2 つのリズムを作る

1. Auto で Poppy を Song、Cycle 0.5 拍、Width 50% にする。Out を 2 台の Millet の Clock につなぐ。
2. どちらも Rotation 0 にする。1 台目は Steps 8、Hits 3 で 1・4・7 番目に、2 台目は Steps 4、Hits 1 で 1・5 番目にゲートが開く。Hits 1 なら Steps がそのまま分周数になる。
3. Sieve の A に 1 台目、B に 2 台目をつなぐ。XOR なら重なる先頭が消えて 4・5・7 番目、AND なら先頭だけが残る。Out を素材の入った Oat の Trigger につなぎ、Oat を Bowl に送る。

Millet の Steps は 1 周の分割数（1〜128）。Hits 0 は全休符、Steps 以上は全打。Rotation は正で右、負で左にずれる。通ったゲートの長さは Clock と同じ。

- **Follow**（新規追加時）は Song の Poppy を Clock に直結し、Reset を空けると曲の位置に合わせる。上の 1 台目なら 2 番目で鍵を押しても次の打点は 4 番目。曲の途中からの再生やループでも同じ位置で鳴る。停止中は Poppy の進みに従う。
- **Note** は鍵ごとに最初に受けたパルスを 1 番目として数える。以前のパッチはこちら。Follow でも Poppy が Note のとき、別の部品から Clock を受けるとき、Reset をつないだときはこの数え方になる。Reset が立ち上がると出力を閉じ、次の Clock から先頭に戻る。両方が同時に立ち上がればその場で先頭を演奏する。

### 好きな打点を描き、音程を切り替える

1. Auto で Sesame を Song、8 ステップ、Cycle 4 拍にして、鳴らす位置だけ中央線より上に描く。Poppy は Song、Cycle 0.5 拍、Width 50%。Sieve の A に Sesame、B に Poppy をつなぎ AND を選ぶ。連続する打点の間にも休みが入り、1 打ずつトリガーできる。分割数を変えたら Sesame の Cycle を Poppy の Cycle × ステップ数に合わせる。
2. 2 台の Tapioca の Center を 60 と 72 にして Scoop の A と B に送る。Select に Sieve をつなぐと、正の間だけ B、ほかは A になる。未接続の Select は A を選ぶ。
3. Scoop → Molasses → Sugar の Pitch とつなぎ、Sugar を Bowl に送る。Molasses の Rise と Fall はそれぞれ CV が 100% 変わるのにかかる時間。1 オクターブの移動なら設定値の 12/127 なので、Rise 1,000 ms で約 94 ms。最初の入力値から始まり、上昇と下降の速さを別々に決められる。
4. 音声を切り替える場合は、2 音を Fold の Audio A・B に入れ、Blend 0%、Depth 100% で Sieve を Blend 端子へ送る。切替時のクリックが気になるときは間に Molasses を挟む。

### 音量や打点で音色を動かす

- **Syrup** の Audio に Oat をつなぎ、Out で別の音源のフィルターを動かす。各声で Level 適用後の音量を読み、Boost で感度、Attack と Release で追従の速さを調整する。
- **Peel** の Trigger は初期状態で MIDI Gate。Auto なら Sieve などにつなぐ。立ち上がるたびにゼロから始まり、Rise・Fall・Lift・Tail の時間をかけて Point 0〜3 に順に移動する。離鍵後も進行中のカーブは最後まで進み、終了するとゼロに戻る。音量に使うなら Point 3 は 0% にすると滑らかに終わる。

### 2 つの音をステップで混ぜる

Fold の入力に Sugar と Cinnamon をつなぎ、Sesame の出力で混合比を動かす。

### ひとつの音を ADSR で鳴らす

1. Sugar A を追加する。すでに Bowl に直結していたら Disconnect で外す。
2. Yeast B と Salt C を追加する。Yeast の Gate は最初から MIDI Gate につながっている。
3. Salt C の Audio に Sugar A、Control に Yeast B を選び、Bowl を Connect。Test A3 を押し、Yeast B の Release を延ばして聴き比べる。

- **Sugar と Cinnamon** は Note（鍵盤追従）、Free（Hz 指定）、Sync（1 周の拍数）を選べる。20 Hz 未満の Free / Sync は変調専用。Pitch 接続中は入力の音程を優先する。FM で音程の変調幅を半音単位で指定する。Sugar の Contour は 2 つ目の音程入力で初期値は 0 st。
- **Oat** は 1 台につき 1 素材。Trigger の立ち上がりで In〜Out の範囲を再生する。初期値は MIDI Gate。Auto では Poppy などをつなぐ。Pitch 未接続なら原速、MIDI Pitch なら C4 が原速。FM は変化幅を半音単位で指定する。出力はモノ。音量の形は Yeast と Salt で作れる。
- **Start** は発音時に読む開始位置。Once / Loop では先頭から、Reverse / Rev loop では末尾からの距離。**Scrub** では **Position** が読み取り位置そのものになる。Cup Keys を選び、Icing → Position をつないで鍵盤を押すと、描いた線に沿って波形をたどる。位置を止めると音も止まる。Start と Position の入力はノブに加算される。
- **素材の変更** は波形に WAV をドロップ。Cup で内蔵音に戻す。Patisserie、Charlotte とも各インスタンスで異なる WAV は最大 4 種類、各 192,000 フレームまで（48 kHz で 4 秒）。同じ音声は内部で共有する。[Pantry Sync](Actions/README.md#pantry) が有効なら Samples に取り込み、曲の保存後に Media/Samples へもコピーする。同期停止中や失敗時は元ファイルが必要。既存の埋め込み素材はそのまま開ける。差し替えは選んだ Oat だけに効く。旧 A〜D 方式の Oat パッチは作り直しが必要。
- **Cinnamon** の Position は波形の位置。右の Position 入力で変調元を選び、Scan で深さと方向を調整する。使用例では Scan を 0% にすると波形が止まる。
- **Flour** は Soft、White、Air の 3 色。Soft と Air は Tone で帯域を調整できる。White は全帯域を通す。
- 接続済みの入力名を押して **Insert Sift** を選ぶと、その入力の手前だけにフィルターが入る。他の分岐は残る。空き枠があり、接続できるときだけ表示される。
- **Sift** の Audio に音声または CV、Cutoff に変調元を選ぶ。Low pass / Band pass / High pass を切り替え、Depth で変調幅を ±4 オクターブまで指定できる。たとえば 600 Hz に Depth +2 で Yeast をつなぐと、最大 2400 Hz まで開く。曲線と右の周波数は発音中の 1 ボイスを表示する。Icing → Sift → Cinnamon FM のように変調にも使える。低域通過では直流も通るので、CV を処理した出力を Plate の Audio に送るときは注意する。
- **Ratio** は Input A と Input B に CV または Gate を選び、Amount A / B でそれぞれの強さと向きを調整する。未接続の入力は 0。積、和、差、最小、最大、平均のいずれかを選び、結果を −100〜+100% に収める。A、B、Out のメーターは発音中の 1 ボイスを表示する。出力は変調専用で、別の Ratio にも送れる。
  - 打鍵の強さで音量を変えるには、Sugar Out → Salt Audio、Salt → Bowl をつなぐ。Ratio の Input A に MIDI Gate、Input B に MIDI Velocity を選び、A × B、両方 100% で Ratio Out → Salt Control をつなぐ。A と B は交換できる。MIDI Gate は約 1 ms の時定数で滑らかに変化する。離鍵後に長い余韻が欲しい場合は Gate の代わりに Yeast Out を使う。
  - MIDI Gate を Ratio に直結したパッチは、この接続に対応する版で開く。以前の版では配線検査で拒否される。
- **Sesame J** は Song で 2 拍を 16 ステップに分け、**Icing K** は Note で Cinnamon A の FM 入力で音程を打鍵ごとに揺らす。新しく追加した Sesame、Icing、Poppy は Song で始まる。Cycle は 1 周の拍数。Song は全ボイスが同じ位置を共有し、再生中は曲の拍に合わせる。Note は鍵盤を押すたびにその音だけ先頭から始める。
- Sesame の段数は 1〜16、Icing は 64 点。グラフをドラッグして描き、ダブルクリックで 1 点、Clear で全体を中央の 0 に戻す。新しい接続先は **Route to...** から選ぶ。
- Sugar、Cinnamon、Flour、Oat、Cacao、Almond、Ice の **Raw** は Level をゼロにしても変調に使える。音量にエンベロープを付けるには Yeast と Salt を組み合わせる。

部品と配線はプロジェクトに保存する。旧固定枠のパッチは自動変換されない。REAPER から Plate、Voice mode、Macro 1〜8 を操作できる。[開発ロードマップ](ROADMAP.md)

## デモを聴く

### Biscuit とラック

[Biscuit](Examples/Biscuit.RPP) ・ [KitFlight](Examples/KitFlight.RPP) ・ [GingerSnap](Examples/GingerSnap.RPP) ・ [Soundcheck](Examples/Soundcheck.RPP) ・ [FXCheck](Examples/FXCheck.RPP)

### 単体モジュールの接続

[SugarKeys](Examples/SugarKeys.RPP) ・ [Sesame](Examples/Sesame.RPP) ・ [SugarYeast](Examples/SugarYeast.RPP)

### Pudding の合奏

[Octet](Examples/Octet.RPP) ・ [Arco](Examples/Arco.RPP) ・ [Rosin](Examples/Rosin.RPP) ・ [Nocturne](Examples/Nocturne.RPP) ・ [Inlay](Examples/Inlay.RPP) ・ [Dulcet](Examples/Dulcet.RPP) ・ [Serenade](Examples/Serenade.RPP) ・ [Parade](Examples/Parade.RPP)

## 音源の探し方

鍵盤から弾く音源は REAPER の FX ブラウザで Scone（旧 Sprout）、Cassata（旧 Sorbet、Mint）、Puff（旧 Flour）、Churro（旧 Cinnamon）、Tart（旧 Slice）を探す。旧名が残る場合は FX → Scan for new plugins で更新する。

Charlotte と Patisserie の内部ではノイズは **Flour**、ウェーブテーブルは **Cinnamon**、サンプラーは **Oat**（旧 Slice）。単体 JSFX のファイル名と保存パラメーターは同じ。

## Pudding の合奏

[Octet.RPP](Examples/Octet.RPP) は Pudding のうち 8 種で演奏する 8 小節。FX ブラウザで `Pudding` を検索すると楽器別に並ぶ。旧名が残る場合は FX → Scan for new plugins で更新する。ファイル名とパラメーターの順序は従来どおり。

1〜3 番は Flute、Clarinet、Brass。順に旋律を受け渡し、後半では和音になる。4〜6 番は Piano、Guitar、Mallet。4 小節目でこの 3 本をソロにすると、下がるピアノと上がる撥弦、その上で鳴る木の打音を聴き分けられる。7 番の Cello と 8 番の Drum は低音とリズムを担当する。

### ペダルと弱奏を聴く

[Nocturne.RPP](Examples/Nocturne.RPP) の冒頭は同じピアノの音型を 2 回繰り返す。1 小節目はペダルなし。2 小節目だけペダルを踏むと、離鍵した音が伸び、ほかの弦の響きが重なる。3〜5 小節目は Flute、Clarinet、Brass の順に、弱い吹き出しから旋律が前に出るまでを聴き比べられる。

[Compass.RPP](Examples/Compass.RPP) は Pudding Piano の音域別試奏。1〜8 小節は A0 から A7 まで毎小節 1 オクターブずつ上がる。ラを弱く、強く弾き、シ、ドへ進む。最高音は C8。9 小節目は和音に戻り、最後だけペダルを踏む。音域を代表する 24 鍵の比較で、全鍵の検査は別に行う。

Piano は MIDI 21〜32 が単弦、33〜44 が二弦、45 以上が三弦の試作。複弦はわずかに調律をずらす。44 以下は低音駒、45 以上は中高音駒から同じ響板を鳴らす。鍵ごとに弦とハンマーの質量比、フェルトの接触幅が変わる。**Hammer**（初期値 74%）でフェルトの硬さ、**Strike** で打点を変える。強く打つほど早くハンマーが離れる。打鍵直後は衝撃と鍵盤の底打ちがフレームを鳴らし、弦の基音と第 2 成分が駒に強く伝わる。打点の反対側にある駒を通して共通の響板を鳴らし、響板の動きも発音中の弦に返す。これまでの 6 ノブのまま既存曲の音色と音量も変わる。

Piano は打鍵でダンパーが上がり、離鍵で戻る小さな機構音を響板に送る。ペダルを踏んでいる間は鍵ごとの機構音を止め、ペダル単体でも上下の動作音がする。MIDI 90（F♯6）以上はダンパーなしの設定で、離鍵後も Decay に沿って響く。Release は MIDI 89 以下の離鍵に効く。同じ設定でも低い弦ほどゆっくり止まる。

Piano は CC64 が 64 以上のチャンネルの音で、中音域 2 オクターブ分の 24 個の共振器を鳴らす。同じ Piano 内の全チャンネルで共振器と響板を共有する。管楽器はベロシティを下げるほど音の立ち上がりも柔らかくなる。ノブの追加はなく、保存済みの曲にもこれらの変化が反映される。

Piano は Level の後で Crown のピーク制御を使い、出力のサンプルピークを −1 dBFS に抑える。強い和音の直後は約 60 ms の時定数で音量が戻る。既存曲で強打の響きが詰まる場合は Level を少し下げ、トラック側で音量を調整する。

### 弦と胴の響きを聴く

Octet の 4 番（Piano）、5 番（Guitar）、7 番（Cello）を順にソロにする。Piano では和音が切れた直後の響板、Guitar では弦を弾いた直後の丸み、Cello では低音の胴鳴りが聴きどころ。Release を短くして少し間を空けて弾くと、弦の音が消えたあとに残る短い響きを聴き取りやすい。

各音源で全弦が一つの響板または胴を鳴らす。響きの中心は鍵盤の高さに追従しない。擦弦 3 種では Body で胴の大きさを変えられる。従来の曲にもこの響きが加わる。ノブと保存済みの値はそのまま使える。

## 金管と打弦と膜鳴

[Parade.RPP](Examples/Parade.RPP) は 108 BPM の 4 小節。冒頭は金管の合間に打弦の和音が入る。3 小節目の前半は打弦が旋律を引き継ぎ、最後は音程の違う太鼓を連打して全員で止まる。各音源は 8 音まで同時に演奏できる。

- **Pudding Brass**（1 番）は唇の振動と管から戻る波を使う。Fanfare で長い音を伸ばし、Breath で息の強さ、Lips で唇の閉じやすさを変える。Bell を下げると高域が丸くなる。
- **Pudding Piano**（2 番）は低音から順に 1・2・3 本の弦に計最大 48 成分を配分する。Decay は音域ごとの減衰時間の基準で、低音ほど長く響く。ハンマーのフェルトは深く潰れるほど硬くなり、戻るときは弦を押す力が弱まる。Hammer の初期値は 88%。Grand は 92%、柔らかい Felt は 42%。同じ強さで弾いて Hammer を下げると、弦に触れる時間が延びて打音が丸くなる。Strike は弦を叩く位置。Stiffness を上げるほど高い成分が整数倍より上にずれる。MIDI 76 より上では Hammer を上げるほどフレームの衝撃が強まり、フェルトの打音が短くなる。打鍵後は弦の振動が響板の高域にも徐々に伝わる。
- **Pudding Drum**（3 番）は円い膜の 6 つの振動を重ねる。Tom で Rim を上げながら同じ鍵盤を繰り返し叩くと、中央から縁へ打点が移る。Mallet はばちの硬さ、Ring は高い成分の残り方。4 番の Biscuit をミュートすると聴き取りやすい。

打弦と膜は打鍵時に硬さと位置が決まる。Decay は押鍵中の減衰、Release は離鍵後の余韻を調整する。

## 管と擦弦

[BowStudy.RPP](Examples/BowStudy.RPP) は同じバッハの冒頭を **Pudding Bow** で弾く。弦と弓の擦れが駒を介してひとつの胴を鳴らす。表板・裏板・胴内の空気などからの放射音だけを聴ける。駒の動きは発音中の各弦に戻り、弦を止めても胴の響きが少し残る。外部の残響は加えていない。打鍵の強さで弾き始めの弓速が変わる。同じチャンネルで十分に鳴った鍵を押したまま 1〜3 半音離れた音を弾くと、弦の振動と運弓を引き継ぐ。元の音は離鍵まで残る。冒頭のシ・ラ・シを 1 小節目の前半と後半で聴き比べる。**Speed** は弓速、**Pressure** は弓圧、**Position** は駒から弓までの距離を弦長に対する比率で指定する。最後のソで Speed 50%、Position 14% のまま Pressure を 45%、65%、80% と変えて弾き直す。滑りの回数や音程も変わり、極端な組み合わせでは安定した音が出ない。Attack と Release は音量の立ち上がりと余韻を調整する。

[Prelude.RPP](Examples/Prelude.RPP) は J. S. Bach の無伴奏チェロ組曲第 1 番 BWV 1007〈プレリュード〉冒頭 4 小節を Pudding Cello だけで演奏する。第 5 小節の頭の低いソを伸ばして試奏を終える。テンポは 72。最初のソからレ、シへの移弦と、4 小節目のラと最後のファ♯から低いソへの移り変わりを聴き比べる。Mousse の Mix は 18%、Decay は 1.8 秒。FX チェーンで Mousse 左のチェックを外すと、チェロ単体で聴ける。

Cello の **String** は新しい音で優先する弦。Auto は開放音が指定音以下のうち最も高い弦を選ぶ。C / G / D / A を指定しても開放音より低い音は自動選択に戻る。発音中の弦は変わらない。Prelude のシを D 線と A 線で聴き比べるには、String を D と Auto に切り替えて曲頭から再生する。

**Bow** は同じ MIDI チャンネルで前の音の立ち上がりが終わってから、次の異なる音を少し重ねたときに効く。Auto は同じ弦の指替えをつなぎ、Separate は指替えでも弓を返す。Slur は移弦しても弓の向きを保ち、次の弦に弓速の一部を引き継ぐ。Prelude は String Auto、Bow Slur。プリセットは両方 Auto。従来の 7 項目は同じ順番だが、弦ごとの減衰や弓圧への応答が変わる。

**Cello のレガート**を試すには、第 1 小節のシ・ラ・シを聴き比べる。前半は一音ずつ離し、後半は隣の音を約 20 ms 重ねた。同じ MIDI チャンネルで、アタックを終えた音を押したまま、同じ弦と推定される別の音を弾くと、弦の振動と弓の摩擦を保ったまま音程を変える。別の弦、同時打鍵、同音の再打鍵、ペダルだけで残った音は独立して鳴る。弦は C2・G2・D3・A3 のうち弾ける最高の弦と仮定する。重なりが長くてもレガートになるため、同じ弦に割り当てられる音をずらして重ねたいときは MIDI チャンネルを分ける。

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

**Pudding Mallet** の [Inlay.RPP](Examples/Inlay.RPP) は 6 小節。1〜4 小節は同じ旋律をシロフォン、マリンバ（1 オクターブ下）、ヴィブラフォン、グロッケン（2 オクターブ上）の順に弾き、最後に 4 台が合流する。

[Facets.RPP](Examples/Facets.RPP) は同じ旋律でばちの硬さを比べる。1〜2 小節目は Xylophone（74 → 100%）、3〜4 小節目は Glockenspiel（88 → 100%、C6〜E7）。Hard プリセットでは接触が短くなり、打撃直後だけ高い振動が加わる。

上のボタンは楽器の構造だけを切り替える。ばちや余韻も一緒に変えるには同名の REAPER プリセットを選ぶ。Felt はマリンバを柔らかいばちで弾く設定。Strike は打点。Hardness を上げるか強く弾くと、ばちが早く離れる。Tube は基音に合わせた共鳴管との結びつき。グロッケンのプリセットは 0% で音板だけを鳴らす。

旧 Metal は Instrument に変更。旧曲の Metal の値やオートメーションは引き継げない。Maple は Xylophone、Bronze は Vibraphone を選び直す。

両方とも Decay は鍵盤を押したままの減衰の目安。短いノートの余韻は Release で調整する。

## Truffle と Torte

**Truffle** は正弦波 4 基の線形 FM。A は常に出力し、B・C・D は Out か自分より前の 1 基に送る。複数を同じ送り先にまとめられる。Ratio は鍵盤の周波数に対する倍率。Level は Out なら音量、それ以外は変調の強さ。Decay を右端の Hold にするとその発振器は減衰しない。Index は全体の変調の深さ、Feedback D は D 自身への戻し量。高音で深く変調すると折り返しが聞こえる場合がある。

**Torte** は 1〜16 倍の周波数の正弦波を足す。棒を上下にドラッグして各成分の強さを変える。1 が基音。Tilt で高次の倍音をまとめて増減し、Damp を上げると高い成分から早く消える。高音域では再生できない倍音を除く。Reed で偶数番を足すと音の空洞感が薄れる。

## Biscuit

[KitFlight.RPP](Examples/KitFlight.RPP) では同じ MIDI が 1 小節ずつ、粗い 8 ビットの **Crisp**、低音が長く残る **Deep**、木のように短く響く **Dry**、金属的な **Alloy** の順に鳴る。40 音すべてをコードで生成する。

- [Biscuit.RPP](Examples/Biscuit.RPP) では内蔵ビートを再生しながら左上でキットを替えられる。パッドを押し、ステップ上の **Kit** で追従、音色名で固定。下線が固定の目印。**All follow kit** で固定を一括解除する。
- **Kick / Snare / CH / OH** を選ぶと左上に調整バーが出る。左右ドラッグでキックの減衰、スネアの胴鳴り、開閉別のハットの明るさを調整し、ダブルクリックで 50% に戻す。次の打音から反映される。
- **Pattern** は REAPER のテンポに同期する。パッドを押して音を選び、下のステップをクリックすると通常、アクセント、休符の順に変わる。Shift + クリックでゴーストノート。ステップを編集すると自動で Pattern に切り替わる。
- [Biscuit.lua](Actions/README.md#biscuit-のパターンを書き出す) で現在のパターンを標準 MIDI アイテムや Waffle にコピーできる。書き出し先を鳴らすときは Source を MIDI にする。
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

- Chime は Root とその 1.5 倍、2 倍の周波数に共鳴する。短い打音で Focus を上げると余韻を聴き取りやすい。
- Eclair の Vowel は 0、25、50、75、100% で A、E、I、O、U を通る。Shift で 3 つの共鳴点をまとめて移動する。
- Roulade は Split の上下でドラムとホーンを別々の速度で回す。Depth は左右の音量と到達時間の揺れを変える。
- Brioche は 2 倍オーバーサンプリングのアンプ。Bias で非対称な歪みを加える。単体とラックの両方で 16 サンプルを遅延補償する。
- Chantilly は 12 帯域のボコーダー。Key 0% では入力 1/2 の音量変化で内蔵のノコギリ波を鳴らす。別トラックの声を 3/4 に送り、Key を 100% にすると、声で 1/2 のシンセを喋らせられる。ラックでは **More > Key** を使う。3/4 が無音のときは外部キーの処理音も無音になる。
- Ganache は初期状態で短いキャビネット IR（Cab）をコード生成する。外部 IR は File、残響を合成するときは Mousse を使う。モデルの変更時は残響をリセットする。ラックでは Model ボタンから選択し、変調先には Trim と Mix を使う。

### 音を測る、整える

[Soundcheck.RPP](Examples/Soundcheck.RPP) を再生すると Biscuit のドラムが 4 小節鳴る。キックは Deep、スネアは Crisp に固定し、ほかはキットに追従する。FX チェーンの Loupe と REAPER 同梱の Loudness Meter を切り替えて確認する。どちらも音を変更しない単体メーターで、曲全体ならマスターの最後に挿す。

- **Loupe** は左右のパワーを平均したスペクトラム。グラフにカーソルを置いて周波数とレベルを読む。Hold で表示を止め、Live で戻る。下限は −120、−96、−60 dBFS から選ぶ。
- **Loudness Meter Peak/RMS/LUFS (Cockos)** で True Peak、LUFS-M・S・I を確認する。Soundcheck は再生開始時にリセットする設定。旧 Scale を使った曲では Scale をこの標準 FX に差し替え、Peak を true peak にする。
- **Skim** は直流や超低域をカットする。**Decaf** は電源ハムの基本波とその倍音を狙う。**Clarify** は左右を連動させた 8 帯域のエキスパンダーで、小さな音を抑える。余韻が途切れる場合は Range を下げる。3 種とも単体、Assort、Charlotte で使える。

[名前と役割の一覧](Effects/Names.md) ・ [FX の対応表](Effects/FX.md)

### お気に入りを別の曲で使う

Ganache の IR、Tart のサンプル、Churro の編集波形は、単体版で音色設定と一緒に保存できる。

素材の保存方式は自動で決まる。**Pantry** は共有素材庫、**Linked** は元ファイル、**Embedded** は FX 内に保存した音声を示す。表示を押して方式を変更する操作はない。

1. FX の上部で **＋ → Save preset…** を選び、名前を付ける。
2. 次の曲で同じ FX を追加し、上部のプリセット欄からその名前を選ぶ。ノブの設定も切り替わる。
3. 曲を保存する。Pantry の素材は同期後に RPP と Media を一緒に渡せる。プリセットを別の環境へ渡す場合は [Pantry Bank](Actions/README.md#pantry) で配布用 RPL を作る。Linked の場合は先に同期を有効にして取り込み直す。

元の曲も Extract Media も開く必要はない。プリセットに残していなかった素材や、設定を含めず素材だけを取り出したい場合は [Extract Media](Actions/README.md#extract-media) を使う。

### Ganache で外部 IR を使う

単体版は波形表示、Assort と Charlotte は選択した Ganache の編集パネルに WAV をドロップする。Model が File に切り替わる。[Pantry Sync](Actions/README.md#pantry) が動いていれば、取り込んだ IR を Pantry に保存して、曲の保存後に Media にもコピーする。同期停止中や取り込み失敗時は元の WAV が必要。ラック内の File は同じ IR を共有する。

差し替えは新しい WAV を再ドロップする。読み込み失敗時は直前の素材を保持し、素材がなければ原音を通す。既存の埋め込み IR はそのまま開ける。Pantry に移すには同期を有効にして再ドロップする。

一覧から選ぶ場合はリソースフォルダの `Data/amp_models` に WAV を置く。取り込み後は **List** で一覧を表示し、別の候補を選ぶ。同じ候補の再取り込みには **Read list** を使う。ドロップと同様に Pantry へ取り込む。同期停止中や取り込み失敗時は Data からの相対パスを保存する。元の WAV はその場所に残す。

プロジェクトのレートに変換後、393,216 フレームまで使える。48 kHz で 8.192 秒、96 kHz で 4.096 秒。長い素材は末尾を切り、単体で TRUNCATED、ラックで切り詰めたフレーム数を表示する。

**IR channels** は Stereo で左の反射を左入力に、右の反射を右入力に適用する。左右の音量差は保持する。以前の左右平均を使う場合は Mono sum を選ぶ。ラックではファイルとこの設定を共有する。取り込み時のステレオを保持し、レートを変更した場合は保存した PCM を線形補間して同じフレーム上限を適用する。再読込時には古い残響が消え、長いファイルでは一瞬音が途切れることがある。

旧版の Room・Hall と音色 Parlour・Gallery は廃止した。単体版の Model は Cab = 0、File = 1。ラックは正規化値 0.5 以上で File になる。旧曲は Model とオートメーション、読み込む IR を確認する。

## Waveshaper - Marzipan

開発版で曲線の保存順を A、1、2、B に統一した。旧版で保存した Marzipan は単体・ラックとも作り直す。旧 4 枚形式は順序が変わり、旧 1〜2 枚形式ではラック内で後続の素材まで正しく読めない場合がある。

**A → 1 → 2 → B** の順に 4 枚の曲線を使う。**Morph** を 0%、約 33%、約 67%、100% にするとそれぞれの曲線を確認できる。途中では隣り合う 2 枚の出力を線形補間する。上のボタンで編集先を選んでも Morph は動かない。初期値は A が Soft、B が Fold。1 と 2 はその中間。

**Shape** で Linear、Soft、Fold、Asymmetric を選び、グラフをドラッグして歪み方を描く。横軸は Drive をかけた入力、縦軸は出力で、どちらも −1〜1。範囲を超えた入力には両端の値を使う。Linear でも強く押し込むとクリップする。

- 65 点の間は直線でつながる。中央は無音を保つため 0 に固定。ダブルクリックでその点を 0 に戻す。**Mirror right to left** で右半分の符号を反転して左半分に写す。
- **Drive**（+6 dB）で入力を調整し、**Mix**（100%）で原音と混ぜ、**Output**（−6 dB）で全体の音量を合わせる。曲線の変更は 5 ms で切り替える。2 倍オーバーサンプリングと直流除去を使用し、原音も含めて 16 サンプル遅れる。
- Assort と Charlotte では **Shaper - Marzipan** を追加し、**Draw >** で描画、**< Main** でつまみに戻る。曲線はスロットごとに保存される。
- **Shape → Copy A here / Copy B here** は選んだ 1 枚を端の曲線で上書きする。端を描き直しても 1、2 は変わらない。**Rebuild 1 and 2 from A and B** を選ぶと 1 と 2 の編集内容を捨て、現在の両端から作り直す。
- **Praline Arc** は Macro 1 を上げると Soft、Asymmetric、Linear、Fold を順に通る。
- **Almond Swirl** は Macro 1 に Morph を割り当てたプリセット。0% から 100% へ上げると Soft から Fold へ移る。独自に割り当てる場合は **Draw >** の Morph の下の **+ Mod** からマクロや LFO を選ぶ。
- **Cocoa Dust** は 3 Band の C（高域）に Soft を Mix 40% でかける。A、B、D は空。まず高側の分割点（初期値 3600 Hz）と Mix で加工の範囲と量を調整する。

## 時間と音程

- Madeleine は ms 指定のディレイ。Millefeuille の More で 2、3 本目の時刻と左右の広がりを調整できる。Tatin は短い区間を逆向きに重ねる。Feedback は最大 92%。遅延の上限は 159998 サンプル、Tatin の Slice は最大 79998 サンプルなので、高いサンプルレートでは設定より短くなることがある。
- Macaron は単声、Opera は 2〜4 声の移調。各声は ±12 半音（単体版は 0.1 半音刻み）。声数を選び、共通の Window と Mix を調整する。ラックでは More に Window と追加声がある。旧 Balance は Voice C に変更。以前の 2 声は均等配分になるため、旧 Balance のオートメーションは見直す。短い窓を重ねる方式で、フォルマント補正や調性の自動判定は行わない。Fizz は各周波数に同じ Hz を足す。
- **Tape Stop - Mochi** の **Stop** を押すと Brake（初期値 360 ms）で減速し、**Live** で Start（120 ms）をかけて現在の入力へ戻る。どちらも 20〜750 ms。画面上部で速度を確認できる。停止中も録音は続き、停止前の位置から続きを再生する機能はない。完全に無音にするには Mix を 100% にする。
- ラックの Mochi は **Stop** を 50% 以上にすると減速し、下げると再始動する。**More >** で Start を調整できる。Stop をマクロに割り当てると、オートメーションで繰り返し操作できる。単体の Stop ボタンに比べてラックではつまみの平滑化が入る。
- Bonbon は 1 拍を四分音符として区間を反復。Gelato は固定した断片を重ねて音を伸ばす。どちらも Hold が 50% 以上で録音済みの区間を保持する。履歴が短いときは必要な長さを待つ。長さの変更は次の捕捉時に反映。保持した音声はプロジェクトに保存されない。
- Confetti は入力を録音し続け、Lookback で指定した過去の位置から音の粒を取り出す。Scatter で読み出す時刻をばらつかせる。

## ダイナミクス

Press・Shell・Crown・Shard の単体版は、画面の Reduction と同じ減衰量を REAPER 7 のゲインリダクションメーターにも送る。Shell はゲートが閉じると無音でも減衰を示す。

Assort の Press を選び、REDUCTION で圧縮量を確認できる。Macro 1 を 0% から 100% へ上げると
原音に戻り、Macro 2 を上げると後段の Shard に強く入力する。REDUCTION は Mix で原音を戻す前の値。
ラックの **Factory presets → Sugar Dip (key 3/4)** にもこの設定を収録した。

自分のトラックで試す手順

1. 和音を鳴らすトラックを 4 チャンネルにする。低音側の 1/2 から和音側の 3/4 に音声を送り、MIDI は送らない。
2. 単体の Press で **Duck** を選ぶ。Assort と Charlotte では Press の名前の右にある **Main** を **Key 3/4** に切り替える。
3. Threshold を下げて沈み込みを深くし、Release で戻る速さを決める。デモの単体 Press は比較用にバイパスしてある。試すときはラック側の Press をオフにする。

キックの頭からベースを下げるには、キックをベース側の 3/4 に送り、Press で **Instant 3/4** を選ぶ。単体では Duck を読み込んだ後で切り替える。ラックでは Press の検出メニューから選ぶ。キーの左右で大きい方のピークを使い、先読みなしでそのサンプルから両チャンネルを同じ量だけ下げる。

Instant では Attack の設定を保持したまま無効にする。Release は戻りの時定数で、指定時間後にも減衰量の約 37% が dB 値で残る。下がり方が急すぎる場合は Mix を下げるか、単体の External 3/4、ラックの Key 3/4 に戻して Attack を調整する。

| モジュール | 使いどころ |
| --- | --- |
| Shell | Gate は小さい音を Range の分だけ下げる。Expand はしきい値を下回るほど Ratio に従って下げる。Hold で短い隙間をつなぐ |
| Crown | 左右連動でサンプルピークを Ceiling 以下に抑える。先読みなし。トゥルーピークは保証しない |
| Shard | 左右独立で波形をクリップする。Softness が 0% なら硬く、上げるほど早く丸め始める。オーバーサンプリングなし |

## 音色と動き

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

## Up-Down Compressor - Meringue

Low より小さな音を Upward で持ち上げ、High より大きな音を Downward で抑える。片側だけ使うときはもう片方を 0% にする。負の値で伸張に切り替わる。例えば Upward を負にすると小さな音がさらに小さくなる。上部のメーターは左右共通のゲイン変化を示す。

## OTT-style 3-Band Compressor - Trifle

120 Hz と 2.5 kHz で 3 帯域に分け、それぞれ −36 dB 以下を持ち上げ、−18 dB 以上を抑える。Depth は初期値 40%。余韻やノイズが目立つ場合は Upward を下げる。Tone を上げると低域が下がり高域が上がる。Depth 0% で Tone も無効になり、Output 0 dB なら原音に戻る。

どちらも Time を上げると反応と戻りが遅くなる。Output は最後の音量調整に使う。Assort と Charlotte では **Up-down comp - Meringue** と **OTT comp - Trifle** を選ぶ。

## Ribbon

キックの立ち上がりやベースの輪郭を変える位相分散 FX。単体と Assort・Charlotte の FX レーンで使える。**Center** で遅らせたい周波数を選び、**Q** を上げるとその周辺の遅れが長くなる。単体版の下段には中心周波数での群遅延を表示する。上限はサンプルレートの 45%。

初期値は 600 Hz、Q 1。まず原音を混ぜずに試す。設定が一定なら周波数ごとの振幅は保たれるが、波形のピークは変わる。並列で原音を足すと位相差で一部の帯域が弱まる。低域で余韻が長すぎる場合は Q を下げる。

## Assort

**Factory presets → Praline Sundae** からラックを呼び出せる。マクロの位置はホスト側に残る。

| マクロ | 操作先 | 設定例 |
| --- | --- | --- |
| 1 | Caramel の Drive | 15% |
| 2 | Popcorn の Mix | 45% |
| 3 | Mousse の Mix | 35% |
| 4 | Spatula の Width | 12% |

Popcorn は音符ボタンで拍を選ぶ。ラック版では片側 159998 サンプルまで（48 kHz で約 3.33 秒）。
上限に達すると **Rack time limit** と実際の時間を表示する。長い反響には単体版を使える。
Spatula ではピークと相関を確認できる。Caramel の遅延は並列レーンと全体の Mix で自動補正する。

FX チェーンで Assort を選び、Macro 1 で低域を削り、Macro 2 で高域の明るさを調整できる。
Sift を選ぶと左下の名前の右にモードが出る。ここで **High pass** を選べる。
Coulis は Bell、Low shelf、High shelf、Notch を切り替えられる。複数帯域を調整するときは必要な数だけ並べる。
Turntable、Press、Twist、Popcorn、Mousse、Caramel、Shell、Flan、Palmier、Blancmange、Toffee、Nougat、Quince の追加パラメーターは **More >** から開く。
保存形式は v4。旧形式を読み込むと初期パッチに戻る。

初期設定の Peach Melba では Macro 1 を上げると Sift のフィルターが開き、
Macro 2 を上げるとフィルターの原音が混ざる。Ripple の Depth は LFO A で動く。
Factory presets で Carousel（A の後で B と C を並列処理）、Sugar Glass（リング変調）、Empty rack も選べる。
プリセットを切り替えても外部のノブと配色は維持する。

- **+ Add effect** で各レーンに最大 6 個の FX を追加する。Sift、Ripple、Swirl、Donut、Turntable、Pinch、Coulis、Salt、Crumb、Press、Twist、Spatula、Popcorn、Mousse、Caramel、Shell、Crown、Shard、Flan、Jelly、Honeycomb、Palmier、Blancmange、Toffee、Strudel、Nougat、Quince、Sherbet、Brittle、Domino、Fondant、Taffy、Madeleine、Millefeuille、Tatin、Macaron、Fizz、Opera、Bonbon、Gelato、Confetti、Chime、Eclair、Roulade、Brioche、Chantilly、Ganache、Skim、Decaf、Clarify、Ribbon、Meringue、Trifle、Mochi、Marzipan の 55 種。同じ種類も複数挿せる。
- 行を選ぶと左下で調整できる。左下の FX 名で置き換え、On でバイパス、**Edit** で上下移動、別レーンの末尾への移動、削除。移動時は変調設定も保持する。
- A〜D の 4 レーンは左から右へ、各レーン内は上から下へ進む。上部の境界ボタンをクリックすると、その左右が **Serial**（直列）と **Parallel**（並列）で切り替わる。左下の SIGNAL FLOW で全体を確認できる。
- 並列で結んだレーンは同じ入力を受け、次の直列レーンの手前で合流する。たとえば B+C と C+D を選ぶと A の出力が B、C、D に分かれる。空のレーンは原音を通す。
- **Weight** は並列グループ内の混合比。100 と 100 は半々、100 と 50 は 2 対 1。全て 0 ならそのグループは無音。旧 2 レーン形式の内部設定は読み込めない。
- **3 Band** は Assort と Charlotte で共通。A が低域、B が中域、C が高域を受け持つ。3 つの出力を足し、D（Post）で全体を処理する。例えば A に Press、C に Caramel、D に Crown を置くと、低域を圧縮し、高域だけ歪ませ、最後に全体のピークを抑えられる。空の B は中域をそのまま通す。
- 上部の **200 Hz** と **3600 Hz** を上下にドラッグして分割点を動かす。低側は 40〜1000 Hz、高側は 1200〜10800 Hz。緩やかに分けるので境界付近の音は隣の帯域にも入る。各レーン下の **Low / Mid / High** は 0〜200% の音量。0% でその帯域を消し、100% で等倍。ダブルクリックで初期値に戻る。
- **3 Band** をオフにすると以前の Serial / Parallel と Weight に戻る。どちらのモードでも同じ FX を使う。分割点、各帯域の音量、モードはプロジェクトに保存される。Factory presets からラックを読み込むとその設定に切り替わる。
- **+ Add mod** で LFO、Sesame、Icing、Ratio を合計 6 基まで追加できる。A〜F の空き枠を順に使う。x で削除すると、その枠を参照する FX と Ratio の接続も外れる。
- **LFO** は名前を押すと波形を拡大し、Hz / beats、Phase、Bi / Uni を編集できる。Charlotte の Global と同じ操作で、全レーンが同じタイミングで揺れる。
- **Sesame** は 1〜16 ステップ、**Icing** は 64 点の曲線。名前で編集画面を開き、ドラッグで描く。ダブルクリックで 1 点、Clear で全体を中央に戻す。beats を上下にドラッグして 1 周を 0.25〜16 拍に設定する。初期設定の Song では再生中は曲位置に同期し、停止中も進む。Done で一覧に戻る。
- **Ratio** の A と B は Zero、Macro 1〜8、自分より前の枠から選ぶ。掛け算、足し算、引き算、最小、最大、平均に対応。マクロは 0〜1、波形と演算結果は −1〜1。Ratio を重ねて複数の変調元を 1 つのノブに送れる。
- **+ Mod** で変調元を選び、深さの右の **+** で最大 4 つまで重ねる。**Edit** で一覧を開き、各行の深さを正負の両方向にドラッグする。**Del** はその行だけ解除する。短い縦線は変調後の値を示す。数値は上下ドラッグ、Shift で微調整、ダブルクリックで初期化。
- REAPER には Input、Output、Mix、Macro 1〜8 を公開。内部設定はプロジェクトまたは REAPER の FX プリセットに保存する。

### Sugar Pump と Sugar Gate

Assort の **Factory presets** または Charlotte の **FX + Mods presets** で選ぶ。どちらも外部キーを使わず、曲の拍に合わせて Salt の Gain を動かす。初期周期は四分音符 1 拍。

- **Sugar Pump** は拍頭で音量を約 10% まで下げ、拍の 4 分の 3 をかけて元に戻す。Icing A の曲線を描き替えると戻り方が変わる。下がりすぎる場合は Salt の変調量を −90% から 0% に近づける。
- **Sugar Gate** は拍の前半を通し、後半を閉じる。Sesame A の 2 ステップを編集して開閉のパターンを変えられる。

### Sugar Key と Sugar Note

不規則なキックに合わせるときは、両ラックで次のプリセットを使える。Icing A を開くと左上で **Song / Key 3/4 / MIDI** を選べる。外部入力の場合、指定した拍数だけ曲線を 1 回読み、変調量 0 で待つ。途中で次の入力を受けると先頭からやり直す。深さは Salt の変調量で調整する。

- **Sugar Key** はキックのトラックからラックのあるトラックへ音声 1/2 → 3/4 のセンドを作る。左右どちらかのピークが −24 dBFS に達すると開始。両方が −40 dBFS 未満で 30 ms 続くと再び検出できる。長い余韻で次のキックを拾えない場合は短いキー信号か MIDI を使う。
- **Sugar Note** は全チャンネルのベロシティが正のノートオンで開始。Assort は MIDI を後段にも渡す。Charlotte では同じノートで音源も鳴る。トリガーだけを別系統にしたいときは Sugar Key を使う。

### Mille Stripe で試す

Assort の **Factory presets** または Charlotte 右上の **FX + Mods presets** から **Mille Stripe** を選ぶ。音を通して Macro 1 をゆっくり上げる。Sesame A の 8 ステップと Macro 1 を Ratio B で掛けた値が Sift の Cutoff を動かす。Macro 1 を 0 に戻すとカットオフの動きだけが止まり、Icing C の曲線による Resonance の変化は残る。

## 変調を試す

Sesame は 1〜16 ステップ、Icing は 64 点を直接編集できる。単体版の Cycle は 1 周の拍数。Icing は波形名から基本 5 波形と Draw を切り替えられる。Phase は開始位置。Beats の Song は曲位置に追従し、Free は連続、Note は最後の打鍵でリセットする。Hz では Free と Note が使える。Out は 1 本で、0〜100% をブロック単位で更新する。ダブルクリックで 1 点、Clear で全体を中央（Out 50%）に戻す。点はプロジェクト内に保存する。旧版の各点のオートメーションは引き継がない。旧版からのリンクは新しい Out につなぎ直す。

[Sesame.RPP](Examples/Sesame.RPP) では Sesame が 2 拍を 8 ステップに分けて Churro の Position を動かす。
Milk は Fold の Blend を周期的に動かし、Caramel を通した音と原音を行き来する。
同じ接続を作るには、同一トラックの FX チェーンで Sesame を Churro の前に置く。Churro の Position を動かし、Param → Parameter modulation/MIDI link で前段の Sesame の Out を選ぶ。MIDI ノートを弾き、リンクの Scale で動きの幅を調整する。

並列処理には 3/4ch が空いている 4ch トラックを使う。Flake → Caramel → Fold の順に置くと、Flake が原音を 3/4ch に複製し、Caramel が 1/2ch を加工する。Fold の Blend で加工音と原音を混ぜる。独立した音量で足す場合は Fold の位置に Batter を置く。

## 録った音を弾く

**保存形式は v4 のみ対応。** v1〜v3 のマップは初期音色 After Dinner に戻る。旧プロジェクトで作った音色を残す場合は、旧版で v4 に変換してから開く。

- **Factory / Map** で全域の Init、初期状態の After Dinner、左右に広がる Duet、交互発音の Carousel、奏法を重ねた Affogato を選ぶ。マップ全体が置き換わるので自作の楽器は先に保存する。
- 中央の行か左の矩形を選ぶ。重なる場所はクリックで順送り。鍵盤の上側ほど強く試奏できる。
- **MAP** の ＋ / − で最後に弾いた鍵を中心に最大8倍まで拡大できる。倍率を押すと全域に戻る。拡大中は左右ボタンで半画面、ホイールで1オクターブずつ移動する。
- 青い印で和音の各鍵と強さを確認できる。**Follow** をオンにすると、次の打鍵から実際に鳴った最後の層を選び、一覧とマップが追従する。離鍵音では移動しない。手でゾーンを選んだり、スクロールや編集を始めたりすると解除される。
- 右の **ZONE** で分割・追加・削除・範囲編集を行う。**SPLIT POINT** の数値を上下ドラッグし、隣の **Split key / Split velocity** を押すとその値から新しい範囲が始まる。打鍵やマップの位置は **Use last hit** で取り込む。**+ Layer** は同じ範囲を −12 dB で重ねる。
- 選択中の行に WAV をドロップするとその行だけ差し替わる。右の **Sources** からも中央の素材一覧を開ける。右の数値は上下ドラッグ。Start / End はフレーム単位。発音中の音は打鍵時の設定を使う。
- 8打鍵と試奏1音、各4層、32ゾーン。内蔵4素材と追加7素材。1素材576,000フレームまで（48 kHz で12秒）。モノは M、ステレオは ST と表示し、左右の波形を上下に分けて再生時も保持する。
- 左下 **SAMPLE** の青い端を横ドラッグして IN / OUT を決める。Shift を押しながらで1論理ピクセルにつき1フレーム。ダブルクリックでその端をリセット。表示だけをピークに合わせて拡大する。上の Attack、Release、Output は上下ドラッグ。
- **Affogato** では MIDI 60 を弱く押すと Velvet、強く弾くと Sugar Glass と Ceramic Cup が響く。強く弾いたまま MIDI 56〜67 を順に試すとガラスから陶器へ音色が移る。離鍵で短い Walnut が鳴る。
- 右の **Gate** を押してゾーンごとの奏法を選ぶ。Gate は離鍵で減衰、One shot は離鍵後も末尾まで再生、Release は離鍵時に一度だけ再生。ペダル使用時はペダルを上げたときに離鍵扱いになる。Release も打鍵時の強さ、マクロ、RR と4層の枠を使う。Loop をオンにすると Gate に戻る。
- **CROSSFADE** で Key と Vel の低い側（in）と高い側（out）のフェード幅を上下ドラッグする。0 は無効。隣り合うゾーンを12鍵重ね、低音側の Key out と高音側の Key in を両方12にすると等電力でつながる。分割した軸では、新しい境界の幅を0にし、外端の幅を各ゾーンに収める。もう一方の軸は変わらない。
- 右の **Loop** で IN から OUT の手前までをリリース中も繰り返す。隣の数値で継ぎ目のフェードを 0〜200 ms から選ぶ。上限は区間の半分。重ねた冒頭は次の周回で飛ばす。
- **RR** を同じ番号（1〜8）にしたゾーンは、鍵と強さが合う再生可能な候補から順番に一つずつ鳴る。順番は鍵ごとに管理する。画面鍵盤と MIDI はそれぞれ独立して進み、Panic で両方が先頭に戻る。Off は毎回重なる。**Carousel** で同じ鍵を連打すると Ceramic Cup、Walnut、Sugar Glass が交代し、長押しすると Velvet が伸びる。
- 中央の **Sources** では **Play** で元の音を試聴し、素材名で選択ゾーンだけを差し替える。IN / OUT は全長に戻り、Root、鍵域、音量、マクロは維持される。**Refs** の数字で使用ゾーンを巡回する。参照数ゼロの追加素材は再利用や再読込で消える。
- **Factory** は Ceramic Cup（陶器）、Walnut（短い木の打音）、Sugar Glass（ガラスの響き）、Velvet（柔らかい持続音）。全て C4、48 kHz、1.2 秒の合成素材。プロジェクトには ID だけを保存する。
- [Pantry Sync](Actions/README.md#pantry) が取り込みに成功すると、共有できる WAV への短い参照を保存する。同期がない場合や失敗時は元ファイルが必要。
- リンク切れや長さ・レート・チャンネル数の変更時は該当素材だけ無音になる。**Relink all refs...** を押して同じフレーム数・レート・チャンネル数の WAV をドロップすると全参照を再接続する。内容の同一性は検査しない。通常のドロップは選択中の1ゾーンだけを新しい素材に替える。
- 右の **Show macros** から Gain、Pan、Tune にそれぞれ M1〜M8 を一つ選び、右隣で変化量を指定する。下の M1〜M8 は全ゾーン共通で REAPER からも操作できる。次の打鍵から反映。

Tart は In〜Out の範囲で Start から順再生・逆再生・反復できる。Scrub を選んで打鍵し、Position を動かすと波形を直接たどれる。Granita は Position 付近を 2 粒ずつ重ねる。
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

## Churro で波形を動かす

Churro で和音を伸ばし、MIDI CC1 を動かすと波形が変わる。
Classic の Position は Sine → Reed → Hollow → Glass を連続的に補間する。モジュレーションホイールを上げると
Position の設定値から 100% に向かう。全域を試すには Position を 0% にして弾く。

TABLE から Classic、Mille Crepe、Caramel、Rock Candy、Raspberry、Petit Fours を選べる。

### 自分の波形を作る

Churro 単体版、Charlotte、Patisserie には、それぞれ内蔵 6 種とは別に編集用の **User** が 1 つある。ファクトリー波形はすべてコードで生成する。

- **描く**　内蔵波形を Position で選び、**Draw copy** でその一断面をコピーする。ドラッグして離すと音が変わる。ダブルクリックで 1 点をゼロに、Clear で 1 枚を消音。Duplicate は末尾に複製し、Delete は選択中の 1 枚を取り除く。Done で立体表示に戻る。
- **読み込む**　1 周期なら **Single cycle**（4〜4096 サンプル）。連結した波形なら 1 周期の長さを 32〜4096 の 2 の累乗から選び、モノ WAV を画面にドロップする。最大 25 枚、末尾の端数は unused に表示。たとえば 2,048 サンプル × 8 枚なら **2048 samples** を選ぶ。長い録音からの自動音程検出は行わない。
- **弾く**　Position または CC1 で先頭から末尾までを連続的に動かす。**Edit frames** の左右ボタンで描きたい波形を選ぶと Position も移動する。1 枚だけなら Position で音は変わらない。
- **単体版で切り替える**　**User > Factory** と **Return to User** で往復できる。新しい WAV の読み込み成功時と **Replace User** は、既存の User を置き換える。

**Charlotte と Patisserie** では Cinnamon の波形表示にモノ WAV（4〜4096 サンプル）を直接ドロップできる。拡大表示でも常に 1 周期として取り込み、成功するとその発振器が User に切り替わる。失敗時は元の波形を保ち、理由を短く表示する。複数周期の取り込みや描画には波形メニュー横の **Edit** を開く。Draw copy または WAV のドロップで User を作成すると、同じシンセ内の別の Cinnamon でも波形メニューから User を選べる。編集・差し替えは User を選んでいる全台に反映される。Position、変調、発振位相は個別。すべての Cinnamon を外しても User は曲に残る。別のトラックやシンセとは連動しない。

曲には 1 枚あたり 64 点を保存する。元 WAV は不要。発音には DC を除いた第 16 倍音までを使い、高音ではさらに倍音を減らす。元の音声をそのまま再生したいときは Tart を使う。

開発用の試奏版は python3 -B tests/cinnamon.py --demo で一時フォルダに生成できる。

## Milk で Churro の音色を動かす

Milk を Churro の前に置き、REAPER のパラメーターリンクで Milk の Out を Churro の Position につなぐ。

## 単体 FX で音程とリズムを組む

[SugarKeys.RPP](Examples/SugarKeys.RPP) では 1 本の長い C4 を REAPER のパラメータリンクで演奏する。Sesame のステップを描き替えると、音程とリズムが一緒に変わる。Biscuit は別トラックでドラムを担当する。

- **Tapioca** は Input の 50% を Center とし、0〜100% を ±Span の範囲に変換して音階に合わせる。Out は MIDI ノート番号を 127 で割った値を百分率で出す。Tune は C4（60）からの差を ±24 半音に収めて Churro の Tune に送る。
  - MIDI を補正するときは音源の前に単体 Tapioca を置き、上部の **Thru**（初期値）を **MIDI Snap** に切り替え、Scale と Root を選ぶ。最寄りの音へ移し、同距離なら高い方を選ぶ。Center・Span は CV 専用。Patisserie 内では従来どおり CV を補正する。
  - 同じバス・チャンネルで同じ音に重なると、最初の強さで鳴り、最後の離鍵で止まる。例として C Major で C♯ と D を押すと D が一つ鳴る。押したまま設定を変えても離鍵先は変わらない。
- **Poppy** の Cycle は拍単位。Song は再生位置に同期し、Free はテンポに合わせて位相を進め続ける。Width を上げると音が長くなる。
- **Millet** は REAPER のパラメータリンクで Poppy の Out を Clock に受け、打点を均等に散らす。単体版のリンクはブロック単位なので、短いパルスを取りこぼす場合はサンプル単位で処理する Patisserie を使う。
- **Scoop** は Select が正なら B、それ以外は A を Out に送る。**Molasses** は Input の上昇と下降の速さを別々に制限する。単体版は 0〜100% を REAPER のパラメータリンクでブロックごとに受け渡す。負の値やサンプル単位の制御には Patisserie を使う。
- **Sieve** は正の入力をオンとする。AND は両方、OR は少なくとも片方、XOR は片方だけ、A without B は A だけがオンのときに 100% を出す。NOT A は B に関係なく A がオフの間に 100% を出す。

- **Cutter** は Signal と Ref + Threshold を比較し、条件を満たす間だけ Out が 100% になる。使用例では Poppy を Signal、Sesame を Ref に接続し、Out で Salt の Gain を開閉する。Threshold を 12% から 40% に上げると休符が増える。

3 つとも入力音はそのまま通す。Out の更新はオーディオブロック単位。ブロックより短いパルスは取りこぼすことがある。サンプル単位での配線には Patisserie を使える。

## Sugar と Yeast を変調に使う

[SugarYeast.RPP](Examples/SugarYeast.RPP) では Sugar の三角波が Churro の Position を動かし、MIDI で起動した Yeast が Fold の Blend を動かす。各変調元の Out は同じトラックの後段 FX から REAPER の Parameter Modulation/MIDI Link で選べる。

- Sugar（Y）は鍵盤や ADSR を持たない発振器。初期状態の Ctrl は入力音をそのまま通す。+ Audio を選び 20 Hz 以上にすると同じ波を左右に加算する。Level は音声だけに効く。A3 Tone は 220 Hz の連続音。旧 MIDI 音源版の設定とは互換性がない。
- Yeast（H）は各 MIDI ノートの ADSR を計算し、最大値を Out に送る。ノートごとに変調先を分けるなら Patisserie の Yeast を使う。
- 単体版の Out は 0〜100% で、オーディオブロックごとに更新する。速い変調には Patisserie の内部配線を使う。

## トラックから Cassata を操作する

FX ウィンドウを閉じたまま Tone、Blend、Width、Motion を上下にドラッグできる。
Shift で微調整、ダブルクリックで 0% に戻る。各マクロの効き方は音色の変調設定によって変わる。

自分のプロジェクトでは FX チェーンで Cassata を右クリックし、
Show embedded UI in TCP（トラック）または MCP（ミキサー）を有効にする。
表示が小さいときはトラックやミキサーの高さを広げる。枠に合わせて横一列、2 × 2、縦一列に切り替わる。

## Cassata を弾く

**MAIN** では 8 音ポリの各音に OSC A と B を重ねる。Voices を 2〜5 にすると
Detune で音程差、Width で左右の広がりを調整できる。Pulse のときだけ Pulse width が現れる。
Sub は鍵盤の 1 オクターブ下の正弦波。Drive はフィルターの手前にあり、
音をまとめた後に Ripple のコーラス、Popcorn のテンポ同期ディレイの順に通る。

**MODULATION** の縦が変調元、横が変調先。たとえば OSC A を Pulse にして LFO A 行の A PW 列を
上下にドラッグするとパルス幅の揺れが変わる。Shift で微調整、ダブルクリックでゼロに戻る。
A/B st は音程、Wid はユニゾンの幅。Random は打鍵ごとに変わる。

両画面の下にある 4 本のマクロは REAPER からも操作できる。
Tone は明るさ、Blend は A/B の混ざり方、Width は広がりを調整する。
Motion は専用の「4 Motion x B」行に設定した変調の深さを変える。通常の LFO B 行は独立して動く。

## Charlotte を弾く

新規インスタンスは空。**GEN → + Add** で Oscillator を追加し、鍵盤を弾く。16 行のどこに置いても、同じ種類の部品には同じノブと変調入力がある。旧版のパッチとオートメーションは引き継がない。

### 発振器を選ぶ

1. Cinnamon を追加し、行を選んで **Mix** を **Mod only** に切り替える。行名の * は変調専用の印。
2. Cacao を追加し、**Audio in** で Cinnamon からの **Linear FM** を選ぶ。右の割合で深さを調整する。Cinnamon の Position を動かすと変調波形が変わる。
3. 同じ Cinnamon を別の行にも送れる。各行が受け取れる音声入力は 1 本。自身と循環する候補は表示しない。接続元を消すとその入力は Direct に戻る。

Oscillator、Cinnamon、Cacao、Almond、Ice の間では Ring と Linear FM を使える。Phase の受け手は Oscillator、Sync は Oscillator 同士に限る。音声は各発振器の Level の後、Pan とグループ処理の前から取り出す。

### グループで音を重ねる

**+ Group** で新しいグループを作る。行頭の文字で所属を変え、Up / Down で同じグループ内を並べ替える。Sift などの処理は同じグループ内で上にある音源にかかる。発振器の接続は別のグループに移しても残る。グループごとに ADSR、Gain、Pan と出力先を設定できる。To FX は共有ラックへ、Direct はラックを通さず出力する。

### 変調を割り当てる

GEN のノブ下の **+ Mod** から変調元を選ぶ。リンクは各ノブ 4 本まで。編集画面で符号付きの深さを決め、Direct を別の変調元に変えると、その値で深さを調節できる。下段で変調元を選び **Assign** からノブを指定してもよい。Macros の targets で割り当て先に移動できる。

REAPER からは Output、グループ A の ADSR、Macro 1〜8、Assort Mix と IR 設定を操作できる。行のパラメーターを自動化する場合はマクロに割り当てる。

### LFO の選び方

| 変調元 | 周期・同期 | 波形 | 位相・極性 | 打鍵時の動き | 送れる先 |
| --- | --- | --- | --- | --- | --- |
| RACK C〜H | 0.01〜32 Hz または 0.125〜16 拍 | 基本 5 種と Draw | Phase、Bi / Uni | Free または Voice / Note | 音源 |
| GLOBAL + FX A〜F | 0.05〜20 Hz または 0.25〜16 拍 | 基本 5 種 | 同上 | Global。全声で連続 | 音源と合算後の FX |

右下の一覧で LFO を選ぶ。速さは上下ドラッグ、波形は名前をクリック。単位を押すと Hz と beats が切り替わる。切り替え後は表示された値で周期を調整する。

**Free** は全声が同じタイミングで揺れる。**Voice / Note** は和音をずらして弾くと音ごとに揺れ始める。**Global** は打鍵でリセットせず、同じ波形で音源と FX の両方を動かせる。どの LFO も beats はテンポに追従し、曲位置には固定しない。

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
2. その中に `Effects/petit-fours` を作り、配布元の `Effects` の中身を `.jsfx.rpl` も含めてまとめてコピーする。例として `Effects/petit-fours/cinnamon.jsfx` と `Effects/petit-fours/panel.jsfx-inc` が同じ階層に並ぶ。開発時は `petit-fours` を配布元の `Effects` へのシンボリックリンクにしてもよい。
3. FX ブラウザを更新し、`Petit Fours` で検索する。デモはこのフォルダ名で FX を参照する。
4. Examples は任意の場所にフォルダごと置く。
5. 任意で [テーマ連動](Actions/README.md#テーマ連動) を有効にする。配布元の `Actions/Theme Setup.lua` を REAPER のアクション一覧から一度実行し、Yes を選んで再起動する。Effects だけを導入すると JSFX は Chocolat 表示になる。

[FXCheck.RPP](Examples/FXCheck.RPP) では同じフォルダの [Sprout.wav](Examples/Sprout.wav) を使い、曲全体でエフェクトを試せる。
最初は原音に近い設定。Crumb の FX 画面上部で PF Arcade を選んで比較する。

## FACTORY プリセット

開発中のシンセは初期値から音を作り、REAPER の FX プリセットかプロジェクトに保存する。Charlotte v16 では旧 Matrix の Output 変調を廃止した。全体の音量は Output を直接自動化する。

Assort 左下の Factory presets と Charlotte 右上の FX + Mods presets から Peach Melba、Carousel、Sugar Glass、Praline Sundae、Sugar Dip、Honey Twist、Reel Cream、Ginger Snap、Sugar Rush、Cafe Creme、Mille Stripe、Sugar Pump、Sugar Gate、Cocoa Dust、Almond Swirl、Sugar Key、Sugar Note、Praline Arc を選べる。Empty rack は全レーンを空にする。

**74 製品・222 音色**は REAPER の FX 画面上部のプリセット欄から選ぶ。一覧の名前には `PF ` が付く。初期値に戻すには Reset to factory default を選ぶ。編集した音色は「+」の Save preset で別名保存しておくと、配布音色の更新と区別できる。

音色が表示されないときは JSFX と同じ場所に対応するファイル（例 `crumb.jsfx.rpl`）があるか確認し、「+」の Import preset library から読み込む。同名の自作音色を残すには Import with new name を選ぶ。

**部分変更用の 13 種**は各製品内から選ぶ。Biscuit のキットは打ち込みを保持し、Ganache の設定は取り込んだ IR データを保持する。Sesame・Icing はパターンや描画、Tiramisu はマップを切り替える。以下の表では標準音色の `PF ` を省略した。

更新前の画面が残っている場合は JSFX を再読み込みする。Midnight Send は残響のみのセンド用。

| FX | プリセット |
| --- | --- |
| Patisserie | Honey Steps |
| Biscuit | Arcade, Neon Room, Deep Pocket, Night Drive |

| Sugar | Ramp, Pulse, A3 Tone |
| Yeast | Snap, Rise |
| Syrup | Snap, Silk |
| Peel | Double, Swell |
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
| Pudding Mallet | Xylophone, Marimba, Vibraphone, Glockenspiel, Felt, Xylophone Hard, Glockenspiel Hard |
| Pudding Guitar | Nylon, Wire, Mute |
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

## Stereo Meter - Spatula (Petit Fours)

FX ブラウザで `Stereo Meter - Spatula (Petit Fours)` を検索する。見つからない場合は FX 一覧を更新する。
初期状態はゲイン 0 dB、幅 100%、左右とも正極性で入力をそのまま通す。

- Width は中央の音を保ちながら左右の差を調整する。0% でモノ、100% で原音、200% で差成分が 2 倍になる。
- Monitor を Mono にすると Width の値を保ったまま左右の平均を聴ける。Stereo に戻すと元の幅に戻る。モノ化は出力にも反映される。
- Left / Right polarity は入力の極性を個別に反転する。片側だけ反転して Mono にすると左右の差を聴ける。Channels で左右を交換できる。
- PEAK は出力のサンプルピーク。0 dBFS 以上で数値が約 1 秒赤くなる。リミッターは入っていないので、幅を広げた際は Gain で調整する。
- CORRELATION は出力の左右相関。+1 は同相、-1 に近いほどモノ化で打ち消しやすい。無音や片側のみのときは「--」を表示する。

## Drive - Caramel (Petit Fours)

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

### Scone でビブラートをかける

MIDI エディタの CC レーンで「01 Mod Wheel」を選び、値を 0 → 127 → 0 と描く。
ノートと同じ MIDI チャンネルにだけビブラートがかかる。ホイールが 0 のときは元の音程に戻る。

ビブラートは Motion と独立しており、5 Hz、ホイール最大で ±30 セント。

## Sync delay - Popcorn (Petit Fours)

[原音](Examples/Sprout.wav) と [Popcorn を通した音](Examples/Popcorn.wav) をヘッドホンで聴き比べる。
試聴版は Scone のステレオミックスに初期設定の処理を C に移して適用し、末尾に 4 秒の余韻を加えたもの。
REAPER で同じ設定を試すには Master FX に Popcorn を追加する。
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

## Reverb - Mousse (Petit Fours)

8 本の遅延を混ぜて左右に返す。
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
