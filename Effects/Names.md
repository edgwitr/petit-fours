# Petit Fours の名前と役割

名前は音の動きや操作を思い出す手がかりにする。[Recipe](Recipe.md) に機能を併記し、似た処理は素材や時間の単位で選べるようにする。各 FX の詳細は [対応表](FX.md) を参照。

物理モデリング音源は「Pudding ＋ 楽器名」で探せる。パネル左上に楽器名、右上にシリーズ名を表示する。既存の RPP が参照する JSFX ファイル名は維持する。

## 音源の命名

まず「何を受け取り、何を返すか」を書く。発音部品には素材名を、鍵盤や演奏パターンで鳴らせる楽器には菓子名を付ける。部品が単体 JSFX として使える場合も、Sugar のように発振だけを担当するなら素材名のままにする。複数の素材を組み合わせるホストには Charlotte や Patisserie のような固有名を使う。物理モデルは Pudding に楽器名を添える。

| 処理 | 素材名 | 楽器名 | 旧単体名 |
| --- | --- | --- | --- |
| 基本波形 | Sugar | Scone、Sorbet | Sprout、Mint |
| ノイズ | Flour | Puff | Flour |
| ウェーブテーブル | Cinnamon | Churro | Cinnamon |
| サンプル再生 | Oat | Tart、Tiramisu | Slice、Tiramisu |
| 4 オペレーター FM | Cacao | Truffle | Truffle |
| 16 倍音の加算 | Almond | Torte | Torte |
| 粒の重ね合わせ | Ice | Granita | Granita |

Cacao、Almond、Ice は設計上の素材名。現時点では [DSP 関数](README.md#発音部品の境界)として使える。ホストで選べる部品は [Recipe](Recipe.md) に記載する。素材名とファイルの識別子は独立している。既存の JSFX パスとホストの保存 ID は変えず、名称の変更に合わせてデモとガイドを更新する。

## 現在の名前

| 役割 | モジュール |
| --- | --- |
| シンセ、ラック、ドラム | Scone、Sorbet、Truffle、Torte、Charlotte、Assort、Biscuit、Patisserie |
| 物理モデリング | Pudding Guitar、Pudding Mallet、Pudding Flute、Pudding Violin、Pudding Viola、Pudding Cello、Pudding Clarinet、Pudding Brass、Pudding Piano、Pudding Drum |
| 発振、録音素材 | Sugar、Puff、Churro、Tart、Granita、Tiramisu |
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

- Pudding はプリンの揺れにちなんだ、振動をモデル化する音源シリーズ。楽器名は音色の目安で、擦弦は Violin、Viola、Cello、Mallet は木と金属の打音を含む。
- Truffle は外側から芯へ変調を送る FM 音源。Torte はケーキの層のように倍音を重ねる加算音源。

- Tiramisu は鍵域と打鍵の強さに応じて、一つの素材から何層もの音を重ねる。
- Granita は氷を削ってすくうように録音素材から音の粒を取り出す。ノイズを作る Puff、ライブ入力を粒にする Confetti と使い分ける。
- Roulade はロール菓子の渦巻きをロータリースピーカーの回転に重ねた。
- Opera は原音に 2〜4 声を重ねるハーモナイザー。歌とケーキの層にちなんだ名前。
- Ratio は変調値 A と B を材料に、六つの演算から一つを選んで出力を作る。

## 系統とモチーフ

- Scone は基本的なポリシンセ、Sorbet はステレオの重なりを作る。Charlotte はジェネレーターと Assort のレーンを組み合わせる独立した系統。Patisserie は空の作業台から部品をつなぐモジュラーシンセ。
- Turntable はケーキの回転台とパンの動きが重なる。
- Popcorn と Madeleine は それぞれ拍同期とミリ秒指定のディレイ。Madeleine は過去の音が戻ってくる記憶のイメージ。
- Parfait は周波数の層を、Meringue は泡立てた角の高さを読む。Skim、Decaf、Clarify は何を取り除くかで選ぶ下ごしらえの道具。
