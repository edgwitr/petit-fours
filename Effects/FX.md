# Petit Fours のエフェクト一覧

音作りやミックスで使う処理を、どこから呼び出せるかで整理した。対象は Petit Fours 内の実装。
REAPER 標準 FX や外部プラグインは含めない。保存 ID は [Recipe](Recipe.md) を参照。

- **単体**は REAPER の FX チェーンに挿せる JSFX。共通ラックに対応するものは 55 種。
- **ラック**は Assort と Charlotte の Assort FX の共通メニュー。単体 FX 全 55 種に対応。Charlotte では全ボイスを合算した後に処理する。
- **発音部**は Charlotte の GENERATORS 内。音ごとに処理できる。「同左」はラックと同じ操作項目を持つ発音部の行を示す。
- **未搭載**はその場所で直接選べないという意味。ノブの有無と信号処理を確認した。単体版とラック版は全 55 種の代表設定で波形を比較済み。条件は [共通処理の検証](README.md#共通処理の追加と検証) を参照。

## ラック対応 FX と単体アナライザー

| 用途 | 単体 | ラック | 発音部 |
| --- | --- | --- | --- |
| ローパス・バンドパス・ハイパス | [Sift](sift.jsfx) | LP / BP / HP、Cutoff、Resonance、Mix | 同左 |
| 1 バンド EQ | [Coulis](coulis.jsfx) | Bell、Low shelf、High shelf、Notch | 同左 |
| コンプレッサー | [Press](press.jsfx) 左右連動、外部キー 3/4 | Main / Key 3/4 / Instant 3/4、Threshold、Ratio、Mix、Attack、Release、Output | 未搭載 |
| ノイズゲート・エキスパンダー | [Shell](shell.jsfx) | Gate / Expand、Threshold、Range、Ratio、Attack、Hold、Release | 未搭載 |
| ピークリミッター | [Crown](crown.jsfx) | Input、Ceiling、Release | 未搭載 |
| クリッパー | [Shard](shard.jsfx) | Input、Ceiling、Softness | 未搭載 |
| 描画式ウェーブシェイパー | [Marzipan](marzipan.jsfx) | Draw A/1/2/B、Shape、Drive、Output、Mix、Morph | 未搭載 |
| 歪み・サチュレーション | [Caramel](caramel.jsfx) 3 曲線、音量補正 | 3 曲線、Drive、Compensation、Mix、Output | 未搭載 |
| ビット深度・サンプルレート低減 | [Crumb](crumb.jsfx) | Bits、Sample rate、Mix | 未搭載 |
| コーラス | [Ripple](ripple.jsfx) | Rate、Depth、Mix。単体版と同じ操作項目 | 未搭載 |
| フランジャー | [Flan](flan.jsfx) | Rate、Depth、Mix、Feedback | 未搭載 |
| ビブラート | [Jelly](jelly.jsfx) | Rate、Depth、Mix | 未搭載 |
| コームフィルター | [Honeycomb](honeycomb.jsfx) | Frequency、Feedback、Mix | 未搭載 |
| ウェーブフォルダー | [Palmier](palmier.jsfx) | Drive、Round、Mix、Tone | 同左 |
| ワウ・フラッター | [Blancmange](cassata.jsfx) | Rate、Wow、Mix、Flutter | 未搭載 |
| クロスオーバー | [Strudel](strudel.jsfx) | Split、Low、High | 未搭載 |
| 2 バンドコンプ | [Nougat](nougat.jsfx) | Split、Bass、Treble、Ratio、Release | 未搭載 |
| ダイナミック EQ | [Quince](quince.jsfx) | Frequency、Threshold、Range、Q | 未搭載 |
| ディエッサー | [Sherbet](sherbet.jsfx) | Split、Threshold、Range | 未搭載 |
| トランジェントシェイパー | [Brittle](brittle.jsfx) | Attack、Sustain、Mix | 未搭載 |
| M/S 相互変換 | [Domino](domino.jsfx) | First、Second | 未搭載 |
| 低域モノ化 | [Fondant](fondant.jsfx) | Split、Amount | 未搭載 |
| 左右の時間差調整 | [Taffy](taffy.jsfx) | Left、Right | 未搭載 |
| テープ風サチュレーション | [Toffee](toffee.jsfx) | Drive、Emphasis、Mix、Tone | 未搭載 |
| 上下方向の圧縮・伸張 | [Meringue](meringue.jsfx) | Low、High、Upward、Downward、Time、Output | 未搭載 |
| OTT 風 3 帯域圧縮 | [Trifle](trifle.jsfx) | Depth、Time、Upward、Downward、Tone、Output | 未搭載 |
| 位相分散 | [Ribbon](ribbon.jsfx) | Center、Q | 未搭載 |
| フェイザー | [Twist](twist.jsfx) | Rate、Center、Mix、Sweep | 未搭載 |
| オートパン・トレモロ | [Turntable](turntable.jsfx) 拍同期、左右位相、波形調整 | 自由速度または拍同期、左右位相、波形調整、Mix | 未搭載 |
| リング変調 | [Donut](bonbon.jsfx) | Frequency、Mix | GEN の発振器間で RM が可能。音声処理用の行は未搭載 |
| ディレイ・ピンポン | [Popcorn](popcorn.jsfx) 拍同期、Tone、Feedback | 拍同期、Feedback、Tone、Ping-pong、Mix。最大 159998 サンプル | 未搭載 |
| ディレイ（ms） | [Madeleine](madeleine.jsfx) | Time、Feedback、Mix | 未搭載 |
| マルチタップ | [Millefeuille](millefeuille.jsfx) | Early、Feedback、Mix、Middle、Late、Spread | 未搭載 |
| テープ停止・再始動 | [Mochi](mochi.jsfx) | Brake、Stop、Mix、Start | 未搭載 |
| 逆再生 | [Tatin](tatin.jsfx) | Slice、Feedback、Mix | 未搭載 |
| 移調 | [Macaron](macaron.jsfx) | Pitch、Window、Mix | 未搭載 |
| 周波数シフト | [Fizz](fizz.jsfx) | Shift、Mix | 未搭載 |
| ハーモナイザー | [Opera](opera.jsfx) | Voice A〜D、Mix、Window、2〜4 voices | 未搭載 |
| リピート | [Bonbon](pralinette.jsfx) | Length、Hold、Mix | 未搭載 |
| フリーズ | [Gelato](gelato.jsfx) | Slice、Hold、Mix、Pitch | 未搭載 |
| グラニュラー | [Confetti](confetti.jsfx) | Size、Pitch、Mix、Lookback、Scatter | 未搭載 |
| レゾネーター | [Chime](chime.jsfx) | Root、Focus、Mix | 未搭載 |
| フォルマントフィルター | [Eclair](eclair.jsfx) | Vowel、Focus、Mix、Shift | 未搭載 |
| ロータリースピーカー | [Roulade](roulade.jsfx) | Speed、Depth、Mix、Split | 未搭載 |
| アンプシミュレーター | [Brioche](brioche.jsfx) | Drive、Tone、Mix、Bias、Output | 未搭載 |
| ボコーダー | [Chantilly](chantilly.jsfx) | Pitch、Release、Mix、Key、Output | 未搭載 |
| DC カット | [Skim](skim.jsfx) | Cutoff、Mix | 未搭載 |
| 電源ハム除去 | [Decaf](decaf.jsfx) | Mains、Focus、Mix、Harmonics | 未搭載 |
| 8 帯域ノイズ低減 | [Clarify](clarify.jsfx) | Threshold、Range、Mix、Release | 未搭載 |
| スペクトラム | [Loupe](parfait.jsfx) | 未搭載 | 未搭載 |
| 畳み込み・キャビネットIR | [Ganache](ganache.jsfx) | Model、Trim、Mix。IR ファイルとチャンネルはラック全体で共有 | 未搭載 |
| リバーブ | [Mousse](mousse.jsfx) プリディレイ、減衰時間、高域減衰 | Pre-delay、Decay、Damping、Mix | 未搭載 |
| ゲイン調整 | [Pinch](pinch.jsfx) −36〜0 dB | 同じ減衰範囲に Mix を追加 | 発振器の Level と共通 Output あり。独立したゲイン行は未搭載 |
| VCA | [Salt](salt.jsfx) 0〜100% | 0〜100% | 共通の音量 ADSR あり |
| ステレオ回転 | [Swirl](swirl.jsfx) | Angle、Mix | 未搭載 |
| 増幅・幅・モノ確認・極性反転・左右交換・ミュート・ピークと相関の計測 | [Spatula](spatula.jsfx) | Gain、Width、Mono、左右極性、左右交換、Mute、ピーク・相関表示 | 未搭載 |

### 組み合わせて使えるもの

| 用途 | 現在の方法 | 専用モジュールとの違い |
| --- | --- | --- |
| 音量の周期変調、リズムゲート | Milk、Sesame、Icing などで Salt を変調 | 入力音量に追従するゲートには Shell を使う |
| オートフィルター、エンベロープワウ | Milk や Syrup で Sift の Cutoff を変調 | 単体 FX 間のリンクが必要。Assort 内では 全モードの Cutoff を LFO で動かせる |
| 並列処理、原音とのブレンド | Flake で分岐し、Batter で加算または Fold でクロスフェード。Assort はレーン間の並列と Weight を使う | 3 Band で低・中・高を並列にし、4 本目を合流後に使う |
| サンプル再生・グラニュラー | Slice、Granita で録音した音を MIDI 演奏 | 連続入力には Confetti を使用 |

## 追加と検査

発音部には音ごとに処理する意味のあるものを選ぶ。残響や長いディレイを各ボイスに複製すると消費メモリが増える。[候補と採用条件](../ROADMAP.md#音作りに使うエフェクト)と[登録手順](README.md#recipe-への登録)を参照。

- [共通フィルター](filter.jsfx-inc) に Sift、Coulis、Twist の処理をまとめた。
- [ラックの編集画面](assort-panel.jsfx-inc) はモードと最大 6 個の連続値を扱う。変調元と作業領域はホストごとに指定する。
- [Recipe の対応表](Recipe.md) は単体版とホストの変更に合わせて更新する。機能の違いはこのページに記録する。
