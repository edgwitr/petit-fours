# 3 製品の設計とコード点検

**2026-12-18 の調査記録。** 現行の数値は[第二次全体監査](ProductAudit.md)と[実機記録](../GUI-CHECKS.md)を参照。追跡中の JSFX 80 本と共通ファイル 154 本、検査、同梱 RPP を対象に、固定枠の役割と呼び出し元を確認した。[実装記録](../DEVELOPMENT-HISTORY.md#1-charlotte-の音源と変調)は別に管理する。下記に負荷測定の条件と結果を記録した。

| 製品 | 最初にできてほしいこと | 守る境界 |
| --- | --- | --- |
| [Patisserie](Patisserie.md) | 端子を選んで楽器の回路を組む | 配線が音を決める。表示の移動で音は変わらない。初期配線も外せる |
| Confiserie | 音源を一つ選んですぐ弾き、音を重ねながら変調する | グループ内の順序が音を決める。標準の出力は自動で用意し、変調専用にもできる。合算後の FX は持たず、Glacerie を後ろに挿す |
| Glacerie | 入ってきた音に FX を足し、直列・並列を組み替える | 入力・合流・遅延の整合を保つ。発音管理は持ち込まない |

## Phase Plant に学ぶ操作と信号の流れ

Kilohearts の [Phase Plant 公式マニュアル](https://kilohearts.com/docs/phase_plant) と [Modulation](https://kilohearts.com/docs/modulation) を参照。左列は公開されている動作を要約したもの。内部の評価順、循環時の遅延、保存方法は推定しない。右列は Confiserie 向けの提案。

| 公式資料の節と動作 | Confiserie での判断 |
| --- | --- |
| Generator Area・Groups ｜ 初回にグループと出力を自動作成。音源は上から来た音に加算し、フィルター等は上流の信号を処理。グループ境界で自動経路が切れる | 現行の行とグループを生かす。音源追加時に別の入力行を探させない。入力がない処理行には理由を出す |
| Envelope Output・Curve Output ｜ 振幅を整え、既定は FX 1。出力を切って変調にだけ使える。FX、Master、Sideband へ送れる | AMP の Out 1/2、Out 3/4、Mod only で分ける。曲線・複数出力・サイドチェインは別途判断 |
| Audio Rate Modulation・Mix・Aux ｜ 音源や処理器を変調元にでき、グループも越えられる。位相、周波数の線形変調、音程の指数変調、音量の乗算は効果が違う。Mix は上流の和を、Aux は指定した信号を受ける | まず発振器単体の出力を別の行の Phase と Ring に使う。上流の和との区別を保つ。既存の Sync は Confiserie 固有の互換対象。任意配線の実装は後回し |
| Modulation ｜ マクロと変調器を共通の操作で割り当て、複数の変調や深さへの変調を編集できる | 既存のノブ、深さ、Via を生かす。音声レートの接続と通常の変調では対象を区別し、接続元からも追えるようにする |
| Effect Lanes・Unison ｜ 3 レーン。右側のレーンか Master へ送り、左から連続した範囲に声別 FX を設定できる。音源単体と全体の Unison は作用範囲が異なる | 合算後の FX は Glacerie に分け、Out 3/4 で送り先を選ぶ。声別 FX は別の課題。まず声ごとの Chiffon Cake と合算後の FX で検証し、全ラックの声数分の複製は避ける |

## 固定する理由の点検

- Confiserie では旧 31 音色のうち固定 LFO を使うものが 18、MOD を使うものが 23、少なくとも片方を使うものが 30。必要な枠を音色ごとに生成すれば Init に常設する理由はない。v15 は旧形式を変換しない。グリッドは Mint と同じ行配置を使い、先頭 3 行を空ける。
- 発音枠を奪うとき、[共通の割り当て](../Effects/voice.jsfx-inc) はリリース中の小さい声、次に古い声を選ぶ。Mint はその声のレベルを使う。Confiserie の AMP はグループ化の時点で打鍵ごとの初期化に変わった。旧 MOD だけが前の値を使っていたため、追加 ADSR と AMP の開始処理を [pf_voice_env](../Effects/env.jsfx-inc) に統一した。
- [Mint](../Effects/poly.jsfx-inc) の B は Motion の信号にもなる。Sprout のビブラート、Macaron の拍、Patisserie の明示配線、Glacerie の共通 FX はそれぞれ楽器・ホストの機能として維持する。
- Osc A/B・Coconut・Chiffon Cake はホストのスライダー番号とグリッドを維持し、追加行と同じノブ定義から変調幅、上下限、表示を生成する。先頭行の Tune だけが ±24 半音を超える差も解消した。
- 定義名の検索結果から生成コード、テスト、利用例を照合。呼び出しのない pf_sift_mix_value、pf_links_clear、pf_matrix_mix、pf_mod_route を削除した。pf_source_bind は利用例、pf_patch_source と pf_stack_links_valid は検査が使う。

## Confiserie の処理と保存

[共通の行形式と発振順](../Effects/README.md#confiserie-の変調と保存形式)を参照。行番号に固有の機能は持たせない。

## Patisserie と Glacerie の点検

| 箇所 | 所見と次の検査 |
| --- | --- |
| [Patisserie の計画](../Effects/patisserie-plan.jsfx-inc) と [発音](../Effects/patisserie-voice.jsfx-inc) | 接続変更時の順序計算と安定 ID は維持。Plate まで届く経路の印は余韻判定に使うが、切り離した部品も係数更新・発音・メーターの対象。未接続のまま時計を進める用途がある。12 枠の測定後も発振と時計は維持。スナップショットの先頭・幅と Bowl の ID を初期化時に求める |
| [部品の判定](../Effects/patisserie-patch.jsfx-inc) | 未使用だった pastry_generator と pastry_tonal は削除済み。各 *_view はレシピから呼び出しを生成する |
| [共通 FX](../Effects/glacerie.jsfx-inc) | pf_box_plan はブロック単位で遅延・外部キー・IR を調べる。pf_box_audio は毎サンプル各レーンの並びと結合を読み直す。変更の境界を揃える試作は、再生中の並べ替え・バイパス・外部キー・残響の維持を確認して採否を決める |
| [ボタンと変調の重ね掛け](../Effects/layer-panel.jsfx-inc) | Confiserie と Glacerie が使う。レーン、メーター、FX の編集は [Glacerie の画面](../Effects/glacerie-panel.jsfx-inc) だけが持つ |
| [共通変調器](../Effects/glacerie-mod.jsfx-inc) | ブロックごとに使用中の ID を st[5318..5323] に詰める。st[14] はその個数、st[15] は FX または並列接続の有無。削除した変調器の出力と位相は同じブロックで消す |

### 容量の基準

分離前の測定。共通 FX 領域は 5,376 ＋ 24 × 320,512 ＝ **7,697,664 セル**。[配置検査](../tests/confiserie.py) と実機の次の空き番地は Confiserie が 7,938,765、Glacerie が 7,699,544、Patisserie が 243,784。Confiserie は素材参照の先頭 8,388,480 まで 449,715 セル空く。各製品の空と最大枠の予約範囲は同じで、今回の変更による増減もない。高位の素材・IR 領域と OS の常駐メモリはこの値に含まない。

### 2026-12-18 の負荷測定

[検査用プロジェクト](../tests/load.py) を生成し、REAPER 7.35、96 kHz で 280fbad と比較。音声出力を切り、描画スレッドで製品のブロック処理とサンプル処理を実行した。MIDI 入力は除外。各条件で最初の 16 ブロックを除き、128 ブロックの平均を記録。単位は 256 サンプルあたりの µs。実際のオーディオスレッドの締切や再生中の CPU 使用率は別途確認する。

| 条件 | 変更前 | 変更後 |
| --- | ---: | ---: |
| Glacerie 空 | 53.43 | 5.88 |
| Glacerie LFO F のみ | 197.87 | 46.41 |
| Glacerie Chiffon Cake 24 段 | 956.41 | 829.39 |
| Confiserie 空 | 127.56 | 114.42 |
| Confiserie LFO F のみ | 251.85 | 220.93 |
| Confiserie Chiffon Cake 24 段 | 1044.69 | 859.70 |
| Patisserie Auto 空 | 45.55 | 56.35 |
| Butter 12 台未配線 | 518.31 | 439.33 |
| 12 台目を Plate へ接続 | 611.45 | 584.95 |

Glacerie は左右 ±0.1、Confiserie は無発音。24 段はレーンごとに初期値の Chiffon Cake 6 台を直列に接続。左出力の絶対値の総和は前後とも Glacerie 11039.07337、Patisserie 2216.23180。Patisserie の空は遅く出た。小さな差には実行ごとのばらつきも含む。

廃止前の Baked Alaska の Hall は 384,000 フレーム。初回準備は 19.435 → 17.107 ms、同じホストの 2 台目は 0.054 → 0.102 ms。2 台分と照合処理を含む 256 サンプルの定常平均は 1096.7 → 1105.3 µs、全区間の最大は 1761.0 → 2034.9 µs。片方にインパルス、片方に無音を入れ、417,792 フレームにわたり左右の IR と末尾の無音を照合。最大誤差は表示上 0.0000000000。初回は依然として 1 ブロックの 2.67 ms を超える。この計測後に Room と Hall を廃止した。現在の内蔵 Cab は直接計算だけで鳴り、[外部 IR の検査](../tests/ganache.py) で初期化時間も測る。
