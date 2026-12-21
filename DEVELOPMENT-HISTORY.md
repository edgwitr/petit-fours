# Petit Fours 実装記録と設計の経緯

2026-12-18 までの記録。以下の進捗、候補、保留事項は整理前のもの。現在の優先順位と未完了の作業は [開発ロードマップ](ROADMAP.md) を参照。

## 直近の開発結果

### 1. Patisserie ｜ 初期配線と演奏中の動作を分ける（完了）

**実装**　すべてのパッチで Gate と Velocity をつないだ場所で音量を作る。[Madeleine](https://github.com/edgwitr/petit-fours/blob/f6a902889fac7b0cdc084d57cfeef6dfe137808c/Examples/Madeleine.RPP) で 2 本の経路を弾き比べられる。

**方針**　すぐ鳴らせる入口は残す。補助が必要なら部品の追加時や初期パッチの作成時に、見えて外せる配線または明示されたモードとして設定する。利用者が外した線は、並べ替えや再読込で復活させない。複数の CV は Ratio などで組み合わせる。Charlotte の 4 本式エディタは持ち込まない。

- [x] [初期配線と発音管理の設計](Design/Patisserie.md) に鍵盤追従、Gate、Velocity、声の解放の分担を記録。REAPER で Sugar → Bowl と Sugar → Sift → Salt → Bowl の離鍵を比較した。
- [x] [FirstKeys](https://github.com/edgwitr/petit-fours/blob/f6a902889fac7b0cdc084d57cfeef6dfe137808c/Examples/FirstKeys.RPP) で空の Init から Sugar 単体と Sugar ＋ Salt を選べる。Bowl で直結音と Release が合流したときの出力を検証した。
- [x] Yeast の Gate が Off の場合と Wafer から受ける場合を MIDI と Auto で検証。並べ替えたパッチの端子を保存・再読込して比較した。
- [x] 余韻の途中で Yeast を移動しても波形と声の解放時刻が一致。REAPER の [Undo と Redo](tests/patisserie_undo.py) で 2 枠追加、Salt Control の切断、Velocity への差し替えを往復し、各段階の保存内容を照合した。
- [x] v2 も配線どおりに鳴らし、v3 で保存する。旧曲の自動ゲートと強弱は維持しない。

### 2. Charlotte ｜ 同じ部品は同じ手順で編集する（共通項目は完了）

**実装**　[Prism](https://github.com/edgwitr/petit-fours/blob/f6a902889fac7b0cdc084d57cfeef6dfe137808c/Examples/CharlottePrism.RPP) の 2 台の Sift は、どちらも Cutoff・Reso のノブ下から変調を編集できる。専用枠では既存の変調表と MATRIX を直接編集し、追加枠では従来の最大 4 本を使う。保存形式とスライダー番号は維持する。

- [x] ノブから接続を追加・調整・解除し、複数の接続を一覧で確認する。マクロの接続先から該当する Sift に移動できる。
- [x] 移動では接続を保持し、削除後に置き直すと接続は空になる。[Undo](tests/charlotte_sift_undo.py) では接続も戻る。専用枠のパラメーターとオートメーションは枠に残す。
- [x] Duo の Cutoff で移動・削除・再追加の前後にオートメーションを再生。Sorbet・Ribbon・Glaze と合わせて[再保存を検査](tests/charlotte_automation.py)。
- [x] Osc A・B の Tune・Level・Pan と最初の Flour の Level に広げた。変調元の Voice・Global と AMP / GROUP・MOD ADSR / VOICE を区別する。追加行だけにある Flour の Tone と Sift の Mix の変調は従来どおり。

### 3. Assort と共通部品 ｜ 実演で確かめる（保存・復元を確認）

[Charlotte Glaze](https://github.com/edgwitr/petit-fours/blob/f6a902889fac7b0cdc084d57cfeef6dfe137808c/Examples/CharlotteGlaze.RPP) と Assort の Mille Stripe で、マクロから接続先へ移動し、深さを変えて[通常版で保存・復元を確認](tests/macro_restore.py)。両ホストで FX の 2 本目以降が消える読み込み処理を修正した。

新しい部品や増枠は、既存の組み合わせで作れない音や具体的な制約が見つかったときに検討する。

## REAPER との連携

単体版の配置や接続には REAPER 標準の FX チェーンとパラメータリンクを使う。[Touch & Assign と Flavours](Actions/README.md) はそれぞれ独立したアクションとして維持する。

統合パネルは配布対象から外した。将来必要になったら、標準機能で手間のかかる音作りを具体例にして、Petit Fours らしい操作を改めて設計する。ラックの保存を扱う場合は描画波形、ステップ、録音素材まで含めて音を再現できるか確認する。

## 実装記録

[Recipe](Effects/Recipe.md) を REAPER の EEL2 プリプロセッサに移行。全 80 種の[単体版](Effects/README.md#単体-jsfx-の生成)、共通ラック 50 種の登録と処理分岐、Patisserie の端子とパラメータ、Charlotte の行メニュー、状態領域、行別表示、変調先と発音処理を読み込み時に展開する。

### 共通化の棚卸し（2026-12-17）

調査で見つかった課題は次の実装に入る前にここへ追記する。製品の機能計画とは別に進捗を管理する。

| 段階 | 進捗 | 内容 |
| --- | --- | --- |
| 1. 保存・配置と素材定義 | 実装済み | ラックの配置・保存・復元時の ID 検査、内蔵テーブル名と範囲を共有 |
| 2. パラメータ操作 | 実装済み | Recipe で平滑化を展開。縦ドラッグ、微調整、操作終了を共通化 |
| 3. モジュレーション接続管理 | 実装済み | 接続の更新、解除、一覧を共有。3 製品でマクロから編集先へ移動 |
| 4. ホストの内部構造分割 | 初回分割済み | Charlotte の画面を 5 ファイルに分割。Patisserie は実行計画、発音、配線 UI、部品表示、マクロ・プリセットを分離 |
| 5. Recipe の実行・描画登録 | 実装済み | Patisserie 全 18 種の実行・描画、係数準備・平滑化・共有クロック、共通 FX のモード別表示を登録。Charlotte 全 8 種の表示・24 項目のノブ・初期化・係数準備・発音を[行定義](Effects/recipe-stack-rows.jsfx-inc)に集約 |
| 6. 素材管理・検証基盤 | 初回実装済み | Ganache と 2 ホストの IR 再読込、Slice と Granita の埋め込み・外部参照・欠損復旧を共通化。[素材検証](tests/media.py) と[一括検証](tests/hosts.py)を整備。実マウスの確認は [GUI-CHECKS](GUI-CHECKS.md) に記録 |

### [Tiramisu ／ Multisampler の設計案](Design/Tiramisu.md)

[操作見本](Design/Tiramisu.html) は音を出さずに打鍵の強さと発音する層の関係を確認できる。単体版の試奏は [AfterDinner.RPP](https://github.com/edgwitr/petit-fours/blob/f6a902889fac7b0cdc084d57cfeef6dfe137808c/Examples/AfterDinner.RPP)。

- Slice は 1 素材をすぐ弾ける軽量機として維持する。Granita は粒状合成を担当する。
- A 実装済み。単体 Tiramisu の内蔵音、鍵域・強弱分割、レイヤー、ペダル、8打鍵と試奏。共用の zones、voice、Yeast を使用。
- B 初回実装済み。モノ素材の埋め込みとリンクの混在、欠損復旧、Sources、安定したゾーン ID、打鍵時の8マクロ、波形トリム。Undo と別レートでの復元を検証。実マウスでの確認は [GUI-CHECKS](GUI-CHECKS.md) に記録。ゾーン編集は右パネルに集約済み。マップは選択と試奏用。拡大と Follow が残る。
- C ステレオ、ループと継ぎ目のフェード、鍵別のラウンドロビン、ワンショット、鍵域・強弱クロスフェード、リリースサンプルを実装。分割時のフェード幅の自動調整は今後検討。
- D 実装済み。Slice を Patisserie と Charlotte の Recipe に登録。1 台 1 素材。Start と Scrub の Position を独立して変調できる。[両ホストの検証](tests/slice_hosts.py) を追加。
- 長いステレオ素材の読込負荷とメモリ使用量を測り、相対パスと移動時の復旧方法を検討する。

## Charlotte の設計と実装記録

以下の 1・2A・2B は従来の開発段階。2B の複数接続は追加行と FX まで実装済み。専用枠との操作統一は上記の「直近の開発結果」で扱う。

### 1. 共通 GUI の密度を Charlotte で試す

- 実装済み。[panel](Effects/panel.jsfx-inc) に外径約 37 の中型ノブ、サイズ別の操作範囲、変調幅と現在値、ADSR の概形表示を追加。標準ノブは外径約 55。Macro と Output は標準のまま。
- Charlotte の Slice、Cinnamon、LFO A/B、AMP・MOD の ADSR に適用。波形の高さは順に 24 → 68、44 → 84、60 → 88。実マウスでの微調整、Undo、見やすさの比較は [GUI-CHECKS](GUI-CHECKS.md) で追跡する。
- 結果を見て Assort、Patisserie、Tiramisu と単体 FX に必要な箇所だけ展開する。Sprout のように操作数が少ない画面は個別に判断する。

### 2A. Charlotte のグループと音量出力（初回実装済み）

2026-12-17。参考にした [Phase Plant の Generator Groups / Envelope Output](https://kilohearts.com/docs/phase_plant) ではグループ境界で自動加算が切れ、出力モジュールが受け取った音に音量カーブを掛けて送り出す。変調用の [Envelope](https://kilohearts.com/docs/modulation) とは別の役割。

**変更前**　[Charlotte](Effects/charlotte.jsfx) は打鍵ごとに [全行](Effects/stack.jsfx-inc) をステレオ 1 組にまとめ、AMP、ベロシティ、音量変調を掛けてから全声を合算し、共通 FX に送る。和音の各音は独立。同じ鍵の各層は AMP と後続の処理を共有する。MOD や RACK の Env で一部の Level を変調しても、AMP が閉じた後の余韻は残せない。

| 案 | 操作と音の違い | 判断 |
| --- | --- | --- |
| 各音源に ADSR を内蔵 | 個別に鳴らせるが、2 台の合計を歪ませてからまとめて音量を絞る用途には別の段が要る | 見送り |
| 同じ縦リスト内にグループを置き、出力に ADSR を持たせる | 共有したい音は同じグループ、分離したい音だけ新規グループ。処理の順序も見える | 採用 |
| 任意の端子間を配線 | 分岐と再合流に強い。接続の手数が増える | Patisserie で扱う |

- [グループ出力](Effects/group-output.jsfx-inc) を導入。16 行をグループに分け、各グループ末尾に 1 出力を常設。Yeast を共用し、声ごと・グループごとに余韻を保持する。変調元 Amp A は A を参照する。
- AMP / MOD は中央に高さ 100 で並べる。時間軸は圧縮し、減衰と余韻は指数曲線で示す。
- [Charlotte Duo](https://github.com/edgwitr/petit-fours/blob/f6a902889fac7b0cdc084d57cfeef6dfe137808c/Examples/CharlotteDuo.RPP) と [検証](tests/charlotte_groups.py) で Slice と Sift、Cinnamon の分離を確認。実マウスの Undo、発音数上限での聴感、負荷比較は [確認リスト](GUI-CHECKS.md) に残す。
- 任意位置の複数出力、グループ単位の FX 送信先、Curve Out、グループ間の経路は保留。

### 2B. Charlotte のモジュレーターと LFO（進行中）

統合する対象は変調元の追加・編集、接続先の指定、深さの調整と解除。音量出力は 2A に置き、打鍵ごとの状態と全体の状態は別に保つ。先に変調先を「対象 ID と項目」で識別できるようにし、追加行の全声共通の計算と各声固有の計算を切り分ける。複数の変調を加算する機能はその後の段階。

[Phase Plant](https://kilohearts.com/docs/phase_plant) と[変調の仕様](https://kilohearts.com/docs/modulation)を参考に、追加、一覧、波形編集、割り当てを一続きにする。配線はリストと + Mod を活かす。

2026-12-18。右下の[変調元一覧](Effects/charlotte-mod-panel.jsfx-inc)と Assign を実装。追加行の接続は行 ID と項目に紐づき、Macro はブロックごと、Global と LFO A/B はサンプルごと、打鍵に依存する変調元や RACK を含む行は声ごとに更新。FX に割り当てられるのは Macro と Global。グループ出力と変調用 ADSR は独立させ、Patisserie は端子を自由に接続する構成のまま。

1. **変調元を一か所に集める（初回実装済み）。** 固定 LFO A/B、音源 RACK、GLOBAL、MOD MATRIX に分かれた操作を下段の一覧と選択中の編集部に整理。Macro は演奏と外部制御の入口に残す。RACK の発振器は GENERATORS との役割を再検討する。
2. **追加 LFO（C〜H 実装済み）。** Hz / 拍同期、位相、連続 / 打鍵リセット、単極 / 双極、基本波形 / 自由描画を実装。[単体 Icing](Effects/icing.jsfx) と [共通処理](Effects/curve.jsfx-inc) を先に検証。[Charlotte Sorbet](https://github.com/edgwitr/petit-fours/blob/f6a902889fac7b0cdc084d57cfeef6dfe137808c/Examples/CharlotteSorbet.RPP) で Note と Free を比較できる。固定 A/B と FX 共有 Global の編集項目をどこまで揃えるかは別途検討。
3. **全体と各声の違いを明示する（初回実装済み）。** Global は音源と合算後の FX で共有、Voice は各打鍵で独立させる。Voice から合算後の FX を選べない理由を UI に表示する。プリセット交換時にどの割り当てが残るかも定義する。
4. **一つのノブに複数の変調を重ねる（追加行と FX で最大 4 本を初回実装）。** 変調元からも変調先からも接続を確認でき、符号付きの深さを個別に調整・解除できるようにする。基準値、変化幅、現在値を区別する。共有部分は Assort にも反映する。変調元同士の接続や外部トリガーは循環検査と負荷計測の後に検討する。

[Charlotte Glaze](https://github.com/edgwitr/petit-fours/blob/f6a902889fac7b0cdc084d57cfeef6dfe137808c/Examples/CharlotteGlaze.RPP) では 1 台の LFO で Slice の Scrub Position と FX の Sift Cutoff を同時に動かす。Position だけに打鍵ごとのエンベロープとベロシティを重ね、Macro 1 で両方を動かす。和音、並べ替え、削除、Undo、再読込で意図した接続と音が保たれるか確認する。

### 3. 演奏・共有と実機確認

[実機確認リスト](GUI-CHECKS.md) は各変更に関係する項目から消化する。Glaze はリズム付きで Macro 1 の動きを試せる。Patisserie の増枠や長い IR は実例と計測を基に別途判断する。

## これまでの開発と継続課題

1. **完了 ｜ Patisserie の登録・端子・パラメータ定義を共通化**
   [部品定義](Effects/recipe-pastry.jsfx-inc) から追加メニュー、入出力の信号種別、入力名、ノブと選択肢、初期値、保存値の検査を生成。REAPER で 159 項目と 11 部品のデモの再保存を確認した。
2. **完了 ｜ Patisserie の入出力を端子ごとに配線**
   [Marbling](https://github.com/edgwitr/petit-fours/blob/f6a902889fac7b0cdc084d57cfeef6dfe137808c/Examples/Marbling.RPP) で Fold の音声 A・B と Blend、鍵盤の Gate・Pitch・Velocity を使用。REAPER で 183 項目と新旧デモの再保存を確認した。枠数の変更は実例と負荷を見て決める。
   [Clockwork](https://github.com/edgwitr/petit-fours/blob/f6a902889fac7b0cdc084d57cfeef6dfe137808c/Examples/Clockwork.RPP) で MIDI に依存しない発音と CV Gate を追加。[PearlDrift](https://github.com/edgwitr/petit-fours/blob/f6a902889fac7b0cdc084d57cfeef6dfe137808c/Examples/TapiocaDrift.RPP) で絶対音程と Quantizer を追加。[SugarPulse](https://github.com/edgwitr/petit-fours/blob/f6a902889fac7b0cdc084d57cfeef6dfe137808c/Examples/SugarPulse.RPP) で Clock、Comparator、Sample & Hold を組み合わせた。
3. **Charlotte の追加行も演奏できるようにする**
   追加行の Macro 対応は完了。2 台目の Sift だけに Macro 5 を割り当て、移動・削除・再読込を確認。Cinnamon の複数配置と Position・Tune・Level のマクロ変調も実装済み。Flour の Soft / White / Air と Tone、ボイス別の Palmier を追加した。Slice と Granita は単体版の保存に対応。鍵域の共有部品を実装済み。Slice の行をまたぐ素材共有を実装。未使用素材の自動解放と波形表示を実装済み。RACK 側の発振器と GENERATORS の役割も整理する。
4. **完了 ｜ Assort と Charlotte の FX 変調を広げる**
   共通ラックに Wafer、Icing、Ratio を導入。Mille Stripe で Wafer × Macro 1 を Sift の Cutoff、Icing を Resonance に接続。両ホストで再保存し、配色以外のラックデータが一致することを確認した。
   [Charlotte Ribbon](https://github.com/edgwitr/petit-fours/blob/f6a902889fac7b0cdc084d57cfeef6dfe137808c/Examples/CharlotteRibbon.RPP) では GLOBAL の Ratio B で Cinnamon、ボイス別の Sift、合算後の Sift を同時に変調する。音源と FX を左右に並べ、同じ変調元を選べるようにした。
5. **作った音を演奏・共有する**
   Patisserie のマクロ 8 個、空の Init、Praline Keys、Marble Swirl、Cup Keys を実装。[PralineKeys](https://github.com/edgwitr/petit-fours/blob/f6a902889fac7b0cdc084d57cfeef6dfe137808c/Examples/PralineKeys.RPP) で音色と余韻を独立に操作できる。マクロごとの割り当て先一覧と対象への移動を実装。単体版と各ホストの接続をデモで検証する。

## 別枠の候補と保留事項

| 対象 | 現状と判断材料 |
| --- | --- |
| Cinnamon | 内蔵 6 種の共有、発振器ごとの選択と保存、立体表示は実装済み。次はユーザー波形の読み込みと保存方法を検討する |
| Biscuit | Crisp / Deep とパッド別指定は実装済み。追加音色やキットを検討。MIDI と Pattern の区別を維持する |
| Ganache | IR は変換後 32768 サンプル、ステレオ素材はモノ合成。長い IR とステレオ対応を別々に計測する |
| Waffle | [レイアウト案](Themes/README.md) まで。短ループの格子 UI は保留 |
| Sprout / Mint / Bloom | Sprout の軽さを維持。Bloom は Mint と異なる演奏・音作りの軸が決まるまで凍結 |
| 導入と検証 | [実機確認リスト](GUI-CHECKS.md) を消化する。作業用 RPP と配布デモを分け、現行の配線を再読込して比較する |

[FX 計画](Effects/FX.md) の第 1〜11 段階は基本機能を実装済み。音ごとの処理は発音部、長い残響などは発音後のラックを優先する。

## Patisserie で完了した部品

- [x] **Flour / Noise**　Soft、White、Air を切り替え、ボイスごとに独立したフィルターでノイズを生成する。
- [x] **Cinnamon / Wavetable**　テーブルを共有し、位相をボイスと部品ごとに分ける。Pitch と Position を個別に変調できる。
- [x] **Sift / Filter**　音声とカットオフ変調を受け、鍵盤の各音を独立して処理する。
- [x] **Whisk / Clock・Cutter / Comparator・Sprinkle / S&H**　拍や CV で値を取り込んで次の立ち上がりまで保つ。
- [x] **Pearl / Quantizer**　CV を 4 種の音階に合わせ、Sugar と Cinnamon の Absolute に送る。
- [x] **Fold / Crossfade**　2 音の混合比をボイスごとに変調する。
- [x] **Ratio / Math**　2 つの変調を符号付きで演算し、複数の変調先や別の Ratio に送る。
- [x] **Wafer / Step・Icing / Draw LFO**　単体版と Charlotte の共通エディタで 1〜16 ステップと 64 点を編集し、Note / Song を選択する。

Flour と Cinnamon の単体版は MIDI と ADSR を残し、Patisserie では共通の発音処理だけを使う。聴き比べは [GUI-CHECKS.md](GUI-CHECKS.md) にまとめた。
