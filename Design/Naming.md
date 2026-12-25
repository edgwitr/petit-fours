# Petit Fours の命名選考

## 確定した発音素材と楽器（2026-12-25）

完成した楽器と、そのお菓子に使う材料を組にして選ぶ。以下の素材名と楽器名は他の用途に割り当てない。Patisserie、Assort、Waffle は固定。表の左から右に、同じ順で対応する。

| 発音方式 | 現行素材 | 現行楽器 | 採用素材 | 採用楽器 |
| --- | --- | --- | --- | --- |
| 基本波形（ポリ、ステレオ） | Sugar | Scone、Cassata | Flour | Madeleine、Palmier |
| ノイズ | Flour | Puff | Oats | Crumble |
| ウェーブテーブル | Cinnamon | Churro | Cocoa | Marble Cake |
| サンプル再生（単一、マルチ） | Oat | Tart、Tiramisu | Cream | Cream Puff、Millefeuille |
| 4 オペレーター FM | Cacao | Truffle | Butter | Pound Cake |
| 16 倍音の加算 | Almond | Torte | Almond | Florentine |
| グラニュラー | Ice | Granita | Syrup | Granita |

製品への反映は全体の選考後に行う。[現行名](../Effects/Names.md) のうち Flour はノイズから基本波形へ移す。Madeleine（Delay）、Palmier（Wavefolder）、Millefeuille（Multi-Tap Delay）、Syrup（Envelope Follower）は移動元の改名も必要。Butter と Batter の紛らわしさも Mixer の選考時に確認する。

## 変調・演算 16 種の候補（未確定）

現行名と過去案を伏せ、確定済みの名前を除いて 3 人が独立に提案した。変調源は粒の並びや時間変化が伝わる食材、演算と制御は操作を連想できる製菓道具も候補に含めた。

| 機能 | 現行 | A | B | C |
| --- | --- | --- | --- | --- |
| Macro | Glaze | Spice | Spices | Dragee |
| LFO | Milk | Jelly | Taffy | Candy Cane |
| MIDI ADSR | Yeast | Meringue | Meringue | Gelatin |
| Random / Hold | Sprinkle | Sprinkles | Sprinkles | Sprinkles |
| Step Sequencer | Sesame | Pearls | Chocolate | Choc Bar |
| Draw LFO | Icing | Icing | Icing | Icing |
| Mod Math | Ratio | Mixer | Mixer | Mixer |
| Pitch Quantizer | Tapioca | Sieve | Comb | Comb |
| Clock | Poppy | Drops | Pearls | Sugar Cube |
| Euclidean Gate | Millet | Divider | Sesame | Pie Marker |
| Gate Logic | Sieve | Stencil | Stencil | Cutters |
| Slew Limiter | Molasses | Honey | Honey | Spatula |
| CV Switch | Scoop | Coupler | Tongs | Divider |
| Comparator | Cutter | Scale | Sieve | Scale |
| Envelope Follower | Syrup | Sponge | Probe | Glaze |
| MIDI MSEG | Peel | Caramel | Caramel | Caramel |

Mixer は音声ミキサー、Comb は Comb Filter、Scale は音階と混同しやすい。Jelly、Taffy、Meringue、Spatula、Caramel は現行 FX と重なるため、採用時にはそれぞれの移動先も決める。

## 参考記録　旧候補 84 件

**未採用の比較案。** 2026-12-25。現行の [Recipe](../Effects/Recipe.md) から機能名だけを取り出して順序を混ぜ、会話履歴やソースを渡さず別のエージェントに命名を依頼した。候補の重複を避け、商標や一般語に寄った案は再提案を依頼。理由は短く編集した。番号はこの表専用。

99 製品のうち、Patisserie・Charlotte・Assort、Pudding 11 音源、統合した Batter の 15 件は対象外。ラック内の素材名と製品名は別に扱う。FX ブラウザでの機能名は引き続き先頭に置く。

- **現行名と一致 6 件**。名前の由来を知らなくても同じ連想になった。
- **別製品の現行名 25 件**。「現 12」は現在 12 番で使用中。移動元も合わせて決める必要がある。
- **現行製品にない名前 53 件**。「ファイル 16」は 16 番のファイル名と衝突する。現行名のリンクから実際のファイルを確認できる。

### 先に検討したい案

機能との対応が明快で、現行製品名と重ならないものは 18 Pinwheel、23 Biscotti、58 Marshmallow、65 Speculoos、79 Croissant。43 Petitfour はシリーズ名と、52 Butter は Batter と近く、現行名の維持も検討したい。03・68・14 は Churro と Millefeuille が順に移るため一緒に比較する。

### 全候補

| 番号 | 機能 | 現行名 | 候補 | 連想 | 注意点 |
| --- | --- | --- | --- | --- | --- |
| 01 | Delay | [Madeleine](../Effects/madeleine.jsfx) | **Madeleine** | ひと口の記憶が後からよみがえる | 一致 |
| 02 | Resonator | [Chime](../Effects/chime.jsfx) | **Canele** | 硬い殻の内側に響く空洞がある | — |
| 03 | Oscillator | [Sugar](../Effects/sugar.jsfx) | **Churro** | 規則的な波形の断面が続く | 現 68 |
| 04 | Wow + Flutter | [Blancmange](../Effects/cassata.jsfx) | **Jelly** | 大きな揺れと小刻みな震えが重なる | 現 12 |
| 05 | Comparator | [Cutter](../Effects/cutter.jsfx) | **Halfmoon** | 白と黒の糖衣が境界で分かれる | — |
| 06 | Poly synth | [Scone](../Effects/sprout.jsfx) | **Baklava** | 幾層もの生地が一緒に鳴る | — |
| 07 | LFO source | [Milk](../Effects/milk.jsfx) | **Molasses** | 糖蜜がゆっくりと波打つ | 現 73 |
| 08 | Clock | [Poppy](../Effects/whisk.jsfx) | **Sago** | 均一な粒が拍のように並ぶ | — |
| 09 | Reverse | [Tatin](../Effects/tatin.jsfx) | **Tatin** | 焼き上がりを裏返して仕上げる | 一致 |
| 10 | Phase dispersion | [Ribbon](../Effects/ribbon.jsfx) | **Vermicelli** | 細いチョコの糸がばらばらに広がる | — |
| 11 | Drive | [Caramel](../Effects/caramel.jsfx) | **Caramel** | 熱を加えるほど香ばしく色づく | 一致 |
| 12 | Vibrato | [Jelly](../Effects/jelly.jsfx) | **Flan** | なめらかな表面が細かく震える | 現 53 |
| 13 | OTT-style 3-Band Compressor | [Trifle](../Effects/trifle.jsfx) | **Napoleon** | 三層の生地とクリームを押し固める | — |
| 14 | Multi-Tap Delay | [Millefeuille](../Effects/millefeuille.jsfx) | **Profiterole** | 小さなシューがいくつも連なる | — |
| 15 | DC cut | [Skim](../Effects/skim.jsfx) | **Lemon** | 酸味で後に残る重さを切る | — |
| 16 | Step Sequencer | [Sesame](../Effects/wafer.jsfx) | **Chocolate** | 板の区画を順番にたどる | — |
| 17 | Drum machine | [Biscuit](../Effects/biscuit.jsfx) | **Popcorn** | 粒ごとに違う打音が弾ける | 現 51 |
| 18 | Stereo rotation | [Swirl](../Effects/swirl.jsfx) | **Pinwheel** | 渦巻き模様が左右を巡る | — |
| 19 | Dynamic EQ | [Quince](../Effects/quince.jsfx) | **Pectin** | 酸や糖の量に応じて固さが変わる | — |
| 20 | Tape | [Toffee](../Effects/toffee.jsfx) | **Licorice** | 黒く長い帯を巻き取れる | — |
| 21 | Rotary | [Roulade](../Effects/roulade.jsfx) | **Baumkuchen** | 回転させながら層を焼き重ねる | — |
| 22 | Noise reduction | [Clarify](../Effects/clarify.jsfx) | **Fondant** | ざらつきを覆って表面を整える | 現 46 |
| 23 | Repeater | [Bonbon](../Effects/pralinette.jsfx) | **Biscotti** | 二度焼いて同じ工程を繰り返す | — |
| 24 | MIDI MSEG | [Peel](../Effects/peel.jsfx) | **Icing** | 線を引いて自由な輪郭を描ける | 現 49 |
| 25 | Transient Shaper | [Brittle](../Effects/brittle.jsfx) | **Praline** | 硬い殻と柔らかな余韻を作り分ける | — |
| 26 | Stereo filter | [Sift](../Effects/sift.jsfx) | **Palmier** | 左右対称の二つの渦が開く | 現 79 |
| 27 | Chorus | [Ripple](../Effects/ripple.jsfx) | **Trifle** | 異なる層が混ざり合って厚みを作る | 現 13 |
| 28 | Envelope Follower | [Syrup](../Effects/syrup.jsfx) | **Glaze** | 素材の起伏に沿って薄くかかる | 現 67 |
| 29 | De-esser | [Sherbet](../Effects/sherbet.jsfx) | **Cream** | 鋭い刺激をまろやかに包む | — |
| 30 | Two-Band Compressor | [Nougat](../Effects/nougat.jsfx) | **Macaron** | 二枚の生地が中身を挟み込む | 現 42 |
| 31 | Pan + tremolo | [Turntable](../Effects/turntable.jsfx) | **Candycane** | 縞模様が左右に移りながら明滅する | — |
| 32 | M/S matrix | [Domino](../Effects/domino.jsfx) | **Battenberg** | 二色の生地を組み替えて格子を作る | — |
| 33 | Sampler | [Tart](../Effects/slice.jsfx) | **Bonbon** | ひと口分の音を包み込む | 現 23、ファイル 74 |
| 34 | Noise layer | [Puff](../Effects/flour.jsfx) | **Streusel** | 細かなそぼろを上から重ねる | — |
| 35 | Clipper | [Shard](../Effects/shard.jsfx) | **Brownie** | 平らな天面で角張った形に切り揃える | — |
| 36 | Vocoder | [Chantilly](../Effects/chantilly.jsfx) | **Marzipan** | 素材を別のものの形に似せて成形する | 現 66 |
| 37 | Stereo Meter | [Spatula](../Effects/spatula.jsfx) | **Ladyfingers** | 棒状の二本を並べて高さを比べる | — |
| 38 | Amp Simulator | [Brioche](../Effects/brioche.jsfx) | **Espresso** | 小さな一杯に力強い色と香りを凝縮する | — |
| 39 | MIDI ADSR | [Yeast](../Effects/yeast.jsfx) | **Meringue** | 絞り出した角から裾まで輪郭が続く | 現 58 |
| 40 | Tape Stop | [Mochi](../Effects/mochi.jsfx) | **Taffy** | 引き伸ばすにつれて動きが鈍る | 現 82 |
| 41 | Reverb | [Mousse](../Effects/mousse.jsfx) | **Mousse** | 空気をたっぷり含んで広がる | 一致 |
| 42 | Pitch shift | [Macaron](../Effects/macaron.jsfx) | **Souffle** | ふくらんで上がり冷めると下がる | — |
| 43 | Multisampler | [Tiramisu](../Effects/tiramisu.jsfx) | **Petitfour** | 多彩な小菓子をひと皿から選べる | シリーズ名に近い |
| 44 | Gate / Expander | [Shell](../Effects/shell.jsfx) | **Choux** | 蒸気の力で大きく開いて膨らむ | — |
| 45 | Peak Limiter | [Crown](../Effects/crown.jsfx) | **Ganache** | 上から覆って突出した部分を抑える | 現 65 |
| 46 | Mono bass | [Fondant](../Effects/fondant.jsfx) | **Fudge** | 低く密度の高いひとかたまり | — |
| 47 | Spectrum Analyzer | [Loupe](../Effects/parfait.jsfx) | **Spumoni** | 異なる色と味が帯状に並ぶ | — |
| 48 | CV switch | [Scoop](../Effects/scoop.jsfx) | **Turnover** | 折り返しで中身の向きが切り替わる | — |
| 49 | Draw LFO | [Icing](../Effects/icing.jsfx) | **Syrup** | 自由な曲線を垂らして描ける | 現 28 |
| 50 | Euclidean gate | [Millet](../Effects/millet.jsfx) | **Rosette** | 花弁が円周上に等間隔で並ぶ | — |
| 51 | Sync delay | [Popcorn](../Effects/popcorn.jsfx) | **Wafer** | 規則的な格子に反復が揃う | ファイル 16 |
| 52 | VCA | [Salt](../Effects/salt.jsfx) | **Butter** | 加える量で全体の厚みを調節する | Batter と紛らわしい |
| 53 | Flanger | [Flan](../Effects/flan.jsfx) | **Strudel** | 薄い生地を巻いてずらしながら重ねる | 現 69 |
| 54 | Comb Filter | [Honeycomb](../Effects/honeycomb.jsfx) | **Honeycomb** | 規則的な空洞が連続する | 一致 |
| 55 | Mod math | [Ratio](../Effects/ratio.jsfx) | **Nougat** | 異なる材料をひとつに練り合わせる | 現 30 |
| 56 | Phaser | [Twist](../Effects/twist.jsfx) | **Zebracake** | 交互に広がる縞が波の干渉を思わせる | — |
| 57 | FM Synth | [Truffle](../Effects/truffle.jsfx) | **Sherbet** | 酸味と発泡感が複雑な刺激を生む | 現 29 |
| 58 | Up-Down Compressor | [Meringue](../Effects/meringue.jsfx) | **Marshmallow** | 押すと縮み離すと膨らむ | — |
| 59 | Granular Sampler | [Granita](../Effects/granita.jsfx) | **Semolina** | 小さな粒を集めて生地を作る | — |
| 60 | Formant Filter | [Eclair](../Effects/eclair.jsfx) | **Gummy** | 口の形で響きが変わる弾力を持つ | — |
| 61 | Pitch Quantizer | [Tapioca](../Effects/pearl.jsfx) | **Rockcandy** | 結晶が決まった格子に揃う | — |
| 62 | Additive Synth | [Torte](../Effects/torte.jsfx) | **Layercake** | 一層ずつ足して全体を組み立てる | — |
| 63 | Splitter | [Flake](../Effects/flake.jsfx) | **Orange** | 一つの実が独立した房に分かれる | — |
| 64 | Live Granulator | [Confetti](../Effects/confetti.jsfx) | **Granita** | 凍りかけの液体を次々と細粒にする | 現 59 |
| 65 | Convolution Reverb / IR | [Ganache](../Effects/ganache.jsfx) | **Speculoos** | 型に刻まれた細部まで生地に写し取る | — |
| 66 | Waveshaper | [Marzipan](../Effects/marzipan.jsfx) | **Cookie** | 型によって輪郭を作り変える | — |
| 67 | Macro source | [Glaze](../Effects/glaze.jsfx) | **Vanilla** | 少量で全体の印象を一度に変える | — |
| 68 | Wavetable Synth | [Churro](../Effects/cinnamon.jsfx) | **Millefeuille** | 重なる薄い層を順にたどる | 現 14 |
| 69 | Crossover | [Strudel](../Effects/strudel.jsfx) | **Linzertorte** | 生地の帯を交差させて格子を作る | — |
| 70 | Random / hold | [Sprinkle](../Effects/sprinkle.jsfx) | **Jawbreaker** | 次の色が現れるまで同じ層が続く | — |
| 71 | Single-band EQ | [Coulis](../Effects/coulis.jsfx) | **Cherry** | 一点だけを際立たせる | — |
| 72 | Compressor | [Press](../Effects/press.jsfx) | **Shortbread** | 生地をぎゅっと押し詰めて焼く | — |
| 73 | Slew limiter | [Molasses](../Effects/molasses.jsfx) | **Custard** | 急な動きを粘りでなめらかにする | — |
| 74 | Ring modulation | [Donut](../Effects/bonbon.jsfx) | **Donut** | 輪の形がリング変調を表す | 一致 |
| 75 | Gain | [Pinch](../Effects/pinch.jsfx) | **Sugar** | 量に応じて甘さ全体が増す | 現 03 |
| 76 | Hum removal | [Decaf](../Effects/decaf.jsfx) | **Mint** | 後に残るしつこい風味を消す | ファイル 80、旧音源名 |
| 77 | Harmonizer | [Opera](../Effects/opera.jsfx) | **Neapolitan** | 三つの味が並んで調和する | — |
| 78 | Gate logic | [Sieve](../Effects/sieve.jsfx) | **Pretzel** | 交差する生地が複数の輪を作る | — |
| 79 | Wavefolder | [Palmier](../Effects/palmier.jsfx) | **Croissant** | 生地を繰り返し折り込む | — |
| 80 | Stereo synth | [Cassata](../Effects/mint.jsfx) | **Baci** | 二つの半球が対になって一つの菓子になる | — |
| 81 | Bitcrusher | [Crumb](../Effects/crumb.jsfx) | **Brittle** | 硬い板が砕けて粗い粒になる | 現 25 |
| 82 | Stereo delay | [Taffy](../Effects/taffy.jsfx) | **Eclair** | 左右に長く伸びる二本の余韻 | 現 60 |
| 83 | Freeze | [Gelato](../Effects/gelato.jsfx) | **Sorbet** | 果汁の状態を冷やし固める | — |
| 84 | Frequency Shifter | [Fizz](../Effects/fizz.jsfx) | **Zest** | 香りの成分を一段明るい方向へ動かす | — |
