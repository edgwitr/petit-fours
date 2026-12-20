# Petit Fours 全製品の棚卸し

> **棚卸し後の変更**　Bloom と専用デモ 3 曲を撤去。以下は撤去前の記録。現在の集計は inventory.py で再現できる。

2026-12-20、対象は f397f9d。[操作の棚卸し](Simplicity.md) に続き、製品の境界、重複実装、保存形式、標準機能に戻せる操作を調べた。今回は調査と検査の追加まで。既存の音色、保存形式、キー配置は維持した。

## 先に手を付ける三件

| 順 | 提案 | 判断材料 | 成功の条件 |
| --- | --- | --- | --- |
| 1 | Mint と Bloom のパラメーター定義を一か所に置く | Mint の 43 個中 41 個は番号、名前、初期値、範囲、刻みが Bloom と一致。両方を手で直す必要がある | 生成後の全 103 定義が変更前と一致。MintGarden と Bloom で音色呼出、マクロ、保存復帰を比較 |
| 2 | 旧 Launcher 固有のコマンド解釈を Waffle の共通処理から外す | 旧パネルだけの audition、launch、scene1〜4 を全パネルの実行部が知っている | ClipCapture と PanelLab から同じ設定を使え、Device Rack 単独時に旧再生処理を読み込まない。既存の短い設定で動くことを検査 |
| 3 | ラックの Pinch で Mix の役割を検証する | 固定値なら Gain 一つで同じ出力になる。Mix に変調を当てた場合は挙動が違う | 保存済みの割り当て、初期値と変調時の音量カーブを比較。別々に動かす用途が残る限り削らない |

最初の二件は利用者の操作を変えずに進められる。三件目は実験。ファイル数や登場回数だけを理由に廃止する製品は今回見つからなかった。

## 調査範囲と再現

Git 管理下の単体 JSFX 80 本、共有 include 156 本、Actions の Lua 31 本と EEL 1 本を対象に、宣言、呼び出し先、重なる処理を調べた。生成されたローカルの検査用 JSFX は除外。[Recipe](../Effects/Recipe.md) を正本とし、[inventory.py](../tests/inventory.py) でスライダー定義と 50 曲の配置を照合した。リポジトリ直下で次を実行できる。

```sh
python3 -B tests/inventory.py
python3 -B tests/package.py
```

- 製品ごとに数えたスライダーは計 507 個。出力、非表示、ファイル選択も含む。画面上のノブの個数や DSP 負荷は示さない。
- **42 製品が単体で登場、21 製品がホスト内だけで登場、17 製品は明示配置なし**。Assort と Charlotte の FX 順序、Charlotte の発音列、Patisserie のモジュール記録を読み、同じ曲内の反復を一件にまとめた。バイパスや未接続も含む。単体とホストの両方にある製品は最初の 42 に含む。
- Sift は単体 0 曲、ホスト内 18 曲。Cinnamon は単体 9 曲、ホスト内 10 曲。Charlotte の Oscillator は Recipe に従い Sugar に対応付けた。設定範囲は異なる。
- Assort.RPP の 1 台、CandyRush.RPP の 4 台、FirstKeys.RPP の 1 台には個別の保存パッチがない。初期化時に補われる部品、選択可能な全プリセット、ユーザーの曲は集計外。たとえば Swirl と Bonbon は共有ラックのプリセットにも登場する。Madeleine.RPP という曲名も単体 FX の使用を意味しない。
- 明示配置のない 17 製品は Batter、Bonbon、Chantilly、Chime、Domino、Fizz、Gelato、Glaze、Macaron、Madeleine、Opera、Peel、Quince、Strudel、Swirl、Syrup、Taffy。先に Macaron と Opera、Glaze と標準リンクを同じ素材で比較する。全製品の試聴、CPU 計測、利用頻度調査は今回の範囲外。

## 製品ごとの判断

各製品を主な用途で一度ずつ分類した。細かな設定項目は [FX 一覧](../Effects/FX.md) を参照。

| 対象 | 残す違いと、減らせそうな仕様 |
| --- | --- |
| Sprout、Mint、Bloom | Sprout は 14 パラメーターで素早く音色を決められる。Mint は 2 発振器、Bloom は 3 基の接続と相互変調が主役。Mint のマクロや音色をそのまま残し、共通定義から整理する |
| Charlotte、Patisserie、Assort | 音源の自動出力、端子の明示配線、入力音の加工で最初の操作が違う。追加時の挙動は分け、共有箇所は下表に限定する |
| Biscuit | パッド、キット、アクセント、ゴーストがまとまっている。パターン編集時の自動モード変更が外部 MIDI 演奏を中断しないか試す。一般のピアノロール機能は増やさない |
| Sugar、Flour、Cinnamon | 周期波、ノイズ、波形間の移動。Sugar の制御出力と音声出力、Flour の打鍵エンベロープには単体の用途がある。ホスト側の全操作を移植しない |
| Slice、Granita、Tiramisu、Confetti | 通常再生、録音素材の粒状再生、複数ゾーン、連続入力の粒状処理。録音部分を既に共有する前二者から保存先の選択を試す |
| Glaze、Milk、Wafer、Icing | 4 マクロ、周期波、段階列、描画曲線。単発の LFO は Touch & Assign を先に案内。Glaze は複数 FX を一緒に動かす例で単体の価値を評価 |
| Yeast、Peel、Syrup | 打鍵 ADSR、複数点の形状、入力音量追従。Peel の必要性は ADSR で作れない二段の動きが伝わるかで評価する |
| Ratio、Cutter、Pearl、Whisk、Sprinkle | 演算、比較、音階への量子化、拍クロック、ランダム保持。小部品として残す。定番の組合せはパッチ例に置く |
| Flake、Batter、Fold | 分岐、独立した二つのゲイン、単一のブレンド。Batter の係数和は自由で Fold は常に 1。単純な分岐は標準の送信経路も案内する |
| Pinch、Salt、Spatula | dB 減衰、ゼロまで落とせる線形 VCA、幅・位相・監視。Pinch のラック専用 Mix だけを再評価する |
| Domino、Swirl、Turntable、Roulade | M/S 変換、角度回転、周期パン、帯域を分けた回転。Turntable の拍同期とラックでの Hz 指定は両方残す価値を比較 |
| Sift、Coulis、Quince、Sherbet | 通過帯域、静的 EQ、動的 EQ、歯擦音抑制。後二者は検出帯域と Q の違いを同じ声で確認する |
| Strudel、Fondant、Nougat | 帯域別ゲイン、低域モノ化、二帯域圧縮。分割後の処理が異なる。分割係数の計算を変更するときに一緒に検査 |
| Press、Shell、Crown、Shard、Brittle | 圧縮、ゲート、上限管理、クリップ、過渡音。外部キーや先読みを一律に追加しない。遅延と外部入力はラック検査に残す |
| Caramel、Palmier、Brioche、Toffee、Crumb | 歪み曲線、折り返し、アンプ、テープ、量子化。Caramel と Brioche は同音量で比較し、Bias や補正の価値を判断 |
| Skim、Decaf、Clarify | 直流、電源ハム、広い帯域の雑音を処理。Soundcheck の調整例を入口にし、全 FX に補正スイッチを追加しない |
| Taffy、Madeleine、Popcorn、Millefeuille | 左右別 0〜20 ms、帰還付き ms、拍同期、複数タップ。時間単位を選ぶ操作を各製品に重ねない |
| Ripple、Flan、Jelly、Cassata、Twist | コーラス、帰還付きフランジャー、ビブラート、二種の揺れ、位相変化。共通の速度表示を優先し、個別の要点を残す |
| Pralinette、Gelato、Tatin | 拍同期の反復、音程を変えられる凍結、逆再生。Hold の説明を揃える。拍と ms の保存値は混ぜない |
| Macaron、Opera、Fizz、Bonbon | 一声移調、二声とバランス、Hz シフト、リング変調。先頭二つは既に pf_transpose を共有。Opera の片声だけで音が一致しても演算量と操作数を比較する |
| Honeycomb、Chime、Eclair、Chantilly | 帰還コーム、共振、母音、ボコーダー。外部キーを使う Chantilly は発振器だけの例と外部入力例を対にする |
| Mousse、Ganache | 合成残響と IR。IR のファイル選択、復帰、失敗時の保持は Ganache 系だけに置く |
| Meringue、Parfait | ラウドネス・真のピークとスペクトラム。入力を変えない性質を維持。各ラックに同じ計測画面を増やさない |

## 実装の境界を追った結果

### シンセとホスト

- [Mint](../Effects/mint.jsfx) と Bloom で異なる先頭 43 枠は 1 と 7 の Wave。Bloom には Table と Noise がある。[poly](../Effects/poly.jsfx-inc) と [matrix](../Effects/matrix.jsfx-inc) は既に共有。次は A と B の波形選択肢を引数にして宣言を共有する。オフライン検査の [native_source.py](../tests/native_source.py) も同じ宣言を展開する必要がある。検査側に定義を再掲すると利点が消える。保存領域は 192 と 324 セルで別々に保つ。
- Assort と Charlotte は [共通ラック](../Effects/assort.jsfx-inc) の追加、移動、保存、DSP を共有する。追加時は空き ID とレーン末尾を確認し、復元時は 584 セルの本体を検証する。不正時の初期パッチは Assort が 1、Charlotte が 4。表示と初期化の差を消すと音源追加時の挙動まで変わる。
- Sift は単体、共通 FX、Charlotte 発音部、Patisserie にまたがる好例。[値域](../Effects/recipe-voice.jsfx-inc) と [ラック定義](../Effects/recipe-sift.jsfx-inc) を共用しながら、ボイス単位の処理と合算後の処理を選べる。ホストを統合するより、値域から表示への変換を変更するときに 4 経路を比較するほうがよい。
- [Pinch](../Effects/recipe-pinch.jsfx-inc) ではラックの最終出力倍率が `1 − Mix + Mix × 10^(Gain/20)` になる（Mix は 0〜1）。例えば −20 dB、Mix 50% なら倍率 0.55、約 −5.19 dB。静止値は一つの Gain に置き換えられる。変調元を二つ持つ状態や補間中の値まで同じになる保証はない。

### 素材の入力から復元まで

| 対象 | 受付・検証 | 反映・保存・失敗時 | 判断 |
| --- | --- | --- | --- |
| Ganache、Assort、Charlotte | [IR パネル](../Effects/impulse-panel.jsfx-inc) がドロップを受け、[impulse](../Effects/impulse.jsfx-inc) が作業領域に読む | 成功した音声を複写し、フレーム、レート、チャンネル、末尾を保存・検査。読込失敗時は既存 IR を保持 | 保存処理を維持。ホストごとのスライダー番号だけを揃えるための変更は不要 |
| Cinnamon、Charlotte、Patisserie | [入力パネル](../Effects/cinnamon-panel.jsfx-inc) でモノ、周期、上限、倍音を検査 | 成功時だけ次の波形を公開。[波形](../Effects/wavetable-user.jsfx-inc) を保存。ホストは [素材の順序](../Effects/wavetable-host.jsfx-inc) を共有 | 別のインポート画面を増やさない。無音、ステレオ、長すぎる入力を共通テストに残す |
| Slice、Granita、Tiramisu | [保存方式](../Effects/media.jsfx-inc) の切替で相対参照の成立を確認。失敗は −1 | [録音](../Effects/capture.jsfx-inc) は単一の素材、[ゾーン](../Effects/tiramisu-map.jsfx-inc) はチャンネルと共有参照を保存。不一致なら切替を中止 | 先に選択操作だけを共通化。Relative の削除は既存曲の参照先を確認してから判断 |
| Charlotte と Patisserie の Slice | [共有バンク](../Effects/sample-bank.jsfx-inc) で長すぎる素材を拒否し、既存素材と照合 | 次ブロックで確定。最大 4 素材、不足時は割り当てを保つ。保存は所有 ID とデータ | 単体の録音機能を移植しない。容量と参照の保護を維持 |

### REAPER に任せる範囲と短い設定

| 対象 | 提案 |
| --- | --- |
| Clips と旧 Launcher | 現行の H は鳴った小節を記録する。旧版は未演奏の選択から曲末に MIDI を先に作る。[launcher.lua](../Actions/waffle/launcher.lua) 166 行と入口 10 行を撤去できる条件は、後者の用途を手放せること。[clips.lua](../Actions/waffle/clips.lua) の読み取りは現行も使用する。ファイルごとの削除は避ける |
| Waffle の設定 | [共通の実行部](../Actions/waffle/init.lua) は関数、配列、標準アクション番号、独自 actions を受け付ける。旧 Launcher のコマンドはパネルが提供し、利用者は keys で割り当てる。Clips の固定キーを全て設定項目にする前に、選択、演奏、編集の衝突を調べる |
| MIDI 編集 | Clips は標準エディターのテイクを照合して閉じた時に保存する。[Grid](../Actions/waffle/grid.lua) は 64 ステップを空き範囲に挿入する独立した試作。両者の重複を理由に一括削除しない。CC やテキストを黙って消さない検査も残す |
| Routing、Automation、Arrange | 送信作成時の帰還チェックとミュート、書き込みモードの確認、既存レーンへの移動は価値がある。ポイント編集、フェード、重なりは本体に任せる。Tracks と Mixer で同じ制御を再実装する前に既存の選択・トグルを使う |
| その他の Actions | TrackSearch と TrackSets は検索と保存の別用途。Flavours は一括配色、Touch & Assign は標準 LFO 設定後に終了。Pantry の単独版とパネルは同じ scan を呼ぶ。常駐スクリプトへの統合は不要 |
| テーマ、プリセット | 未設定の Chocolat、任意の Theme Setup を維持。既存の起動ファイルを保護する処理は残す。308 音色とラック 11 音色の数は機能の重複を示さない。同じ入力、同じ音量で比べてから整理する |

### 互換性にかかる実際の費用

- [Patisserie](../Effects/patisserie-file.jsfx-inc) は v2 と v3 を同じレイアウトで読み、v3 で書く。未知形式や容量超過で未解釈のデータを退避する処理には保存時の消失を防ぐ目的がある。旧版の許可を外しても退避処理は必要。
- [Clips](../Actions/waffle/bank.lua) の v1 と v2 は一つのパターンで読む。旧版を弾いても別の読み込み関数は消えない。Charlotte は v15、Mint は v6、Bloom は v7 の各形式を判定している。ローカルの古い検査用ファイルを配布コードに含めて数えない。
- [検査用の欠番表](../tests/native_source.py) は 19 製品で 25 枠。詰めると自動化やリンク先の番号がずれる。今回の調査では番号を詰めることで解消する操作上の問題は見つからなかった。

次の変更では、同じ入力から同じ保存結果が得られるかを先に比較する。利用者の操作が変わる候補は、減る手順と失う操作を対にして判断する。
