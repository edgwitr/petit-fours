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

## 確定した変調・演算 16 種（2026-12-25）

変調源は粒の並びや時間変化が伝わる食材、演算と制御には操作を連想できる製菓道具も使う。Mod Math は音声ミキサーとの混同を避けて Ratio を維持する。

| 機能 | 現行 | 採用名 |
| --- | --- | --- |
| Macro | Glaze | Spice |
| LFO | Milk | Jelly |
| MIDI ADSR | Yeast | Meringue |
| Random / Hold | Sprinkle | Sprinkles |
| Step Sequencer | Sesame | Chocolate |
| Draw LFO | Icing | Icing |
| Mod Math | Ratio | Ratio |
| Pitch Quantizer | Tapioca | Sieve |
| Clock | Poppy | Sugar Cube |
| Euclidean Gate | Millet | Sesame |
| Gate Logic | Sieve | Stencil |
| Slew Limiter | Molasses | Honey |
| CV Switch | Scoop | Tongs |
| Comparator | Cutter | Scale |
| Envelope Follower | Syrup | Glaze |
| MIDI MSEG | Peel | Caramel |

Glaze、Sesame、Sieve は変調系の中で用途が変わる。Jelly（Vibrato）、Meringue（Up-Down Compressor）、Caramel（Drive）は FX 側の改名と同時に移す。

## 確定した FX・分岐合流・計測 58 種（2026-12-25）

[Recipe](../Effects/Recipe.md) の共通ラック ID 1〜55 に合わせた。56〜58 はこの表だけの番号。単体とラックは同じ名前を使い、FX 検索では機能名を先頭に置く。製品への反映は全体の選考後に行う。

| 番号 | 機能 | 現行 | 採用名 |
| ---: | --- | --- | --- |
| 1 | Stereo filter | Sift | Chinois |
| 2 | Chorus | Ripple | Trifle |
| 3 | Stereo rotation | Swirl | Pinwheel |
| 4 | Ring modulation | Donut | Donut |
| 5 | Pan + tremolo | Turntable | Taffy |
| 6 | Gain | Pinch | Souffle |
| 7 | Single-band EQ | Coulis | Thumbprint |
| 8 | VCA | Salt | Piping Bag |
| 9 | Bitcrusher | Crumb | Brittle |
| 10 | Compressor | Press | Brownie |
| 11 | Phaser | Twist | Zebra Cake |
| 12 | Stereo Meter | Spatula | Calipers |
| 13 | Sync delay | Popcorn | Popcorn |
| 14 | Reverb | Mousse | Cotton Candy |
| 15 | Drive | Caramel | Creme Brulee |
| 16 | Gate / Expander | Shell | Popover |
| 17 | Peak Limiter | Crown | Cake Leveler |
| 18 | Clipper | Shard | Cookie Cutter |
| 19 | Flanger | Flan | Ribbon Candy |
| 20 | Vibrato | Jelly | Panna Cotta |
| 21 | Comb Filter | Honeycomb | Churro |
| 22 | Wavefolder | Palmier | Crepe |
| 23 | Wow + Flutter | Blancmange | Blancmange |
| 24 | Tape | Toffee | Swiss Roll |
| 25 | Crossover | Strudel | Pastry Wheel |
| 26 | Two-Band Compressor | Nougat | Macaron |
| 27 | Dynamic EQ | Quince | Mochi |
| 28 | De-esser | Sherbet | Zester |
| 29 | Transient Shaper | Brittle | Eclair |
| 30 | M/S matrix | Domino | Battenberg |
| 31 | Mono bass | Fondant | Cheesecake |
| 32 | Stereo delay | Taffy | Ladyfingers |
| 33 | Delay | Madeleine | Wafer |
| 34 | Multi-Tap Delay | Millefeuille | Profiteroles |
| 35 | Reverse | Tatin | Tatin |
| 36 | Pitch shift | Macaron | Marshmallow |
| 37 | Frequency Shifter | Fizz | Offset Spatula |
| 38 | Harmonizer | Opera | Neapolitan |
| 39 | Repeater | Bonbon | Biscotti |
| 40 | Freeze | Gelato | Sorbet |
| 41 | Live Granulator | Confetti | Shaved Ice |
| 42 | Resonator | Chime | Canele |
| 43 | Formant Filter | Eclair | Oblea |
| 44 | Rotary | Roulade | Baumkuchen |
| 45 | Amp Simulator | Brioche | S'more |
| 46 | Vocoder | Chantilly | Mooncake |
| 47 | Convolution Reverb / IR | Ganache | Springerle |
| 48 | DC cut | Skim | Scraper |
| 49 | Hum removal | Decaf | Cherry Pitter |
| 50 | Noise reduction | Clarify | Skimmer |
| 51 | Phase dispersion | Ribbon | Spun Sugar |
| 52 | Up-Down Compressor | Meringue | Whoopie Pie |
| 53 | OTT-style 3-Band Compressor | Trifle | Napoleon |
| 54 | Tape Stop | Mochi | Molasses |
| 55 | Waveshaper | Marzipan | Marzipan |
| 56 | Splitter | Flake | Divider |
| 57 | Mixer / Crossfade | Batter | Whisk |
| 58 | Spectrum Analyzer | Loupe | Loupe |

Delay 系は拍に合わせて弾ける Popcorn、薄い時間差の Wafer、左右一対の Ladyfingers、複数の粒が並ぶ Profiteroles で区別する。

Churro はウェーブテーブル音源から、Molasses は Slew Limiter から移す。Brittle、Eclair、Macaron、Taffy、Trifle、Mochi も現行 FX から別の FX へ移るため、全体の改名時にファイルと参照を一緒に更新する。

## ラックシンセ、ドラムマシン、物理モデルの候補（未確定）

現行名・過去案を伏せて、予約名の範囲を変えた 2 条件でそれぞれ別の 3 人に依頼した。物理モデルは共通名の後ろに現行の楽器名を付ける。

| 予約範囲 | 案 | ラックシンセ | ドラムマシン | 物理モデル |
| --- | --- | --- | --- | --- |
| 固定名と発音素材・楽器まで | A | Baklava | Bonbon | Marzipan |
| 同上 | B | Opera | Popcorn | Marzipan |
| 同上 | C | Babka | Popcorn | Marzipan |
| 変調・演算・FX まで含む | D | Baklava | Dango | Cannoli |
| 同上 | E | Baklava | Dango | Bonbon |
| 同上 | F | Baklava | Dango | Bonbon |

確定名を維持する場合は Baklava、Dango、Bonbon が有力。Opera は現行 Harmonizer、Bonbon は現行 Repeater から移せる。楽器を優先して再検討する場合のみ、Popcorn（Sync Delay の代案は Checkerboard）と Marzipan（Waveshaper の代案は Fondant）が対象。FX の採用名は変更していない。

## 全体を一度に命名した比較案（未採用）

固定名は Patisserie、Assort、Waffle。3 人にそれぞれ、発音素材から楽器を作る関係を伝え、現行名と段階別の選考結果を伏せて全体を一度に命名してもらった。各列は独立した案で、上の表の決定は維持する。物理モデルは 11 楽器を共通の 1 枠にまとめた。番号は今回の比較用でラック ID とは異なる。

### 材料と完成楽器

| 番号 | 役割 | 段階別 | 一括 A | 一括 B | 一括 C |
| ---: | --- | --- | --- | --- | --- |
| 1 | 基本波形素材 | Flour | Dough | Butter | Flour |
| 2 | Poly Synth | Madeleine | Brioche | Shortbread | Brioche |
| 3 | 左右に広げるStereo Synth | Palmier | Palmier | Palmier | Palmier |
| 4 | ノイズ素材 | Oats | Cocoa | Cocoa | Sugar |
| 5 | Noise Layer楽器 | Crumble | Tiramisu | Tiramisu | Dacquoise |
| 6 | Wavetable素材 | Cocoa | Batter | Jam | Cocoa |
| 7 | 位置を動かすWavetable Synth | Marble Cake | Baumkuchen | Roulade | Marble Cake |
| 8 | 録音再生素材 | Cream | Fruit | Chocolate | Jam |
| 9 | Sampler | Cream Puff | Compote | Truffle | Jam Tart |
| 10 | Multisampler（鍵域・強弱で重ねる） | Millefeuille | Trifle | Opera | Battenberg |
| 11 | 4オペレーターFM素材 | Butter | Butter | Egg | Egg |
| 12 | FM Synth | Pound Cake | Millefeuille | Souffle | Pound Cake |
| 13 | 16倍音加算素材 | Almond | Almond | Almond | Almond |
| 14 | Additive Synth | Florentine | Florentine | Nougat | Florentine |
| 15 | 録音を粒にする素材 | Syrup | Ice | Crumbs | Rice |
| 16 | Granular Sampler | Granita | Kakigori | Crumble | Ohagi |

### 変調と演算

| 番号 | 役割 | 段階別 | 一括 A | 一括 B | 一括 C |
| ---: | --- | --- | --- | --- | --- |
| 17 | Macro | Spice | Scoop | Scoop | Scoop |
| 18 | LFO | Jelly | Whisk | Rocker | Whisk |
| 19 | MIDI ADSR | Meringue | Yeast | Yeast | Gelatin |
| 20 | Random / Hold | Sprinkles | Sprinkles | Sprinkles | Dice |
| 21 | Step Sequencer | Chocolate | Chips | Mold | Mold |
| 22 | Draw LFO | Icing | Icing | Icing | Piping Bag |
| 23 | Mod Math | Ratio | Recipe | Measure | Recipe |
| 24 | Pitch Quantizer | Sieve | Sieve | Comb | Comb |
| 25 | Clock | Sugar Cube | Timer | Timer | Timer |
| 26 | Euclidean Gate | Sesame | Pearls | Chips | Pie Marker |
| 27 | Gate Logic | Stencil | Stencil | Cutters | Stencil |
| 28 | Slew Limiter | Honey | Honey | Glaze | Honey |
| 29 | CV Switch | Tongs | Funnel | Spout | Nozzle |
| 30 | Comparator | Scale | Scale | Balance | Spoon |
| 31 | Envelope Follower | Glaze | Probe | Foil | Hydrometer |
| 32 | MIDI MSEG | Caramel | Piping Bag | Fondant | Cutter |

### FX と計測 1

| 番号 | 役割 | 段階別 | 一括 A | 一括 B | 一括 C |
| ---: | --- | --- | --- | --- | --- |
| 33 | Stereo filter | Chinois | Pretzel | Linzer | Pretzel |
| 34 | Chorus | Trifle | Cotton Candy | Meringue | Mille Crepe |
| 35 | Stereo rotation | Pinwheel | Pinwheel | Pinwheel | Pinwheel |
| 36 | Ring modulation | Donut | Donut | Cruller | Donut |
| 37 | Pan + tremolo | Taffy | Butterfly Cake | Blancmange | Taiyaki |
| 38 | Gain | Souffle | Souffle | Syrup | Syrup |
| 39 | Single-band EQ | Thumbprint | Madeleine | Kiss | Cherry |
| 40 | VCA | Piping Bag | Marshmallow | Honey | Spigot |
| 41 | Bitcrusher | Brittle | Brittle | Brittle | Brittle |
| 42 | Compressor | Brownie | Brownie | Brownie | Brownie |
| 43 | Phaser | Zebra Cake | Marble Cake | Marble | Baumkuchen |
| 44 | Stereo Meter | Calipers | Calipers | Ruler | Balance |
| 45 | Sync delay | Popcorn | Chocolate Bar | Battenberg | Checkerboard Cake |
| 46 | Reverb | Cotton Candy | Pavlova | Pavlova | Cotton Candy |
| 47 | Drive | Creme Brulee | Creme Brulee | Caramel | Caramel |
| 48 | Gate / Expander | Popover | Cream Puff | Profiterole | Sifter |
| 49 | Peak Limiter | Cake Leveler | Icebox Cake | Florentine | Fondant |
| 50 | Clipper | Cookie Cutter | Shortbread | Slice | Shortbread |
| 51 | Flanger | Ribbon Candy | Candy Cane | Ribbon | Ribbon Candy |
| 52 | Vibrato | Panna Cotta | Jelly | Jelly | Jelly |
| 53 | Comb Filter | Churro | Churro | Churro | Churro |
| 54 | Wavefolder | Crepe | Fortune Cookie | Croissant | Croissant |
| 55 | Wow + Flutter | Blancmange | Flan | Flan | Flan |
| 56 | Tape | Swiss Roll | Swiss Roll | Toffee | Roll Cake |
| 57 | Crossover | Pastry Wheel | Battenberg | Divider | Divider |
| 58 | Two-Band Compressor | Macaron | Macaron | Macaron | Macaron |
| 59 | Dynamic EQ | Mochi | Lava Cake | Mochi | Souffle |
| 60 | De-esser | Zester | Truffle | Ganache | Mousse |

### FX と計測 2

| 番号 | 役割 | 段階別 | 一括 A | 一括 B | 一括 C |
| ---: | --- | --- | --- | --- | --- |
| 61 | Transient Shaper | Eclair | Jawbreaker | Eclair | Canele |
| 62 | M/S matrix | Battenberg | Babka | Corer | Sandwich |
| 63 | Mono bass | Cheesecake | Mont Blanc | Bundt | Cheesecake |
| 64 | Stereo delay | Ladyfingers | Cat Tongues | Cannoli | Twist Donut |
| 65 | Delay | Wafer | Eclair | Biscotti | Madeleine |
| 66 | Multi-Tap Delay | Profiteroles | Profiteroles | Croquembouche | Dango |
| 67 | Reverse | Tatin | Tarte Tatin | Tatin | Tatin |
| 68 | Pitch shift | Marshmallow | Chimney Cake | Taffy | Chiffon |
| 69 | Frequency Shifter | Offset Spatula | Layer Cake | Dobos | Layer Cake |
| 70 | Harmonizer | Neapolitan | Neapolitan | Neapolitan | Neapolitan |
| 71 | Repeater | Biscotti | Biscotti | Baumkuchen | Biscotti |
| 72 | Freeze | Sorbet | Sorbet | Sorbet | Sorbet |
| 73 | Live Granulator | Shaved Ice | Granita | Granita | Granita |
| 74 | Resonator | Canele | Canele | Canele | Cream Puff |
| 75 | Formant Filter | Oblea | Cannoli | Baba | Financier |
| 76 | Rotary | Baumkuchen | Lollipop | Kurtos | Lollipop |
| 77 | Amp Simulator | S'more | Rock Cake | Fudge | Praline |
| 78 | Vocoder | Mooncake | Mooncake | Marzipan | Marzipan |
| 79 | Convolution Reverb / IR | Springerle | Speculoos | Madeleine | Mooncake |
| 80 | DC cut | Scraper | Angel Food | Leveler | Leveler |
| 81 | Hum removal | Cherry Pitter | Linzertorte | Pitter | Corer |
| 82 | Noise reduction | Skimmer | Glace Fruit | Sieve | Skimmer |
| 83 | Phase dispersion | Spun Sugar | Kataifi | Kataifi | Sprinkles |
| 84 | Up-Down Compressor | Whoopie Pie | Dorayaki | Dorayaki | Whoopie Pie |
| 85 | OTT-style 3-Band Compressor | Napoleon | Opera | Napoleon | Napoleon |
| 86 | Tape Stop | Molasses | Taffy | Dondurma | Taffy |
| 87 | Waveshaper | Marzipan | Marzipan | Pretzel | Gummy |
| 88 | Splitter | Divider | Divider | Knife | Pie Server |
| 89 | Mixer / Crossfade | Whisk | Spatula | Whisk | Spatula |
| 90 | Spectrum Analyzer | Loupe | Loupe | Loupe | Loupe |

### 楽器とシリーズ

| 番号 | 役割 | 段階別 | 一括 A | 一括 B | 一括 C |
| ---: | --- | --- | --- | --- | --- |
| 91 | Rack Synth | 未定 | Croquembouche | Sundae | Opera |
| 92 | Drum Machine | 未定 | Bonbon | Bonbon | Mochi |
| 93 | 物理モデル共通名 | 未定 | Praline | Praline | Bonbon |

### 組み合わせの意図

- A・B の Cocoa → Tiramisu は、ノイズを音の表面に薄く重ねる操作をココアの仕上げに見立てた。C は Cocoa を波形の断面が変わる Marble Cake に使う。
- 録音素材の粒状再生は A が氷を削る Ice → Kakigori、B が砕いた粒を散らす Crumbs → Crumble、C が米粒の残し方で食感を変える Rice → Ohagi。3 案ともライブ入力には凍るそばから削る Granita を使う。
- ラックは A が部品をつないで塔にする Croquembouche、B がレーンごとに違うソースをかける Sundae、C が何層も重ねる Opera。
- A・B は箱の仕切りに打音を並べる Bonbon と、中身を楽器ごとに変える Praline を組にした。C は打つ動作を Mochi に託し、Bonbon を物理モデルの共通名にした。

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
