# Petit Fours 開発ロードマップ

2026-12-17 棚卸し。以下の順序は提案。実装済みの機能と未決定の候補を分けて記録する。

新しいモジュールは[単体版で動作を確認してから各ホストへ組み込む](Effects/README.md#モジュールは単体版から作る)。Patisserie の追加可能な 15 種はすべて単体でも使用できる。

[Recipe](Effects/Recipe.md) を REAPER の EEL2 プリプロセッサに移行。全 80 種の[単体版](Effects/README.md#単体-jsfx-の生成)、共通ラック 50 種の登録と処理分岐、Patisserie の端子とパラメータ、Charlotte の行メニュー、状態領域、行別表示、変調先と発音処理を読み込み時に展開する。Studio は Lua で登録する。

## いまの到達点

| 製品 | できること | 次に解きたい制約 |
| --- | --- | --- |
| Patisserie | 15 種を共通 12 枠に配置。MIDI 8 声と Auto 1 声。CV Gate、絶対音程、音階補正 | 8 マクロ。各ノブに直接指定できるマクロは 1 個 |
| Charlotte Preview | 16 行の GENERATORS、6 枠の RACK、FX と共有する GLOBAL 6 枠 | 追加行の各項目は変調元 1 個まで。音源側の RACK と GLOBAL の使い分け |
| Assort | 50 FX、4 レーン、直列・並列、8 マクロ、変調 6 枠 | Ratio の入力はマクロと先行枠。FX の各項目に直接指定できる変調元は 1 つ |

## 共通化の棚卸し（2026-12-17）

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

[操作見本](Design/Tiramisu.html) は音を出さずに打鍵の強さと発音する層の関係を確認できる。単体版の試奏は [AfterDinner.RPP](Examples/AfterDinner.RPP)。

- Slice は 1 素材をすぐ弾ける軽量機として維持する。Granita は粒状合成を担当する。
- A 実装済み。単体 Tiramisu の内蔵音、鍵域・強弱分割、レイヤー、ペダル、8打鍵と試奏。共用の zones、voice、Yeast を使用。
- B 初回実装済み。モノ素材の埋め込みとリンクの混在、欠損復旧、Sources、安定したゾーン ID、打鍵時の8マクロ、波形トリム。Undo と別レートでの復元を検証。実マウスでの確認は [GUI-CHECKS](GUI-CHECKS.md) に記録。ゾーン編集は右パネルに集約済み。マップは選択と試奏用。拡大と Follow が残る。
- C ステレオ、ループと継ぎ目のフェード、鍵別のラウンドロビン、ワンショット、鍵域・強弱クロスフェード、リリースサンプルを実装。分割時のフェード幅の自動調整は今後検討。
- D 実装済み。Slice を Patisserie と Charlotte の Recipe に登録。1 台 1 素材。Start と Scrub の Position を独立して変調できる。[両ホストの検証](tests/slice_hosts.py) を追加。
- 長いステレオ素材の読込負荷とメモリ使用量を測り、相対パスと移動時の復旧方法を検討する。

## 次の開発順案 ｜ Slice 実装後

次の重点は Charlotte で「音を動かす」操作を揃えること。まず 1 画面で試し、使い勝手を確認した部品から共通化する。第 1 段階を試作中。第 2 段階以降は提案。

### 1. 共通 GUI の密度を Charlotte で試す

- 実装済み。[panel](Effects/panel.jsfx-inc) に外径約 37 の中型ノブ、サイズ別の操作範囲、変調幅と現在値、ADSR の概形表示を追加。標準ノブは外径約 55。Macro と Output は標準のまま。
- Charlotte の Slice、Cinnamon、LFO A/B、AMP・MOD の ADSR に適用。波形の高さは順に 24 → 68、44 → 84、60 → 88。実マウスでの微調整、Undo、見やすさの比較は [GUI-CHECKS](GUI-CHECKS.md) で追跡する。
- 結果を見て Assort、Patisserie、Tiramisu と単体 FX に必要な箇所だけ展開する。Sprout のように操作数が少ない画面は個別に判断する。

### 2A. Charlotte のグループと音量出力（調査・設計案）

2026-12-17。実装前に音声経路を決める。参考にした [Phase Plant の Generator Groups / Envelope Output](https://kilohearts.com/docs/phase_plant) ではグループ境界で自動加算が切れ、出力モジュールが受け取った音に音量カーブを掛けて送り出す。変調用の [Envelope](https://kilohearts.com/docs/modulation) とは別の役割。

**現状**　[Charlotte](Effects/charlotte.jsfx) は打鍵ごとに [全行](Effects/stack.jsfx-inc) をステレオ 1 組にまとめ、AMP、ベロシティ、音量変調を掛けてから全声を合算し、共通 FX に送る。和音の各音は独立。同じ鍵の各層は AMP と後続の処理を共有する。MOD や RACK の Env で一部の Level を変調しても、AMP が閉じた後の余韻は残せない。

| 案 | 操作と音の違い | 判断 |
| --- | --- | --- |
| 各音源に ADSR を内蔵 | 個別に鳴らせるが、2 台の合計を歪ませてからまとめて音量を絞る用途には別の段が要る | 見送り |
| 同じ縦リスト内にグループを置き、出力に ADSR を持たせる | 共有したい音は同じグループ、分離したい音だけ新規グループ。処理の順序も見える | 第一候補 |
| 任意の端子間を配線 | 分岐と再合流に強い。接続の手数が増える | Patisserie で扱う |

- **操作案**　最初の音源でグループと Envelope Out を自動作成。「+ Generator」は選択グループに追加。「+ Group」で独立した出力を作る。まず各グループ末尾に 1 出力を常設し、全出力を既存 FX の入口で合算する。共通 AMP の二重掛けは避け、マスター Output は残す。任意位置の複数出力、FX 送信先指定、Curve Out、グループ間の経路は別途検討。
- **表示案**　現行の AMP / MOD の高さ 23 の概形は縦方向の差を読み取りづらい。選択した Envelope Out または変調用 Env の編集面に高さ 100〜120 程度のグラフと数値を置く。非選択時はグループ名と短い要約を残す。時間軸の圧縮は明示し、減衰と余韻は実際のカーブに近づける。常時 2 面の拡大との比較も行う。
- **内部設計**　既存の Yeast を再利用。各声 × 出力 ID で状態を持つ。現在は [発音管理](Effects/voice.jsfx-inc) の発音中フラグと AMP の段階が同じセル。ゲート、ペダル、消音、声の再割り当てを分離し、全出力の余韻が終わるまで声を維持する。従来の Amp ADSR を参照する変調はどの出力を指すか明示する。グループと出力の安定 ID、保存、Undo、削除時の接続解除を先に定義。上限と 16 行の数え方は負荷と表示を見て決める。
- **検証案**　Slice の短い打音と Cinnamon の長いパッドを同時に鳴らし、打音だけに Sift を掛ける。和音、ペダル、連打、発音数超過でもパッドの余韻が途中で切れないこと。同じグループに移すと 2 音を一緒に処理できること。保存・並べ替え後も設定が別の層へ移らないこと。

### 2B. Charlotte のモジュレーターと LFO（調査・設計案）

統合する対象は変調元の追加・編集、接続先の指定、深さの調整と解除。音量出力は 2A に置き、打鍵ごとの状態と全体の状態は別に保つ。先に変調先を「対象 ID と項目」で識別できるようにし、追加行の全声共通の計算と各声固有の計算を切り分ける。複数の変調を加算する機能はその後の段階。

[Phase Plant](https://kilohearts.com/docs/phase_plant) と[変調の仕様](https://kilohearts.com/docs/modulation)を参考に、追加、一覧、波形編集、割り当てを一続きにする。配線はリストと + Mod を活かす。

1. **変調元を一か所に集める。** 固定 LFO A/B、音源 RACK、GLOBAL、MOD MATRIX に分かれた操作を下段の一覧と選択中の編集部に整理。Macro は演奏と外部制御の入口に残す。RACK の発振器は GENERATORS との役割を再検討する。
2. **LFO を必要な数だけ追加できる形にする。** まず現行の容量内で、各台に Hz / 拍同期、位相、連続 / 打鍵リセット、単極 / 双極、基本波形 / Icing の自由描画を用意する。単体と共通の処理を先に検証する。
3. **全体と各声の違いを明示する。** Global は音源と合算後の FX で共有、Voice は各打鍵で独立させる。Voice から合算後の FX を選べない理由を UI に表示する。プリセット交換時にどの割り当てが残るかも定義する。
4. **一つのノブに複数の変調を重ねる。** 変調元からも変調先からも接続を確認でき、符号付きの深さを個別に調整・解除できるようにする。基準値、変化幅、現在値を区別する。共有部分は Assort にも反映する。変調元同士の接続や外部トリガーは循環検査と負荷計測の後に検討する。

最初の実演では 1 台の LFO で Slice の Scrub Position と FX の Sift Cutoff を同時に動かす。次に Position だけに打鍵ごとのエンベロープを重ねる。和音、並べ替え、削除、Undo、再読込で意図した接続と音が保たれるか確認する。

### 3. 演奏・共有と実機確認

[実機確認リスト](GUI-CHECKS.md) は各変更に関係する項目から消化する。上の実演をリズム付きデモにし、マクロだけで音の変化を試せるようにする。Patisserie の増枠や長い IR は実例と計測を基に別途判断する。

## これまでの開発と継続課題

1. **完了 ｜ Patisserie の登録・端子・パラメータ定義を共通化**
   [部品定義](Effects/recipe-pastry.jsfx-inc) から追加メニュー、入出力の信号種別、入力名、ノブと選択肢、初期値、保存値の検査を生成。REAPER で 159 項目と 11 部品のデモの再保存を確認した。
2. **完了 ｜ Patisserie の入出力を端子ごとに配線**
   [Marbling](Examples/Marbling.RPP) で Fold の音声 A・B と Blend、鍵盤の Gate・Pitch・Velocity を使用。REAPER で 183 項目と新旧デモの再保存を確認した。枠数の変更は実例と負荷を見て決める。
   [Clockwork](Examples/Clockwork.RPP) で MIDI に依存しない発音と CV Gate を追加。[PearlDrift](Examples/PearlDrift.RPP) で絶対音程と Quantizer を追加。[SugarPulse](Examples/SugarPulse.RPP) で Clock、Comparator、Sample & Hold を組み合わせた。
3. **Charlotte の追加行も演奏できるようにする**
   追加行の Macro 対応は完了。2 台目の Sift だけに Macro 5 を割り当て、移動・削除・再読込を確認。Cinnamon の複数配置と Position・Tune・Level のマクロ変調も実装済み。Flour の Soft / White / Air と Tone、ボイス別の Palmier を追加した。Slice と Granita は単体版の保存に対応。鍵域の共有部品を実装済み。Slice の行をまたぐ素材共有を実装。未使用素材の自動解放と波形表示を実装済み。RACK 側の発振器と GENERATORS の役割も整理する。
4. **完了 ｜ Assort と Charlotte の FX 変調を広げる**
   共通ラックに Wafer、Icing、Ratio を導入。Mille Stripe で Wafer × Macro 1 を Sift の Cutoff、Icing を Resonance に接続。両ホストで再保存し、配色以外のラックデータが一致することを確認した。
   [Charlotte Ribbon](Examples/CharlotteRibbon.RPP) では GLOBAL の Ratio B で Cinnamon、ボイス別の Sift、合算後の Sift を同時に変調する。音源と FX を左右に並べ、同じ変調元を選べるようにした。
5. **作った音を演奏・共有する**
   Patisserie のマクロ 8 個、空の Init、Praline Keys、Marble Swirl、Cup Keys を実装。[PralineKeys](Examples/PralineKeys.RPP) で音色と余韻を独立に操作できる。マクロごとの割り当て先一覧と対象への移動を実装。次は単体版・各ホスト・Studio の接続をデモで検証する。

## 別枠の候補と保留事項

| 対象 | 現状と判断材料 |
| --- | --- |
| Cinnamon | 内蔵 6 種の共有、発振器ごとの選択と保存、立体表示は実装済み。次はユーザー波形の読み込みと保存方法を検討する |
| Biscuit | Crisp / Deep とパッド別指定は実装済み。追加音色やキットを検討。MIDI と Pattern の区別を維持する |
| Ganache | IR は変換後 32768 サンプル、ステレオ素材はモノ合成。長い IR とステレオ対応を別々に計測する |
| Waffle / Studio | Waffle は [レイアウト案](Themes/README.md) まで。Touch & Assign と Mod links は実装済み。新しい操作に価値がある場面を選び、短ループの格子 UI は低優先に置く |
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
