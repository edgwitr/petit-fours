# Recipe ｜ モジュール対応表

単体 JSFX と各ホストの対応一覧。数字はホストごとの保存 ID。共通ラックは Glacerie で使える。
Confiserie 発音部は対応する行の種類を示す。Butter と Coconut は単体版と設定範囲が異なる。固定端子の Bowl、MIDI、Plate は表から除く。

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

| 単体版 | 役割 | 共通ラック | Confiserie 発音部 | Patisserie 素材名と入力 → 出力 |
| --- | --- | --- | --- | --- |
| [Glacerie](glacerie.jsfx) | Stereo FX rack | — | — | — |
| [Hand Mixer](hand-mixer.jsfx) | Mixer / Crossfade | — | — | 13 Hand Mixer · Audio A (Audio), Audio B (Audio), Blend (CV) → Audio |
| [Macaron](macaron.jsfx) | Drum machine | — | — | — |
| [Doughnut](doughnut.jsfx) | Ring modulation | 4 Ring | — | — |
| [Lava Cake](lava-cake.jsfx) | Amp Simulator | 45 Amp | — | — |
| [Gingersnap](gingersnap.jsfx) | Transient Shaper | 29 Transient | — | — |
| [Creme Brulee](creme-brulee.jsfx) | Drive | 15 Drive | — | — |
| [Flan](flan.jsfx) | Wow + Flutter | 23 Wow + Flutter | — | — |
| [Conversation Tart](conversation-tart.jsfx) | Vocoder | 46 Vocoder | — | — |
| [Confiserie](confiserie.jsfx) | Rack Synth | — | — | — |
| [Canele](canele.jsfx) | Resonator | 42 Resonator | — | — |
| [Cream Horn](cream-horn.jsfx) | Wavetable Synth | — | 5 Cream | 8 Cream · Pitch (CV), Position (CV), FM (CV) → Out (Audio/CV), Raw (CV) |
| [Blancmange](blancmange.jsfx) | Noise reduction | 50 Noise reduction | — | — |
| [Granita](granita.jsfx) | Live Granulator | 41 Live grains | — | — |
| [Financier](financier.jsfx) | Single-band EQ | 7 EQ | 4 Financier | — |
| [Fondant](fondant.jsfx) | Peak Limiter | 17 Limiter | — | — |
| [Peanut Brittle](peanut-brittle.jsfx) | Bitcrusher | 9 Crusher | — | — |
| [Measuring Spoon](measuring-spoon.jsfx) | Comparator | — | — | 16 Measuring Spoon · Signal (CV/Gate), Ref (CV/Gate) → CV/Gate |
| [Hummingbird Cake](hummingbird-cake.jsfx) | Hum removal | 49 Hum removal | — | — |
| [Battenberg](battenberg.jsfx) | M/S matrix | 30 M/S matrix | — | — |
| [Langue de Chat](langue-de-chat.jsfx) | Formant Filter | 43 Formant | — | — |
| [Lemon Drop](lemon-drop.jsfx) | Frequency Shifter | 37 Freq shift | — | — |
| [Egg Separator](egg-separator.jsfx) | Splitter | — | — | — |
| [Ribbon Candy](ribbon-candy.jsfx) | Flanger | 19 Flanger | — | — |
| [Lamington](lamington.jsfx) | Noise layer | — | 2 Coconut | 7 Coconut · なし → Out (Audio/CV), Raw (CV) |
| [Mud Pie](mud-pie.jsfx) | Mono bass | 31 Mono bass | — | — |
| [Madeleine](madeleine.jsfx) | Convolution Reverb / IR | 47 Convolution | — | — |
| [Sorbet](sorbet.jsfx) | Freeze | 40 Freeze | — | — |
| [Rolling Pin](rolling-pin.jsfx) | Macro source | — | — | — |
| [Rice Pudding](rice-pudding.jsfx) | Granular Sampler | — | 10 Rice | 21 Rice · Pitch (CV), Position (CV) → Out (Audio/CV), Raw (CV) |
| [Honeycomb Toffee](honeycomb-toffee.jsfx) | Comb Filter | 21 Comb | — | — |
| [Pastry Brush](pastry-brush.jsfx) | Draw LFO | 変調 | — | 12 Pastry Brush · なし → CV |
| [Jelly](jelly.jsfx) | Vibrato | 20 Vibrato | — | — |
| [Floating Island](floating-island.jsfx) | Pitch shift | 36 Pitch shift | — | — |
| [Millefeuille](millefeuille.jsfx) | Delay | 33 ms delay | — | — |
| [Churro](churro.jsfx) | Waveshaper | 55 Shaper | — | — |
| [Whisk](whisk.jsfx) | LFO source | — | — | — |
| [Croquembouche](croquembouche.jsfx) | Multi-Tap Delay | 34 Multi tap | — | — |
| [Palmier](palmier.jsfx) | Stereo synth | — | — | — |
| [Angel Cake](angel-cake.jsfx) | Reverb | 14 Reverb | — | — |
| [Taffy](taffy.jsfx) | Tape Stop | 54 Tape Stop | — | — |
| [Marshmallow](marshmallow.jsfx) | Up-Down Compressor | 52 Up-down comp | — | — |
| [Nanaimo Bar](nanaimo-bar.jsfx) | OTT-style 3-Band Compressor | 53 OTT comp | — | — |
| [Whoopie Pie](whoopie-pie.jsfx) | Two-Band Compressor | 26 Two-band comp | — | — |
| [Neapolitan](neapolitan.jsfx) | Harmonizer | 38 Harmony | — | — |
| [Crepe Suzette](crepe-suzette.jsfx) | Wavefolder | 22 Wavefolder | 6 Crepe Suzette | — |
| [Rainbow Cake](rainbow-cake.jsfx) | Spectrum Analyzer | — | — | — |
| [Patisserie](patisserie.jsfx) | Modular synth | — | — | — |
| [Cookie Cutter](cookie-cutter.jsfx) | Pitch Quantizer | — | — | 14 Cookie Cutter · CV (CV) → CV |
| [Decorating Pen](decorating-pen.jsfx) | MIDI MSEG | — | — | 26 Decorating Pen · Trigger (CV/Gate) → CV |
| [Pound Cake](pound-cake.jsfx) | Gain | 6 Trim | — | — |
| [Checkerboard Cookie](checkerboard-cookie.jsfx) | Sync delay | 13 Sync delay | — | — |
| [Baumkuchen](baumkuchen.jsfx) | Repeater | 39 Repeat | — | — |
| [Fudge](fudge.jsfx) | Compressor | 10 Compressor | — | — |
| [Souffle](souffle.jsfx) | Dynamic EQ | 27 Dynamic EQ | — | — |
| [Kitchen Scale](kitchen-scale.jsfx) | Mod math | 変調 | — | 10 Kitchen Scale · Input A (CV/Gate), Input B (CV/Gate) → CV |
| [Cotton Candy](cotton-candy.jsfx) | Phase dispersion | 51 Phase dispersion | — | — |
| [Trifle](trifle.jsfx) | Chorus | 2 Chorus | — | — |
| [Cinnamon Roll](cinnamon-roll.jsfx) | Rotary | 44 Rotary | — | — |
| [Cream Puff](cream-puff.jsfx) | VCA | 8 VCA | — | 3 Cream Puff · Audio (Audio), Control (CV/Gate) → Audio |
| [Brownie](brownie.jsfx) | Clipper | 18 Clipper | — | — |
| [Fortune Cookie](fortune-cookie.jsfx) | Gate / Expander | 16 Gate | — | — |
| [Mousse](mousse.jsfx) | De-esser | 28 De-esser | — | — |
| [Custard](custard.jsfx) | Stereo filter | 1 Filter | 3 Custard | 9 Custard · Audio (Audio/CV), Cutoff (CV) → Audio/CV |
| [Shortbread](shortbread.jsfx) | DC cut | 48 DC cut | — | — |
| [Truffle](truffle.jsfx) | Sampler | — | 7 Chocolate | 18 Chocolate · Trigger (CV/Gate), FM (CV), Pitch (CV), Start (CV), Position (CV) → Out (Audio/CV), Raw (CV) |
| [Lunettes](lunettes.jsfx) | Stereo Meter | 12 Stereo | — | — |
| [Sugar Shaker](sugar-shaker.jsfx) | Random / hold | — | — | 17 Sugar Shaker · Input (CV/Gate), Clock (CV/Gate) → CV |
| [Shortcake](shortcake.jsfx) | Poly synth | — | — | — |
| [Banana Split](banana-split.jsfx) | Crossover | 25 Crossover | — | — |
| [Butter](butter.jsfx) | Oscillator | — | 1 Butter | 1 Butter · Pitch (CV), Contour (CV), FM (CV) → Out (Audio/CV), Raw (CV) |
| [Pinwheel Cookie](pinwheel-cookie.jsfx) | Stereo rotation | 3 Rotate | — | — |
| [Thermometer](thermometer.jsfx) | Envelope Follower | — | — | 25 Thermometer · Audio (Audio) → CV |
| [Sandwich Cookie](sandwich-cookie.jsfx) | Stereo delay | 32 Stereo delay | — | — |
| [Tarte Tatin](tarte-tatin.jsfx) | Reverse | 35 Reverse | — | — |
| [Rocky Road](rocky-road.jsfx) | Multisampler | — | — | — |
| [Swiss Roll](swiss-roll.jsfx) | Tape | 24 Tape | — | — |
| [Bonbon Brass](bonbon-brass.jsfx) | Lip brass | — | — | — |
| [Bonbon Piano](bonbon-piano.jsfx) | Struck string | — | — | — |
| [Bonbon Harpsichord](bonbon-harpsichord.jsfx) | Plucked keyboard | — | — | — |
| [Bonbon Harp](bonbon-harp.jsfx) | Concert harp | — | — | — |
| [Bonbon Strings](bonbon-strings.jsfx) | Bowed string section | — | — | — |
| [Bonbon Drum](bonbon-drum.jsfx) | Drum head | — | — | — |
| [Bonbon Kick](bonbon-kick.jsfx) | Bass drum | — | — | — |
| [Bonbon Snare](bonbon-snare.jsfx) | Snare drum | — | — | — |
| [Bonbon Hat](bonbon-hat.jsfx) | Hi-hat | — | — | — |
| [Bonbon Cymbal](bonbon-cymbal.jsfx) | Cymbal | — | — | — |
| [Bonbon Flute](bonbon-flute.jsfx) | Flute | — | — | — |
| [Bonbon Violin](bonbon-violin.jsfx) | Bowed string | — | — | — |
| [Bonbon Viola](bonbon-viola.jsfx) | Bowed string | — | — | — |
| [Bonbon Bow](bonbon-bow.jsfx) | Modal bowed string | — | — | — |
| [Bonbon Cello](bonbon-cello.jsfx) | Bowed string | — | — | — |
| [Bonbon Contrabass](bonbon-contrabass.jsfx) | Bowed string | — | — | — |
| [Bonbon Clarinet](bonbon-clarinet.jsfx) | Single reed | — | — | — |
| [Bonbon Saxophone](bonbon-saxophone.jsfx) | Conical reed | — | — | — |
| [Bonbon Guitar](bonbon-guitar.jsfx) | Plucked string | — | — | — |
| [Bonbon Electric](bonbon-electric.jsfx) | Electric guitar | — | — | — |
| [Bonbon Bass](bonbon-bass.jsfx) | Electric bass | — | — | — |
| [Bonbon Mallet](bonbon-mallet.jsfx) | Modal bars | — | — | — |
| [Baklava](baklava.jsfx) | Additive Synth | — | 9 Filo | 20 Filo · Pitch (CV), Even (CV) → Out (Audio/CV), Raw (CV) |
| [Sugar Plum](sugar-plum.jsfx) | FM Synth | — | 8 Sugar | 19 Sugar · Pitch (CV), Depth (CV) → Out (Audio/CV), Raw (CV) |
| [Panna Cotta](panna-cotta.jsfx) | Pan + tremolo | 5 Pan | — | — |
| [Marble Cake](marble-cake.jsfx) | Phaser | 11 Phaser | — | — |
| [Muffin Tin](muffin-tin.jsfx) | Step Sequencer | 変調 | — | 11 Muffin Tin · なし → CV |
| [Pie Divider](pie-divider.jsfx) | Euclidean gate | — | — | 22 Pie Divider · Clock (CV/Gate), Reset (CV/Gate) → CV/Gate |
| [Spatula](spatula.jsfx) | Slew limiter | — | — | 24 Spatula · CV (CV/Gate) → CV |
| [Funnel](funnel.jsfx) | CV switch | — | — | 27 Funnel · A (CV/Gate), B (CV/Gate), Select (CV/Gate) → CV/Gate |
| [Sieve](sieve.jsfx) | Gate logic | — | — | 23 Sieve · A (CV/Gate), B (CV/Gate) → CV/Gate |
| [Kitchen Timer](kitchen-timer.jsfx) | Clock | — | — | 15 Kitchen Timer · なし → CV/Gate |
| [Piping Bag](piping-bag.jsfx) | MIDI ADSR | — | — | 2 Piping Bag · Gate (CV/Gate) → CV |
