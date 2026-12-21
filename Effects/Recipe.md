# Recipe ｜ モジュール対応表

単体 JSFX と各ホストの対応一覧。数字はホストごとの保存 ID。共通ラックは Assort と Charlotte で使える。
Charlotte 発音部は対応する行の種類を示す。Oscillator と Flour は単体版と設定範囲が異なる。固定端子の Bowl、MIDI、Plate は表から除く。

単体の Puff、Churro、Tart に対応する素材名は Flour、Cinnamon、Oat。Truffle、Torte、Granita はそれぞれ Cacao、Almond、Ice の設定を細かく編集できる独立音源。[素材と楽器の対応](Names.md#音源の命名)も参照。

登録方法は [Recipe への登録](README.md#recipe-への登録) を参照。ホストの対応を変えたらこの表も更新する。

| 単体版 | 役割 | 共通ラック | Charlotte 発音部 | Patisserie 素材名と入力 → 出力 |
| --- | --- | --- | --- | --- |
| [Assort](assort.jsfx) | Stereo FX rack | — | — | — |
| [Batter](batter.jsfx) | Mixer | — | — | — |
| [Biscuit](biscuit.jsfx) | Drum machine | — | — | — |
| [Donut](bonbon.jsfx) | Ring modulation | 4 Ring | — | — |
| [Brioche](brioche.jsfx) | Amp | 45 Amp | — | — |
| [Brittle](brittle.jsfx) | Transient | 29 Transient | — | — |
| [Caramel](caramel.jsfx) | Drive | 15 Drive | — | — |
| [Blancmange](cassata.jsfx) | Wow + Flutter | 23 Wow + Flutter | — | — |
| [Chantilly](chantilly.jsfx) | Vocoder | 46 Vocoder | — | — |
| [Charlotte](charlotte.jsfx) | Rack synth | — | — | — |
| [Chime](chime.jsfx) | Resonator | 42 Resonator | — | — |
| [Churro](cinnamon.jsfx) | Wavetable | — | 5 Cinnamon | 8 Cinnamon · Pitch (CV), Position (CV) → Audio/CV |
| [Clarify](clarify.jsfx) | Noise reduction | 50 Noise reduction | — | — |
| [Confetti](confetti.jsfx) | Live grains | 41 Live grains | — | — |
| [Coulis](coulis.jsfx) | Single-band EQ | 7 EQ | 4 Coulis | — |
| [Crown](crown.jsfx) | Peak Limiter | 17 Limiter | — | — |
| [Crumb](crumb.jsfx) | Bitcrusher | 9 Crusher | — | — |
| [Cutter](cutter.jsfx) | Comparator | — | — | 16 Cutter · Signal (CV/Gate), Ref (CV/Gate) → CV/Gate |
| [Decaf](decaf.jsfx) | Hum removal | 49 Hum removal | — | — |
| [Domino](domino.jsfx) | M/S matrix | 30 M/S matrix | — | — |
| [Eclair](eclair.jsfx) | Formant | 43 Formant | — | — |
| [Fizz](fizz.jsfx) | Freq shift | 37 Freq shift | — | — |
| [Flake](flake.jsfx) | Split | — | — | — |
| [Flan](flan.jsfx) | Flanger | 19 Flanger | — | — |
| [Puff](flour.jsfx) | Noise layer | — | 2 Flour | 7 Flour · なし → Audio/CV |
| [Fold](fold.jsfx) | Crossfade | — | — | 13 Fold · Audio A (Audio), Audio B (Audio), Blend (CV) → Audio |
| [Fondant](fondant.jsfx) | Mono bass | 31 Mono bass | — | — |
| [Ganache](ganache.jsfx) | Convolution | 47 Convolution | — | — |
| [Gelato](gelato.jsfx) | Freeze | 40 Freeze | — | — |
| [Glaze](glaze.jsfx) | Macro source | — | — | — |
| [Granita](granita.jsfx) | Grain sampler | — | 10 Ice | 21 Ice · Pitch (CV), Position (CV) → Audio/CV |
| [Honeycomb](honeycomb.jsfx) | Comb | 21 Comb | — | — |
| [Icing](icing.jsfx) | Draw LFO | 変調 | — | 12 Icing · なし → CV |
| [Jelly](jelly.jsfx) | Vibrato | 20 Vibrato | — | — |
| [Macaron](macaron.jsfx) | Pitch shift | 36 Pitch shift | — | — |
| [Madeleine](madeleine.jsfx) | ms delay | 33 ms delay | — | — |
| [Scale](meringue.jsfx) | LUFS + true peak | — | — | — |
| [Milk](milk.jsfx) | LFO source | — | — | — |
| [Millefeuille](millefeuille.jsfx) | Multi tap | 34 Multi tap | — | — |
| [Cassata](mint.jsfx) | Stereo synth | — | — | — |
| [Mousse](mousse.jsfx) | Reverb | 14 Reverb | — | — |
| [Nougat](nougat.jsfx) | Two-band comp | 26 Two-band comp | — | — |
| [Opera](opera.jsfx) | Harmony | 38 Harmony | — | — |
| [Palmier](palmier.jsfx) | Wavefolder | 22 Wavefolder | 6 Palmier | — |
| [Loupe](parfait.jsfx) | Spectrum | — | — | — |
| [Patisserie](patisserie.jsfx) | Modular synth | — | — | — |
| [Tapioca](pearl.jsfx) | Quantizer | — | — | 14 Tapioca · CV (CV) → CV |
| [Peel](peel.jsfx) | MIDI MSEG | — | — | — |
| [Pinch](pinch.jsfx) | Gain | 6 Trim | — | — |
| [Popcorn](popcorn.jsfx) | Sync delay | 13 Sync delay | — | — |
| [Bonbon](pralinette.jsfx) | Repeat | 39 Repeat | — | — |
| [Press](press.jsfx) | Compressor | 10 Compressor | — | — |
| [Quince](quince.jsfx) | Dynamic EQ | 27 Dynamic EQ | — | — |
| [Ratio](ratio.jsfx) | Mod math | 変調 | — | 10 Ratio · Input A (CV), Input B (CV) → CV |
| [Ripple](ripple.jsfx) | Chorus | 2 Chorus | — | — |
| [Roulade](roulade.jsfx) | Rotary | 44 Rotary | — | — |
| [Salt](salt.jsfx) | VCA | 8 VCA | — | 3 Salt · Audio (Audio), Control (CV/Gate) → Audio |
| [Shard](shard.jsfx) | Clipper | 18 Clipper | — | — |
| [Shell](shell.jsfx) | Gate / Expander | 16 Gate | — | — |
| [Sherbet](sherbet.jsfx) | De-esser | 28 De-esser | — | — |
| [Sift](sift.jsfx) | Stereo filter | 1 Filter | 3 Sift | 9 Sift · Audio (Audio), Cutoff (CV) → Audio |
| [Skim](skim.jsfx) | DC cut | 48 DC cut | — | — |
| [Tart](slice.jsfx) | SAMPLER | — | 7 Oat | 18 Oat · Trigger (CV/Gate), Speed (CV), Pitch (CV), Start (CV), Position (CV) → Audio/CV |
| [Spatula](spatula.jsfx) | Stereo + meter | 12 Stereo | — | — |
| [Sprinkle](sprinkle.jsfx) | Random / hold | — | — | 17 Sprinkle · Input (CV/Gate), Clock (CV/Gate) → CV |
| [Scone](sprout.jsfx) | Poly synth | — | — | — |
| [Strudel](strudel.jsfx) | Crossover | 25 Crossover | — | — |
| [Sugar](sugar.jsfx) | Oscillator | — | 1 Oscillator | 1 Sugar · Pitch (CV), Contour (CV) → Audio/CV |
| [Swirl](swirl.jsfx) | Stereo rotation | 3 Rotate | — | — |
| [Syrup](syrup.jsfx) | Follower | — | — | — |
| [Taffy](taffy.jsfx) | Stereo delay | 32 Stereo delay | — | — |
| [Tatin](tatin.jsfx) | Reverse | 35 Reverse | — | — |
| [Tiramisu](tiramisu.jsfx) | Multisampler | — | — | — |
| [Toffee](toffee.jsfx) | Tape | 24 Tape | — | — |
| [Pudding Brass](cornet.jsfx) | Lip brass | — | — | — |
| [Pudding Piano](financier.jsfx) | Struck string | — | — | — |
| [Pudding Drum](savarin.jsfx) | Drum head | — | — | — |
| [Pudding Flute](souffle.jsfx) | Flute | — | — | — |
| [Pudding Violin](violin.jsfx) | Bowed string | — | — | — |
| [Pudding Viola](croissant.jsfx) | Bowed string | — | — | — |
| [Pudding Cello](cello.jsfx) | Bowed string | — | — | — |
| [Pudding Clarinet](choux.jsfx) | Single reed | — | — | — |
| [Pudding Guitar](linguette.jsfx) | Plucked string | — | — | — |
| [Pudding Mallet](canele.jsfx) | Modal bars | — | — | — |
| [Torte](torte.jsfx) | Additive synth | — | 9 Almond | 20 Almond · Pitch (CV), Even (CV) → Audio/CV |
| [Truffle](truffle.jsfx) | FM synth | — | 8 Cacao | 19 Cacao · Pitch (CV), Depth (CV) → Audio/CV |
| [Turntable](turntable.jsfx) | Pan + tremolo | 5 Pan | — | — |
| [Twist](twist.jsfx) | Phaser | 11 Phaser | — | — |
| [Sesame](wafer.jsfx) | Step | 変調 | — | 11 Sesame · なし → CV |
| [Poppy](whisk.jsfx) | Clock | — | — | 15 Poppy · なし → CV/Gate |
| [Yeast](yeast.jsfx) | MIDI ADSR | — | — | 2 Yeast · Gate (CV/Gate) → CV |
