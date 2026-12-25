# Petit Fours のエフェクト一覧と実装計画

音作りやミックスで使う処理を、どこから呼び出せるかで整理した。対象は Petit Fours 内の実装。
REAPER 標準 FX や外部プラグインは含めない。下の番号は開発順の提案。未実装の項目は製品名を決めていない。

- **単体**は REAPER の FX チェーンに挿せる JSFX。共通ラックに対応するものは 55 種。
- **ラック**は Assort と Charlotte の Assort FX の共通メニュー。単体 FX 全 55 種に対応。Charlotte では全ボイスを合算した後に処理する。
- **発音部**は Charlotte の GENERATORS 内。音ごとに処理できる。現時点で音声を加工する行は Sift と Coulis。
- **未搭載**はその場所で直接選べないという意味。ノブの有無と信号処理を確認した。単体版とラック版は全 55 種の代表設定で波形を比較済み。条件は [共通処理の検証](README.md#共通処理の追加と検証) を参照。

## FX 55 種と単体メーター 2 種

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
| ウェーブフォルダー | [Palmier](palmier.jsfx) | Drive、Round、Mix、Tone | 未搭載 |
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
| 並列処理、原音とのブレンド | Flake で分岐し、Batter で加算または Fold でクロスフェード。Assort はレーン間の並列と Weight を使う | 帯域分割は並列レーンに Strudel を置く |
| サンプル再生・グラニュラー | Slice、Granita で録音した音を MIDI 演奏 | 連続入力には Confetti を使用 |

## 追加候補と順序

次の候補と検査の順番は[ロードマップ](../ROADMAP.md#音作りに使うエフェクト)にまとめる。

1〜11 の基本機能を実装済み。4 の対象は下表を参照。
発音部には音ごとに処理する意味のあるものを選ぶ。すべてを各ボイスに複製すると、特に残響や長いディレイでメモリ消費が増える。

| 順 | テーマ | 実装・検証すること |
| --- | --- | --- |
| 1 | Sift の共通化 | 単体・ラック・発音部でモードと係数変換を共通化。ラックの HP と Mix 0% を検証済み |
| 2 | パラメトリック EQ | Coulis を 3 か所に実装。4 モードの中心周波数での応答を検証済み |
| 3 | 既存 FX の差分解消 | Turntable の同期・位相・Shape を追加。Pinch の Mix は維持。Donut の位相を修正。Ripple の初期遅延を修正し、Swirl、Donut を含めた全 FX で代表設定の波形を照合 |
| 4 | モジュール登録の共通化 | [Recipe](recipe-rack.jsfx-inc) から追加・置換メニュー、名称、初期値、表示形式を生成。全 55 種のラック設定を単体と共有。発音部は Sift と Coulis の連続値、Charlotte の変調先表示を共通化。6 種のモード名と初期値も単体から生成。ラック固有の切り替えは各ホストで管理 |
| 5 | 既存 8 種のラック対応 | Salt、Crumb、Twist、Press、Spatula、Popcorn、Mousse、Caramel を追加済み。Caramel の 16 サンプル遅延は並列経路の時間合わせも確認 |
| 6 | 基本ダイナミクス | ノイズゲート / エキスパンダー、ピークリミッター、クリッパー、外部サイドチェイン対応の Press とダッキング |
| 7 | 音色と動き | フランジャー、ビブラート、コームフィルター、ウェーブフォルダー、ウォウ・フラッター、テープサチュレーション |
| 8 | 帯域とステレオ | クロスオーバー、マルチバンドコンプ、ダイナミック EQ、ディエッサー、トランジェントシェイパー、M/S エンコード・デコード、低域モノ化、左右の時間差調整 |
| 9 | 時間と音程 | ミリ秒指定・マルチタップ・逆再生ディレイ、ピッチシフター、周波数シフター、ハーモナイザー、スタッター / リピート、フリーズ、グラニュラー FX |
| 10 | 空間・特殊処理 | 畳み込みリバーブ / キャビネット IR、アンプシミュレーター、ロータリースピーカー、レゾネーター、ボコーダー、フォルマントフィルター |
| 11 | 計測と補正 | スペクトラムアナライザー、ラウドネス / トゥルーピーク計測、DC カット、ハム除去、ノイズ低減。計測系は単体を優先 |

### 実装時の注意点

- [共通フィルター](filter.jsfx-inc) に Sift、Coulis、Twist の処理をまとめた。
- [ラックの編集画面](assort-panel.jsfx-inc) はモードと最大 6 個の連続値を扱う。変調元と作業領域はホストごとに指定する。
- [Recipe の対応表](Recipe.md) は単体版とホストの変更に合わせて更新する。機能の違いや実装計画はこのページに記録する。
