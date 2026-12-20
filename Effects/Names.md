# Petit Fours の名前と役割

名前は音の動きや操作を思い出す手がかりにする。[Recipe](Recipe.md) に機能を併記し、似た処理は素材や時間の単位で選べるようにする。各 FX の詳細は [対応表](FX.md) を参照。

物理モデリング音源は製品名の先頭に `P-` を付ける。FX ブラウザ、パネル、デモのトラック名、操作ガイドで統一し、RPP が参照する JSFX ファイル名には付けない。

## 現在の名前

| 役割 | モジュール |
| --- | --- |
| シンセ、ラック、ドラム | Sprout、Mint、Truffle、Torte、Charlotte、Assort、Biscuit、Patisserie |
| 物理モデリング | P-Linguette、P-Canele、P-Souffle、P-Croissant、P-Choux、P-Cornet、P-Financier、P-Savarin |
| 発振、録音素材 | Sugar、Flour、Cinnamon、Slice、Granita、Tiramisu |
| 分岐、合流 | Flake、Batter、Fold |
| 変調、演算 | Glaze、Milk、Yeast、Sprinkle、Wafer、Icing、Ratio、Pearl、Whisk、Cutter、Syrup、Peel |
| フィルター、EQ、補正 | Sift、Coulis、Strudel、Quince、Sherbet、Skim、Decaf、Clarify |
| 音量、ダイナミクス | Pinch、Salt、Press、Shell、Crown、Shard、Nougat、Brittle |
| ステレオ、定位 | Swirl、Spatula、Domino、Fondant、Taffy、Turntable |
| 歪み、音色変換 | Crumb、Caramel、Bonbon、Palmier、Toffee、Brioche |
| 揺れ、回転 | Ripple、Twist、Flan、Jelly、Honeycomb、Cassata、Roulade |
| 時間、空間、粒子 | Popcorn、Mousse、Madeleine、Millefeuille、Tatin、Pralinette、Gelato、Confetti、Ganache |
| 音程、共鳴、声 | Macaron、Fizz、Opera、Chime、Eclair、Chantilly |
| 計測 | Parfait、Meringue |

## 名前の由来

- P-Cornet は角笛形のコルネと金管楽器。P-Financier は鍵盤に似た長方形の焼き菓子から名付けた打弦音源。P-Savarin は円い型を使う菓子にちなんだ膜鳴音源。
- P-Souffle は息で鳴る笛。P-Croissant は弓の曲線を思わせる擦弦。P-Choux は中が空洞のシューにちなんだリード管。
- P-Linguette は細い舌のような形の菓子から名付けた撥弦音源。P-Canele はカヌレの型を連想する木と金属の打音。
- Truffle は外側から芯へ変調を送る FM 音源。Torte はケーキの層のように倍音を重ねる加算音源。

- Tiramisu は鍵域と打鍵の強さに応じて、一つの素材から何層もの音を重ねる。
- Granita は氷を削ってすくうように録音素材から音の粒を取り出す。ノイズを作る Flour、ライブ入力を粒にする Confetti と使い分ける。
- Roulade はロール菓子の渦巻きをロータリースピーカーの回転に重ねた。
- Opera は原音に 2〜4 声を重ねるハーモナイザー。歌とケーキの層にちなんだ名前。
- Ratio は変調値 A と B を材料に、六つの演算から一つを選んで出力を作る。

## 系統とモチーフ

- Sprout、Mint は植物でつながる。Charlotte はジェネレーターと Assort のレーンを組み合わせる独立した系統。Patisserie は空の作業台から部品をつなぐモジュラーシンセ。
- Turntable はケーキの回転台とパンの動きが重なる。
- Popcorn と Madeleine は それぞれ拍同期とミリ秒指定のディレイ。Madeleine は過去の音が戻ってくる記憶のイメージ。
- Parfait は周波数の層を、Meringue は泡立てた角の高さを読む。Skim、Decaf、Clarify は何を取り除くかで選ぶ下ごしらえの道具。
