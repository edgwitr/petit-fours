# Petit Fours の名前と役割

FX ブラウザでは全製品を `Petit Fours 機能名 - 採用名` で表示します。例えば `Petit Fours Compressor - Fudge`、`Petit Fours Rack Synth - Confiserie` です。物理モデルは `Petit Fours Bowed string - Bonbon Violin` のようにシリーズ名に楽器名を添えます。Waffle の補助 FX も同じ順序です。

[機能・ファイル・ラックと端子の対応](Recipe.md) の第 2 列が機能名です。JSFX の `desc:` と同梱プリセットのライブラリ名を一致させます。ファイル名は採用名を小文字にし、空白をハイフンに置き換えたものです。ホストの保存 ID は変えていません。例えば `butter.jsfx` は基本波形の Butter、FM 素材の Sugar を使う楽器は `sugar-plum.jsfx` の Sugar Plum です。旧表示名で検索する外部スクリプトやお気に入りは更新してください。

## 音源の命名

Confiserie と Patisserie では発音素材を選び、単体の楽器は素材から作る菓子の名前で探します。Glacerie と Patisserie のエフェクトは、単体版と同じ名前です。Patisserie、Confiserie、Glacerie は部品を組む製品なので、お菓子ではなくお店の名前にしています。

| 処理 | 素材名 | 楽器名 |
| --- | --- | --- |
| 基本波形 | Butter | Shortcake、Palmier |
| ノイズ | Coconut | Lamington |
| ウェーブテーブル | Cream | Cream Horn |
| サンプル再生 | Chocolate | Truffle、Rocky Road |
| 4 オペレーター FM | Sugar | Sugar Plum |
| 16 倍音の加算 | Filo | Baklava |
| 粒の重ね合わせ | Rice | Rice Pudding |

Sugar、Filo、Rice は Confiserie と Patisserie の両方で選べる。[発音処理](README.md#発音部品の境界)はそれぞれ Sugar Plum、Baklava、Rice Pudding と共有する。ホストで選べる部品は [Recipe](Recipe.md) に記載する。素材名とファイルの識別子は独立している。ホストの保存 ID は維持し、名称の変更に合わせてデモとガイドを更新する。

## 現在の名前

| 役割 | モジュール |
| --- | --- |
| シンセ、ラック、ドラム | Shortcake、Palmier、Sugar Plum、Baklava、Confiserie、Glacerie、Macaron、Patisserie |
| 物理モデリング | Bonbon Guitar、Bonbon Electric、Bonbon Bass、Bonbon Mallet、Bonbon Flute、Bonbon Violin、Bonbon Viola、Bonbon Cello、Bonbon Contrabass、Bonbon Strings、Bonbon Bow、Bonbon Clarinet、Bonbon Saxophone、Bonbon Brass、Bonbon Piano、Bonbon Harpsichord、Bonbon Harp、Bonbon Drum、Bonbon Kick、Bonbon Snare、Bonbon Hat、Bonbon Cymbal |
| 発振、録音素材 | Butter、Lamington、Cream Horn、Truffle、Rice Pudding、Rocky Road |
| 分岐、合流 | Egg Separator、Hand Mixer |
| 変調、演算 | Rolling Pin、Whisk、Piping Bag、Sugar Shaker、Muffin Tin、Pastry Brush、Kitchen Scale、Cookie Cutter、Kitchen Timer、Pie Divider、Sieve、Spatula、Funnel、Measuring Spoon、Thermometer、Decorating Pen |
| フィルター、EQ、補正 | Custard、Financier、Banana Split、Souffle、Mousse、Shortbread、Hummingbird Cake、Blancmange |
| 音量、ダイナミクス | Pound Cake、Cream Puff、Fudge、Fortune Cookie、Fondant、Brownie、Whoopie Pie、Marshmallow、Nanaimo Bar、Gingersnap |
| ステレオ、定位 | Pinwheel Cookie、Lunettes、Battenberg、Mud Pie、Sandwich Cookie、Panna Cotta |
| 歪み、音色変換 | Peanut Brittle、Creme Brulee、Churro、Doughnut、Crepe Suzette、Swiss Roll、Lava Cake |
| 揺れ、回転 | Trifle、Marble Cake、Cotton Candy、Ribbon Candy、Jelly、Honeycomb Toffee、Flan、Cinnamon Roll |
| 時間、空間、粒子 | Checkerboard Cookie、Angel Cake、Millefeuille、Croquembouche、Tarte Tatin、Taffy、Baumkuchen、Sorbet、Granita、Madeleine |
| 音程、共鳴、声 | Floating Island、Lemon Drop、Neapolitan、Canele、Langue de Chat、Conversation Tart |
| 計測 | Rainbow Cake |

## 名前の由来

[採用名と選定理由](../Design/NamingDecision.md) を参照してください。変調と配線には調理器具、音を加工する FX と計測にはお菓子の名前を使っています。
