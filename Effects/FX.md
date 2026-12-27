# Petit Fours のエフェクト一覧

音作りやミックスで使う処理を、どこから呼び出せるかで整理した。対象は Petit Fours 内の実装。
REAPER 標準 FX や外部プラグインは含めない。保存 ID は [Recipe](Recipe.md) を参照。

- **単体**は REAPER の FX チェーンに挿せる JSFX。共通ラックに対応するものは 55 種。
- **ラック**は Dobos Torte と Sweets の Dobos Torte FX の共通メニュー。単体 FX 全 55 種に対応。Sweets では全ボイスを合算した後に処理する。
- **発音部**は Sweets の GENERATORS 内。音ごとに処理できる。「同左」はラックと同じ操作項目を持つ発音部の行を示す。
- **未搭載**はその場所で直接選べないという意味。ノブの有無と信号処理を確認した。単体版とラック版は全 55 種の代表設定で波形を比較済み。条件は [共通処理の検証](README.md#共通処理の追加と検証) を参照。

## ラック対応 FX と単体アナライザー

| 用途 | 単体 | ラック | 発音部 |
| --- | --- | --- | --- |
| ローパス・バンドパス・ハイパス | [Chiffon Cake](chiffon-cake.jsfx) | LP / BP / HP、Cutoff、Resonance、Mix | 同左 |
| 1 バンド EQ | [Financier](financier.jsfx) | Bell、Low shelf、High shelf、Notch | 同左 |
| コンプレッサー | [Fudge](fudge.jsfx) 左右連動、外部キー 3/4 | Main / Key 3/4 / Instant 3/4、Threshold、Kitchen Scale、Mix、Attack、Release、Output | 未搭載 |
| ノイズゲート・エキスパンダー | [Fortune Cookie](fortune-cookie.jsfx) | Gate / Expand、Threshold、Range、Kitchen Scale、Attack、Hold、Release | 未搭載 |
| ピークリミッター | [Florentine](florentine.jsfx) | Input、Ceiling、Release | 未搭載 |
| クリッパー | [Biscotti](biscotti.jsfx) | Input、Ceiling、Softness | 未搭載 |
| 描画式ウェーブシェイパー | [Churro](churro.jsfx) | Draw A/1/2/B、Shape、Drive、Output、Mix、Morph | 未搭載 |
| 歪み・サチュレーション | [Creme Brulee](creme-brulee.jsfx) 3 曲線、音量補正 | 3 曲線、Drive、Compensation、Mix、Output | 未搭載 |
| ビット深度・サンプルレート低減 | [Peanut Brittle](peanut-brittle.jsfx) | Bits、Sample rate、Mix | 未搭載 |
| コーラス | [Trifle](trifle.jsfx) | Rate、Depth、Mix。単体版と同じ操作項目 | 未搭載 |
| フランジャー | [Ribbon Candy](ribbon-candy.jsfx) | Rate、Depth、Mix、Feedback | 未搭載 |
| ビブラート | [Jelly](jelly.jsfx) | Rate、Depth、Mix | 未搭載 |
| コームフィルター | [Honeycomb Toffee](honeycomb-toffee.jsfx) | Frequency、Feedback、Mix | 未搭載 |
| ウェーブフォルダー | [Crepe Suzette](crepe-suzette.jsfx) | Drive、Round、Mix、Tone | 同左 |
| ワウ・フラッター | [Flan](flan.jsfx) | Rate、Wow、Mix、Flutter | 未搭載 |
| クロスオーバー | [Banana Split](banana-split.jsfx) | Split、Low、High | 未搭載 |
| 2 バンドコンプ | [Whoopie Pie](whoopie-pie.jsfx) | Split、Bass、Treble、Kitchen Scale、Release | 未搭載 |
| ダイナミック EQ | [Souffle](souffle.jsfx) | Frequency、Threshold、Range、Q | 未搭載 |
| ディエッサー | [Mousse](mousse.jsfx) | Split、Threshold、Range | 未搭載 |
| トランジェントシェイパー | [Gingersnap](gingersnap.jsfx) | Attack、Sustain、Mix | 未搭載 |
| M/S 相互変換 | [Battenberg](battenberg.jsfx) | First、Second | 未搭載 |
| 低域モノ化 | [Mud Pie](mud-pie.jsfx) | Split、Amount | 未搭載 |
| 左右の時間差調整 | [Sandwich Cookie](sandwich-cookie.jsfx) | Left、Right | 未搭載 |
| テープ風サチュレーション | [Swiss Roll](swiss-roll.jsfx) | Drive、Emphasis、Mix、Tone | 未搭載 |
| 上下方向の圧縮・伸張 | [Marshmallow](marshmallow.jsfx) | Low、High、Upward、Downward、Time、Output | 未搭載 |
| OTT 風 3 帯域圧縮 | [Nanaimo Bar](nanaimo-bar.jsfx) | Depth、Time、Upward、Downward、Tone、Output | 未搭載 |
| 位相分散 | [Cotton Candy](cotton-candy.jsfx) | Center、Q | 未搭載 |
| フェイザー | [Marble Cake](marble-cake.jsfx) | Rate、Center、Mix、Sweep | 未搭載 |
| オートパン・トレモロ | [Panna Cotta](panna-cotta.jsfx) 拍同期、左右位相、波形調整 | 自由速度または拍同期、左右位相、波形調整、Mix | 未搭載 |
| リング変調 | [Doughnut](doughnut.jsfx) | Frequency、Mix | GEN の発振器間で RM が可能。音声処理用の行は未搭載 |
| ディレイ・ピンポン | [Checkerboard Cookie](checkerboard-cookie.jsfx) 拍同期、Tone、Feedback | 拍同期、Feedback、Tone、Ping-pong、Mix。最大 159998 サンプル | 未搭載 |
| ディレイ（ms） | [Millefeuille](millefeuille.jsfx) | Time、Feedback、Mix | 未搭載 |
| マルチタップ | [Croquembouche](croquembouche.jsfx) | Early、Feedback、Mix、Middle、Late、Spread | 未搭載 |
| テープ停止・再始動 | [Molasses Cookie](molasses-cookie.jsfx) | Brake、Stop、Mix、Start | 未搭載 |
| 逆再生 | [Tarte Tatin](tarte-tatin.jsfx) | Slice、Feedback、Mix | 未搭載 |
| 移調 | [Floating Island](floating-island.jsfx) | Pitch、Window、Mix | 未搭載 |
| 周波数シフト | [Lemon Drop](lemon-drop.jsfx) | Shift、Mix | 未搭載 |
| ハーモナイザー | [Cassata](cassata.jsfx) | Voice A〜D、Mix、Window、2〜4 voices | 未搭載 |
| リピート | [Baumkuchen](baumkuchen.jsfx) | Length、Hold、Mix | 未搭載 |
| フリーズ | [Sorbet](sorbet.jsfx) | Slice、Hold、Mix、Pitch | 未搭載 |
| グラニュラー | [Granita](granita.jsfx) | Size、Pitch、Mix、Lookback、Scatter | 未搭載 |
| レゾネーター | [Canele](canele.jsfx) | Root、Focus、Mix | 未搭載 |
| フォルマントフィルター | [Eclair](eclair.jsfx) | Vowel、Focus、Mix、Shift | 未搭載 |
| ロータリースピーカー | [Cinnamon Roll](cinnamon-roll.jsfx) | Speed、Depth、Mix、Split | 未搭載 |
| アンプシミュレーター | [Lava Cake](lava-cake.jsfx) | Drive、Tone、Mix、Bias、Output、Speaker | 未搭載 |
| ボコーダー | [Conversation Tart](conversation-tart.jsfx) | Pitch、Release、Mix、Key、Output | 未搭載 |
| DC カット | [Shortbread](shortbread.jsfx) | Cutoff、Mix | 未搭載 |
| 電源ハム除去 | [Hummingbird Cake](hummingbird-cake.jsfx) | Mains、Focus、Mix、Harmonics | 未搭載 |
| 8 帯域ノイズ低減 | [Blancmange](blancmange.jsfx) | Threshold、Range、Mix、Release | 未搭載 |
| スペクトラム | [Rainbow Cake](rainbow-cake.jsfx) | 未搭載 | 未搭載 |
| 畳み込み・キャビネットIR | [Baked Alaska](baked-alaska.jsfx) | Model、Trim、Mix。IR ファイルとチャンネルはラック全体で共有 | 未搭載 |
| リバーブ | [Pavlova](pavlova.jsfx) プリディレイ、減衰時間、高域減衰 | Pre-delay、Decay、Damping、Mix | 未搭載 |
| ゲイン調整 | [Pound Cake](pound-cake.jsfx) −36〜0 dB | 同じ減衰範囲に Mix を追加 | 発振器の Level と共通 Output あり。独立したゲイン行は未搭載 |
| VCA | [Cream Puff](cream-puff.jsfx) 0〜100% | 0〜100% | 共通の音量 ADSR あり |
| ステレオ回転 | [Pinwheel Cookie](pinwheel-cookie.jsfx) | Angle、Mix | 未搭載 |
| 増幅・幅・モノ確認・極性反転・左右交換・ミュート・ピークと相関の計測 | [Lunettes](lunettes.jsfx) | Gain、Width、Mono、左右極性、左右交換、Mute、ピーク・相関表示 | 未搭載 |

### 組み合わせて使えるもの

| 用途 | 現在の方法 | 専用モジュールとの違い |
| --- | --- | --- |
| 音量の周期変調、リズムゲート | Whisk、Muffin Tin、Pastry Brush などで Cream Puff を変調 | 入力音量に追従するゲートには Fortune Cookie を使う |
| オートフィルター、エンベロープワウ | Whisk や Thermometer で Chiffon Cake の Cutoff を変調 | 単体 FX 間のリンクが必要。Dobos Torte 内では 全モードの Cutoff を LFO で動かせる |
| 並列処理、原音とのブレンド | Egg Separator で分岐し、Hand Mixer で加算またはクロスフェード。Dobos Torte はレーン間の並列と Weight を使う | 3 Band で低・中・高を並列にし、4 本目を合流後に使う |
| サンプル再生・グラニュラー | Slice、Rice Pudding で録音した音を MIDI 演奏 | 連続入力には Granita を使用 |

## 追加と検査

発音部には音ごとに処理する意味のあるものを選ぶ。残響や長いディレイを各ボイスに複製すると消費メモリが増える。[候補と採用条件](../ROADMAP.md#音作りに使うエフェクト)と[登録手順](README.md#recipe-への登録)を参照。

- [共通フィルター](filter.jsfx-inc) に Chiffon Cake、Financier、Marble Cake の処理をまとめた。
- [ラックの編集画面](dobos-torte-panel.jsfx-inc) はモードと最大 6 個の連続値を扱う。変調元と作業領域はホストごとに指定する。
- [Recipe の対応表](Recipe.md) は単体版とホストの変更に合わせて更新する。機能の違いはこのページに記録する。
