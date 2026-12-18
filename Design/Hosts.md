# 3 製品の設計とコード点検

2026-12-18 更新。追跡中の JSFX 80 本と共通ファイル 152 本、検査、同梱 RPP を対象に、固定枠の役割と呼び出し元を確認した。[実装順](../ROADMAP.md#1-charlotte-の音源と変調)は別に管理する。CPU の実測比較は未実施。

| 製品 | 最初にできてほしいこと | 守る境界 |
| --- | --- | --- |
| [Patisserie](Patisserie.md) | 端子を選んで楽器の回路を組む | 配線が音を決める。表示の移動で音は変わらない。初期配線も外せる |
| Charlotte | 音源を一つ選んですぐ弾き、音を重ねながら変調する | グループ内の順序が音を決める。標準の出力は自動で用意し、変調専用にもできる |
| Assort | 入ってきた音に FX を足し、直列・並列を組み替える | 入力・合流・遅延の整合を保つ。発音管理は持ち込まない |

## Phase Plant に学ぶ操作と信号の流れ

Kilohearts の [Phase Plant 公式マニュアル](https://kilohearts.com/docs/phase_plant) と [Modulation](https://kilohearts.com/docs/modulation) を参照。左列は公開されている動作を要約したもの。内部の評価順、循環時の遅延、保存方法は推定しない。右列は Charlotte 向けの提案。

| 公式資料の節と動作 | Charlotte での判断 |
| --- | --- |
| Generator Area・Groups ｜ 初回にグループと出力を自動作成。音源は上から来た音に加算し、フィルター等は上流の信号を処理。グループ境界で自動経路が切れる | 現行の行とグループを生かす。音源追加時に別の入力行を探させない。入力がない処理行には理由を出す |
| Envelope Output・Curve Output ｜ 振幅を整え、既定は FX 1。出力を切って変調にだけ使える。FX、Master、Sideband へ送れる | まずグループ末尾の AMP に出力先を持たせる。通常の FX 入口、直通、出力オフで Duo を試す。曲線・複数出力・サイドチェインは別途判断 |
| Audio Rate Modulation・Mix・Aux ｜ 音源や処理器を変調元にでき、グループも越えられる。位相、周波数の線形変調、音程の指数変調、音量の乗算は効果が違う。Mix は上流の和を、Aux は指定した信号を受ける | まず発振器単体の出力を別の行の Phase と Ring に使う。上流の和との区別を保つ。既存の Sync は Charlotte 固有の互換対象。任意配線の実装は後回し |
| Modulation ｜ マクロと変調器を共通の操作で割り当て、複数の変調や深さへの変調を編集できる | 既存のノブ、深さ、Via を生かす。音声レートの接続と通常の変調では対象を区別し、接続元からも追えるようにする |
| Effect Lanes・Unison ｜ 3 レーン。右側のレーンか Master へ送り、左から連続した範囲に声別 FX を設定できる。音源単体と全体の Unison は作用範囲が異なる | 既存の共通 4 レーンを維持。グループ送信と声別 FX は別の課題。まず声ごとの Sift と合算後の FX で検証し、全ラックの声数分の複製は避ける |

## 固定する理由の点検

- Charlotte では旧 31 音色のうち固定 LFO を使うものが 18、MOD を使うものが 23、少なくとも片方を使うものが 30。必要な枠を音色ごとに生成すれば Init に常設する理由はない。v13 は旧形式を変換しない。グリッドは Mint と同じ行配置を使い、先頭 3 行を空ける。
- 発音枠を奪うとき、[共通の割り当て](../Effects/voice.jsfx-inc) はリリース中の小さい声、次に古い声を選ぶ。Mint と Bloom はその声のレベルを使う。Charlotte の AMP はグループ化の時点で打鍵ごとの初期化に変わった。旧 MOD だけが前の値を使っていたため、追加 ADSR と AMP の開始処理を [pf_voice_env](../Effects/env.jsfx-inc) に統一した。
- [Mint と Bloom](../Effects/poly.jsfx-inc) の B は Motion の信号にもなる。Sprout のビブラート、Biscuit の拍、Patisserie の明示配線、Assort の共通 FX はそれぞれ楽器・ホストの機能として維持する。
- 次に減らす対象は GEN の先頭だけ別扱いになる Osc A/B・Flour・Sift と、同梱デモ専用になった RACK 発振器。ホスト自動化と保存データの都合を音源の種類に持ち込まない。
- 定義名の検索結果から生成コード、テスト、利用例を照合。呼び出しのない pf_sift_mix_value、pf_links_clear、pf_matrix_mix、pf_mod_route を削除した。pf_source_bind は利用例、pf_patch_source と pf_stack_links_valid は検査が使う。

## Charlotte の処理と保存

1. 新規の発振器は GEN に集約した。[依存順の計算](../Effects/oscillator-links.jsfx-inc) とグループ内の行順を分離し、[発振処理](../Effects/generator.jsfx-inc) を旧 RACK と共有する。同梱デモは Rack input の位置と C〜H の変調を保ったまま再生する。GEN が満杯でも既存の行を取り合わない。
2. [グループ処理](../Effects/group-output.jsfx-inc) は各声の AMP・Gain・Pan を掛けて加算し、本体が声を合算してから共通 FX に一度渡す。ここで既にグループの区別が消える。送信先の振り分けはグループ加算時に行う。直通も現行の音量・遅延補正・最終段を通し、元信号との二重加算を防ぐ。
3. [専用ノブ](../Effects/charlotte-named-panel.jsfx-inc) は使用中のグリッド 19 行とホスト 4 経路への参照、[追加行](../Effects/stack.jsfx-inc) は独自の深さと監視リストを持つ。新しい経路表を丸ごと追加すると削除・Undo・保存・表示の同期箇所が増える。操作と割当先の列挙を共通化し、既存の値は一度だけ評価する。

### 移行で壊れやすい音

[検査用データ](../tests/charlotte.py) と同梱 RPP の保存値を照合。RACK 発振器を使う 3 曲はいずれも形式 13、先頭は Rack input → Sift。

- [Pollen](../Examples/CharlottePollen.RPP) は C を直接鳴らさず D の位相と E のリングへ分岐。C の音量は Env F で動く。現在の取り出し位置は音量の後、Pan の前。Sync 用の周期境界は音量から独立する。
- [Orchard](../Examples/CharlotteOrchard.RPP) は C と G を合流。前の C が後ろの変調器も参照する。音声の順序制約を通常の変調にまでかけると壊れる。
- [Parfait](../Examples/CharlotteParfait.RPP) は Orchard を含む複数トラック。別インスタンスとの状態分離も確認する。

同梱デモの C〜H はそのまま読み書きし、発振時に GEN と同じ関数を呼ぶ。新規追加は GEN だけにした。[Pollen GEN](../Examples/CharlottePollenGen.RPP) では元の C〜E を GEN で組み直し、再保存後も元の曲と PCM が一致した。

## Patisserie と Assort の点検

| 箇所 | 所見と次の検査 |
| --- | --- |
| [Patisserie の計画](../Effects/patisserie-plan.jsfx-inc) と [発音](../Effects/patisserie-voice.jsfx-inc) | 接続変更時の順序計算と安定 ID は維持。Plate まで届く経路の印は余韻判定に使うが、切り離した部品も係数更新・発音・メーターの対象。未接続のまま時計を進める用途がある。12 枠で接続時と切断時を測り、再接続時の位相・乱数・表示を比較してから省略を判断 |
| [部品の判定](../Effects/patisserie-patch.jsfx-inc) | 未使用だった pastry_generator と pastry_tonal は削除済み。各 *_view はレシピから呼び出しを生成する |
| [共通 FX](../Effects/assort.jsfx-inc) | pf_box_plan はブロック単位で遅延・外部キー・IR を調べる。pf_box_audio は毎サンプル各レーンの並びと結合を読み直す。変更の境界を揃える試作は、再生中の並べ替え・バイパス・外部キー・残響の維持を確認して採否を決める |
| [Assort の画面](../Effects/assort-panel.jsfx-inc) と [Charlotte の画面](../Effects/charlotte-fx-panel.jsfx-inc) | メーター・同期時間上限・IR 短縮の表示は candy_stats へ統合済み。送信先とレーン構成は各製品が決める |
| [共通変調器](../Effects/assort-mod.jsfx-inc) | 使用有無の印 st[5318] は削除済み。6 枠は両ホストで音源や FX から参照するための上限。空の枠の走査を省く場合は削除後の出力と位相を検査する |

### 容量の基準

共通 FX 領域は 5,376 ＋ 24 × 320,512 ＝ **7,697,664 セル**。これはアドレス範囲であり、常駐メモリの実測値ではない。[Charlotte の配置検査](../tests/charlotte.py) では 38 件の予約と MIDI 領域の末尾が 7,935,987（次の空き番地）。[IR の開始](../Effects/impulse.jsfx-inc) まで **64,013 セル**。Cinnamon の素材、長い IR、声別 FX をそれぞれこの空きに収まる前提で設計しない。遅延補正のリングは 400 サンプルで、[現行の検査](../tests/recipes.py) は最長遅延 × 24 が 400 未満であることを要求する。

次の負荷比較は同一環境・同一レート・同一ブロック長で変更前後を記録する。Charlotte は 1 声と 8 声、Patisserie は時計だけと 12 枠、Assort は空と同じ FX を 24 枠にした場合を分ける。再生中の最大負荷、操作時の音切れ、確保セル数、保存サイズを残す。音色や操作を犠牲にして行数だけを減らさない。
