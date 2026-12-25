# Petit Fours 第二次全体監査

2026-12-25、製品コードは [9dec172](https://github.com/edgwitr/petit-fours/tree/9dec172d8e7601a3e4579089189074607afe5ab3)。次の作業は[ロードマップ](../ROADMAP.md)、以前の調査は[実装記録](../DEVELOPMENT-HISTORY.md#第二次全体監査までの到達点)へ。

**最初に直すのは素材を扱う経路と保存形式。** 製品の統合は Batter と Fold から比較する。代表設定での波形一致だけで、長い時間設定、再読込、変調中の一致までは保証できない。新しい FX を増やす前にこの差を測る。

## 何を数えたか

リポジトリ直下で `python3 -B tests/inventory.py` を実行すると、[Recipe](../Effects/Recipe.md) の各製品について、組み込める場所、スライダー数、間接参照を含む依存数、独自保存、配布 RPL、デモへの配置と代表曲が出る。追跡中の JSFX 100 本、共有ファイル 165 本、デモ 20 曲が対象。合計 580 個は非表示や出力を含むスライダー ID。音質、個々の利用頻度、全製品の実時間負荷は集計から判断できない。

| 製品を部品として使える場所 | 製品数 | 対象 |
| --- | ---: | --- |
| 共通 FX ラックのみ | 51 | [FX 一覧](../Effects/FX.md)のうち下の 4 製品を除く |
| 共通 FX ＋ Charlotte 発音部 | 2 | Coulis、Palmier |
| 共通 FX ＋ Patisserie | 1 | Salt |
| 共通 FX ＋両方の発音部 | 1 | Sift |
| ラック変調 ＋ Patisserie | 3 | Icing、Ratio、Sesame |
| Charlotte 発音部 ＋ Patisserie | 7 | Churro、Puff、Granita、Tart、Sugar、Torte、Truffle |
| Patisserie のみ | 12 | Cutter、Fold、Tapioca、Peel、Sprinkle、Syrup、Millet、Molasses、Scoop、Sieve、Poppy、Yeast |
| 上記の部品に対応しない製品 | 23 | ホスト 3、Pudding 11、Batter、Biscuit、Flake、Glaze、Milk、Cassata、Loupe、Scone、Tiramisu |

共通 FX は 55 種。変調 3 種は別枠。Patisserie は 24 種に固定の Bowl・MIDI・Plate を加えて 27 種。対応は同じ役割を持つという意味で、たとえば Tart と Oat で録音や編集の全操作が一致するわけではない。

- 曲に直接登場する製品は 37。ラック内だけの 4 種は GingerSnap の Brittle、Fondant、Nougat、Sherbet。残る 59 種に Charlotte と Patisserie も含む。音色と検査用パッチは集計外。デモを減らした影響が大きく、未配置を廃止理由にしない。
- [配布検査](../tests/package.py)では標準 RPL が 74 製品・226 音色。製品内の選択肢を含む FACTORY は 239、共有ラックは別に 18。RPL がなくても曲への保存はできる。独自の `@serialize` を持つ 13 製品と標準 RPL 配布が重なるのは Patisserie だけ。
- 今回は全製品の静的照合に、後述の転送試験と既存の実機記録を組み合わせた。以下の統廃合は設計判断。製品の削除・改名・保存形式の変更はまだ行っていない。

## 統合と廃止の判断

| 対象 | 判断と根拠 | 採用条件・影響 |
| --- | --- | --- |
| [Batter](../Effects/batter.jsfx) と [Fold](../Effects/fold.jsfx) | 統合を試す。どちらも 4 入力、3/4 を消去、5 ms 平滑化。Batter は A×a＋B×b、Fold は A×(1−x)＋B×x。a＋b＝1 の範囲だけ同じ | Fold に Blend と独立 A/B のモードを試す。無音、両方 100%、逆相、連続変調、途中切替を比較。Blend の 1 操作と既存の端子を保てれば Batter 単体の廃止候補。Dry と Parallel の 2 音色を作り直す。Patisserie 内の Fold は 1 入力の Blend 操作を維持 |
| Flake | 維持。1/2 を残し 3/4 を作る分岐で、上の 2 製品とは信号の向きが逆 | Sesame と SugarYeast の 4ch 配線を標準ピン操作だけで再現し、Copy の変調が不要か確認 |
| Pinch・Salt・Spatula | 当面維持。Salt の線形ゲインは無音まで下がり CV で駆動できる。Pinch は −36〜0 dB。Spatula は −60〜+12 dB に加え幅や極性を扱う | Pinch のラック Mix は Gain −20 dB、Mix 50% で約 −5.19 dB。dB の中間値 −10 とは異なる。固定の減衰だけなら標準ゲインも候補。独立変調の検査を先に行う |
| Macaron・Opera・Fizz・Donut | 分離を維持。前二者は移調の計算を共有し、1 声と 2〜4 声で操作量と負荷が違う。Hz シフトとリング変調は別の処理 | [声数別の測定](../DEVELOPMENT-HISTORY.md#opera-の声数)を基準にする。Opera に 1 声を追加しても、単体の窓幅・音程・Mix の即時操作が隠れるなら統合しない |
| Madeleine・Millefeuille・Popcorn・Taffy | 単位やタップの意味を残す。1 タップ、3 タップの分布、拍同期と左右交互、左右別の短い時間差を区別 | 同じ履歴の読出しは共有する。単体とラックの上限は下記の境界条件で検査 |
| Press・Meringue・Trifle・Nougat | 検出と帯域分割の共有を優先。外部キー、上下方向、3 帯域、2 帯域で手順が異なる | Trifle と 3 Band ＋ Meringue は同じ設定手数・計算量かを比較。固定構成の速さを失う統合は見送る |
| Scone・Cassata・Charlotte・Patisserie | 弾き始めの操作、固定の音作り、音源の積み重ね、明示配線で入口を分ける | Scone は 14 ID、Cassata は 43 ID と独自保存を持つ。Scone の最短操作を Cassata の Init から再現し、手数、公開パラメーター、8 声の負荷を比較してから再判定。製品名とファイル名の対応は [Names](../Effects/Names.md) に従う |
| Pudding 11 製品 | 弓・息・打撃ごとに比較。楽器別の調整を捨てる一括統合は保留 | Bow の実験モデルと弦楽器の出力を同一視しない。実録比較と多声負荷を揃える。試聴の順は Piano C6 が先 |
| Glaze・Milk・Icing・Sesame・Peel | 標準リンクを使い、4 手動マクロ、周期、描画、段階、MIDI 再始動を区別 | 単純な LFO は標準機能を先に試す。外部へ渡す値の保存、再開、位相の差を確認する |

### Batter の統合で失う範囲

[配布 RPL](../Effects/batter.jsfx.rpl) の Dry は 100/0、Parallel は 80/20。どちらも Fold の Blend 0%、20% で表せる。初期値 50/50 も同じ。別々のつまみで片方だけ下げたり、両方を最大にしたりする操作は失われる。Batter は同梱曲への直接配置がなく、Fold は Sesame と SugarYeast の変調先なので、試作では Fold の先頭パラメーターを保つ。

[計算式](../Effects/math.jsfx-inc)を倍精度で 1 秒ずつ比較した。初期係数を 0.5 とし、257 サンプルごとに Blend を 0、0.2、1、0.5 の順に循環。Batter は同時に 1−Blend と Blend を設定し、両方とも 5 ms の平滑化を適用。入力をサンプル番号 n から (n mod 127 − 63)/64 と (n mod 97 − 48)/48 で作ると 44.1 / 48 / 96 kHz の最大絶対差は 2×10⁻¹⁵ 未満。これは式の比較。実際に別のつまみを異なる時刻に動かす場合は補数関係が崩れる。

## 共有処理の境界

[参照の探索](../tests/native_source.py)では panel と recipe が各 100 製品、math 88、delay 38、lfo 36、filter 31。逆に 32 ファイルは参照元が 1 製品。Charlotte は 127、Assort は 94、Patisserie は 51 ファイルへ到達する。プリプロセッサの定義を含むため、数は変更の影響範囲を示す。CPU や常駐量には換算できない。

- Assort と Charlotte はレーンの合流・遅延補正・固定レコードを共有する。Charlotte の発音前後の区別は残す。Sift は単体、合算後、声別、配線先で比較する。発音部の Palmier は Drive、Round、Mix、Tone を持つ。以前の FX 一覧にあった「未搭載」を訂正し、[発音部の登録](../Effects/recipe-stack-rows.jsfx-inc)と表を検査するようにした。
- [代表波形 55/55 と負荷 660/660](../GUI-CHECKS.md#機能差と回帰検査)は既測。Turntable の自由速度と Mix、Pinch の Mix はラック独自。Spatula は 5 スイッチをまとめて保存し、Ganache の素材とチャンネルはラック単位。ラックの枠ごとに IR を複製する前に共有の範囲を画面に示す。
- [Popcorn の比較試験](../tests/fx_parity.py)はバッファと短いタップを揃える。製品の[単体](../Effects/popcorn.jsfx)は最大 8 秒相当、[ラック](../Effects/assort.jsfx-inc)は片側 159998 サンプルまで。96 kHz・60 BPM の 1/2 は要求 192000、差 32002 サンプル（約 333 ms）。48 kHz では両方 96000。通常幅の上限表示も含め、上限前後を別試験にする。
- 24 枠の状態領域は 320512 × 24 セル。IR は PCM とカーネルを共有し、履歴は枠別。[既測](../GUI-CHECKS.md#1-回目の-performance-meter)の 254 → 302 MB は REAPER 全体の表示。上限の `maxmem` や短時間の最終書込位置から節約量を決めない。空、短い処理 24 個、長い遅延 24 個、複数 IR を別々に起動し、再利用後も計測する。

## 素材・Undo・形式変更

1. **送信**。[リスト選択](../Effects/impulse.jsfx-inc)は分割読込の最後に[共有メモリへ全 PCM を送る](../Effects/pantry.jsfx-inc)。8 秒ステレオで 768000 値。[今回の独立試験](../GUI-CHECKS.md#リスト再選択と-pantry-送信2026-12-25)で再選択の最長区間の平均は 1.276 → 4.209 ms。ドロップは画面側。分割送信では全量が揃ってから受信側に公開し、中止、6 枠満杯、同期終了時も元の参照を残す。
2. **履歴**。[以前の埋め込み試験](Media.md#素材を持つ全8製品のundo容量)で他の FX を 3 回編集すると Tiramisu は +123 MB、Charlotte は +36 MB。[4 台の別試験](Media.md#4-台の-undo-と保存時の同期)で Pantry 参照なら 160 操作を戻せた。素材量と製品が異なるため、前者にも同じ効果が出るか再測定する。Tart・Granita の録音や波形編集まで外部参照に変えない。
3. **旧形式の廃止候補**。[Patisserie](../Effects/patisserie-file.jsfx-inc) は v6 で書き、v2〜5 も読む。v4 以前と v5 以降で Plate の接続数が異なる。[Honey Steps](../tests/patisserie.py) は既定 v4 で [RPL](../Effects/patisserie.jsfx.rpl) と [Honey Room](../tests/Honey%20Room.RfxChain) にも入っている。先に v6 で再構築し、Raw、Pitch、マクロ、3 出力を比較。その後に旧 FM の変換と Raw 昇格処理を外す。未知版・過容量・途中切れの保護は別責務。現状の退避は 8192 セルに上限がある。
4. **編集**。独自保存 13 製品のうち編集開始・終了を対にする 10 製品は配布検査を拡大。残りの Ganache、Tart、Granita は素材選択と録音等の確定時点を個別に検証する。18 製品の旧 Theme 欠番は RPL と PLINK の番号体系が違う。詰めるだけの変更は保留し、[対応検査](../tests/package.py)を残す。

## MIDI と配線

[Notes の参照モデル](../tests/notes.py)を再実行した。3 鍵を同じチャンネル・音高に変換した場合、離鍵の順序 6 通りのうち、元の鍵と正しく対応したのは先入れ順で 1 通り、発音 ID で 6 通り。和音の一部が重なる場合は 3 通りと 6 通り。最後の残音だけを検査するとすべて合格してしまう。加工した経路だけに ID を付け、途中の各離鍵で「どの声が残ったか」を実機で検査する。

[配線モデル](../tests/gate_design.py)では 8 分割 3 打の Millet に 2 打点目から参加すると、声別カウンターは 2、5、8、共有クロックは 4、7 で発火する。途中参加の意味が異なるため、Song と Note を一つの暗黙動作にまとめない。いずれも実曲での発生率や JSFX の負荷を示す実験ではない。

## 制作手順と追加候補

Waffle はセルとアレンジの往復、Biscuit は打点の編集、Tiramisu は鍵域と強弱の割当を担当する。標準 MIDI、FX チェーン、ルーティングに任せる範囲は[比較記録](../DEVELOPMENT-HISTORY.md#midi-の標準機能との比較)を参照。TrackSearch はその場の検索、TrackSets は選択の再利用。短い Lua から個別に呼べる入口を残す。Chocolat と Whipped Cream の切替、狭い幅、Shift の意味は実操作の再検査に回す。

外部製品との比較は既存の[機能表](../Effects/FX.md)と過去の調査に基づく。今回は競合の最新カタログの網羅性を調べていない。新機能は既存の組み合わせで欠ける操作を先に決める。研究候補は[計画の末尾](../ROADMAP.md#音作りに使うエフェクト)に分離した。
