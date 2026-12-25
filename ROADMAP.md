# Petit Fours 開発ロードマップ

2026-12-25 更新。**第一期の設計課題は完了。第二期は①物理モデリングと② Patisserie 全体の再設計調査を並行中。** 試聴の合間に[プロジェクト構造の改善](#第二期の並行作業とプロジェクト構造の改善)を進める。分野別の残件と配布前の確認は引き続き追跡する。

[実装記録](DEVELOPMENT-HISTORY.md) ｜ [実機確認](GUI-CHECKS.md) ｜ [検査の実行](tests/README.md) ｜ [制作・試奏のルール](AGENTS.md) ｜ [操作の棚卸し](Design/Simplicity.md) ｜ [製品比較の記録](Design/ProductAudit.md)

## 開発順

| 区分 | 進め方 |
| --- | --- |
| 第一期・完了したサブ項目 | 計測器 → Waffle の初期パネル → Wet/Dry → ゲインリダクション → Waffle の読み込み |
| 第一期・完了した[本筋](#設計理念から見直す七つの課題) | 端子仕様、Charlotte の専用枠撤廃、発音部品の編集、Waffle の操作、素材の再利用、録音処理の整理まで完了 |
| 分野別の課題 | [エフェクト](#音作りに使うエフェクト) ｜ [作曲と連携](#音楽を組み立てる部品) ｜ [Lua 設定とモーダル操作](#lua-設定とモーダル操作) ｜ [素材管理](#素材をプロジェクトと一緒に持ち運ぶ) ｜ [制作画面](#制作画面とクリップ) ｜ [物理モデリング](#物理モデリング) |
| 製品仕様が固まったら | [音色とデモの制作・配布確認](#演奏導入リリース) |

### 第二期　楽器の音と制作の部品

1. **進行中**　[物理モデリング](#物理モデリング)。Mallet は音板 4 種を試作済み。Pudding Piano は AT を基準に C6 の立ち上がりを次回試聴する。Cello と Bow は一旦保留。
2. **調査・設計中**　[Patisserie 全体の見直し](#patisserie-の再設計)を進める。[MIDI の拡充候補](#音楽を組み立てる部品)は単体利用と内部配線を別々に評価する。単体は同梱 FX と Tapioca の MIDI Snap を活用。
3. **その後**　採用した部品を実際の曲で検証し、[音色・デモと配布](#演奏導入リリース)へつなぐ。Pantry の移設確認、Lua のキー対応表、Waffle の実出力測定は分野別に残す。新しい制作画面を前提にしない。

### 第二期の並行作業とプロジェクト構造の改善

2026-12-24 に cb22dca を点検。まず統合試験の参照を直し、共通部品の変更を複数のホストで検証できるようにする。製品を使う人に Python や生成手順を追加しない。

#### 1. 検査用ファイルを製品から分離する

- [x] [LocalProject](tests/probe_project.py) に 15 本の生成処理を移行。[18 条件](tests/local_projects.py)を各 2 回生成し、製品側の Effects が変わらないことを確認。
- [x] [統合試験](tests/hosts.py) は子の検査 6 件と依存ファイルを集め、同名で内容が違えば停止。子フォルダを破棄後、インストール済み製品 4 本を含む全 10 件を REAPER 7.86 で開き直した。全ラックの数値再測定は別途行う。
- [x] 統合試験、Patisserie、FX 比較、ラック負荷、発振器検査を移行。MIDI 比較を含む計 25 条件を各 2 回生成。製品側への書き込みなし。
- [x] Biscuit・Meter・Nougat・Pattern・Keys・Sources の画面とリンク検査を LocalProject に移行。7 条件で旧版と検査用 JSFX が一致し、リンクと Biscuit の RPP は検査用 JSFX の参照先だけ変更。全 53 条件を各 2 回生成し、製品側の変更なし。
- [x] 保存・Undo・素材関連の残り 10 本を LocalProject に移行。2026-12-25 に全 69 条件を各 2 回生成し、製品側の変更なし。[IR 移設試験](tests/portable_ir.py) は REAPER 7.86 で元 WAV を退避後、相対・絶対パスとも開けない状態で復元を確認。
- [x] 画面とリンクの 6 本（7 条件）を REAPER 7.86 で保存・再読込。Biscuit・Icing・Nougat は[製品コードで再保存](tests/panel_restore.py)して照合。Cinnamon の点編集と Patisserie の配線編集は Undo・Redo 後の保存値が一致。[実機記録](GUI-CHECKS.md#画面とリンクの再読込2026-12-25)
- [ ] Cinnamon の波形置換、Tiramisu の Undo と素材の履歴サイズ、IR 移設以外の素材検査を移行後の構成で再確認。

#### 2. 製品定義とホストの重複を減らす

- [x] Almond の減衰式を [additive](Effects/additive.jsfx-inc) に集約。Torte・Charlotte・Patisserie の旧式と引数置換後の式を照合し、48 / 96 kHz、0・12・100% の計 18 条件で係数一致。平滑化と保存値は従来どおり。
- [x] [ingredients](Effects/ingredients.jsfx-inc) に Cacao・Almond の表の位置計算を集約。[両ホスト](tests/ingredients.py) で各 9 通りと Ice を検査し、新規・保存後の再読込とも各 19/19。保存 ID とノブ位置は維持。

#### 3. モジュール間の依存関係を確認する

- [x] 配布検査と試験生成で [import・include の探索](tests/native_source.py) を共用。欠落経路を表示し、入れ子の欠落と同名衝突を[独立検査](tests/local_projects.py)で確認。
- [x] 95 製品で変更前後の依存先が一致。[配布検査](tests/package.py) で間接参照も含め capture を Tart・Granita、impulse を Ganache・Charlotte・Assort に限定。

#### 4. ファイルと文書の置き場所を揃える

- [x] 開発順には現在の比較基準と次の判断を残し、ピアノの試作履歴は[実装記録](DEVELOPMENT-HISTORY.md)、検査の入口は[検査手順](tests/README.md)に集約。
- [x] [登録手順](Effects/README.md#recipe-への登録) に文書の役割を明記。製品名・保存 ID の正本は [Recipe](Effects/Recipe.md)。製品名、ホスト ID、リンクは製品・配布検査で確認。

### 標準機能の棚卸し

**REAPERそのものを、Petit Foursの最大の共通モジュールとして扱う。**

[標準プリセットの移行](Design/Presets.md)に続き、以下の 5 件を比較した。[実機結果と判断の根拠](GUI-CHECKS.md#標準機能の棚卸し)を参照。

- [x] **計測器**　Scale を廃止し、[Soundcheck](Examples/Soundcheck.RPP) は同梱の Loudness Meter に移行。逆相でも左右のパワーを測れる Loupe と IR 用の FFT 処理は維持。
- [x] **Waffle** はクリップランチャーに限定。統合パネル・Device Rack・独自 Routing を撤去。素材の取り出しは単独の Extract Media に残す。
- [x] **Wet/Dry**　Crumb で標準 Wet と独自 Mix を比較。音色固有の比率とラックの個別調整は Mix に保存し、FX 全体の混合は REAPER に任せる。
- [x] **ゲインリダクション**　Press・Shell・Crown・Shard の単体版で既存の減衰量を REAPER に通知。製品を開いたまま dB 値を読める表示も残す。
- [x] **クリップの読み込み**　既存の Take は[標準 API](Actions/waffle/performance.lua) で取り込み、空のアレンジからの読み込みと長尺 WAV の先読みは[ファイルを直接扱う](Actions/waffle/bank.lua)。仮アイテムは標準 MIDI 編集時に限定する。

## 設計理念から見直す七つの課題

- **Patisserie** は端子をつないだとおりに鳴る。表示順で音を変えない。初期配線は見えて外せる。Gate・Velocity の暗黙処理は廃止済み。複数の CV は Ratio などで組む。[設計](Design/Patisserie.md) と [配線試験](tests/patisserie_gui.py) を回帰確認に使う。12 枠の拡張は具体的に収まらないパッチと負荷を見て判断する。
- **Charlotte** は音源を足すとすぐ弾けるシンセ。グループ内は上から自動で加算・処理し、発振器どうしは表示順を問わず接続する。移動しても接続は部品を追う。
- **Assort** は 50 種の FX を 4 レーンに組み、8 マクロで演奏する。Charlotte と合算後の FX 処理を共有する。両ホストで FX の 2 本目以降の変調が消える問題を修正し、[保存・復元を検証済み](tests/macro_restore.py)。
- 新しい部品は[単体版から作る](Effects/README.md#モジュールは単体版から作る)。DSP、単位、ノブ、Undo、保存の検査を共有する。配置と接続は製品ごとの操作に合わせる。

### 判断の基準

**コードが短いことと、部品が小さいことは別。** 100 行で使い方まで決めてしまう部品と、300 行で単独でも自由に組み合わせても使える部品なら、後者を選ぶ。

[設計理念](README.md#petit-fours-の設計理念)に照らして、機能を増やすときも、共通化するときも、次の三つを問う。

- **mini.nvim** — 必要な部品だけを取り出し、短い設定で自分の制作手順を作れるか。
- **Kilohearts** — 単体で覚えた操作や音作りを、そのままホストに持ち込めるか。
- **モジュラー** — 何をどこにつなぎ、どの順で動かすかを使う人が決められるか。

残したいのは、Assort と単体 FX の共通 Recipe、Charlotte の追加直後から弾ける自動配線、Patisserie の見えて外せる配線。Pudding の楽器ごとの独立性、TrackSearch・TrackSets の引数だけで呼べる手軽さ、テーマを導入しなくても使えることも守る。

当初の 7 件のうち、Clips の画面分離と旧 Waffle の単独操作は、統合パネル廃止後の第 3 節にまとめた。[Lua での操作](Actions/README.md#lua-で操作を組み合わせる)と[画面なしの演奏](Actions/README.md#画面なしで演奏する)が現在の入口。

以下は 2026-12-21 の[点検時点](https://github.com/edgwitr/petit-fours/tree/2a6ece4)での課題。★ は理念との隔たりの大きさを示す。作業は依存関係を考えて上から進め、各項目の操作例が通ったら完了とする。

### 1. 同じ端子には同じ信号をつなげる

- [x] ★★★ **[Patisserie](Effects/patisserie-voice.jsfx-inc) の Pitch を揃える。** [端子と信号の共通仕様](Effects/Recipe.md#patisserie-の端子と信号) に従い、Pitch を絶対音程、FM を相対変調に統一。Gate と Trigger の違い、Audio と CV の用途、未接続時の動作も明記した。
  - [実機試験](tests/patisserie_gui.py) で Tapioca から Sugar・Cinnamon・Cacao・Almond・Ice・Oat に同じ音程を送り、モード変更なしで C4・C5・MIDI 0 を確認。Oat は C4 で原速。Sugar・Cinnamon は Pitch を外して FM で A4 から A5 に移調できた。
  - [保存試験](tests/patisserie_file.py) は旧配線の変換を含む 70 件が一致。v4 から旧 Absolute の入力を外すと Note に戻る。

### 2. 部品を置いた順番で、できることが変わらないようにする

- [x] ★★★ **[Charlotte](Effects/stack.jsfx-inc) の専用枠を撤廃。** v16 で全 16 行の割り当てと変調を共通化。[5 種の発振器](Effects/oscillator-links.jsfx-inc) をグループをまたいで接続できる。

#### 発音部品の自由度

- [x] ★★☆ **[Cacao・Almond](Effects/ingredients.jsfx-inc) の音作りを両ホストで共有。** Cacao は接続と周波数比、Almond は倍音の分布と傾きを各 3 × 3 通りから選べる。初期音は維持し、個別の精密調整は Truffle と Torte に残した。[実機試験](tests/ingredients.py) で発音と設定の保存・復元を確認。

### 3. 画面を開かずに制作手順を組めるようにする

- [x] ★★★ **[Waffle](Actions/Waffle.lua) の演奏を画面から切り離した。** [キー割り当て](Actions/waffle/clip_keys.lua)は任意の行とシーンに対応。[共通の演奏操作](Actions/waffle/launcher.lua)を別の ReaScript から呼べる。試験曲専用の条件と読み込みは tests に移した。

### 4. 素材を製品の外でも使えるようにする

- [x] ★★★ **[Extract Media](Actions/README.md#extract-media) から録音素材を取り出す。** Oat・Ice、Tart・Granita、Tiramisu の保存形式を変えず、別の曲で新規トラック作成と float WAV 出力を共通化。元 WAV を外して[実機で確認](GUI-CHECKS.md)。
- [x] ★★☆ **[Tart と Granita](Effects/capture.jsfx-inc) の共通処理を絞る。** 録音・保存・MIDI・エンベロープを共有。Tart は Oat、Granita は Ice だけを読み込む。[実機で録音と再読み込み、変更前後の波形を確認](GUI-CHECKS.md#tart-と-granita-の再生処理)。

## 分野別の課題

### 音作りに使うエフェクト

[現行の単体・ラック対応表](Effects/FX.md) と [Kilohearts の製品群](https://kilohearts.com/products/kilohearts_subscription) を照合。公開されている操作と用途を参考に、必要な処理を独自に設計する。REAPER 同梱 FX と既存の組み合わせを先に試す。単体・Assort・Charlotte で計算とパラメーターを共有し、試聴前に無音、急変、左右、保存、処理負荷を確認する。

#### 先に数値で確かめるもの

- [x] **位相分散**　[Disperser](https://kilohearts.com/products/disperser) を参考に [Ribbon](Effects/ribbon.jsfx) を追加。固定角を指定する同梱 Phase Rotator、原音と混ぜて谷を動かす Twist と使い分ける。[実測](GUI-CHECKS.md#ribbon-の位相分散2026-12-25)は単体・両ラックで一致。
- [ ] Ribbon をキックとベースで試聴し、Center と Q の初期値、低域での余韻、ピークの変化を評価する。
- [x] **上下方向の圧縮と伸張**　[Dynamics](https://kilohearts.com/products/dynamics)  を参考に [Meringue](Effects/meringue.jsfx) を追加。Press のニーを共通化し、強音で持ち上げを即時解除する検出器を Trifle と共有。持ち上げは最大 24 dB、−72 dB から弱めて −90 dB で止める。
- [x] **3 帯域の圧縮**　[Xfer OTT](https://xferrecords.com/freeware) と [Live の Multiband Dynamics](https://www.ableton.com/en/manual/live-audio-effect-reference/) を参考に [Trifle](Effects/trifle.jsfx) を追加。120 Hz と 2.5 kHz で分割し、帯域ごとに左右連動。Nougat は 2 帯域版として維持。[検査結果](GUI-CHECKS.md) に原音一致と境界の測定を記録。
- [x] FX の検索名とラック選択メニューを機能名優先に変更。旧ファイル名と保存 ID を維持。
- [ ] Meringue と Trifle をドラムや残響の長い素材で音量を揃えて試聴し、アタック、余韻、ノイズの持ち上がりと初期値を評価する。
- [x] **高速ダッキング**　[Compactor](https://kilohearts.com/products/compactor) を参考に、Press の単体・Assort・Charlotte に Instant 3/4 を追加。同梱 MIDI EQ Ducker は MIDI 入力を使う。ここではラック内の音声キーと前段の遅延補正を共用し、先読みなしで処理する。[Duck との比較](GUI-CHECKS.md) を記録。
- [ ] キックとベースで Instant 3/4 と通常の Duck を聴き比べ、急な減衰によるクリックと Release の戻りを確認する。
- [x] **帯域別レーン**　[Multipass](https://kilohearts.com/products/multipass) を参考に Assort と Charlotte に 3 Band を追加。共通の 2 分割点で A〜C に低・中・高域を送り、D は合流後に処理する。同梱 3BandSplitter / Joiner と並列 Strudel を比較し、[素通し、遅延補正、保存を検証](GUI-CHECKS.md)。
- [ ] 3 Band をドラムとベースで試聴。隣の帯域への漏れ、低域だけを圧縮したときの境界、高域を歪ませたときの出力、モード切り替え時のクリックを確認する。
- [x] **Tape Stop**　[Mochi](Effects/mochi.jsfx) を単体と両ラックに追加。Tatin、Bonbon と録音領域と補間読み出しを共用。トラック全体の再生速度を変えず、レーンごとに停止と再始動を操作できる。[速度、折り返し、切替時の測定](GUI-CHECKS.md) を記録。
- [x] **拍同期の音量変調**　Sugar Pump と Sugar Gate を追加。Icing と Sesame から Salt を動かし、両ラックで出力を測定。
- [x] **[Shaper](https://kilohearts.com/products/shaper) 系の描画**　同梱の waveshapers/graphdist と Liteon/waveshapermulti を調査。Marzipan は 1 枚の曲線を単体・両ラックで編集できる。Caramel の 2 倍処理を共用し、[倍音、直流、折り返し](GUI-CHECKS.md) を測定。
- [x] **Cocoa Dust**　3 Band の高域に Marzipan を入れたプリセットを追加。
- [x] **[Shaper Table](https://kilohearts.com/products/shaper_table) 系の補間**　Marzipan は 4 枚の独立編集と連続補間に対応。Almond Swirl は両端の間を直線補間し、Praline Arc は中間の 2 枚にも別の形を使う。
- [x] **[Kickstart 2](https://www.kickstart-plugin.com/) 系の再始動**　両ラックの Icing に Song、Key 3/4、MIDI を用意。Sugar Key と Sugar Note を追加。既存の 3 Band で処理する帯域を選べる。
- [ ] Sugar Key の検出漏れと Sugar Note の連打時の戻り、Praline Arc の音量差を試聴する。
- [x] [Fold と Silk を 12 条件・4 構成で比較](GUI-CHECKS.md)。16 サンプル遅延の 4 倍処理を Caramel・Marzipan・Brioche に採用。
- [ ] Fold を強く駆動したときに端点で出力がゼロになる影響を、自由描画と比較する。
- [ ] Marzipan の Fold と自由描画で高域の折り返しや編集中のクリックを試聴する。Cocoa Dust は音量を揃えて原音と比較する。
- [ ] Mochi の再始動時の原音への戻り方と、Sugar Pump / Sugar Gate の拍頭のクリック、変調の深さを試聴する。

#### 100 製品の整理

- [x] 共通ファイル 165 件の参照元を追跡し、未使用の旧マトリクス処理を削除。両ラックの固定レコードの保存・復元を共通化。配布検査に未参照ファイルとボタン引数の点検を追加。
- [x] [55 種の操作差と DSP 負荷](GUI-CHECKS.md)を点検。単体・ラックの操作項目を双方向に検査し、1 枠の書き込み範囲と 24 枠の処理時間を測定。歪み処理と帯域フィルターを共通化。
- [x] Charlotte 8 声に外部キー・長い遅延・ステレオ IR を組み合わせ、[実再生の CPU と RAM](GUI-CHECKS.md) を測定。切り替えと定常処理を分け、波形の段差・連続無音・再生位置を追跡。
- [x] IR 読み込み、FFT 準備、24 枠の設定、初回のサンプル処理を分けて測定。カーネル準備とディレイの初回書き込みを軽量化。
- [x] [IR と 24 枠の同時切り替え](GUI-CHECKS.md)で初回の PCM コピーを省き、再生中のリスト読込・正規化・FFT・ラック起動を分散。2 秒と 8 秒のステレオ IR で Mix 復帰までを計測。
- [ ] 長い IR の再選択と Pantry 同期時の読込・転送を測る。先読みなしの入力監視でデバイスの欠落も確認する。

#### 既存の部品で試すもの

| 参考にするもの | 最初の試作と採用の判断 |
| --- | --- |
| ShaperBox・Gross Beat | 音量変調と独立した時間操作を検討する |
| RC-20・Faturator・Decapitator・Saturn | Blancmange、Crumb、Toffee、Mousse のラック音色から試す。入力強弱を保つ歪みと帯域別の歪みは別に比較する |
| Ladder Filter・Nonlinear Filter・Phase Distortion | Sift との共振の違い、自己発振の上限、入力による位相変調を確認。採否には試聴が必要 |
| Ensemble・Dual Delay・Channel Mixer・3-Band EQ | Ripple、Madeleine、Spatula、Coulis と標準 FX で不足する操作を絞る。Slice EQ・Carve EQ 相当の多バンド編集は ReaEQ と比較してから決める |
| [Filter Table](https://kilohearts.com/products/filter_table)・Supermassive・Soothe2・Gullfoss | 周波数応答の補間、長い拡散残響、共振抑制、周波数バランスの自動補正を別々の研究課題とし、CPU 負荷と遅延を測ってから採用する |

### Patisserie の再設計

- [x] [The Grid・REAKTOR Blocks・Primary と現行実装の比較](Design/Patisserie.md#patisserie-全体の再設計調査)。端子の役割、処理のタイミング、声の範囲、画面操作を分けて検討する。既存の計算部品と配線検査を再利用する。
- [x] **信号の分岐**。7 音源の Out と Raw を分離。Icing → Sift → Cinnamon FM も接続可能。通常版 468 件、64 枠の検査版 189 件、旧版を含む保存試験 80 件が一致。
- [x] **一つの枝に Sift を挿入**。接続済みの入力から Insert Sift。空き枠と配線を検査し、他の分岐を維持する。
- [x] [Gate と CV の配線案 5 通り](Design/Patisserie.md#数値の運び方と端子の役割)を静的に比較。Plate Gate のブロック判定と Cutter のしきい値を数値モデルで比較した。
- [x] Ratio の A・B で MIDI Gate を受ける。追加は 2 組、出力は CV のみ。通常版と 64 枠版の配線・保存試験を追加。
- [ ] **次の検証**。Ratio の入力と Route to、ペダル・再打鍵、保存再読込、Sift 経由の直流、切替時のクリック、実際の Undo / Redo を確認。
- [x] [声の範囲と部品交換の境界](Design/Patisserie.md#声の範囲と部品交換の境界)を整理。24 種の端子を集計し、共有クロックと声別カウンターの途中参加をモデルで比較。
- [x] **部品交換**。配線候補と確定処理を分離し、[Replace](Design/Patisserie.md#交換で守るもの) を追加。24 種の入力と設定を共有キーで照合し、同じ ID のまま交換。解除する配線やマクロを事前表示する。
- [ ] **交換の実機確認**。通常版・64 枠版で満杯時の交換、キャンセル、素材とマクロ、保存再読込、Undo / Redo、余韻中の交換、下流の保持値を確認。Chocolat と Whipped Cream の通常幅・狭い幅を確認し、一覧と配線図の操作を比較する。
- [ ] **声の前後を分ける**。既存の Song 位相を再利用し、鍵盤を弾く前から走る Millet と声別の Millet を比較。[Notes 端子](Design/Patisserie.md#第二期の設計案-notes-端子)から和音生成・分散・確率へ進む。詳細は次節。
- [ ] **再利用と負荷**。部分回路の複製と入出力の公開を試す。1 / 8 声で計測し、枠数、ステレオ化、明示的な遅延を伴う帰還は必要性に応じて判断する。

### 音楽を組み立てる部品

次の順に小さく比較する。共通化するのは計算やデータの意味。MIDI の発音・消音、CV の連続値、Gate の立ち上がりは受け側で扱う。Lua と JSFX にまたがる場合は同じ入力と期待値で検査する。全候補を製品化する前提は置かない。

1. **MIDI**。REAPER 7.86 の[同一入力による無音比較](tests/midi_compare.py)。チャンネル 2 の 61・62 と 3 の 61 を保持し、離鍵と CC64 を送った。以下はイベント比較に基づく判断。タイミング精度と確率の分布は未測定。

   | 用途 | 単体の判断と設定例 | Patisserie 内部での判断 |
   | --- | --- | --- |
   | 分散和音・和音生成 | 単一チャンネルなら同梱 Arpeggiator の Up、Rate 1、Chorderizer の +4 / +7。どちらも今回の出力は ch 1。 | 優先。和音全体を声の割り当て前に加工する。 |
   | 音階補正 | Map To Key の C では 3 音とも ch 1 の 62。複数チャンネルを保持する用途に単体 [Tapioca](Effects/pearl.jsfx) の MIDI Snap を採用。同じ ch の同音だけを束ねた。Patisserie とは [音階と最近音の計算](Effects/pitch.jsfx-inc) を共有。 | 既存の声別 CV 補正は維持。分散前の和音補正は別途検討。 |
   | 強弱・タイミング | 同梱 Velocity Control の倍率 0.5 で 83 → 41、87 → 43。揺らぎは Velocity and Timing Humanizer、一定の遅れは MIDI Delay の 50 ms。 | 強弱は既存の CV 演算を先に試す。発音時刻の移動は Notes の予約処理待ち。 |
   | 反復 | 同梱 Note Repeater の Size 1 beat。出力は ch 1。複数 ch の反復は保留。 | 分散とクロック・再発音を共有できるか検証。 |
   | 振り分け | 同梱 Note Filter の下限 62、CC 通過。特定音の移送は Route Note To Channel で 61 → ch 5、トラック間は標準 Send。 | Notes の分岐と条件付きの振り分けを区別。後者は用途待ち。 |
   | 確率 | 自前のステップ列には Megababy の確率指定を使う。空パターンでは入力が通過。外部入力を確率で間引く処理は用途待ち。 | 優先。Gate の間引きと押鍵単位の採否を分ける。 |

   - [x] [Notes の設計](Design/Patisserie.md#第二期の設計案-notes-端子)と[無音の参照モデル](tests/notes.py)。標準 FX を前段に挿せるだけでは内部の要件を満たした扱いにしない。
   - [x] [MIDI と Notes の比較](Design/Patisserie.md#midi-と-notes-の比較)。3 鍵の離鍵順を 4 条件 × 6 通り比較。直結は既存 MIDI、加工時だけ発音 ID を添える案を実機検証の第一候補とする。端子は Notes 一つで、Gate は声の割り当て後に作る。
   - [x] [既存方式と反例](Design/Patisserie.md#gate-と-cv-の統合を判断する)。Bitwig・VCV Rack・REAPER・CLAP を調査。[型としきい値の比較](tests/gate_design.py)ではRatio 変更後の統合で増える 47 組が 2 端子に集中。Gate 専用の伝送は増やさず、端子名と型は暫定維持。
   - [ ] **信号の分岐と合わせて実機比較**　同じ声での 5 ms の切れ目、同一サンプルの再打鍵、ペダル保持を 48 / 96 kHz で試す。生の状態・平滑値・声の世代を記録し、Salt のクリック、Oat の発音回数、Yeast の再開、Plate の出力を照合する。
   - [ ] 任意 CV → Plate Gate を検査用コピーで開放。Cutter 経由と比較し、操作数・誤接続・既存パッチの出力・保存復元を確認して型の統合範囲を決める。しきい値の変更とは分ける。
   - [ ] Keyboard → Voices の直結・切断、型と循環の拒否、保存復元を JSFX で確認。次に和音生成を挿し、同音の逆順離鍵、ペダル、発音枠の再利用を実機検証。
   - [ ] 分散・確率と共通クロックを試し、再配線時の消音と負荷を測る。単体 MIDI Snap の再打鍵は既存曲で確認。
   - [x] MIDI Snap の出力 6 イベントが一致。離鍵まで補正先を固定。内部試験でモード変更、再打鍵、別バス、ポリフォニック・プレッシャー、All Notes Off も検査。
   - [x] [ユークリッドリズム](Actions/waffle/rhythm.lua) の打点と MIDI 変換を分離し、[Waffle の読み書きで検査](tests/rhythm.lua)。1〜128 分割、休符、全打、回転を含む。単独の Lua 試作。
   - [x] [Rhythm](Actions/README.md#リズムを作る) から Waffle の空セルと標準 MIDI アイテムへ出力。[REAPER 7.86 の無音試験](tests/rhythm_reaper.lua) で Biscuit の 13 分割 5 打を 960 PPQ で比較し、ティック単位の丸めを統一。既存セル・アイテムの保護、Undo / Redo、保存後の再読込を確認した。音声の比較は未実施。
2. **モジュラー**
   - [x] Poppy → [Millet](Effects/millet.jsfx) でユークリッドリズムと分周、[Sieve](Effects/sieve.jsfx) でゲートの論理演算。単体版と Patisserie で処理を共有。[実機検査](GUI-CHECKS.md) で再開、先頭、負の回転、Reset を確認。
   - [x] Patisserie の Icing は新規追加時に Song。Millet の Follow は Song の Poppy 直結・Reset なしで曲位置に追従。Note は鍵ごとに数える。
   - [ ] 両サイズで Follow の途中再生、停止・再開、ループ、途中打鍵、保存復元と表示を実機確認。
   - [x] [任意の打点と信号切替](Guide.md#好きな打点を描き音程を切り替える)。Sesame と Poppy を Sieve の AND で組み合わせて隣接打点を分離。音声は Fold、CV と Gate は Scoop で切り替える。Molasses で上昇・下降の速度を指定する。
   - [x] [Syrup と Peel](Guide.md#音量や打点で音色を動かす) を Patisserie に追加。声ごとの音量追従、4 区間の再トリガー、離鍵後の完走、マクロと配線の保存を検査。
   - [x] Patisserie の [追加メニュー](Guide.md#部品と配線) を用途別 4 列に整理。配線例を REAPER 標準プリセット PF Honey Steps に収録。
3. **製品間の連携**
   - [x] [Biscuit のパターン](Actions/README.md#biscuit-のパターンを書き出す) を標準 MIDI アイテムと Waffle に渡す。アクセント、ゴースト、Swing、Undo / Redo と保存を実機で照合。
   - [x] [Waffle の WAV](Design/Waffle.md) を media.lua 経由で Tart・Granita に取り込む。[実機検査](tests/clip_instruments.lua) で Undo / Redo と保存後の PCM を照合。
   - [x] [Patisserie の CV・Gate](Guide.md#cv-と-gate-を後段の-fx-に送る) を Plate から後段 FX へ渡す。REAPER 標準リンクの保存・再生を[実機で確認](tests/patisserie_out.lua)。
   - [Honey Room](tests/honey_room.lua) はマクロ連動・音量追従の検証専用。Charlotte と Assort のチェーンは標準機能で解決できない課題が出るまで保留。
4. **Lua の制作手順**
   - [x] Track Search・Track Sets・FX Flow に続き、[Favorite FX](Design/SmallActions.md#お気に入り-fx-の挿入案) で選択トラックに不足する FX を追加。改名・バイパス・再実行・Undo / Redo を確認。
   - [x] アイテムと MIDI ノートは [REAPER 標準の絞り込み](Actions/README.md#アイテムと-midi-ノートを探す) を使う。候補を先に表示し、0 件なら選択を更新しない。
   - [x] [Set FX](Actions/SetFX.lua) でスロットの異なる同一 FX のノブを揃え、1 回の Undo / Redo を[実機確認](tests/set_fx_reaper.lua)。

### Lua 設定とモーダル操作

**音作りと同じように、制作環境も小さな部品から組み立てる。** mini.nvim に倣い、使いたい機能だけを短い Lua 設定で組み合わせられるようにする。REAPER 本体の設定や個人のショートカットはそのまま使えるようにする。

- [x] [Lua の入口](Actions/init.lua) から、演奏キーやモード、FX の別名、単独アクションを設定する。
- [x] Waffle の [MOVE と LIVE](Actions/README.md#移動と演奏を切り替える) を選択式にし、[移動・演奏・終了](tests/clip_manual.lua) を検査。
- [x] **Waffle 内の操作。** [標準操作との比較](GUI-CHECKS.md#waffle-の検索と標準操作2026-12-23) を実施。トラック管理は標準の Track Manager、セル移動は選択行からの起動と / 検索。MIDI エディターと標準入力欄を優先する。
- [x] [本体の移動モード](Actions/README.md#reaper-本体の移動モード) を標準 Alt-16 で切り替え、選択行から Waffle Keys をクリックなしで起動・演奏・終了。
- [ ] 本体と Waffle のモーダル設定は個人環境で一旦無効。PC キーボードの MIDI 演奏は後日実装。本体の Normal から演奏に入るキーは暫定 `m`（Music）。`i` は編集用に留保。Waffle 内の MIDI 編集キーは維持。
- [ ] Vim のキー一覧にモードごとの意味と Petit Fours での対応を記す。REAPER 標準操作・独自操作・未割当・競合を区別する。
- [ ] 右ドックのまま初回フォーカスを得る手段が見つかれば再検証。実キーボードの Shift+N、日本語 IME、他 OS も確認する。

### 素材をプロジェクトと一緒に持ち運ぶ

お気に入りは標準プリセットに保存し、通常の制作に追加の Lua を要求しない。以下の順に進める。

1. [x] 過去の曲から取り出す操作を Extract Media に限定し、Biscuit・Waffle と共有する処理は media.lua に分ける。Pantry は共通素材庫の名前にする。
2. [x] [素材を保存する単体 5 製品とラック 3 製品の Undo 容量](Design/Media.md#素材を持つ全8製品のundo容量) を実測。別 FX の編集 3 回で最大構成の Tiramisu は 41 → 164 MB、別トラックで編集すると 41 MB のまま。
3. [x] プリセットの自立性と Undo 負荷を両立する方法を比較する。複数台、リンク時、実用的な長さの素材を比較し、履歴上限到達後に戻せる操作数を確認する。
   - [x] [Ganache の標準プリセットと Undo](Design/Media.md#プリセットと編集時の履歴) を比較。呼び出し後も直接編集は 3 回で 12 MB 増加。標準エンベロープの点は 4.0 MB のまま、Undo・Redo の出音も一致。
   - [x] [通常ノブと既存のオートメーション](Design/Media.md#通常ノブと既存のオートメーション) を比較。標準画面での点の値変更は軽いが、既存カーブがプリセット値より優先された。通常ノブの自動置換は見送る。
   - [x] [Tart・Granita の埋め込みと曲内リンク](tests/media_lab/Portable.md) を比較。後段 3 編集と移動・再起動後も PCM 一致。Tart は標準プリセットの展開、素材交換の Undo・Redo、RS5k と resolve_fn2 も検査。
   - [x] [Lua による標準保存の監視](Design/Media.md#保存前に-lua-で素材を収集できるか) では保存後の変化だけを確認。保存前の収集には使わない。
   - [x] [Tart の標準プリセットと共通素材庫](Design/Media.md#共通素材庫と曲内コピー) を実測。呼び出しと曲内展開を 1 回の Undo にまとめると 3 編集後も 0.00 MB。移動後は Lua で再リンクして PCM 一致。
   - [x] [Pantry と標準プリセットの相対参照](Design/Media.md#pantry-と標準プリセットの相対参照) を Tart で実測。展開後の別名保存で 198 バイト。再起動後も標準一覧から直接選択できた。
   - [x] [Pantry の配布と曲の復旧](Design/Media.md#pantry-の配布と曲の復旧) を試作。Tart と Granita の RPL を展開・再埋め込みして全バイト一致。Tart の標準インポート、競合保護と失敗時の巻き戻しを確認。
   - [x] 保存済み RPP から参照素材を Media に収集し、移動先で開く前に Pantry に補充。RPP 無変更で Tart と Granita の出力 PCM が復旧。
   - [x] [Pantry の自動同期](Design/Media.md#pantry-の自動同期) を Tart・Granita に追加。標準保存、別名保存、開いた後の自動補充、起動時設定を実測。RPL の変換は Pantry Bank、登録は標準メニューを使用。
   - [x] [Pantry の保存先とドロップ](Design/Media.md#pantry-の保存先とドロップ)。Tart・Granita・Tiramisu の直接取り込みと Tiramisu のステレオ RPL 変換。
   - [x] Ganache・Assort・Charlotte の IR ドロップと同期、Ganache 単体の RPL 変換、実行中の同期停止。
   - [x] Charlotte・Patisserie の Oat・Ice を Pantry に接続し、[IR と Samples の用途別保存](Design/Media.md#ir-と-samples-の用途別保存) を実測。
   - [x] [元の名前とラックの配布](Design/Media.md#元の名前とラックの配布)。日本語を含む元ファイル名の保持、同名の区別、3 ラックの RPL 往復、再生中の保存を停止後に同期。
   - [x] [4 台の Undo と保存時の同期](Design/Media.md#4-台の-undo-と保存時の同期)。初回保存、既存曲の上書き直後の終了、6 件の同時受付、履歴上限での比較を実測。即時収集用の Pantry Save を追加。
   - [ ] ラックの標準 RPL メニュー、初回・別名保存と同時の終了、即編集再開、最大長の複数素材、混在バンク、他 OS、実際のウィンドウ間ドラッグを検証。
   - [ ] 元の曲を保ったまま別フォルダに書き出す試作を検討。標準 Save As のコピー漏れ、元の標準プリセットへの戻し方、配線とオートメーション、同名異内容、実マウスでの連続ドラッグを確認する。
4. [x] [外部素材の保存方式を自動化](Design/Media.md#一覧の-ir-と保存方式)。手動切り替えを廃止。Ganache の一覧も単体・両ラックで Pantry に収集する。

- [ ] 素材を読み込んで曲を保存し、元の場所から移した後にも開けるかを音源別に検査する。通常の保存・再生で Extract Media を操作する必要がないことを確かめる。
- [x] Ganache・Tart・Churro 単体の埋め込み素材を [標準プリセットで別の曲へ移す](Design/Presets.md#埋め込み素材の再利用)。プリセット削除後も保存先の曲から同じ PCM を再現した。
- [ ] Ganache の 4 経路の True Stereo は別途負荷を測って判断する。
- [ ] 配布前に別 OS でのファイル選択と保存を確認。大きな曲で取り出し時間とメモリを測る。Tiramisu 単体の最大容量は検証済み。
- [ ] 元の WAV と Data がない別環境で再生とレンダーを照合。手順と制限を README に反映。

### 制作画面とクリップ

**作曲の中心は REAPER。** アレンジ、編集、ミキシングは本体の画面と操作を使う。Waffle はクリップの録音・演奏・編集とアレンジの行き来を支える。独立した作曲画面は作らない。

- [x] [FX Flow](Actions/README.md#fx-の処理順を比べる) で複数トラックの処理順を比較する。編集は標準 FX チェーンに任せる。
- [x] Waffle でアレンジの MIDI ループを Glue せずに取り込む。選択アイテムのコピーで、通常・倍速・開始位置のずれ・末尾の境界を実機確認。
- [x] Waffle の固定 4 小節ループを廃止。編集カーソルから開始し、空行のアレンジと他の行のクリップを同時に演奏。小節単位のリピートでも各セルの周期を維持。
- [x] 通常再生に途中参加し、トラック単位でアレンジに戻す。実機で MIDI、WAV、混在行の切替と離脱後の再生継続を確認。
- [x] 小節途中のリピートでもクリップの周期を維持。手動シークは移動先の拍に合わせる。2.5 拍の折り返し、MIDI と長尺 WAV、予約中の前後シークを[実機確認](tests/clip_transport.lua)。
- [x] [セルごとの拍子と周期](Design/Waffle.md) を独立させる。4/4 上で 7/8 と 5/4 を同時再生し、変拍子をまたぐ MIDI と長尺 WAV の位置を実測。
- [x] テンポと切替予約の小節頭を REAPER と共有。7/8 → 5/4 → 3/8 の小節境界、120 → 150 → 180 BPM、加速とリピートを MIDI と長尺 WAV で実測。録音の時間換算は [Lua テスト](tests/clip_meter.lua) で確認。
- [x] [WAV の音程維持試験](Design/Waffle.md#wav-の音程維持試験)。B_PPITCH を設定したテイクの取り込みからセル出力まで確認。Granita の粒子処理と WSOLA は比較試作に留める。
- [x] 8 MiB 以下の WAV セルに Preserve pitch を追加。REAPER の伸縮結果を再生中に共有し、マーカーの先読み、手動変更、連続加速の近似、同じ BPM での再利用を[実機確認](tests/clip_stretch.lua)。
- [x] 長尺 WAV の音程維持を 3 枠の先読みと標準伸縮マーカーで実装。短尺の切替と長尺の継ぎ目を調整し、[1・4・8 行で実測](tests/clip_stretch_stream.lua)。
- [x] 音声転送をまとめて起動と先読みを短縮。小節をまたぐブロックを補正し、[7/8 → 5/4 → 3/8 → 11/16 と 7/8 の連続減速](Design/Waffle.md#拍子変更と減速)を 8 行で検証。
- [x] [8 行の発音・打音・音切れを 5 分間測定](tests/clip_timing.lua)。奇数拍子 234 小節、12,000 打を確認。伸縮用トラックのミュートと一定速区間の先行読み出しを追加。
- [ ] 手動変更・小節境界の音程の最大誤差を抑え、実出力のループバック、異なるバッファ長、高負荷の曲で遅延と音切れを測る。
- [ ] 小節途中の拍子変更で生じる短い小節、拍子マーカーの演奏中の編集、WAV をアレンジに戻す際の小節ごとの伸縮を検討。
- [ ] 実マウスと高 DPI、テーマ切替、ドッキング、大規模プロジェクト、録音中の挙動を確認。
- [x] Scene Folder の演奏を [Lua](Actions/README.md#画面なしで演奏する) から操作。REAPER の階層を使い、子だけを同時に切り替え、外のループ位置を維持することを[実機確認](GUI-CHECKS.md#waffle-のフォルダ演奏2026-12-23)。
- [x] [折り畳んだ空の親行](Actions/README.md#フォルダ単位で演奏する) から子だけを演奏。親に素材がある場合は通常操作を維持。
- [ ] **設備待ち**　[Recording](Design/Waffle.md#一度は試す-gui-案) は標準 TCP の録音待機・入力・モニター表示を先に比較。セル録音に足りない情報だけ補う。

- [ ] 実負荷での転送遅延、ミュート時の同期、異なる素材への切替時のクリック音を確認する。
- [ ] **設備待ち**　マイク・楽器入力からセルに直接録音。入力のある環境で小節同期、停止時の WAV 保存、キャンセル時の破棄と録音設定の復元を検証する。
- [x] 演奏中の素材交換、セル単位の履歴、停止直後の標準 Undo / Redo を[実機確認](GUI-CHECKS.md#waffle-の素材交換と-midi-録音2026-12-23)。演奏中も以前の版を再利用する。
- [x] 空セルに 1・2・4・8・16 小節の MIDI を録音。停止中は最初の打鍵、Waffle 演奏中は次の小節頭から開始。仮想鍵盤入力で折り返しを確認。
- [x] [入力モニターと MIDI 重ね録り](GUI-CHECKS.md#waffle-の入力モニターと重ね録り2026-12-23)。同じ音源で試聴し、対象セルのループ先頭から 1 周だけ追加。元ファイルを保持する。
- [ ] 演奏中の本体 Undo や古い履歴で一時 FX が復元される問題を検討。実機鍵盤の遅延、入力 FX の変換、バス 16 を既に使う曲を確認。
- [ ] Finder からの実ドロップ、音程を維持するテンポ追従を検証。
- [x] [アレンジとセルを独立](Design/Waffle.md#通常の曲で試す)。トラック・音源・クロックを共有し、素材の移動は明示的なコピーと演奏の書き出しに限る。自動セル生成とループ範囲への追従は廃止。
- [ ] 通常の曲への対応を広げる前に高負荷時の直前予約、異なるバッファ、別タブの同時再生、演奏中の複製、一時番号による変更済み表示を検証する。
- [ ] MIDI の小節をまたぐ持続音と連続した音声を試す。休符からの復帰、切替時の欠音、長いフレーズの途中からの再開を比較する。
- [ ] 演奏と編集でクリップとアレンジの表示面積を切り替える。階層、録音入力、縮小時、150・200% 表示、マスターとトランスポートの配置も検証する。

### 物理モデリング

[第二期の追調査](Design/PhysicalModels.md#第二期の追調査-2026-12-23)を踏まえ、Pudding Piano は [W の実測と試聴評価 78 点](DEVELOPMENT-HISTORY.md#pudding-piano-w-の音域別比較2026-12-24)を基準に[比較試験](tests/piano_attack.py)を続ける。音色の試聴には同じ鍵の実録を並べる。音量差を調べる試験では鍵ごとの音量補正を外す。

- [x] W と [試作 X](DEVELOPMENT-HISTORY.md#pudding-piano-x-の余韻試験) を比較。高音の打撃感が課題。余韻延長は保留。
- [x] [W・Y・Z](DEVELOPMENT-HISTORY.md#pudding-piano-yz-の高音試験) は音色の変化を確認。実物に近づいたかは不明で採用保留。
- [x] [響板の試作 AA](DEVELOPMENT-HISTORY.md#pudding-piano-aa-の音量差) の音量比較は好評。高音 5 鍵で [実録 → W → AA](DEVELOPMENT-HISTORY.md#steinway-b-の参照音) の比較を用意。
- [x] [AB の高音の余韻](DEVELOPMENT-HISTORY.md#pudding-piano-ab-の高音の余韻) は好評。比較後半の持続音が弱い。
- [x] [AC の持続音](DEVELOPMENT-HISTORY.md#pudding-piano-ac-の持続音) は単音試聴で好評。次の比較の基準にする。
- [x] [AD の打撃音](DEVELOPMENT-HISTORY.md#pudding-piano-ad-の打撃音) は単音で概ね好評。次の試聴の基準にする。
- [x] [AE の響板](DEVELOPMENT-HISTORY.md#pudding-piano-ae-の響板) は単音で少し広がった。左右差と高い響きをさらに強めて比較する。
- [x] [AF の広がりと倍音](DEVELOPMENT-HISTORY.md#pudding-piano-af-の広がりと倍音) は単音の弦の響きが好評。次の基準にする。
- [x] [AG の機構音](DEVELOPMENT-HISTORY.md#pudding-piano-ag-の機構音) は AF と聴き分けにくかった。
- [x] [AH と AI の比較](DEVELOPMENT-HISTORY.md#pudding-piano-ah-と-ai-の比較) で直接音の強調は不採用。AI の響きの評価は保留。
- [x] [AJ](DEVELOPMENT-HISTORY.md#pudding-piano-aj-と原音の立ち上がり) は A5・C6・D6・E6・G6 で好評。E7 のうなりを再検討する。
- [x] [E7 のうなり](DEVELOPMENT-HISTORY.md#pudding-piano-e7-のうなり) は AK と AM の差が小さく、C7 でやや好評の AM を仮基準にする。
- [x] [側板の反射](DEVELOPMENT-HISTORY.md#pudding-piano-an-と-ao-の側板反射) は AO が好評。ただし差は小さく、高音の空間感が不足。
- [x] [高音弦の共鳴](DEVELOPMENT-HISTORY.md#pudding-piano-ap-と-aq-の高音弦) は方向性が良いが、高音で基音との釣り合いが悪く、中音でも倍音が鳴りすぎる。
- [x] [基音と倍音](DEVELOPMENT-HISTORY.md#pudding-piano-ar-と-as-の基音と倍音) は AS が好評。mf の仮基準にする。
- [x] [AS の強弱](DEVELOPMENT-HISTORY.md#pudding-piano-as-の強弱) は実録より狭く、A5・C6・E6 の強打で倍音が増えにくい。
- [x] [AT の強弱](DEVELOPMENT-HISTORY.md#pudding-piano-at-の強弱) は A5〜E6 が好評。C7 以上では強弱を問わず改善の余地が大きい。
- [x] [AT の全鍵比較](DEVELOPMENT-HISTORY.md#pudding-piano-at-の全鍵比較) を A0〜C8 の pp・mf・ff で測定し、抜粋版と全鍵版を作成。
- [x] [C6 の持続](DEVELOPMENT-HISTORY.md#pudding-piano-c6-の持続) を B5・C6・D6 で切り分けた。全鍵試聴では C6 付近が約 90 点、その他が約 60 点、低音は約 40 点。
- [x] 持続や立ち上がりを変えた 3 案は AT と区別しづらかった。[C6 の打鍵直後](DEVELOPMENT-HISTORY.md#pudding-piano-c6-の打鍵直後) を実録と比較した。
- [x] [C6 の試聴 AU〜AX](DEVELOPMENT-HISTORY.md#pudding-piano-c6-の試聴-auax) では AU のアタックと AW のこもりが不評。AV と AX は大差なし。
- [ ] C6 優先。冒頭 80 ms の平均音量を保ち、最初の 10 ms の強さを変えて試聴する。低音の音作りは保留。C5 付近と C7 以上への応用、モノ合成、離鍵、ペダル、和音は別途確認。
- [ ] チェロでも胴の響きの左右差が空間の感じに影響するか検討する。
- [ ] AA の E7 の余韻、MIDI 77〜78 の差、中低音への影響、弱打・強打を確認して採否を決める。

- [ ] A4 と巻線の余韻の高域不足、C6 の減衰、A6 の 150 ms 付近の膨らみと弱い Hammer での余韻、E6 の立ち上がり、E7 以上の打音を単音で聴き、《木枯らし》の冒頭 14.4 秒からのベル感と、ペダル中に 8 声を超える箇所と 17 声目の音切れを確認する。その後に弱打と強打の音色差を検討する。

- [x] [既存製品・公開特許・研究と Pudding の対応](Design/PhysicalModels.md) を整理。市販品の試奏比較は未実施。
- [x] 弓弦・駒・音板の実測研究を追い、Cello の片道利得と Mallet の打撃時間による励振の差を計算。
- [x] Mallet の接触時間と基音に合わせた共鳴管の双方向結合を実装。[Inlay](Examples/Inlay.RPP) で木琴と鉄琴を比較。[測定条件](DEVELOPMENT-HISTORY.md#mallet-の打撃と共鳴管)を記録。
- [x] [Bronze の打音と余韻](DEVELOPMENT-HISTORY.md#bronze-の打音と余韻)を分けて調整。Inlay の同一旋律で旧版と比較。
- [x] [Mallet の音板 4 種](DEVELOPMENT-HISTORY.md#mallet-の音板-4-種)を実装。Inlay でシロフォン、マリンバ、ヴィブラフォン、グロッケンの順に試奏。
- [x] シロフォンとグロッケンに硬いばちを追加。[Facets](Examples/Facets.RPP) で同じ旋律の通常版と Hard 版を比較。[打撃の測定](DEVELOPMENT-HISTORY.md#mallet-の硬いばち)を記録。
- [ ] 4 種の実録音で打撃直後の雑音・高いモードの減衰と音域差を比較する。音板の反発による離れ方、共鳴管の離調と損失、Piano への適用を別々に検討する。
- [x] [Pudding Bow](Examples/BowStudy.RPP) で胴を通さずに弓速・弓圧と滑りの回数を比較。[接触試験](DEVELOPMENT-HISTORY.md#pudding-bow-の接触試験)を参照。
- [x] Bow の直接音を廃止し、全声で共有する胴の放射と駒から各弦への戻りを実装。[放射と結合の測定](DEVELOPMENT-HISTORY.md#bow-の胴と駒)を追加。
- [x] Bow の放射に板の振動を追加し、打鍵による弓速変化と近い音への指替えを実装。[実音との比較](DEVELOPMENT-HISTORY.md#bow-の指替えと放射)を記録。
- [x] Bow の胴は試聴で好評だった 9 モードに戻した。弓速変化と指替えは維持。14 モードの測定値は比較用に残す。
- [x] [Compass](Examples/Compass.RPP) で Piano の A0〜C8 の各音域に同じ弱打・強打を置く。初版は全域で 1 鍵に 1 組の振動モードを使用。
- [x] Piano の打撃をフェルトの圧縮と反発に変更。単弦・二弦・三弦と共有響板を試作。[88 鍵の打鍵試験](DEVELOPMENT-HISTORY.md#piano-の打撃と響板)と MIDI 33・45 の境界の試聴を実施。
- [x] Piano の複弦に共通の減衰を追加。打鍵・離鍵・ペダルの[機構音と高音の余韻](DEVELOPMENT-HISTORY.md#piano-のダンパーと複弦)を実装し、踏み直し時の共鳴消失を修正。
- [ ] Piano は低音の撥弦らしさと高音のベルらしさを実録音と比較。巻線・裸線をモデル化し、88 鍵の音量、音程、減衰、うなりを測る。96 kHz の多声負荷も下げる。
- [ ] **擦弦の再開時**。Bow の単音で、弓が弦をつかんで周期的な振動に入るまでの時間と滑りのばらつきを実音と比較する。短い音でも擦弦と聴き取れるかを先に評価する。
- [x] Cello の弦別の物理特性、運指と運弓の選択を分離。[D 線と A 線の E4](DEVELOPMENT-HISTORY.md#cello-の弦選択と運弓) で接触幅処理前後・胴への入力・駒の戻り・放射を測定。
- [x] [Cello の C4 の中域](DEVELOPMENT-HISTORY.md#cello-の-c4-の中域)を実録音と比較し、駒と胴の共鳴を調整。
- [ ] C4 の発音直後の第 4 倍音を持続音と分けて調整する。発音開始は滑りの誘導だけを変えて調べる。未調整の音と Prelude で再確認する。

[Pudding シリーズ](Effects/Names.md) はサンプル不要の単体 JSFX で、撥弦・打音・管・擦弦を順に試す。各方式の試作と改良を並行し、複数の音源で共通の処理を確認できた時点で部品にまとめる。試作ごとにこの表の状態と[試奏記録](DEVELOPMENT-HISTORY.md#pudding-の試奏補正記録)を更新する。音の入り方、持続中の変化、余韻を同じフレーズで聴き比べ、次に直す点や見送る理由を残す。後続の順序や方式は試奏結果に応じて変えてよい。

| 段階 | 状態 | 試すこと | 判断の目安 |
| --- | --- | --- | --- |
| 1 Pudding Guitar | 試作済み | Karplus–Strong 法で撥弦。端数ディレイと減衰を調整 | 低中高の音程、連打時の古い音の混入、ピックの硬さ |
| 2 Pudding Mallet | 木琴 2 種・鉄琴 2 種を実装 | 短い打撃で複数の振動を励起。木と金属を比較 | 同じ鍵盤で基音を保ち、倍音の間隔と余韻を聴き分けられる |
| 継続 共通化 | 導波路・振動モード・胴の共鳴を共有 | 励振・共鳴・胴鳴りの重複を点検 | 音作りの違いを残せる処理だけ共有。ホスト組み込みは必要性を再検討 |
| 3 Pudding Flute | 試作済み | 開管の導波路と息の非線形な応答 | 息の強さで音の立ち上がりが変わり、発振が暴走しない |
| 4 Pudding Violin・Viola・Cello | 3 音源に分離。Cello の発音開始・開放弦の共鳴・A 線の持続音を改良 | 弓の摩擦と弦の往復 | 弓圧と速度で持続音を制御できる |
| 5 Pudding Clarinet | 試作済み | 閉管の反射とリードの飽和 | 笛と同じ音域で奇数倍音の違いが分かる |
| 6 Pudding Brass | 試作済み | 唇の共振と管の往復 | 息の強さを変えても基音が安定する |
| 7 Pudding Piano | 試作済み | 16 声、フェルトの反発、1〜3 弦で最大 48 モード、共有響板 18 モード | 強弱や打点で高次成分が変わり、和音の輪郭が残る |
| 8 Pudding Drum | 試作済み | 円形膜の 6 モード | 中央と縁で響きが変わり、連打時に余韻が濁らない |

**今の優先順位 — 素の発音を作り込む**

物理モデリングは行数の削減より発音の質を優先する。まず CC1 なし、同じ打鍵と音域、近い音量で励振と共鳴を個別に比較する。持続音の質と立ち上がりが十分になるまで奏法追加は保留する。

- [ ] 物理モデルは励振器と共鳴体の間でやり取りする信号を整理し、双方向の結合を保つ。
- [x] [Prelude](Examples/Prelude.RPP) と開放弦で Cello の低音を比較。ねじれの試作は保留。弓の滑り出しを最初の 5 周期だけ誘導し、離弦と共鳴を分けた。測定と判断は[試奏記録](DEVELOPMENT-HISTORY.md#pudding-の試奏補正記録)を参照。
- [x] Cello の弦の分散と弓の接触幅を個別に比較。接触幅と摩擦を調整し、直前の運弓による発音の変化と、推定した押弦位置での開放弦の減衰を追加。[実機試験](tests/physical.py)で連続打鍵と休符を比較。
- [x] Cello の G2・D3・A3・B3 を実録音と比較。放射の共鳴を 8 個追加し、[Prelude](Examples/Prelude.RPP) の第 4 小節も修正。[測定条件と結果](DEVELOPMENT-HISTORY.md#pudding-の試奏補正記録)を参照。
- [x] Cello の持続中に弓速と接触幅を変化させ、同一弦と推定した重なりにレガートを追加。[Prelude](Examples/Prelude.RPP) の各小節の前後半で比較。実録音なしで G2 の倍音変化を検査。
- [x] Cello の指替えで振動と弓の摩擦を保ち、持続の最初の約 2 秒に弓速の変化を追加。Prelude は Mousse のオン・オフで比較できる。
- [x] Cello の擦過音と胴の共鳴を調整し、弓が落ち着いた後も弓速・弓圧・接触幅に緩い揺らぎを加えた。Prelude で Mousse を外して比較し、戻して通し試奏。
- [x] Cello の A 線の接触幅を狭め、実録音 3 音との比較から弓位置の自動補正を撤回。駒への伝達に 7 個の共鳴を追加。A3・B3・C4・E4 を含む 6 音で音程を検査。
- [x] Prelude のシ・ラ・シで薄かった低中域を補うため、A 線から駒に伝わる振動に Body と連動する低い共鳴を 3 つ設定。基音の割合と離鍵後の低域を比較。
- [x] Body 68・76・84 で A3〜E4 の半音階を測定。D4 周辺の板の振動を駒へ返し、A 線の E4 周辺を補強。Body 76 で半音階と Prelude の速い移弦を試聴。
- [x] Iowa MIS の C4・E4（pp、mf、ff）で A 線の倍音を再評価。弓が落ち着くにつれて駒に伝わる力の一部を広い共鳴に通す。
- [x] Cello の A 線で連打とレガートを比較。短い間隔での同音の弾き直しは弦の振動を残して弓を返し、同じ弦での指替えは弓の向きを保つ。
- [x] Cello の同一弦の指替えで高い倍音が滑る現象を補正。弓と弦の振動を保ち、新しい音程に直ちに切り替え、指替え時だけ駒に伝わる高域を和らげる。
- [ ] Prelude の高域の「キュルキュル」が、指替え以外の単音や持続中にも残るか試聴で確認する。
- [x] A 線の持続音を C4〜E4 の半音ごとに比較し、駒の共鳴と時間変化を調整。第 1〜12 倍音の平均絶対誤差を 2 回測定した。
- [x] C4・E4 の持続後半と E4 の第 6 倍音を測定。A 線の持続時の力の配分を変更し、F4〜G4 でも確認。[試奏記録](DEVELOPMENT-HISTORY.md#pudding-の試奏補正記録)に比較条件と残る差を記載。
- [ ] 実録音との数値比較を優先し、聴感は異音の発見や曲中の確認に使う。A 線専用の補正を外した場合の倍音比と絶対レベルを、複数音・複数回の測定で比較する。左手のポジション移動とフレーズ全体の運指最適化は未対応。
- [ ] Guitar の弦の変位と指の離れ方、管の励振と管端反射、打弦・打面の接触と減衰も同じ手順で見直す。

**奏法と表情**

- [ ] Cello の低音で鼻にかかる響きを和らげ、指替えの音程変化と弓の返しを磨く。Guitar は指とピックの離れ方を比べる。
- [ ] Flute、Clarinet、Brass は一息の中で強弱をつけ、音のつながりと息の抜け方を作る。
- [ ] Piano、Mallet、Drum は弱打と強打で打面に触れる時間と倍音の消え方を比べる。

**後でまとめて検証する項目**

- [ ] 強打の反復、各楽器の発音数を超える弾き替え、ペダルの高速な踏み直し、極端な音域とパラメーターの組み合わせを確認する。Piano は下記の強打試験を基準にする。
- [ ] 全音源の和音時の負荷と小さいバッファでの再生余裕を同じ環境で比較する。

## 演奏・導入・リリース

- [ ] 製品仕様が固まったシンセから、音色とデモ曲を作り直す。開発中の回帰検査は専用の小さなパッチで行う。Biscuit、単機能の部品、FX、Pudding の例は維持する。
- [ ] その他の曲も Glasshouse と聴き比べ、紹介する音色を聴き分けにくい曲を見直す。
- [ ] 別環境での初回導入、自作音色を同名保存した後の更新、RPL なしの曲復元を確認。変調出力付きの全製品で再生中の切り替えを検査する。
- [ ] 各機能の完成時に短い曲を本気で作る。冒頭のフック、展開、締めまで作り、ビートが合う曲は Biscuit とベースを組む。主役の変化が聴き取れるか REAPER で通して確認する。
- [ ] 単体版と各ホストの接続、マクロ操作、プリセットの切り替えをデモで確認。実マウスの微調整、Undo / Redo、ペダル、最大発音、負荷、表示倍率は [GUI-CHECKS](GUI-CHECKS.md) に記録する。
- [ ] [一括検査](tests/hosts.py)と配布物の検査を行い、作業用 RPP を除外する。新しい環境で導入、デモ再生、素材の復旧、保存・再読込を確認し、既知の制約と旧曲の扱いを明記する。
