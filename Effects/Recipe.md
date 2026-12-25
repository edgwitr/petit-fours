# Recipe ｜ モジュール対応表

単体 JSFX と各ホストの対応一覧。数字はホストごとの保存 ID。共通ラックは Dobos Torte と Sweets で使える。
Sweets 発音部は対応する行の種類を示す。Butter と Coconut は単体版と設定範囲が異なる。固定端子の Bowl、MIDI、Plate は表から除く。

単体の Lamington、Cream Horn、Truffle に対応する素材名は Coconut、Cream、Chocolate。Sugar Plum、Baklava、Rice Pudding はそれぞれ Sugar、Filo、Rice の設定を細かく編集できる独立音源。[素材と楽器の対応](Names.md#音源の命名)も参照。

登録方法は [Recipe への登録](README.md#recipe-への登録) を参照。ホストの対応を変えたらこの表も更新する。

## Patisserie の端子と信号

接続できる信号の種類は Audio、CV、Gate。Pitch と FM は CV の読み方を、Trigger は入力を読むタイミングを表す。入力は 1 本ずつ、同じ出力は何か所にも送れる。

| 端子 | 接続時 | 未接続時 |
| --- | --- | --- |
| Audio | 音としてミックスや加工に送る。音源の Level はこの経路に効く | その入力からは無音 |
| CV | 連続値で制御する。正負を使える。音源の Raw は Level 前、Out は Level 後。分岐しても同じ端子の値は共通 | 変調量は 0。基準値は各部品で決める |
| Pitch | 絶対音程。CV を 0〜1 に収めて 127 倍した MIDI ノート番号。Tune はそこからの移調量 | Butter・Cream は Note / Free / Sync に戻る。Sugar・Filo・Rice は Note、Chocolate は原速が基準 |
| FM | 相対変調。入力 CV × FM ノブの値を半音単位で加える。+12 st で周波数は 2 倍 | 音程を変えない |
| Gate | 0 より大きい間はオン。Piping Bag は離鍵後に再発音しない | オフ |
| Trigger | 0 以下から正に変わった瞬間に 1 回作動。初回が正ならその時に作動 | 作動しない |

**配線例**　Cookie Cutter の Center を 60、音階を Chromatic にして Pitch に送る。Tune と変調が 0 なら Butter・Cream・Sugar・Filo は C4、Rice と Chocolate は素材の原速。72 にすると 1 オクターブ上がる。0 も有効な音程。Chocolate は別途 Trigger が必要で、Scrub では Position が再生位置を決める。追加時の MIDI Gate などの初期配線は外せる。

Patisserie の Hand Mixer は Blend とその変調専用。単体では A/B の音量も独立して設定できる。

## モジュール一覧

| 単体版 | 役割 | 共通ラック | Sweets 発音部 | Patisserie 素材名と入力 → 出力 |
| --- | --- | --- | --- | --- |
| [Dobos Torte](assort.jsfx) | Stereo FX rack | — | — | — |
| [Hand Mixer](batter.jsfx) | Mixer / Crossfade | — | — | 13 Hand Mixer · Audio A (Audio), Audio B (Audio), Blend (CV) → Audio |
| [Macaron](biscuit.jsfx) | Drum machine | — | — | — |
| [Doughnut](bonbon.jsfx) | Ring modulation | 4 Ring | — | — |
| [Lava Cake](brioche.jsfx) | Amp Simulator | 45 Amp | — | — |
| [Gingersnap](brittle.jsfx) | Transient Shaper | 29 Transient | — | — |
| [Creme Brulee](caramel.jsfx) | Drive | 15 Drive | — | — |
| [Flan](cassata.jsfx) | Wow + Flutter | 23 Wow + Flutter | — | — |
| [Conversation Tart](chantilly.jsfx) | Vocoder | 46 Vocoder | — | — |
| [Sweets](charlotte.jsfx) | Rack Synth | — | — | — |
| [Canele](chime.jsfx) | Resonator | 42 Resonator | — | — |
| [Cream Horn](cinnamon.jsfx) | Wavetable Synth | — | 5 Cream | 8 Cream · Pitch (CV), Position (CV), FM (CV) → Out (Audio/CV), Raw (CV) |
| [Blancmange](clarify.jsfx) | Noise reduction | 50 Noise reduction | — | — |
| [Granita](confetti.jsfx) | Live Granulator | 41 Live grains | — | — |
| [Financier](coulis.jsfx) | Single-band EQ | 7 EQ | 4 Financier | — |
| [Florentine](crown.jsfx) | Peak Limiter | 17 Limiter | — | — |
| [Peanut Brittle](crumb.jsfx) | Bitcrusher | 9 Crusher | — | — |
| [Measuring Spoon](cutter.jsfx) | Comparator | — | — | 16 Measuring Spoon · Signal (CV/Gate), Ref (CV/Gate) → CV/Gate |
| [Hummingbird Cake](decaf.jsfx) | Hum removal | 49 Hum removal | — | — |
| [Battenberg](domino.jsfx) | M/S matrix | 30 M/S matrix | — | — |
| [Eclair](eclair.jsfx) | Formant Filter | 43 Formant | — | — |
| [Lemon Drop](fizz.jsfx) | Frequency Shifter | 37 Freq shift | — | — |
| [Egg Separator](flake.jsfx) | Splitter | — | — | — |
| [Ribbon Candy](flan.jsfx) | Flanger | 19 Flanger | — | — |
| [Lamington](flour.jsfx) | Noise layer | — | 2 Coconut | 7 Coconut · なし → Out (Audio/CV), Raw (CV) |
| [Mud Pie](fondant.jsfx) | Mono bass | 31 Mono bass | — | — |
| [Baked Alaska](ganache.jsfx) | Convolution Reverb / IR | 47 Convolution | — | — |
| [Sorbet](gelato.jsfx) | Freeze | 40 Freeze | — | — |
| [Rolling Pin](glaze.jsfx) | Macro source | — | — | — |
| [Rice Pudding](granita.jsfx) | Granular Sampler | — | 10 Rice | 21 Rice · Pitch (CV), Position (CV) → Out (Audio/CV), Raw (CV) |
| [Honeycomb Toffee](honeycomb.jsfx) | Comb Filter | 21 Comb | — | — |
| [Pastry Brush](icing.jsfx) | Draw LFO | 変調 | — | 12 Pastry Brush · なし → CV |
| [Jelly](jelly.jsfx) | Vibrato | 20 Vibrato | — | — |
| [Floating Island](macaron.jsfx) | Pitch shift | 36 Pitch shift | — | — |
| [Millefeuille](madeleine.jsfx) | Delay | 33 ms delay | — | — |
| [Churro](marzipan.jsfx) | Waveshaper | 55 Shaper | — | — |
| [Whisk](milk.jsfx) | LFO source | — | — | — |
| [Croquembouche](millefeuille.jsfx) | Multi-Tap Delay | 34 Multi tap | — | — |
| [Palmier](mint.jsfx) | Stereo synth | — | — | — |
| [Pavlova](mousse.jsfx) | Reverb | 14 Reverb | — | — |
| [Molasses Cookie](mochi.jsfx) | Tape Stop | 54 Tape Stop | — | — |
| [Marshmallow](meringue.jsfx) | Up-Down Compressor | 52 Up-down comp | — | — |
| [Nanaimo Bar](trifle.jsfx) | OTT-style 3-Band Compressor | 53 OTT comp | — | — |
| [Whoopie Pie](nougat.jsfx) | Two-Band Compressor | 26 Two-band comp | — | — |
| [Cassata](opera.jsfx) | Harmonizer | 38 Harmony | — | — |
| [Crepe Suzette](palmier.jsfx) | Wavefolder | 22 Wavefolder | 6 Crepe Suzette | — |
| [Rainbow Cake](parfait.jsfx) | Spectrum Analyzer | — | — | — |
| [Patisserie](patisserie.jsfx) | Modular synth | — | — | — |
| [Cookie Cutter](pearl.jsfx) | Pitch Quantizer | — | — | 14 Cookie Cutter · CV (CV) → CV |
| [Decorating Pen](peel.jsfx) | MIDI MSEG | — | — | 26 Decorating Pen · Trigger (CV/Gate) → CV |
| [Pound Cake](pinch.jsfx) | Gain | 6 Trim | — | — |
| [Checkerboard Cookie](popcorn.jsfx) | Sync delay | 13 Sync delay | — | — |
| [Baumkuchen](pralinette.jsfx) | Repeater | 39 Repeat | — | — |
| [Fudge](press.jsfx) | Compressor | 10 Compressor | — | — |
| [Souffle](quince.jsfx) | Dynamic EQ | 27 Dynamic EQ | — | — |
| [Kitchen Scale](ratio.jsfx) | Mod math | 変調 | — | 10 Kitchen Scale · Input A (CV/Gate), Input B (CV/Gate) → CV |
| [Cotton Candy](ribbon.jsfx) | Phase dispersion | 51 Phase dispersion | — | — |
| [Trifle](ripple.jsfx) | Chorus | 2 Chorus | — | — |
| [Cinnamon Roll](roulade.jsfx) | Rotary | 44 Rotary | — | — |
| [Cream Puff](salt.jsfx) | VCA | 8 VCA | — | 3 Cream Puff · Audio (Audio), Control (CV/Gate) → Audio |
| [Biscotti](shard.jsfx) | Clipper | 18 Clipper | — | — |
| [Fortune Cookie](shell.jsfx) | Gate / Expander | 16 Gate | — | — |
| [Mousse](sherbet.jsfx) | De-esser | 28 De-esser | — | — |
| [Chiffon Cake](sift.jsfx) | Stereo filter | 1 Filter | 3 Chiffon Cake | 9 Chiffon Cake · Audio (Audio/CV), Cutoff (CV) → Audio/CV |
| [Shortbread](skim.jsfx) | DC cut | 48 DC cut | — | — |
| [Truffle](slice.jsfx) | Sampler | — | 7 Chocolate | 18 Chocolate · Trigger (CV/Gate), FM (CV), Pitch (CV), Start (CV), Position (CV) → Out (Audio/CV), Raw (CV) |
| [Lunettes](spatula.jsfx) | Stereo Meter | 12 Stereo | — | — |
| [Cookie Scoop](sprinkle.jsfx) | Random / hold | — | — | 17 Cookie Scoop · Input (CV/Gate), Clock (CV/Gate) → CV |
| [Madeleine](sprout.jsfx) | Poly synth | — | — | — |
| [Banana Split](strudel.jsfx) | Crossover | 25 Crossover | — | — |
| [Butter](sugar.jsfx) | Oscillator | — | 1 Butter | 1 Butter · Pitch (CV), Contour (CV), FM (CV) → Out (Audio/CV), Raw (CV) |
| [Pinwheel Cookie](swirl.jsfx) | Stereo rotation | 3 Rotate | — | — |
| [Thermometer](syrup.jsfx) | Envelope Follower | — | — | 25 Thermometer · Audio (Audio) → CV |
| [Sandwich Cookie](taffy.jsfx) | Stereo delay | 32 Stereo delay | — | — |
| [Tarte Tatin](tatin.jsfx) | Reverse | 35 Reverse | — | — |
| [Rocky Road](tiramisu.jsfx) | Multisampler | — | — | — |
| [Swiss Roll](toffee.jsfx) | Tape | 24 Tape | — | — |
| [Bonbon Brass](pudding-brass.jsfx) | Lip brass | — | — | — |
| [Bonbon Piano](pudding-piano.jsfx) | Struck string | — | — | — |
| [Bonbon Drum](pudding-drum.jsfx) | Drum head | — | — | — |
| [Bonbon Flute](pudding-flute.jsfx) | Flute | — | — | — |
| [Bonbon Violin](pudding-violin.jsfx) | Bowed string | — | — | — |
| [Bonbon Viola](pudding-viola.jsfx) | Bowed string | — | — | — |
| [Bonbon Bow](pudding-bow.jsfx) | Modal bowed string | — | — | — |
| [Bonbon Cello](pudding-cello.jsfx) | Bowed string | — | — | — |
| [Bonbon Clarinet](pudding-clarinet.jsfx) | Single reed | — | — | — |
| [Bonbon Guitar](pudding-guitar.jsfx) | Plucked string | — | — | — |
| [Bonbon Mallet](pudding-mallet.jsfx) | Modal bars | — | — | — |
| [Baklava](torte.jsfx) | Additive Synth | — | 9 Filo | 20 Filo · Pitch (CV), Even (CV) → Out (Audio/CV), Raw (CV) |
| [Sugar Plum](truffle.jsfx) | FM Synth | — | 8 Sugar | 19 Sugar · Pitch (CV), Depth (CV) → Out (Audio/CV), Raw (CV) |
| [Panna Cotta](turntable.jsfx) | Pan + tremolo | 5 Pan | — | — |
| [Marble Cake](twist.jsfx) | Phaser | 11 Phaser | — | — |
| [Muffin Tin](wafer.jsfx) | Step Sequencer | 変調 | — | 11 Muffin Tin · なし → CV |
| [Pie Divider](millet.jsfx) | Euclidean gate | — | — | 22 Pie Divider · Clock (CV/Gate), Reset (CV/Gate) → CV/Gate |
| [Spatula](molasses.jsfx) | Slew limiter | — | — | 24 Spatula · CV (CV/Gate) → CV |
| [Funnel](scoop.jsfx) | CV switch | — | — | 27 Funnel · A (CV/Gate), B (CV/Gate), Select (CV/Gate) → CV/Gate |
| [Sieve](sieve.jsfx) | Gate logic | — | — | 23 Sieve · A (CV/Gate), B (CV/Gate) → CV/Gate |
| [Kitchen Timer](whisk.jsfx) | Clock | — | — | 15 Kitchen Timer · なし → CV/Gate |
| [Piping Bag](yeast.jsfx) | MIDI ADSR | — | — | 2 Piping Bag · Gate (CV/Gate) → CV |
