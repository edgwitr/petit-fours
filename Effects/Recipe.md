# Recipe ｜ モジュール対応表

単体 JSFX と各ホストの対応一覧。数字はホストごとの保存 ID。共通ラックは Assort と Charlotte で使える。
Charlotte 発音部は対応する行の種類を示す。Oscillator と Flour は単体版と設定範囲が異なる。固定端子の Bowl、MIDI、Plate は表から除く。

単体の Puff、Churro、Tart に対応する素材名は Flour、Cinnamon、Oat。Truffle、Torte、Granita はそれぞれ Cacao、Almond、Ice の設定を細かく編集できる独立音源。[素材と楽器の対応](Names.md#音源の命名)も参照。

登録方法は [Recipe への登録](README.md#recipe-への登録) を参照。ホストの対応を変えたらこの表も更新する。

## Patisserie の端子と信号

接続できる信号の種類は Audio、CV、Gate。Pitch と FM は CV の読み方を、Trigger は入力を読むタイミングを表す。入力は 1 本ずつ、同じ出力は何か所にも送れる。

| 端子 | 接続時 | 未接続時 |
| --- | --- | --- |
| Audio | 音としてミックスや加工に送る。音源の Level はこの経路に効く | その入力からは無音 |
| CV | 連続値で制御する。正負を使える。音源の Raw は Level 前、Out は Level 後。分岐しても同じ端子の値は共通 | 変調量は 0。基準値は各部品で決める |
| Pitch | 絶対音程。CV を 0〜1 に収めて 127 倍した MIDI ノート番号。Tune はそこからの移調量 | Sugar・Cinnamon は Note / Free / Sync に戻る。Cacao・Almond・Ice は Note、Oat は原速が基準 |
| FM | 相対変調。入力 CV × FM ノブの値を半音単位で加える。+12 st で周波数は 2 倍 | 音程を変えない |
| Gate | 0 より大きい間はオン。Yeast は離鍵後に再発音しない | オフ |
| Trigger | 0 以下から正に変わった瞬間に 1 回作動。初回が正ならその時に作動 | 作動しない |

**配線例**　Tapioca の Center を 60、音階を Chromatic にして Pitch に送る。Tune と変調が 0 なら Sugar・Cinnamon・Cacao・Almond は C4、Ice と Oat は素材の原速。72 にすると 1 オクターブ上がる。0 も有効な音程。Oat は別途 Trigger が必要で、Scrub では Position が再生位置を決める。追加時の MIDI Gate などの初期配線は外せる。

Patisserie の Batter は Blend とその変調専用。単体では A/B の音量も独立して設定できる。

## モジュール一覧

| 単体版 | 役割 | 共通ラック | Charlotte 発音部 | Patisserie 素材名と入力 → 出力 |
| --- | --- | --- | --- | --- |
| [Assort](assort.jsfx) | Stereo FX rack | — | — | — |
| [Batter](batter.jsfx) | Mixer / Crossfade | — | — | 13 Batter · Audio A (Audio), Audio B (Audio), Blend (CV) → Audio |
| [Biscuit](biscuit.jsfx) | Drum machine | — | — | — |
| [Donut](bonbon.jsfx) | Ring modulation | 4 Ring | — | — |
| [Brioche](brioche.jsfx) | Amp Simulator | 45 Amp | — | — |
| [Brittle](brittle.jsfx) | Transient Shaper | 29 Transient | — | — |
| [Caramel](caramel.jsfx) | Drive | 15 Drive | — | — |
| [Blancmange](cassata.jsfx) | Wow + Flutter | 23 Wow + Flutter | — | — |
| [Chantilly](chantilly.jsfx) | Vocoder | 46 Vocoder | — | — |
| [Charlotte](charlotte.jsfx) | Rack Synth | — | — | — |
| [Chime](chime.jsfx) | Resonator | 42 Resonator | — | — |
| [Churro](cinnamon.jsfx) | Wavetable Synth | — | 5 Cinnamon | 8 Cinnamon · Pitch (CV), Position (CV), FM (CV) → Out (Audio/CV), Raw (CV) |
| [Clarify](clarify.jsfx) | Noise reduction | 50 Noise reduction | — | — |
| [Confetti](confetti.jsfx) | Live Granulator | 41 Live grains | — | — |
| [Coulis](coulis.jsfx) | Single-band EQ | 7 EQ | 4 Coulis | — |
| [Crown](crown.jsfx) | Peak Limiter | 17 Limiter | — | — |
| [Crumb](crumb.jsfx) | Bitcrusher | 9 Crusher | — | — |
| [Cutter](cutter.jsfx) | Comparator | — | — | 16 Cutter · Signal (CV/Gate), Ref (CV/Gate) → CV/Gate |
| [Decaf](decaf.jsfx) | Hum removal | 49 Hum removal | — | — |
| [Domino](domino.jsfx) | M/S matrix | 30 M/S matrix | — | — |
| [Eclair](eclair.jsfx) | Formant Filter | 43 Formant | — | — |
| [Fizz](fizz.jsfx) | Frequency Shifter | 37 Freq shift | — | — |
| [Flake](flake.jsfx) | Splitter | — | — | — |
| [Flan](flan.jsfx) | Flanger | 19 Flanger | — | — |
| [Puff](flour.jsfx) | Noise layer | — | 2 Flour | 7 Flour · なし → Out (Audio/CV), Raw (CV) |
| [Fondant](fondant.jsfx) | Mono bass | 31 Mono bass | — | — |
| [Ganache](ganache.jsfx) | Convolution Reverb / IR | 47 Convolution | — | — |
| [Gelato](gelato.jsfx) | Freeze | 40 Freeze | — | — |
| [Glaze](glaze.jsfx) | Macro source | — | — | — |
| [Granita](granita.jsfx) | Granular Sampler | — | 10 Ice | 21 Ice · Pitch (CV), Position (CV) → Out (Audio/CV), Raw (CV) |
| [Honeycomb](honeycomb.jsfx) | Comb Filter | 21 Comb | — | — |
| [Icing](icing.jsfx) | Draw LFO | 変調 | — | 12 Icing · なし → CV |
| [Jelly](jelly.jsfx) | Vibrato | 20 Vibrato | — | — |
| [Macaron](macaron.jsfx) | Pitch shift | 36 Pitch shift | — | — |
| [Madeleine](madeleine.jsfx) | Delay | 33 ms delay | — | — |
| [Marzipan](marzipan.jsfx) | Waveshaper | 55 Shaper | — | — |
| [Milk](milk.jsfx) | LFO source | — | — | — |
| [Millefeuille](millefeuille.jsfx) | Multi-Tap Delay | 34 Multi tap | — | — |
| [Cassata](mint.jsfx) | Stereo synth | — | — | — |
| [Mousse](mousse.jsfx) | Reverb | 14 Reverb | — | — |
| [Mochi](mochi.jsfx) | Tape Stop | 54 Tape Stop | — | — |
| [Meringue](meringue.jsfx) | Up-Down Compressor | 52 Up-down comp | — | — |
| [Trifle](trifle.jsfx) | OTT-style 3-Band Compressor | 53 OTT comp | — | — |
| [Nougat](nougat.jsfx) | Two-Band Compressor | 26 Two-band comp | — | — |
| [Opera](opera.jsfx) | Harmonizer | 38 Harmony | — | — |
| [Palmier](palmier.jsfx) | Wavefolder | 22 Wavefolder | 6 Palmier | — |
| [Loupe](parfait.jsfx) | Spectrum Analyzer | — | — | — |
| [Patisserie](patisserie.jsfx) | Modular synth | — | — | — |
| [Tapioca](pearl.jsfx) | Pitch Quantizer | — | — | 14 Tapioca · CV (CV) → CV |
| [Peel](peel.jsfx) | MIDI MSEG | — | — | 26 Peel · Trigger (CV/Gate) → CV |
| [Pinch](pinch.jsfx) | Gain | 6 Trim | — | — |
| [Popcorn](popcorn.jsfx) | Sync delay | 13 Sync delay | — | — |
| [Bonbon](pralinette.jsfx) | Repeater | 39 Repeat | — | — |
| [Press](press.jsfx) | Compressor | 10 Compressor | — | — |
| [Quince](quince.jsfx) | Dynamic EQ | 27 Dynamic EQ | — | — |
| [Ratio](ratio.jsfx) | Mod math | 変調 | — | 10 Ratio · Input A (CV/Gate), Input B (CV/Gate) → CV |
| [Ribbon](ribbon.jsfx) | Phase dispersion | 51 Phase dispersion | — | — |
| [Ripple](ripple.jsfx) | Chorus | 2 Chorus | — | — |
| [Roulade](roulade.jsfx) | Rotary | 44 Rotary | — | — |
| [Salt](salt.jsfx) | VCA | 8 VCA | — | 3 Salt · Audio (Audio), Control (CV/Gate) → Audio |
| [Shard](shard.jsfx) | Clipper | 18 Clipper | — | — |
| [Shell](shell.jsfx) | Gate / Expander | 16 Gate | — | — |
| [Sherbet](sherbet.jsfx) | De-esser | 28 De-esser | — | — |
| [Sift](sift.jsfx) | Stereo filter | 1 Filter | 3 Sift | 9 Sift · Audio (Audio/CV), Cutoff (CV) → Audio/CV |
| [Skim](skim.jsfx) | DC cut | 48 DC cut | — | — |
| [Tart](slice.jsfx) | Sampler | — | 7 Oat | 18 Oat · Trigger (CV/Gate), FM (CV), Pitch (CV), Start (CV), Position (CV) → Out (Audio/CV), Raw (CV) |
| [Spatula](spatula.jsfx) | Stereo Meter | 12 Stereo | — | — |
| [Sprinkle](sprinkle.jsfx) | Random / hold | — | — | 17 Sprinkle · Input (CV/Gate), Clock (CV/Gate) → CV |
| [Scone](sprout.jsfx) | Poly synth | — | — | — |
| [Strudel](strudel.jsfx) | Crossover | 25 Crossover | — | — |
| [Sugar](sugar.jsfx) | Oscillator | — | 1 Oscillator | 1 Sugar · Pitch (CV), Contour (CV), FM (CV) → Out (Audio/CV), Raw (CV) |
| [Swirl](swirl.jsfx) | Stereo rotation | 3 Rotate | — | — |
| [Syrup](syrup.jsfx) | Envelope Follower | — | — | 25 Syrup · Audio (Audio) → CV |
| [Taffy](taffy.jsfx) | Stereo delay | 32 Stereo delay | — | — |
| [Tatin](tatin.jsfx) | Reverse | 35 Reverse | — | — |
| [Tiramisu](tiramisu.jsfx) | Multisampler | — | — | — |
| [Toffee](toffee.jsfx) | Tape | 24 Tape | — | — |
| [Pudding Brass](pudding-brass.jsfx) | Lip brass | — | — | — |
| [Pudding Piano](pudding-piano.jsfx) | Struck string | — | — | — |
| [Pudding Drum](pudding-drum.jsfx) | Drum head | — | — | — |
| [Pudding Flute](pudding-flute.jsfx) | Flute | — | — | — |
| [Pudding Violin](pudding-violin.jsfx) | Bowed string | — | — | — |
| [Pudding Viola](pudding-viola.jsfx) | Bowed string | — | — | — |
| [Pudding Bow](pudding-bow.jsfx) | Modal bowed string | — | — | — |
| [Pudding Cello](pudding-cello.jsfx) | Bowed string | — | — | — |
| [Pudding Clarinet](pudding-clarinet.jsfx) | Single reed | — | — | — |
| [Pudding Guitar](pudding-guitar.jsfx) | Plucked string | — | — | — |
| [Pudding Mallet](pudding-mallet.jsfx) | Modal bars | — | — | — |
| [Torte](torte.jsfx) | Additive Synth | — | 9 Almond | 20 Almond · Pitch (CV), Even (CV) → Out (Audio/CV), Raw (CV) |
| [Truffle](truffle.jsfx) | FM Synth | — | 8 Cacao | 19 Cacao · Pitch (CV), Depth (CV) → Out (Audio/CV), Raw (CV) |
| [Turntable](turntable.jsfx) | Pan + tremolo | 5 Pan | — | — |
| [Twist](twist.jsfx) | Phaser | 11 Phaser | — | — |
| [Sesame](wafer.jsfx) | Step Sequencer | 変調 | — | 11 Sesame · なし → CV |
| [Millet](millet.jsfx) | Euclidean gate | — | — | 22 Millet · Clock (CV/Gate), Reset (CV/Gate) → CV/Gate |
| [Molasses](molasses.jsfx) | Slew limiter | — | — | 24 Molasses · CV (CV/Gate) → CV |
| [Scoop](scoop.jsfx) | CV switch | — | — | 27 Scoop · A (CV/Gate), B (CV/Gate), Select (CV/Gate) → CV/Gate |
| [Sieve](sieve.jsfx) | Gate logic | — | — | 23 Sieve · A (CV/Gate), B (CV/Gate) → CV/Gate |
| [Poppy](whisk.jsfx) | Clock | — | — | 15 Poppy · なし → CV/Gate |
| [Yeast](yeast.jsfx) | MIDI ADSR | — | — | 2 Yeast · Gate (CV/Gate) → CV |
