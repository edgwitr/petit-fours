# REAPER で試すこと

## IR の準備と同期ディレイの初回負荷（2026-12-25）

REAPER 7.86、48 kHz。Ganache の分割 FFT では正規化係数が区間幅だけで決まる。カーネルを作るたびに全入力を 1 点ずつ割っていた処理を一括コピーに変え、逆変換の重なりを加算した後で係数を掛ける。先頭 512 タップの直接計算には掛けない。

[IR 単独試験](tests/ir_cost.py)は描画スレッドで同じステレオ WAV を 6 回選択。1 回目を分け、続く 5 回を平均した。最初の 2 秒素材の後に 8 秒素材を試すため、後者の初回には再利用できる領域もある。単位は ms。

| 長さ | 初回の合計 前→後 | 反復時の合計 前→後 | 反復時の FFT 準備 前→後 |
| --- | ---: | ---: | ---: |
| 2 秒 | 3.372 → 2.872 | 2.720 → 2.237 | 1.338 → 0.791 |
| 8 秒 | 25.382 → 21.335 | 9.850 → 8.030 | 4.883 → 2.860 |

### Charlotte 8 声の実再生

[前回と同じ構成](tests/live_rack.py)で 30 秒地点にステレオ IR と 24 枠を投入。Popcorn 21 個は左右の読み取り位置が等しいので、ステレオを交互に格納して補間位置も共有した。各区間は 1 回の測定。負荷が一定の環境での保証値ではない。

| 変更 | IR 選択 | 24 枠の設定 | ブロック準備と最初の 1 点 | 残り 511 点 | 合計 |
| --- | ---: | ---: | ---: | ---: | ---: |
| 前回 | 未分離 | IR と合計 10.99 | 未分離 | 最初の 1 点を含め 12.96 | 23.954 |
| FFT 準備 | 6.930 | 0.128 | 4.493 | 10.567 | 22.118 |
| FFT 準備＋左右隣接 | 6.610 | 0.112 | 2.064 | 11.480 | 20.266 |
| 上記＋歪み 4 倍 | 8.781 | 0.115 | 2.591 | 10.571 | 22.058 |

全変更を反映した 24 枠区間は切り替えを除く 5624 ブロックで平均 4.616 ms、最大 7.794 ms、超過 0。最長連続無音は 10 サンプル。

全変更を入れた試行では IR の時間が増えた。初回の OS・ホスト側の割り当てや読み込み時間も含むため、各変更単独の効果をこの差から断定できない。どの切り替えも 512 サンプル分の 10.667 ms を超える。デバイスへの出力欠落は未判定。

- [ディレイ比較](tests/echo_ring.py) は 678153 フレームで旧計算との誤差が表示上 0.000000000000。初期化と再利用に履歴の長さを使い、Popcorn と Cassata の全消去を廃止した。短い 24576 サンプルの書き込みで Popcorn の末尾は 185088 → 49664 セル。長時間再生で一周した後の容量は同じ。
- Cassata は初期化の開始位置が未定義の factory だったため、復元済みの変調表も消し得た。作業領域の先頭からコーラスの手前までに限定。初期化を含む GUI 試験は 30/30。埋め込みマクロの試験に先立ち、直前の操作で変更した Macro 4 を戻す。
- Ganache は 44.1 / 48 / 96 kHz 相当で単一インパルスに対する応答を比較し 9/9。単体と Assort、Charlotte はステレオ IR を差し替え、全 48000 点の誤差が表示上 0、末尾が +0.3376 → −0.3376 に変わった。

## 歪みの 4 倍処理（2026-12-25）

[比較用プロジェクト](tests/drive_cost.py)で 9 / 15 / 18 kHz、Fold の入力倍率 1 / 4、Silk は 2 / 4 の 12 条件を比較。48 kHz、ピーク 1 の正弦波を入力。直流と基本波を除いた残差 RMS を測定した。4 構成の小信号インパルスのピーク位置は 48/48 で設計値に一致。

| 構成 | 遅延 | Fold ×1 残差 9 / 15 / 18 kHz | Silk ×2 残差 9 / 15 / 18 kHz |
| --- | ---: | --- | --- |
| 従来の 2 倍 | 16 | 0.06696 / 0.06345 / 0.06265 | 0.01795 / 0.03157 / 0.03141 |
| 採用した 4 倍 | 16 | 0.05329 / 0.00035 / 0.01133 | 0.01426 / 0.00042 / 0.00140 |
| 外側を従来のままにした 4 倍 | 20 | 0.06688 / 0.00038 / 0.01311 | 0.01789 / 0.00040 / 0.00386 |
| 係数だけ変えた 2 倍 | 16 | 0.03426 / 0.06862 / 0.07414 | 0.00965 / 0.03393 / 0.03356 |

低い周波数側での平坦さを優先し、[係数の再計算](tests/halfband.py)を配布検査に追加した。15 kHz で Fold ×1 の基本波は 0.56938 → 0.56929、Silk ×2 は 1.03539 → 1.03236。高域を一律に削って得た改善ではない。強いドライブでは差が小さい場合もある。Fold ×4 の 15 kHz は残差 0.14365 → 0.11141。18 kHz は従来の出力自体がほぼゼロになり、4 倍では基本波 0.03304、残差 0.10502 となる。

ステレオ 256 サンプル換算の処理時間は 4096 サンプルを 5 回実行した最小値。Fold ×1 は約 40 → 80 µs、Silk ×2 は約 27 → 53 µs。両方とも同じ現行の曲線関数を使い、フィルターと履歴処理を比較した。リングを小さくしたため、Caramel は 389 → 293 セル、Marzipan は 913 → 817 セル、Brioche は 463 → 367 セル。Brioche の原音の遅延誤差と左右の漏れは表示上 0。

単体とラックの代表値比較は 55/55、境界値試験は 660/660、並列 IR は 1/1。描画式シェイパーは 14/14。15 kHz の残差 RMS は Soft 0.0000387、Fold 0.0003528、Silk 0.0004241。単発編集と連続編集の隣接差は 0.0101589 と 0.0099726。試聴による評価は未実施。

## Charlotte の実再生と高域の検査（2026-12-25）

[実再生用プロジェクト](tests/live_rack.py)を REAPER 7.86、48 kHz、512 samples、120 BPM で先頭から 2 回再生。1 ブロックは 10.667 ms。マスター送信は切り、実際のトランスポートで動く Charlotte の出力を計測した。手順は[検査一覧](tests/README.md#実再生の複合負荷)に記載。

### 1 回目の Performance Meter

| 区間 | CPU | トラック FX CPU | RAM use |
| --- | ---: | ---: | ---: |
| 停止 | 1.3% | 0.34% | 252 MB |
| Oscillator と Sift で 8 声 | 4.5〜4.7% | 3.1〜3.3% | 254 MB |
| 同じ 8 声と FX 24 枠 | 5.0% | 4.4% | 302 MB |

メーターを読んだ時点の値。RAM は REAPER 全体の表示値で、FX 単体の割当量や OS から別途取得した RSS ではない。FX 追加後の増加は約 48 MB。Popcorn だけで左右 160000 セルを 21 組書き込む構成。前回の短時間のアドレス調査と分けて扱う。

### 2 回目のブロック計測

3/4 入力のピークは 0.200。Chantilly の Key を 60% にし、Marzipan、Ganache（96000 フレームのステレオ IR）、Popcorn 21 個（各 1 秒）へ順に通した。24 枠の種類と配置を確認。90 秒でノートとキーを止め、30 秒間の余韻を追跡した。

| 区間 | ブロック数 | 平均 ms | 最大 ms | 超過 | RMS | ピーク | 最大隣接差 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 8 声 | 2813 | 3.287 | 5.737 | 0 | 0.03838 | 0.15621 | 0.02338 |
| 8 声＋24 枠 | 5624 | 4.706 | 7.100 | 0 | 0.01765 | 0.08788 | 0.05914 |
| 余韻 | 2832 | 3.598 | 7.241 | 0 | 0.00823 | 0.08661 | 0.00463 |

切り替えブロックは上表の時間集計から分離した。IR 読み込みとラック設定の準備が 10.99 ms、最初の処理まで含めると 23.954 ms。1 回目の 24 枠区間は準備時間 10.29 ms を別に測り、最初の処理を含む 5625 ブロックで平均 4.690 ms、最大 12.576 ms、超過 1 回。1 回目の最大値の発生位置は未記録。2 回目の定常区間では最大値が 30.016 秒に出た。

両試行で再生位置の飛び、範囲外の出力、0.25 を超える隣接差は 0 件。2 回目の発音中の最長連続無音は 10 サンプル（約 0.21 ms）、余韻の最終ブロックのピークは 0.00000259。検出対象は FX 内の信号で、デバイス出力の欠落や聴感上のクリックまでは判定していない。

### 高域と連続編集

[shaper.py](tests/shaper.py) の Math は 14/14。48 kHz で 15 kHz の正弦波を入力し、定常部 4800 点から直流と基本波の正弦・余弦成分を除いた。第 2 倍音から上はナイキスト周波数を超える。残差 RMS はこの条件での折り返しの目安で、基本波へ重なる成分は含まない。

| 曲線 | 直接計算 | 2 倍処理 | 残差の低下 |
| --- | ---: | ---: | ---: |
| Marzipan Soft | 0.0883386 | 0.0000601 | 63.3 dB |
| Marzipan Fold | 0.4768771 | 0.0634502 | 17.5 dB |
| Caramel Silk（入力 2 倍） | 0.1301475 | 0.0315684 | 12.3 dB |

3 条件とも残差は低下したが Fold と Silk には残る。5 ms の曲線切り替え中に 41 サンプルごとに端点を反転させたときの最大隣接差は 0.0098571。単発編集は 0.0100435。どちらも検査の上限 0.03 未満。

## FX の共通処理と負荷（2026-12-25）

REAPER 7.86、48 kHz、デバイス 512 samples。停止中の一時プロジェクトでマスター送信を切り、描画スレッドから製品の処理を呼んだ。時間は 256 samples あたり。実再生時の CPU 使用率、プロセスの常駐メモリ、音質は未測定。

### 処理時間

rack_profile.py は初期値の 1 枠に左右 0.25、−0.125 を入力。4096 samples を 1 回予熱し、続く 5 回の中央値を取る。設定とメモリ走査を除く。55 種のうち変更前の上位 5 種と、共通処理を変えた製品の抜粋。実行ごとの変動も含む。

| FX | 変更前 µs | 変更後 µs |
| --- | ---: | ---: |
| Chantilly | 370.8 | 198.6 |
| Ganache（Cab） | 203.4 | 189.3 |
| Brioche | 172.6 | 147.6 |
| Opera | 144.4 | 112.3 |
| Marzipan | 141.1 | 112.4 |
| Caramel | 138.0 | 101.1 |
| Decaf | 126.4 | 110.7 |

load.py はブロック処理込みで 16 ブロックを 1 組として予熱後 8 組の平均を取る。4 レーン各 6 枠。Charlotte はノート入力なし。中間版は帯域係数だけを事前計算し、最終版は帯域通過の計算を共有して左右が同じ間の合成と初入力前のキー処理を省いた。

| ホスト | 空 µs | Sift ×24 µs | Chantilly ×24 中間版 µs | Chantilly ×24 最終版 µs |
| --- | ---: | ---: | ---: | ---: |
| Assort | 10.02 | 773.58 | 5923.27 | 4151.36 |
| Charlotte | 77.66 | 862.13 | 5676.97 | 3899.43 |

48 kHz で 256 samples は約 5333 µs。外部キーあり、左右が異なるキャリア、発音中の Charlotte はこの時間を超える可能性がある。キー初入力と左右分離後は履歴を維持する。両経路を最初から動かした比較用インスタンスとの差は切り替えと余韻を含む 4096 samples で表示上 0.00000000。

### メモリ配置と共通化

ラック内の各 FX 専用領域を既知の値で埋め、初期化と測定後に値が異なる最後の位置までを数えた。途中の未使用領域を含み、共通の管理領域や外部 IR は含まない。遅延バッファを持つ製品では測定時間と入力にも依存する。

| 専用領域の先頭からの範囲 | 変更前のセル数 | 変更後のセル数 |
| --- | ---: | ---: |
| Roulade | 161000 | 988 |
| Brioche | 512 | 463 |
| Chantilly | 512 | 159 |
| Chime、Eclair | 512 | 12 |
| Skim、Decaf、Clarify | 各 512 | 4、24、64 |
| Marzipan | 919 | 913 |
| Caramel | 384 | 389 |

Roulade の回転部は 5 ms 分のリングを隣接配置。Caramel と Marzipan は左右一組の処理を共用し、DC 除去の履歴とカーソルを同じ領域に集めた。Brioche も同じチャンネル処理を使い、原音と FIR の重なりを解消。変更前後とも反対側への漏れと原音の 16 samples 遅延の誤差は表示上 0.00000000。

低位領域の末尾は Assort 7705808、Charlotte 7943536 セル。うち 24 枠の固定アドレス範囲は 320512 × 24 セルで変更なし。Popcorn は今回 185088 セルまで届く。短い試験の最終位置で全製品の枠を切り詰めると長い遅延で隣の枠に入る。次の調査では長い遅延と外部 IR を使い、実際に常駐するページを切り分ける。

### 機能差と回帰検査

- 55 種の単体スライダーとラックの項目・モードを双方向に照合。Spatula の 5 スイッチはモードのビットにまとめる。Ganache のファイルとチャンネルはホスト単位で共有する。Turntable の自由速度と Mix、Pinch の Mix はラック側に追加。これ以外の ID 差は検査で失敗とする。
- fx_parity.py は代表設定で 55/55、最大絶対誤差 0.0000000000。ステレオファイル 1/1。rack_stress.py は 44.1、48、96 kHz 相当で 660/660、並列 IR 1/1。
- shaper.py は 10/10。Marzipan、Assort、Charlotte の曲線編集で PASS、保存して再度開き 3 つとも RESTORED。Assort の操作 306/306、Icing の描画 20/20。
- package.py は 100 製品、共有ファイル 165 件、デモ 20 件。local_projects.py は 80 条件を各 2 回生成。

## 外部トリガーと 4 枚の曲線（2026-12-25）

REAPER 7.86、48 kHz、512 samples、120 BPM。マスター送信なし。試聴は未実施。

- [Sugar Key / Sugar Note](tests/pump.py) は Assort と Charlotte で各 Audio 2/2、MIDI 2/2、Timing 1。検査用に 3/4 の左右へ別々にパルスを与え、持続中の二重発火がなく、無音後の再検出と終了後の待機を確認。MIDI は 1 ブロック内のオフセット 17、43 で再始動し、29 のベロシティ 0 を無視。Assort 経由で Charlotte にも到達した。実際のキックでの検出精度は未評価。
- [従来の拍同期](tests/tape.py) は両ラックで PASS。[Marzipan](tests/shaper.py) は 10/10。初期曲線の 401 点で従来の線形補間との差は 0.000001 未満。中間曲線を別々に書き換え、4 位置の参照値を検査した。
- 旧 1 枚、旧 2 枚、新 4 枚の Draw を新しい単体と両ラックで開き、9 通りすべて RESTORED。旧 2 枚の点 48 は A が 0.5、B が −0.25 で、中間 2 枚は 0.25 と 0。新しい形式を旧版で開く動作は対象外。
- 単体とラックの比較 55/55、負荷 660/660、Assort 操作 306/306、パターン編集 20/20。Chocolat と Whipped Cream の通常幅と 72% で 4 枚のタブと Key 3/4 の配置を確認。狭幅は文字が小さい。外部トリガー時の末尾の折り返しを修正後、MIDI の待機表示を暗色の Assort 通常幅・Charlotte 狭幅、明色の Assort 狭幅・Charlotte 通常幅で再確認。

## Marzipan の A/B と Almond Swirl（2026-12-25）

REAPER 7.86、48 kHz、512 samples。マスター送信なし。試聴は未実施。

- [Math](tests/shaper.py) は 9/9。Morph 0〜100% の 401 点で、曲線の参照値と A/B から求めた線形補間値の差は 0.000001 未満。Morph 37% を含む単体とラックの比較は 55/55。ストレス検査 660/660、Assort 通常操作 300/300。
- Draw で A の反転、B へのコピーと部分編集、両ラックの Macro 1 の割り当てを検査。単体、Assort、Charlotte とも保存・再読込後に 48 番の点は A が 0.5、B が −0.25。前版の Draw を新しい処理で開くと A は 0.5、B は Fold の 1、Morph は 0%。旧版での再読込は対象外。
- Chocolat と Whipped Cream の標準寸法と 72% 表示で単体と両ラックの Edit A/B、Morph、グラフを目視。切れや重なりは見当たらず、狭幅では文字が小さい。

## Marzipan と Cocoa Dust（2026-12-25）

REAPER 7.86、48 kHz、512 samples。マスター送信なし。試聴は未実施。

- [Math](tests/shaper.py) は 7/7。Drive と Output は 0 dB、Mix 100%。1 kHz の正弦波で Soft の第 3 倍音は 0.1250466、Asymmetric の第 2 倍音は 0.1381530、定常時の平均は表示上 0.000000000。Soft に 15 kHz を入れた際の 3 kHz の折り返し振幅は直接参照で 0.1249296、2 倍処理で 0.0000386。この入力と曲線での測定値。端点変更時の最大サンプル差は 0.0100435。
- Draw は単体、Assort、Charlotte とも模擬ドラッグと反転後に PASS、保存して開き直して RESTORED。両ラックでは Cocoa Dust の配置と Mix、別の曲線の保持を確認。遅延は単体 16、直列 2 個で 32 サンプル。
- 単体とラックの比較 55/55、ストレス検査 660/660、Assort 操作 306/306、パターン編集 20/20。Chocolat と Whipped Cream の一時コピーで単体・両ラックの描画欄を標準寸法と 72% で目視。切れや重なりは見当たらず、縮小時は文字が小さい。

## Mochi と拍同期の音量変調（2026-12-25）

REAPER 7.86、48 kHz、120 BPM、マスター送信なし。試聴は未実施。

- [テープ検査](tests/tape.py) は 10/10。100 ms の減速と 50 ms の再始動で中間速度、両端の速度と読み出し遅延、Mix、ランプ入力の読み出し位置、書き込み位置の折り返し、左右比、領域末尾を確認。異なる履歴（−0.5 と +0.5）の境目に読み出し位置を置き、連続で方向を切り替えたときの受け渡し区間の最大サンプル差は 0.0020833。任意の素材での上限は未評価。
- Assort と Charlotte の入力を左 0.5、右 −0.25 に固定。左出力は Mochi で停止時 0、再始動後 0.5。Sugar Pump は初回の拍頭 0.05、拍の 90% で 0.5。Sugar Gate は拍の 40% で 0.5、90% で 0。全区間で左ピーク 0.5、左右比の誤差は表示上 0.000000000。Charlotte は最終飽和前で測定。
- 単体とラック 54/54、ストレス検査 648/648、Assort の操作 305/305。Mochi の単体は Chocolat と Whipped Cream の一時コピーで 604 × 304 の Live と 438 × 220 の Stop を確認。切れ・重なりなし。狭幅では速度表示が小さい。遷移中の目視と試聴は未実施。

## 3 Band の合流と保存（2026-12-25）

REAPER 7.86、48 kHz、512 samples。マスター送信なし。試聴は未実施。

- [同梱 FX とラックの比較](tests/band_lanes.py) は分割点 200 Hz と 3600 Hz。同梱 3BandSplitter → 3BandJoiner は 6 チャンネルで各帯域を等倍合流し、インパルスの誤差は表示上 0.000000000。通常の並列 3 レーンに Strudel を計 5 個置き各帯域を等倍で取り出すと、均等な Weight で出力は原音の 0.333333 倍になった。
- 3 Band は Assort と Charlotte とも 9 条件で最大誤差が表示上 0.0000000000。素通し、B に Caramel 2 段と D に 1 段（各 Mix 0%、合計 48 サンプル）、D の −18 dB、各帯域単独の初動、並列 Strudel、分割点の両端と移動を検査した。Charlotte は最終飽和の直前で比較。分割のみの追加遅延は 0 サンプル。
- [疑似操作と復元](tests/band_controls.py) は両ホストで PASS。分割点 2 個と低域レベルをドラッグし、解除後の接続と Weight を確認。再度有効にして保存し、再読込で両方 RESTORED。
- Chocolat と Whipped Cream の一時コピーで Assort は 860 × 740 と 611 × 525、Charlotte は 1330 × 830 と 944 × 589 を確認。分割点、レーン下の音量、3 Band に重なりや切れなし。狭幅では補足文字が小さい。Charlotte の目視確認は A / B 表示。
- 通常の Assort 操作 304/304、単体とラック 53/53、圧縮検査 18/18、ストレス検査 636/636。

## Press の Instant 3/4（2026-12-25）

REAPER 7.86、48 kHz、マスター送信なし。試聴は未実施。

- [単体・Assort・Charlotte](tests/duck.py) で PF Duck と同じ設定（−32 dB、8:1、Attack 1 ms、Release 210 ms、Mix 100%）にし、3/4 に 1 サンプルだけ −0.5 と 1 を入力。最初の減衰は通常 0.57730 dB、Instant 28.00000 dB。Instant は 210 ms 後に 10.30062 dB。右を左の −0.5 倍に保ち、誤差は表示上 0.000000000。Charlotte は最終飽和の直前で比較。
- [Assort の疑似操作](tests/assort_gui.py) は --stripe で 304/304。並列レーンの結合後に置いた Press は両モードとも 16 サンプル待ち、Instant は到達時に 12 dB 減衰。単体とラックの比較は 53/53、3 レートのストレス検査は 636/636。
- 単体の Instant を Chocolat と Whipped Cream で各 660 × 302、460 × 210 の一時コピーで確認。切れや重なりなし。狭幅の補足文字は小さい。

## Meringue と Trifle（2026-12-25）

REAPER 7.86、48 kHz。マスター送信なし。試聴は未実施。

- [圧縮検査](tests/compression.py) は 18/18。上下圧縮・伸張、6 dB のニー、持ち上げ上限、強音への切り替え、無音、Depth 0、左右連動、Time、45 / 120 / 500 / 2500 / 9000 Hz を確認。原音・左右の誤差は表示上 0.000000000。
- Assort と Charlotte で Meringue → Trifle の初期値を直列にした。左入力 −48 dB → −42 dB → −40.20 dB、−6 dB → −12 dB → −13.92 dB の計算に最終出力が一致。右は左の −0.5 倍を維持。Charlotte は最終飽和の直前で測定。
- [単体とラック](tests/fx_parity.py) は 53/53、最大絶対誤差は表示上 0.0000000000。[ラック検査](tests/rack_stress.py) は 3 レートを模擬し 636/636、Failed 0。
- Chocolat と Whipped Cream の一時コピーで 660 × 280 と 460 × 195 の表示を確認。狭幅では補足文字が小さい。FX 追加画面で F5 の後に `Petit Fours comp` を検索し、Press、Nougat、Meringue、Trifle の機能名が先頭に出ることを確認。

## Ribbon の位相分散（2026-12-25）

REAPER 7.86、48 kHz、512 samples。マスター送信なし。試聴は未実施。

- [単体・Assort・Charlotte](tests/ribbon.py) とも左入力の単位インパルスでエネルギー 1、600 Hz の応答 1、右出力 0。Q 1 での群遅延は 611.78375 サンプル（12.75 ms）で理論値と一致。Charlotte は最終段の飽和処理の直前で測定。
- [単体とラック](tests/fx_parity.py) は 51/51。最大絶対誤差は表示上 0.0000000000。[ラック検査](tests/rack_stress.py) は 3 レートを模擬して 612/612、Failed 0、並列 IR 1/1。
- 単体の Chocolat と Whipped Cream を一時コピーで各 420 × 236、300 × 169 に指定し、ノブ、ラベル、群遅延表示に重なりや切れなし。狭い幅では補足文字が小さい。直接ドラッグでは変更を確認できず、疑似ドラッグで Center 207 Hz、Q 2、73.82 ms を確認。RPP も 207、2 を保存。

## 画面とリンクの再読込（2026-12-25）

macOS、REAPER 7.86、48 kHz、512 samples。マスター送信を切り、FX チェーンを閉じて保存。再読込には SHOW だけを戻した RPP のコピーを使用。試聴なし。

- Biscuit 77/77、Icing 20/20、Nougat 4/4。Icing は panel だけを後に展開すると preset の ui_changed が未定義になるため、3 本とも製品の import 順を維持して一時フォルダの入力処理だけを差し替えた。Nougat は廃止済みの内蔵プリセット選択を Shift 微調整に変更。Treble は −15 から −13.7 dB、Bass はリセット後 −18 dB。自動操作を外した製品コードで 3 本を再保存し、操作値と Biscuit 160・Icing 68 個の float が一致。Icing のリアルタイム出力は比較から除外。
- Meter は初回と再読込で 7/7。FFT 0.5、Hann 0.25、残留ハム 0.00007853。
- Keys は再生中に初回・再読込とも PASS。Tune −8〜+9 st、不一致 0、ピーク 0.12044。Sugar と Yeast のリンクは両条件で変動し、音声ピークは制御のみ 0、音声あり 0.03162 で再読込後も一致。
- Cinnamon は先頭の点を編集、Undo、Redo して 9 フレームを照合。Patisserie は Off → MIDI Gate → 空 → MIDI Gate → Off → Velocity の 6 状態を全バイト照合。製品の書き出し形式に合わせて検査の期待値を 4 から 6 に修正。

## Waffle とアレンジの同時演奏（2026-12-23）

macOS、48 kHz、512 samples、240 BPM、固定 4/4。マスターを絞り、Lua からランチャーを起動。アレンジのトラックは検査用 FX、クリップはプレイヤーの MIDI 送信記録と WAV の振幅で照合。

- リピートなしで第 3〜8 小節を通過。アレンジのノートは 6 回。別の 2 行の MIDI は 60・61・62 を 2 周し、WAV の位置も 1・2・3 を 2 周。履歴欠落なし。
- 第 6 小節から 1 小節または 2 小節をリピートしても、3 小節周期は継続。曲末で本体が停止したときはクリップも停止。アイテムのないプロジェクトではリピートなしで 6 小節目まで確認。
- 120 BPM の長尺 WAV 試験は 8 行 × 16 小節一致。先読み 1 回の最大 43.2 ms、連続区間の境界振幅は最小 99.45%。
- 長さの異なるループでの MIDI 録音は Lua テスト。聴感、実機鍵盤、小節途中のループは未確認。

## Waffle のセル独立（2026-12-23）

macOS、100 BPM、クリップ素材のない試験曲。試験用 Lua から通常の読み込み、コピー、再生、解除を実行。マスターを絞り MIDI プレイヤーの送信記録を確認。

- アレンジの 9 小節の反復からセルは生成されない。手動コピーで 9 音を保存。元の 60 を 71 に変更し、第 6〜9 小節をループ指定してもセルの送信は 60。解除後は空セルでアレンジには 71 が残った。
- 固定ループ廃止前の試験では演奏中は 0〜9.6 秒。停止後は 12〜21.6 秒、カーソル 1 秒、リピートオフに復帰。

## Waffle の開始小節（2026-12-23、試作終了）

macOS、EmptyClips.RPP の試験用コピー、100 BPM、48 kHz、512 samples。マスターをミュートし、Lua で通常のランチャーを直接起動。第 6〜9 小節をループ範囲に指定した。

- 曲頭のノート 60 は対象外。第 6・9 小節の 67・68 が 1・4 列目に入った。
- 1 列目を 6 小節演奏。MIDI プレイヤーは毎小節 67 を 1 回送信。3 小節の WAV の位置は 1 → 2 → 3 → 1 → 2 → 3。4 小節で折り返しても演奏履歴の欠落なし。
- 停止後の編集カーソルは 1 秒、リピートはオフ、ループ範囲は 12〜21.6 秒に復帰。実マウス、聴感、演奏中の範囲変更は未確認。

## Waffle の入力モニターと重ね録り（2026-12-23）

macOS、REAPER 7.86、EmptyClips.RPP、100 BPM。マスターを絞り、試験用 Lua からメニュー番号と仮想鍵盤のイベントを入力。Biscuit 直前の検査用 JSFX で押鍵・離鍵とバスを数えた。聴感、物理鍵盤と実マウスは未検証。

- 2 小節の S4 で Overdub MIDI を予約。待機中の 93 と 94 はモニターにだけ届き、3・4 小節目の 95 と 96 を 4 拍差で追加。停止後に 38 → 40 音、標準 Undo で元ファイルの 38 音、Redo で新ファイルの 40 音。
- 別試験でモニターオフの 93 とアレンジの 94 はともに 0 件。オンに戻した 95 と 96 は音源前のバス 1 で各 1 組。押鍵中にオフにした試験では 93 の押鍵と離鍵が各 1 回。重ねた 95 は再生でも検出した。停止時に入力 FX 1 → 0、通常 FX 8 → 7。録音待機と入力モニターはオンを維持。
- [Lua 試験](tests/clip_record.lua) でループ位置、同音の重なり、同時打鍵、チャンネルの独立、元データの不変性を検査。

## Waffle 演奏中の複数小節録音（2026-12-23）

macOS、REAPER 7.86、EmptyClips.RPP、100 BPM。隔離環境で再生し、試験用 Lua からセル座標とメニュー番号を指定。実メニューの Record MIDI → 2 bars が 2 を返すことも別途確認。

- 3 小節目で Biscuit S5 に 2 小節を予約。仮想鍵盤入力に送った開始前の 55 は入らず、4 小節目の 60 と次周の 1 小節目の 67 は開始位置 0.0354、4.0354 拍で保存。演奏を継続して S5 を選び、7 小節目にプレイヤーの列 5 と発音を確認。停止後の標準 Undo で空に戻り、Redo で同じ 2 音を復元した。
- [Lua 試験](tests/clip_record.lua) は全 5 種の長さ、複数回の折り返し、無音、シーク、停止中の 4 小節を検査。実鍵盤と聴感は未確認。

## Waffle の素材交換と MIDI 録音（2026-12-23）

macOS、REAPER 7.86、EmptyClips.RPP、100 BPM、マスターを絞った隔離環境。入力座標・キー・メニュー番号を試験用 Lua で注入。実マウスと聴感は未確認。

- Bells の WAV 1 ↔ 2、Undo live edit、Redo live edit。プレイヤーが小節ごとに読んだ索引は 0 → 1844168 → 0 → 1844168。旧版と新版を再利用し、演奏中の曲にはまだ元の割り当てが残った。
- 停止後 Waffle - Assign clips で 2.wav、標準 Undo で 1.wav、Redo で 2.wav。Bells の FX はいずれも 0。さらに古い履歴には Remove FX が残る。一時 FX の追加と削除を別々のブロックで囲っても、演奏をまたいで囲っても復活し得た。
- 空の S5 で Record MIDI。StuffMIDIMessage で入力 62（仮想鍵盤）へノート 62、ベロシティ 90 を送信。Clips/Media の MIDI を再読し、開始 0、チャンネル 1、音程と強さを照合。標準 Undo で空に戻り、Redo で同じファイルが復元された。機器とチャンネルの絞り込み、同音再打、和音、入力履歴の欠落とキャンセルは [Lua 試験](tests/clip_record.lua)。

## 本体の移動モードと Waffle Keys（2026-12-23）

macOS、REAPER 7.86 の隔離環境で EmptyClips.RPP を使用。マスターを絞り、キー・選択行・列・再生状態を計測。

- 右ドックへの直接起動と、フローティングからドックに移す方法では gfx.getchar(65537) が 5。フローティングでは 7 でフォーカスあり。フォーカス判定は維持した。
- 仮の F8 で Alt-16 を有効にし、j l で 2 行目、2.4 秒、k h i で先頭・解除。F8 は画面配置と競合するので、空いていた b に変更。f で開く Track Manager ではキーが検索欄に届いた。
- 配列を検証用 reaper-kb.ini に追加。b j w l Enter で Bass 第 2 セルが停止から再生へ、Space で停止。Esc で本体に戻り、k で Bells へ。クリックなし。配布ファイルのインポート画面、別 OS、聴感は未検証。

## Waffle のフォルダ演奏（2026-12-23）

macOS、REAPER 7.86 の隔離環境。マスターを絞り、プレイヤーの再生記録を読んだ。

- 試験用の小節数を通常のセルと同じ bars に統一し、MIDI 検算を tests に移した。PetitAudioLab のステレオと MIDI 混在 8 小節、PetitClipLab の MIDI 12 小節、シーク、境界 98 ms 前の休符予約、停止が通った。どちらもアイテム数は 3 のまま。
- tests/empty_clips.py の EmptyClips.RPP で Clips/01〜03 を 02〜04 に移し、先頭に空の親を挿入。Bells と Bass を子にして親を折り畳み、Biscuit を外に残した。画面なしで scene(4) を開始し、1 小節目に folder(1, 2)、2 小節目に folder(1, 0) を予約。子 2 本はともに 4 → 2 → 休符。Biscuit は 4 列目の 2 小節ループを 0 → 1 → 0 と継続した。入れ子とドックへの転送は tests/clip_manual.lua で検査。

- 同じ構成で親行の演奏キーを検査。停止から 2 で親・子・子・外が 0/2/2/0、全体の v から 3 で 4/3/3/4、0 で 4/0/0/4。子の Rest 表示を確認。Chocolat と Whipped Cream のフローティング幅 350 と 214 で親行のラベルと強調表示に重なりなし。
- 自動クリックは押下中も gfx.mouse_x/y が 1155/645 に固定され、ウィンドウ外だった。セル位置での押下は Lua で検査。実マウス、ドック内の親行と高 DPI は未確認。

## Waffle の検索と標準操作（2026-12-23）

macOS、REAPER 7.86 の隔離環境。tests/empty_clips.py の EmptyClips.RPP（Bells、Bass、Biscuit、アレンジは空）を使用。個人設定と同じ modal = true で、音量を絞り、キー、行、列、演奏状態を記録。以下は実行できた手順の数で最短保証はない。

| 目的 | 操作 | クリック | 打鍵 |
| --- | --- | ---: | ---: |
| REAPER の一覧で Bass を探し、行を選んで戻る | View → Track Manager → b a Tab ↓ Esc | 2 | 5 |
| Waffle の先頭行から Bass へ移動 | / b a Enter | 0 | 4 |
| 同じ検索から第 2 列の再生・停止・終了まで | / b a Enter l Enter Space Esc | 0 | 8 |
| Bass 選択で起動後、第 2 列の再生・停止・終了 | l Enter Space Esc | 0 | 4 |

- 標準アクション 40906 で Track Manager を開ける。検索欄の Enter だけではフォーカスは移らず、Tab → ↓ で Bass 行が選択された。これは一覧の選択まで。空のアレンジで Waffle のセルを発音する部分は標準操作と共通ではない。
- Waffle は起動操作を除きドックにフォーカスがある状態から数えた。今回の起動直後はフォーカスがなく、別途余白を 1 回クリックした。起動時の強制フォーカスや本体のキー横取りは行わない。
- Bells 選択のまま Bass の第 2 列を演奏。別試行で Bass の第 2 列を再生中に /be → Enter で Bells の同じ列に移動。Bass の再生セルは変わらず、Space 停止後に MOVE の Esc でタブが閉じた。
- Biscuit S2 を m で開き、標準 MIDI エディターで j k Esc を入力。Track Manager の検索欄では「hjkl i /mn」を入力。どちらも Waffle のキー記録に混入しなかった。
- /b → Enter → n で Bass → Biscuit → Bells。自動操作の Shift+N は小文字 n、修飾フラグ 0 として届いたため実機の逆送りは未確認。大文字、Shift フラグ、UTF-8 の削除は Lua で検査。日本語 IME、別 OS、別テーマ、聴感は未検証。

## Waffle をクリップランチャーに統一（2026-12-22）

- REAPER 7.86 / macOS、Chocolat。再起動後に個人用 Waffle.lua を実行。Rhythm.RPP の既存セルを右の Waffle タブに表示し、下に標準 Mixer が残ることを確認。l → i で LIVE の第 2 列へ移り、Esc 2 回で終了。改名後の Whipped Cream、別倍率と再生音は未確認。
- これ以前の統合パネルとキー転送の記録は撤去前の試験結果。現行の操作は [Waffle](Actions/waffle/README.md) を参照。

## Clips の MOVE と LIVE（2026-12-22）

- macOS / REAPER 7.86、試験用 Rhythm.RPP。Chocolat と Whipped Cream の 350×510 と 190×510 で両モードを目視。狭幅の休符を短縮し、通常幅のページボタンを再確認。別倍率は未検証。
- 右へ 4 回で 5 列目、左へ 4 回で 1 列目。移動中は停止したまま。Enter で再生、i で LIVE、Esc で MOVE に戻っても Stop ボタンが残り、Space で停止。音声出力の比較はしていない。
- Waffle の r・b・t から各入力欄を開きキャンセル。c → l → l → i で右ドックが LIVE 1 / 3、Esc → Tab → 2 で Routing に戻る。3 → c → h で Pantry を表示したまま MOVE 1 / 2 に移動。全トラックをまたぐスクロールと外部エディターでの入力は実機未検証。

## Set FX と個人用 Waffle（2026-12-22）

- REAPER 7.86 / macOS。[新規タブの試験](tests/set_fx_reaper.lua) でスロット 1 と 2 の Mousse（片方は改名）を 25% に変更し、一度ずつの Undo / Redo を確認。未選択・未挿入のトラックを保持。同値再実行、範囲外、存在しない名前で変更回数が増えず、エンベロープがあると他の対象も変更しない。単独アクションの入力欄でも拒否を確認。外部 FX、録音中の動作は未検証。
- 個人設定の f、a、v で検索・別名付き追加・変更の各入力欄を確認。Rack の見出しとタブの重なりを修正。Chocolat と Whipped Cream の 920×460、760×220 で Rack を目視。Tab / Enter で狭い Chocolat の Routing、Whipped Cream の Routing と Pantry を確認。全パネルの全倍率とマウス操作は未確認。

## アイテムと MIDI ノートの検索（2026-12-22）

- REAPER 7.86 / macOS。Project Media/FX Bay の Media Items で選択連動をオフにし、Euclid で Euclidean rhythm が残り、NoMatchPF000 で 0 件、Clear で一覧が戻ることを確認。連動オンでの操作は未検証。
- 同じテイクを標準 MIDI エディターで開き、Filter のオフ → オン → オフを確認。ノート条件と選択操作はガイドで確認。0 件で Set selection を実行した場合の選択保持は未検証。

## Patisserie の外部 CV・Gate（2026-12-22）

- REAPER 7.86 / macOS、96 kHz、512 サンプル。[試験曲](tests/patisserie_out.py) を保存・再読込し、[3 秒の試験](tests/patisserie_out.lua) を実行。Plate の Audio は Off。Molasses → CV Out → Mousse Decay と Millet → Gate Out → Mousse Mix を同時に接続。リンク元 CV の正規化値は約 0.689〜0.736、Mix は 0% と 100% の両方に追従。トラックのピークは 1.5 × 10⁻¹⁶ 程度。ブロックをまたぐ遅れは許容し、サンプル単位の同期は未検証。
- [保存試験](tests/patisserie_file.py) は 12 枠・64 枠合計 70 件一致。[画面・配線試験](tests/patisserie_gui.py) は 459 件合格。検査用コピーで Plate を開き Chocolat と Whipped Cream の描画倍率 100%・75% を目視。端子と値の切れ・重なりなし。実ウィンドウの幅変更、150%・200%、手動でのリンク選択、他社 FX は未確認。

## Honey Room（2026-12-22）

- macOS / REAPER 7.86。[実機試験](tests/honey_room.lua) で検証用チェーンを空トラックの FXCHAIN に読み込み、RPP を保存・再読込。マスター送信を切って再生。Macro 1 を 0 → 75% に設定すると Mousse の Decay は 1.4 → 3.6 秒。Mix は最大 31%、Plate を −60 dB にすると 10% に戻った。PARAMBASE は対象 JSFX の秒・% で指定した。
- FX ブラウザからの手動挿入、既存 FX の後ろに追加した場合、聴感は未確認。GUI と DSP の変更なし。

## Clips から Tart・Granita へ（2026-12-22）

- REAPER 7.86 / macOS。[試験](tests/clip_instruments.lua) では録音バッファとメニュー選択を模擬。48 kHz ステレオ float の 1 超えと逆相を含む入力で両楽器を作成。各 1 回の Undo / Redo、再読込後の元セル、再保存した両楽器の全 96,000 サンプルを照合。上限超過時はトラックを追加しない。
- Chocolat の通常幅で元セルの波形と両トラックを目視。[ドック試験](tests/clip_bank.lua) では 2 ページ目の右クリックから両 FX の生成までを模擬。実画面ではポップアップの表示・選択を確認できず。狭幅、Whipped Cream、倍率別、実音の試聴は未確認。ボタンの配置・画像は変更なし。

## 追加メニュー、Honey Steps、Biscuit（2026-12-22）

- [x] REAPER 7.86 で [Patisserie](tests/patisserie_gui.py) 450 件合格。検査用コピーで Chocolat と Whipped Cream の描画倍率 100% と 75% を目視。4 列 × 6 行で切れや重なりなし。実ウィンドウの幅変更と 150%・200% は未確認。
- [x] 新規 FX の画面を開く前の TrackFX_SetPreset は初回失敗。画面を開くと PF Honey Steps が標準欄に現れ、Auto とマクロを確認。RPP 保存後の JS_SER は配布データと 468 バイト一致。マスター送信を切って約 2.2 秒再生しピーク 0.0944。聴感は未確認。
- [x] [Biscuit と Rhythm](tests/rhythm_reaper.lua) を一時プロジェクトで実行。Pocket の Swing 25% で MIDI アイテムとセルを比較。960 PPQ のキック 0、ハット 780、スネア 1740 tick で強さ 112、48、45 を確認。重複拒否、Source 維持、Undo / Redo、保存と再読込も合格。

## Scoop、Molasses、Syrup、Peel（2026-12-22）

- [x] macOS / REAPER 7.86。[Patisserie](tests/patisserie_gui.py) 450 件合格。Sesame と Poppy の連続打点、Scoop の入力選択と循環拒否、Fold の切替、Molasses の初期値・上下の変化量・目標値への到達、Syrup の音量追従、Peel の再トリガーと離鍵後の完走を含む。[保存検査](tests/patisserie_file.py) は通常版と 64 枠版の計 64 件で再保存したデータが一致。
- [x] 検査用コピーで新規の単体 2 製品と Patisserie の 4 パネル、追加メニューを Chocolat と Whipped Cream、描画倍率 100% と 75% で目視。切れや重なりなし。75% では追加メニューが細かい。実ウィンドウの幅変更、150%・200%、単体のパラメータリンク経由の出力と聴感は未確認。

## Millet と Sieve（2026-12-22）

- [x] macOS / REAPER 7.86。[Patisserie](tests/patisserie_gui.py) 423 件合格。Poppy の位相を検査用に進め、8 分割 3 打、4 分周、XOR を 16 パルス確認。再開後の 13 分割 5 打・回転 −1、Reset と Clock の同時入力、論理演算 5 種も検査。[保存検査](tests/patisserie_file.py) は通常版と 64 枠版を含め 62 件合格。
- [x] 単体版と Patisserie の検査用コピーで Chocolat と Whipped Cream、描画倍率 100% と 75% を目視。縮小時は文字が小さいが切れや重なりなし。実ウィンドウの幅変更、OS 側の倍率変更、150%・200%、単体間の短いパルスの伝達と聴感は未確認。

## Tart と Granita の再生処理

- [x] macOS / REAPER 7.86、48 kHz。変更前の d85fd74 と [比較用 JSFX](tests/source_parity.py) で同じ 32 kHz の素材を再生。検査用に出力を @block で測定し、マスター送信を切った。複音、ベンド、離鍵、再打鍵を含む各 16,000 サンプルで Tart の Once・Loop・Reverse・Rev loop・Scrub と Granita の最大差はすべて 0。Once 以外は Start 20%、Position 42%、In 10%、Out 88%。
- [x] 両製品の検証用コピーに正弦波を入力。各 2,048 フレーム録音し、MIDI 60 で出力を確認。測定値を消して RPP を開き直しても発音し、再保存した録音データはバイト単位で一致。マイク入力と聴感は未確認。[配布検査](tests/package.py) で不要な再生処理の混入を検出する。

## Pantry の録音素材

- [x] macOS / REAPER 7.86。検証用 JSFX で 32 kHz のステレオ WAV を各製品の保存処理に通し、元 WAV を移動。標準の FX 名に戻した RPP から Tart ↔ Granita、Charlotte・Patisserie の共有バンクと Tiramisu の 2 スロット → Tiramisu、Charlotte の編集波形 → Churro を空の曲に追加。Undo・Redo、再読込・再保存後の録音 6 件と書き出した WAV の PCM が保存元とバイト単位で一致。試聴は未実施。
- [x] 48 kHz ステレオ 576,000 フレームを Tiramisu に追加。7 枠すべて同じ長さの合成 RPP は Lua で全件検出。[Lua 5.4 の回帰試験](tests/extract_media.lua) は共有バンク、IR・波形の併存、リンク除外、壊れたデータ、WAV の上書き拒否を確認。
- [x] Waffle の Pantry を実機で表示。検証用にテーマ名を切り替え、Chocolat と Whipped Cream の 920×580・760×430 で一覧と Use... の余白、狭い幅のページボタンを確認。他の表示倍率は未確認。

## Waffle の操作分離

- [x] REAPER 7.86 で [clip_stream.py](tests/clip_stream.py) の PetitStream.RPP を同じフォルダに PetitHeadless.RPP として複製し、[ClipLab.lua](tests/ClipLab.lua) を実行。[画面なしの試験](tests/clip_headless.lua)で 4 行目だけ → 全 8 行 → 4 行目だけ休符 → 停止。各行の選択・信号の有無と停止後の一時 FX・ループ・カーソル復元を確認。別途、シーン切替だけ別の一時 ReaScript から送っても合格。PetitAudioLab もステレオと MIDI で 8 小節合格。
- [x] Lua 5.4 の [ドック試験](tests/clip_manual.lua) で縮小時の 4 行目、独自キー、シーン、別タブへの切替、[Waffle](https://github.com/edgwitr/petit-fours/blob/98aca71/tests/waffle.lua) で同じ操作列のボタン・キー・単独実行を模擬。実機の MIDI コントローラーは未確認。

## Cacao・Almond の共通メニュー

- [x] 2026-12-21 REAPER 7.86 で [発音検査](tests/ingredients.py) は Charlotte、Patisserie とも新規・再読込で各 19/19。保存した Cacao と Almond の選択値を読み出してから全組み合わせを再構築し、各 4096 サンプルの絶対値の和を比較。聴感評価は含めない。
- [x] Chocolat で Cacao、Whipped Cream で Almond を両ホストの通常幅・約 75% 幅で目視。縮小と配色は検査用コピーで指定。メニューの戻り値を模擬した操作検査は [Charlotte](tests/charlotte_gui.py) 66/66、[Patisserie](tests/patisserie_gui.py) 410/410。片方の変更で他方を保ち、キャンセルで値が変わらない。

## Charlotte v16 と同梱音色の整理

- [x] REAPER 7.86 の [接続検査](tests/charlotte_gui.py) は Chocolat と Whipped Cream の通常幅と縮小幅で各 63/63。メニューは模擬入力。FM と Ring の計算、16 行接続、循環拒否、移動・削除も検査した。
- [x] [グループ](tests/charlotte_groups.py) は 9/9。[マクロ](tests/charlotte_automation.py) は行を移動・削除・再追加した 4 区間で低値と高値の双方を確認。保存した 5 種の発振器の接続を製品版で読み直し、再保存した値を照合した。
- [x] [単体検査](tests/standalone.py) で全 91 製品の設定変更後と再読込後の処理を確認。

## 検証記録

手元のマウス、ディスプレイ、耳で確認したらチェックを入れる。デモを保存するときは別名で。

macOS の制限付きシェルから REAPER の実行ファイルを直接起動すると、ヘルプ表示でも `_RegisterApplication` で異常終了した（2026-12-18）。この環境ではシェルからの直接起動を避け、実機検証は通常の REAPER の新規タブで行う。

## 操作整理後 ｜ 2026-12-20、REAPER 7.86

- [x] 実機の模擬入力で Mint 32/32（MintSorbet の Sugar Sky を使う）、Icing 20/20、Biscuit 77/77、Nougat 4/4。共通素材 37/37。
- [ ] 旧相対リンクの別環境での再読込、Clips の実マウスでの移動と交換、Mint に差し替えた 5 曲の音量バランスを確認する。

## Clips の編集・録音・曲末への追加 ｜ 2026-12-20、REAPER 7.86

- [x] CopyClips.RPP の演奏中に Bells S1 の L を 1 から 2 に変更。停止を挟まず Bells が 2/2、Bass と Biscuit が 1/1 の表示になり、3 本のメーターと出力録音を確認。
- [ ] 標準 MIDI エディターでのノート変更直後の発音、長い保持音の切替、編集前後を含む H の書き出しは実機で再確認する。版の選択と容量不足時の保留は Lua で検査。
- [x] MixedClips.RPP で Biscuit の S6 を選んで停止。S8 に Y で録音。96 kHz、ステレオ、32 bit float、230,400 フレーム。録音した S8 と元の S6 を切り替えてドラムを試聴。旧操作 K → N → U で複製し、S8・S12 が RPP で同じ相対パスを参照することを確認。
- [x] S9 への録音を Space でキャンセル。セルは空のまま、追加ファイルなし。S10 を S11 に移し、REAPER の Undo で表示が戻った。
- [x] H で S8（WAV）→ S6（MIDI）→ S7（WAV）を曲末に追加。保存した RPP で 14.4 秒、16.8 秒、21.6 秒の順に並び、一時 FX が残らないことを確認。再追記も確認。
- [ ] 外部入力、遅延の大きな FX、複雑なルーティング、演奏中のミュート変更は未検証。実機の入力は 0 チャンネル。

## Clips のページ送りと混在再生 ｜ 2026-12-20、REAPER 7.86

- [x] MixedClips.RPP の Biscuit だけを鳴らし、S5 のベル → S6 のドラム → S7 のベース → S10 のドラムを録音で確認。停止して保存した RPP に一時プレイヤーが残っていないことを確認。
- [x] Chocolat と Whipped Cream の通常幅・狭幅でページ番号、見出し、波形と MIDI ノートを確認。P・N で移動。別倍率は未検証。
- [ ] 実マウスで矢印を確認する。自動操作では押下中の gfx 座標が (2, -15) に固定された。Lua の模擬クリックで右に移動後、6 列目へ割り当てた素材の再読み込みを検査した。

## Clips の長尺再生 ｜ 2026-12-20、REAPER 7.86

- [x] [LongClips.RPP](Design/Waffle.md#空のアレンジで試す) のシーン 1 を再生し、Bells（float32）、Bass（PCM32）、Biscuit（SMF 形式 1、2,016 ノート）の出音とメーターを確認。X でシーン 2、Z で 1 に復帰。先頭から再生して本体が 4 小節で折り返した後、2 小節目で各行は 1/1、1/1、6/96 と表示された。
- [ ] 96 小節全体の折り返しと多トラックの負荷を実機で確認する。600 行は Lua のメモリ配置のみ検査済み。

## Ganache と操作ごとの再点検 ｜ 2026-12-18、REAPER 7.35

- [x] [ganache_hosts.py](tests/ganache_hosts.py) の `--drop` で単体・Assort・Charlotte に座標とパスを渡した。96 kHz のステレオ WAV を 48 kHz で 48,000 フレームとして読み、再起動したプロジェクトで Saved 1。元ファイルを退避すると Link 1、IR 0、Dry 表示。別試験の `--drop --list` では全画面で Link 0、一覧の IR に復帰。単体とラックの代表設定 50 組は最大絶対誤差 0。
- [ ] Finder から単体の波形表示と両ラックの編集パネルへ実際にドロップする。上の検査では Finder の操作を模擬した。
- [x] 全製品のドロップ受付とポップアップ呼び出しを検索し、位置決めとクリック消費を panel に集約。キャンセル時の処理、選択先、保存方法は各画面に残す。ノブと Tiramisu のバーはドラッグ、微調整、リセットを共有し、移動距離はそれぞれ 150 と 100。素材のリンク切り替えは失敗時に元の状態を保ち、欠損時の再接続は各楽器の素材数に合わせる。
- [x] 模擬入力で Patisserie 367/367、Assort Stripe 297/297、Charlotte Glaze 85/85、Biscuit 75/75、Icing 18/18、Mint 29/29、Tiramisu 87/87。Mint と Charlotte の検査には元の試験曲の保存データが必要。素材管理 37/37 と保存データ照合、ドロップ 26/26 も通過。

## 波形とサンプルのドロップ ｜ 2026-12-18、REAPER 7.35

- [x] [drops.py](tests/drops.py) でファイルの受け渡しと座標を模擬し、音声側への反映を手動で進めた。Patisserie と Charlotte 各 8/8、Cinnamon 2/2、Slice と Granita 各 3/3、Tiramisu 2/2。範囲外の入力が残らず、Slice の取り込み中に Cinnamon が作業領域を上書きしない。Edit の周期長も維持。
- [ ] Finder から両ホストの小さな波形表示へ直接ドロップする。単体版で確認済みの操作をホストでも確認する。

## 配布物と記録 ｜ 2026-12-18、REAPER 7.35

- [x] 追跡ファイルだけを一時フォルダに展開し、そこで Git の索引を作り直して検査した。`python3 -B tests/package.py` で 80 種の依存関係、308 音色、共有ラック 11 種、53 プロジェクト、外部 WAV と説明のリンクを照合。scores、charlotte、mint、sprout、flowers、layers、patisserie も通過。MIDI 入りは 50 曲。Chocolat と Whipped Cream は両方とも生成し、tests/themes.py で各 382 設定・1,266 項目を確認。
- [x] 一時コピーの [CafeCreme.RPP](https://github.com/edgwitr/petit-fours/blob/f6a902889fac7b0cdc084d57cfeef6dfe137808c/Examples/CafeCreme.RPP) を既存の REAPER で開いた。FX チェーンで Assort をバイパスし、Undo で有効に戻した。再びバイパスして保存し、タブを閉じて開き直すと Assort は無効、ラック内の Ganache は On。Assort を有効に戻して Sprout と Biscuit の 4 小節を試聴。今回はホスト側のバイパスを検査した。ラック内のマクロ編集と復元は [専用検査](tests/macro_restore.py) を参照。
- [ ] 新規の REAPER 環境でコピーによる導入、FXCheck の Sprout.wav、リンク素材の復旧を確認する。

## 大掃除 ｜ 2026-12-18、REAPER 7.35、96 kHz

- [x] [負荷測定](tests/load.py) と [変更前後の記録](Design/Hosts.md)。Assort 291/291、Charlotte 484/484、Patisserie 367/367。空のラックでの原音と入力ゲイン、最後の変調器を消した後の位相と出力、再接続を確認。共通 FX は単体比較 50/50、44.1・48・96 kHz のストレス検査 600/600、並列 IR 1/1。
- [x] [単体検査](tests/standalone.py) 80/80。音源 10、制御 12、ラック対応 FX 50、ルーティング 3、計測 2、ホスト 3。各製品の slider1 を初期値から 1 目盛り変更した無送信の RPP を保存し、閉じて再度開き、もう一度保存。両回の @sample で値と左右の出力範囲を検査。全音色の試聴や全ノブのマウス操作は対象外。音色バンクと Recipe は別途 Python で照合。
- [x] [単体とラック](tests/fx_parity.py) 50/50、最大絶対誤差は表示上 0.0000000000。Turntable は拍同期だけを指定し、Depth は両方とも初期値の 85% で比較。新しく追加する Pan と初期値を使うファクトリー音色は従来の 60% より深く揺れる。保存済みの Depth は維持。
- [x] Ganache の IR 表示と Meringue の数値表示をそれぞれ単体に戻した。畳み込みの import は Ganache・Assort・Charlotte のみ。循環位置の更新は math に移し、Ganache と Meringue から delay への依存を外した。

- [x] [共通 MIDI](tests/midi.py) 12 製品で最初のサンプルに同音2回、離鍵1回、CC64 と CC1 を入力。保存した判定で離鍵順とペダル、Bloom・Charlotte・Cinnamon・Mint・Sprout のみ CC1 平滑化を確認。Tiramisu は専用のイベント処理を維持。
- [x] [共通素材](tests/media.py) の旧版 --data で 44/44、再読込 2/2。ステレオの最終フレームだけ異なる同名 WAV と、取り込み後に変わった PCM を拒否。リンク、埋め込み、短いレコードの保存結果も --check で照合。Prism の Slice・Granita を通して試聴。
- [x] [Tiramisu](tests/tiramisu_gui.py) 87/87、復元 9/9。声の再利用と無音の打鍵を含む同音連打を追加。v4 一括保存の変更前後で一時フォルダ名を揃えた保存データが一致。同梱 After Dinner は旧マップを含まない。
- [x] [Patisserie](tests/patisserie_gui.py) 367/367、[Charlotte Duo](tests/charlotte_groups.py) 保存前後 9/9。グループの行数を現行の10セル単位で検査し、声の停止は Mousse の残響と分けて直通と FX 入口で判定。
- [x] 追跡中の JSFX と共通ファイルで、定義しか直接現れない関数は21個。18個は Recipe が生成する画面呼び出し、残り3個は検査・利用例に参照あり。Sift と Coulis の同じ形の変換式は生成時のパラメータ定義が異なるため保持。MIDI キューは32,768件を維持し、未離鍵数に2,048セルを追加。空の FX 変調枠と未接続部品は第4段階で計測する。
- [x] [Tiramisu](tests/tiramisu_gui.py) 83/83。Carousel の MIDI 60 と画面鍵盤の模擬入力を交互に鳴らし、両方が独立に Cup → Walnut と進む。試奏で Follow を更新せず、Panic 後は両方が Cup に戻る。
- [x] [Ganache](tests/ganache_hosts.py) 単体、Assort、Charlotte で検査用ステレオ IR の全 96,000 フレームを比較。保存・復元と差し替え後の再読込で最大誤差 0.000001 未満。両ラックで Cab + Room、Hall + バイパス中の File は読込不要、Hall + 有効な File は読込対象と判定。
- [x] [Assort](tests/assort_gui.py) 290/290。初回は Room の FFT 比較のみ失敗。実行中のラックと重なっていた検査バッファをラックと IR の間へ移し、同じ許容誤差で再検査した。

## Ganache の内蔵 IR を Cab に限定 ｜ 2026-12-18、REAPER 7.35

- [x] [単体計測](tests/ganache.py) で 48 kHz の Cab 準備は 0.017 ms、48,000 サンプル処理は 25.68 ms（今回の実測）。外部 IR は 9/9。96 kHz・4 秒ステレオの読込と準備は 12.10 ms。
- [x] REAPER 7.35、512 サンプル。220 Hz の正弦波に 4 秒のステレオ IR を適用（Trim −6 dB、Mix 100%）。一時コピーでファイルのパスを固定し、再生中に Reload IR ボタンへの入力を模擬。48 kHz で 192,000 フレーム、96 kHz で 384,000 フレーム。両方で再読込を複数回確認した。プロジェクト設定を 48 → 96 → 48 kHz と切り替えて再生復帰を確認。減衰前の出力ピークは各区間で 0.058 未満。試聴用に出力を絞ったシステム録音でも、両方向の切替前後に通常音のピークを超える大きなポップ音は見られなかった。短い音切れは許容する。
- [x] [ステレオ IR](tests/ganache_hosts.py) は単体・Assort・Charlotte で 96,000 フレームすべて一致（表示精度内）、PDC 0。単体とラック 50/50、ステレオ 1/1、連続切替 600/600、並列 IR 1/1、Assort 291/291。
- [x] Glasshouse は Cab、Trim −6 dB、Mix 55%。Cab 選択時はファイル用の操作を隠す。

## Ganache（内蔵 IR 整理前） ｜ 2026-12-18、REAPER 7.35

[ganache.py](tests/ganache.py) は一時 WAV とミュートした検査プロジェクトを生成する。引数なし、`--fixed`、`--baseline` で 2 段、固定幅、旧版 8edc25f を比較。検査後にタブを閉じる。各 DSP 内のレートを指定し、デバイス設定は変更しない。1・2 秒はモノ、4 秒はステレオ。旧版は全条件モノで 32,768 フレームに短縮され、末尾の反射は消えた。新版は左右の入力を 6 サンプルずらし、全 9 条件で末尾まで誤差 0.000001 未満。

表は各 1 回の計測例。単位は ms。各列は 1 / 2 / 4 秒の順。最大値には参照値との比較も含む。実際のオーディオコールバック時間は未測定。

| レート | 読込と準備 | 512 サンプル最大 | 固定分割での最大 |
| --- | --- | --- | --- |
| 44.1 kHz | 0.79 / 1.38 / 4.80 | 1.07 / 1.62 / 1.78 | 1.06 / 1.73 / 3.08 |
| 48 kHz | 0.81 / 1.30 / 4.82 | 1.07 / 1.44 / 1.50 | 1.09 / 1.75 / 3.17 |
| 96 kHz | 1.43 / 2.75 / 10.33 | 1.50 / 1.53 / 1.55 | 1.77 / 3.32 / 6.38 |

- [x] Cab の 48 kHz、1 秒分の計算は旧版 25.45 ms、新版 26.03 ms。初期化は 0.025 / 0.020 ms。
- [x] [素材](tests/media.py) 29/29、[ラック](tests/rack_stress.py) 600/600 と並列・バイパス、[単体比較](tests/fx_parity.py) 50/50 とステレオ末尾が一致。
- [x] [3 ホスト](tests/ganache_hosts.py) の 96 kHz、96,000 フレームで報告遅延 0。再保存後の最大誤差 0.000000074。同名の WAV を `--swap PATH` で更新し、検査コードから Reload を要求。3 ホストとも末尾が +0.4472 から −0.4472 に変わった。外部パスは検査時に差し込み、ラックでは 2 枠を並列に配置した。
- [x] 旧版 Glasshouse の Hall 4000 ms を確認し、最後の余韻まで通して試聴。

## Biscuit ｜ 4 キット

- [x] 2026-12-18、REAPER 7.35。[模擬操作と DSP 検査](tests/biscuit_gui.py) 75/75。40 音の振幅と末尾、開閉ハットの消音、キット追従と固定、Swing、Fill、Shift での弱打を確認。
- [x] 検査用プロジェクトを通常版に差し替え、停止・再開を試聴。保存した 30 パラメータと 640 バイトのパターンが一致。Biscuit と CharlottePrism のコピーで従来の指定値が一致し、新しい 4 項目は 50%。KitFlight と Molasses を通して試聴。

## Cinnamon ｜ User

- [x] 2026-12-18、[検査](tests/cinnamon.py) 22/22。25 枚の再構築は 5 回平均 2.08 ms（ファイル I/O を除く）。サンプルレートの 1/4 の基音と第 3 倍音を含む入力で、位置を毎サンプル変更した 1,000 点が基音の計算値と誤差 0.00001 未満で一致。
- [x] `tests/cinnamon_undo.py --replace` で 301 サンプルの WAV に差し替え、保存、Undo、保存、Redo、保存。`--replace --check PATH` で 9 枚と 1 枚の両状態を照合。
- [x] 2026-12-18、REAPER 7.35。Finder から単体版の Single cycle に `Cinnamon 512.wav`（モノ、96 kHz）を直接ドロップ。512 サンプル、1 枚、余り 0。保存した 64 点と元 WAV の第 1〜16 倍音から計算した値の最大絶対誤差は 1.27 × 10⁻⁸ 未満。元 WAV を退避して再読込し、試聴後の再保存で 264 バイトの波形レコードが一致。システム録音の左チャンネルを発音位置で揃えた 3 秒間の相関は 0.99999。
- [x] 初回ドロップ後、音声処理が止まっていると再生開始まで水平線が出た。共有画面で反映待ちの波形を表示するよう修正。検証用コピーで同じ WAV を直接読み、停止中は反映待ち、再生後は反映済みの状態で同じ曲線を確認。[ホスト用試奏](tests/cinnamon.py)の `--hosts` で Patisserie と Charlotte の User 表示と再生時のメーターも確認。

- [x] 2026-12-18、REAPER 7.35。模擬入力と DSP 検査で Charlotte 483/483、Patisserie 367/367、Cinnamon 20/20。2 枚の編集点を含む保存値も照合。[Slice との同時復元](tests/slice_hosts.py) は Charlotte 13/13、Patisserie 12/12。
- [x] [手描きの Undo / Redo](tests/cinnamon_undo.py) で 9 枚すべてを保存前後で照合。`tests/cinnamon.py --rates` の 2 曲をレンダーし、`--check-rates` に生成先を渡して 44.1 / 96 kHz ともに 440 Hz と CC1 の往復を確認。末尾での第 2 倍音と基音の振幅比はともに 0.299。
- [x] `tests/cinnamon.py --hosts` の PralineWaves と SorbetWaves を Biscuit と試聴し、通常版で再保存したシンセの全セルが生成時と一致。旧版は User の選択番号を受け付けないため、User を含む曲は新版で開く。

- [x] 2026-12-18、REAPER 7.35。[検査](tests/cinnamon.py) は 20/20。32 kHz の一周期、25 × 4096 サンプル、端数、DC、ステレオ、読込失敗、上限超過、帯域、継ぎ目、補間を確認。メニュー以外の編集操作は模擬入力。WAV は検査用ファイルを直接開いた。
- [x] 2 枚の保存値を `--check` で確認。元 WAV を移動し、通常の Cinnamon で開き直して 2 枚を表示。別途 `--demo` の 9 枚を Biscuit と通して試聴。

## Charlotte ｜ LFO IN

- [x] 2026-12-18、REAPER 7.35 で模擬入力と DSP 検査 475/475。H → D → C、循環拒否と復元時の切断、Free と Voice / Note、Rate、Restart、入力元の削除を検証。Sorbet を別ファイルで保存し、パッチ全体の一致を確認。Biscuit と通して試聴。
- [x] 48 kHz、6 基の Voice / Note LFO で音程を変調。36 秒の持続音をオフラインでレンダー。1 声 / 8 声で変更前 22.2 / 4.1 倍、変更後の未接続 22.0 / 3.9 倍、H → G → F → E → D → C を深さ 50% で接続すると 20.3 / 3.5 倍。各 1 回の実時間比。
- [x] 24 bit PCM 比較で Pollen と Glaze は一致。Free の開始位相を 1 サンプル分そろえたため Orchard・Parfait・Expression は最大差が順に 5・1517・1679。Sorbet は経路自体を変更。

## 共通表示の整理

- [x] 2026-12-18、REAPER 7.35、48 kHz。模擬入力と処理の検査で Charlotte 466/466、Assort 285/285、Patisserie 360/360、Icing 18/18。Assort の検査には無音時の相関と両ホスト用の IR 短縮表示を追加。メニュー選択は模擬入力。

## Patisserie ｜ 配線と発音

- [x] 2026-12-18 REAPER 7.35、48 kHz。発音方式を一本化後、通常版 360/360、64 枠版 128/128、保存検査 74/74。

- [ ] [Madeleine](https://github.com/edgwitr/petit-fours/blob/f6a902889fac7b0cdc084d57cfeef6dfe137808c/Examples/Madeleine.RPP) の Bowl で B と F を交互に聴く。B の強さは一定で F にのみ打鍵の強弱が付く。

## 設計変更前の比較

[ロードマップ](ROADMAP.md) の初期配線と操作統一に向けて、現行版の挙動を記録する。変更後も同じ手順を使い、意図した差と既存曲への影響を確認する。

- [x] 2026-12-18 REAPER 7.35、48 kHz。通常版 339/339、64 枠検証版 114/114。模擬入力と出力値で [Sugar 直結と Yeast → Salt](Design/Patisserie.md) を比較。離鍵 30 ms 後の無音と余韻、未配線の Velocity による音量変化、Gate を外して並べ替えた後の MIDI / Auto での無音を確認。
- [x] 2026-12-18 REAPER 7.35、通常版 349/349、64 枠検証版 117/117。模擬操作で 2 枠追加の Undo 通知が 1 回、Salt の Control 切断後に並べ替えても無音。Bowl で同じ Sugar の直結と Salt 経由を合流させ、離鍵 30 ms 後から 256 サンプルは Salt 側だけが出力されることを確認。保存・再読込後の再保存も 38/38。
- [x] 2026-12-18 REAPER 7.35、48 kHz。通常版 351/351、64 枠検証版 119/119。離鍵 125 ms 後に Yeast と Sift の表示順を入れ替えても、離鍵後 1 秒間の各サンプルの絶対差が 1e-9 未満で、声を解放したサンプルも一致した。
- [x] [履歴テスト](tests/patisserie_undo.py) で REAPER の Edit FX が 3 件。Undo で Off → MIDI Gate → 空、Redo で MIDI Gate → Off → MIDI Velocity。各段階の保存データが期待値とバイト単位で一致。FX ウィンドウを閉じた操作は別の履歴になる。
- [ ] [FirstKeys](https://github.com/edgwitr/petit-fours/blob/f6a902889fac7b0cdc084d57cfeef6dfe137808c/Examples/FirstKeys.RPP) で + Sugar and Salt を選び、再生。Undo 1 回で空に戻り、Redo で配線が戻る。
- [ ] 同じ 2 経路を同一の打鍵強度で聴き比べる。Yeast の Gate を外した状態と Wafer に差し替えた状態で、保存・再読込と Undo 後の入力表示と音を確認する。

## Charlotte v15 ｜ グループ出力

- [x] REAPER 7.35 で Charlotte 456/456、Assort 290/290。8 声の FX・直通分離、変調専用グループからの Ring、32 サンプルの遅延補正、保存後の Direct と Cutoff 自動化を確認。
- [x] Duo を通して試聴。陶器音を Direct にすると Mousse の有無で PCM が一致。Cinnamon は To FX と Direct で異なり、両グループを Mod only にすると無音。旧版と比較した 6 曲も全サンプル一致。
- [x] 16 グループに三角波を各 1 台、直通と FX に交互に振り分け、8 音を 9 秒保持。48 kHz、24 bit、ステレオでオフラインレンダーは実時間の 1.9 倍。実時間再生の負荷は機器と設定に依存する。

## Charlotte v14 ｜ GEN と変調

- [x] 変調先の共通化後に REAPER 7.35 で 448/448。先頭行の Tune の上下限、Level の単位、ノブの表示範囲、保存後の接続を確認。下記 6 曲の PCM も再度一致。
- [x] Duo の Cutoff は移動前、移動後、削除中、再追加後の低域・高域とも 15/15。保存後の Duo・Sorbet・Ribbon・Glaze を照合。Prism の先頭 Sift を削除、Undo、Redo しても 2 台目の −55% は維持。

- [x] REAPER 7.35 で 446/446。Flour の Tone と Sift の Mix の割り当て、White での接続保持、行削除、左右と声の分離を確認。保存後の --check-links も通過。
- [x] Pollen・Orchard・Parfait、Sorbet・Glaze・Expression の 2 組を変更前と同じ条件でレンダーし、それぞれ PCM が全サンプル一致。

## Charlotte ｜ GEN の発振器統合（旧版）

- [x] 2026-12-18 REAPER 7.35 で 468/468。16 行の逆順接続、声の分離、循環、移動、削除、グループ間の分岐、旧 RACK の編集を検査。保存後の --check-links も通過。
- [x] [Pollen](https://github.com/edgwitr/petit-fours/blob/f6a902889fac7b0cdc084d57cfeef6dfe137808c/Examples/CharlottePollen.RPP) のコピーで Osc A を削除し、REAPER の Undo 後に保存。--check-rack で接続を含む保存値が一致。
- [x] Pollen・Orchard・Parfait を 0、12、24 秒から同一 MIDI でレンダー。変更前、変更後、再保存後、先頭を Pollen GEN に置き換えた場合とその再保存後で 48 kHz、24 bit、ステレオの PCM 全 2,121,600 フレームが一致。

## Charlotte ｜ Rack input と発振器（旧版）

- [x] 2026-12-18 REAPER 7.35。模擬入力と DSP 検査 466/466。グループ B への追加、A への再接続、発振器と行の独立した削除、空レーンでの追加、行と発振器の往復を確認。保存後に --check-links で照合。
- [x] Unison 1 と Direct、Level 35%、Pan 中央で 4 波形を各 512 サンプル比較。左右とも最大絶対誤差は 1e-9 未満。[Pollen](https://github.com/edgwitr/petit-fours/blob/f6a902889fac7b0cdc084d57cfeef6dfe137808c/Examples/CharlottePollen.RPP) の再生時に C の Mod only、D の Phase C、E の Ring C、Group A の 01 行とステレオ出力を確認。

## Charlotte ｜ 専用枠と追加行

- [x] 4 トラック版 Prism を REAPER 7.35 で全 48 秒再生。6 個のマーカーと各トラックの出力を確認。初期設定でマスターのピークは左 −5.4 dB、右 −6.0 dB。

- [x] 2026-12-18 REAPER 7.35、48 kHz。模擬入力 426/426。マクロから各 Sift への移動、順序交換、削除・再追加を検査。[Prism](https://github.com/edgwitr/petit-fours/blob/f6a902889fac7b0cdc084d57cfeef6dfe137808c/Examples/CharlottePrism.RPP) の再生出力を確認。
- [x] [検証用コピー](tests/charlotte_sift_undo.py) の削除・Undo・Redo を保存して照合。最初の Sift の Macro 1 と MATRIX が Undo で戻り、2 台目は −55% を維持。
- [x] REAPER 7.35、48 kHz。Charlotte 446/446。Osc A・B と Flour の 7 本の変調を同一マクロから操作し、行の移動と削除後の割り当てを確認。新版 Prism の Sift でも削除・Undo・Redo を保存して照合。
- [x] [Duo の検証用コピー](tests/charlotte_automation.py) を先頭から再生。Cutoff の 400 Hz〜12 kHz のカーブで移動前・移動後・削除中・再追加後に low 15/15、high 15/15。各ビットは 1 区間を示す。検証用トラックはマスター出力を切ってパラメーター値を記録。

## Charlotte と Assort ｜ 複数の変調

- [x] Glaze の FX で 2 本目が消える現象を再現。読み込み時に実際に読めたセル数で判定するよう修正し、Duo・Sorbet・Ribbon・Glaze を再保存して全セルを照合。Duo は置き直した Sift の世代番号だけ 1 増える。
- [x] Assort 282/282 と Charlotte の `--shared` 335/335 を保存。通常版で開き直し `tests/charlotte.py --check-shared` で一致。Charlotte 単独の `--check-links` も合格。
- [x] [Glaze](tests/charlotte_gui.py) の `--glaze` 67/67。Macro 1 の一覧から Slice Position −32%、FX Sift Cutoff +45% に変更。Position の 2 本目を削除し、REAPER の Undo で 4 本の順序と深さを復元。[Mille Stripe](tests/assort_gui.py) の `--stripe` 288/288。追加した Macro 2 から Sift Cutoff を −40% → −60% に変更。両方を[通常版で再読込・再保存](tests/macro_restore.py)して一致。

## Charlotte v13 ｜ 追加式の変調器

- [x] REAPER 7.35 の模擬操作・計算 472/472。音色の認識、LFO・ADSR の追加、削除、再割り当て、発音枠の再利用を確認。保存後の Env D、Draw C、Global A、グループ B を `tests/charlotte.py --check-links` で照合。
- [x] Sorbet、Glaze、Expression、Pollen、Orchard、Parfait は移行前後の 48 kHz、24 bit ステレオ PCM が全サンプル一致。

## Charlotte と Icing ｜ LFO（旧形式の検査記録）

- [x] REAPER 7.35 で Charlotte 483/483、Assort 290/290。Charlotte の固定 A、Draw C、Global A の位相と極性、Note と拍同期を同時に保存し、通常版で再保存後に --check-links で照合。
- [x] Sorbet、Glaze、Expression の変更前後で 48 kHz、24 bit ステレオの全サンプルが一致。Sorbet のシンセ単独で Draw C を正弦波、1.5 拍、90 度、Uni に変更し、Position と Cutoff の変調を固定 B に移して比較。Voice / Note と Free のそれぞれで B と C の PCM が一致し、モード間では差が出た。

- [x] 2026-12-18 REAPER 7.35 で単体 Icing 18/18、Charlotte 383/383。模擬操作、打鍵ごとの位相、発音枠の再利用、描画の保持、隣の枠の削除を確認。通常版で Charlotte Sorbet を開き、再保存後の設定を照合。
- [ ] Charlotte Sorbet で Note / Free を聴き比べる。実マウスで Phase の微調整、Draw の編集と Undo を試す。単体 Icing の MIDI 通過と Note のタイミングを異なるバッファサイズで確認。

## Charlotte ｜ 変調元の一覧と割り当て

- [x] 2026-12-18 REAPER 7.35 で模擬入力と計算 363/363、グループ発音 9/9。通常版で再保存し、Cinnamon の Position に Mod ADSR +25%、Global LFO A、グループ B の Attack 188 ms を確認。
- [ ] 実マウスで Charlotte Duo の Cinnamon を選び、+ ADSR → Assign → Position を試す。外部の自動クリックでは Slice のままになった。Pan の上下ドラッグ、Undo、Step / Draw から Done で戻る操作、和音での聴感と CPU 負荷も確認する。

## Charlotte ｜ グループと Envelope Out

- [x] REAPER 7.35 で模擬操作 343/343。グループ追加・行移動・削除後の再利用・独立したパラメータ・AMP / MOD の拡大を検査。[発音検査](tests/charlotte_groups.py) は初回と再読込後に各 9/9。保存した Duo の音色データを照合。
- [ ] [CharlotteDuo.RPP](https://github.com/edgwitr/petit-fours/blob/f6a902889fac7b0cdc084d57cfeef6dfe137808c/Examples/CharlotteDuo.RPP) で Sift を A から B へ移動し、グループと音の変化を聴く。Undo / Redo、ペダル、連打、9 音目の切り替えと最大負荷を確認する。

## Charlotte ｜ 中型ノブと波形

- [x] REAPER 7.35 で [操作テスト](tests/charlotte_gui.py) を実行。Chocolat 等倍、Whipped Cream 80%（検査用に 1064 × 664 で開き slider40 を 1 に固定）とも模擬入力 326/326。Slice、Cinnamon、AMP / MOD、LFO の表示を確認。
- [ ] Charlotte Ribbon を開いて Cinnamon を選び、Position の変調範囲と現在位置を確認する。Slice を追加し、Position と直下の + Mod を交互に操作する。Shift 微調整、ダブルクリック、Undo / Redo が 1 操作ずつ効くか確認する。
- [ ] いつもの表示倍率で、AMP と MOD の概形、LFO の波形選択、Macro とのサイズ差が見やすいか比較する。

## Slice ｜ Patisserie と Charlotte

- [x] REAPER 7.35 で Patisserie と Charlotte は初回各 14/14、復元 11/11 と 12/12。共有、独立した参照解除、逆再生、ループ、Scrub、音程、WAV 埋め込みを確認。GUI 模擬入力 329/329 と 311/311、素材 27/27。単体版の模擬クリックとドラッグで Scrub 選択、Position 50% を確認。
- [ ] 実マウスで単体版の Scrub と Position を試す。両ホストで + Add → Slice の波形に WAV をドロップ。2 台目にも同じ音を読み、片方だけ差し替えて Undo と再読込後の音を確認。Charlotte は左右と + Mod、Patisserie は Whisk → Trigger、Icing → Position と Start を試す。

検証用の `python3 -B tests/slice_hosts.py` が出力する RPP を別タブで開く。先頭の QA 2 台を順に表示して保存し、開き直して両方を確認。

## Tiramisu

- [x] REAPER 7.35、96 kHz で模擬操作・発音 79/79（32ゾーン、拡大、和音、Follow、分割とフェード）、復元 9/9、リンク切れと再指定 11/11。48 kHz のステレオ 576,000 フレーム取り込みは最終測定で 3.67 ms。確保領域は 9,583,397 セル（プロセス全体の実メモリとは異なる）。
- [x] 共通素材 31/31。REAPER/Data 内の WAV を相対名で開き、参照・埋め込み・短すぎるレコードの保存結果を確認。
- [x] After Dinner のコピーを鍵36で分割し、Undo で3ゾーン、Redo で分割直後の保存データと全3,364バイト一致。元のデモも通して試聴。

- [x] REAPER 7.35、48 kHz で模擬操作と DSP 65/65、v4 の再読込 9/9。Affogato の等電力、ペダル待機、離鍵音、One shot の完走、配布版の初期表示を確認。
- [ ] Factory / Map から Affogato を選び、強弱、音域、短い離鍵音を耳で確認。Show macros と Show fades を切り替えて編集する。

- [x] C で REAPER 7.35、48 kHz の模擬入力と DSP 56/56、混在保存の復元 8/8、共用素材と再生部 27/27。ST の上下波形を確認。
- [ ] 実マウスで Carousel を選び、同じ鍵の連打と長押しで打音の交代と Velvet の持続を聴く。Loop の時間と RR 番号を変更し、短い区間の継ぎ目と左右の定位を確認。

- [x] 左にマップと波形、中央に Zones / Sources。REAPER 7.35、48 kHz で模擬入力と発音 43/43、内蔵 Sugar Glass と埋め込み・外部参照の混在復元 7/7。試聴は割り当てと編集履歴に影響しない。

検証は `python3 -B tests/tiramisu_gui.py` が出力する RPP を新しいタブで開く。QA を表示して保存し、閉じてから再度開く。

- [x] B の混在保存を再読込して 6/6。linked.wav を退避し、検証用 RPP のレートを 44.1 kHz に変えて欠損と再リンク 8/8。波形の模擬ドラッグ（復元後の QA で U）が Edit FX 1 件になり、Undo / Redo 後の IN 28 を確認。
- [x] REAPER 7.35 の模擬入力と DSP 検査 32/32。波形、上部の Attack、Sources、削除後の ID、M4 の Gain、リンク切替。右の ZONE に編集を集約。分割位置の独立、Use last hit、分割位置のドラッグ、59/60、89/90、同音、ペダル、8和音と声の再利用、分割、試奏、4層上限、WAV、テーマ切替。配布版の初期画面も確認。
- [x] 保存後の再読込 3/3。32ゾーンで共有した 32 kHz の256フレーム、全参照と再生倍率を復元。保存データの増分はレート込みで 1,028 バイト。
- [ ] AfterDinner の強弱とドラムのバランスを試聴。実マウスで鍵盤、重なった行の順送り、Finder からのドロップ、分割、数値と波形のドラッグ、Shift 微調整、リンク切替の Undo / Redo を確認。

## 素材の保存と復旧

`python3 -B tests/media.py` の出力先を別タブで開き、Media QA を表示する。検証プロジェクトを保存して閉じ、`python3 -B tests/media.py --check 保存先.RPP` を実行する。同じプロジェクトを再度開き、Media QA を選ぶ。検証用の berry cake.wav を一時移動した場合も試す。

- [x] REAPER 7.35 で素材と鍵域の検査 27/27。32 kHz の 1 素材を 2 声で読み、範囲、速度、編集、境界補間、ベロシティの重なり、素材の解除と再登録を検証。保存した RPP で従来の素材保存も再検査。
- [x] REAPER 7.35 で初回 14/14、復元 2/2、欠損 2/2、Assort 264/264。保存後の埋め込み PCM、リンク、壊れた録音の除外を確認。Slice の Missing file と素材復旧後の Granita の波形を確認。
- [ ] Finder から Slice と Granita に WAV をドロップし、Embedded と Linked を切り替える。再生中の差し替え、Undo、Reload、Capture 後の保存を実マウスと耳で確認する。

## Charlotte のジェネレータ処理

- [x] REAPER 7.35 の模擬入力と DSP 検査で 305/305。固定行のスライダーと自由枠の分離、Oscillator のパンと再発音、Rack input から Coulis へのステレオ処理を確認。配布版の初期表示も確認。
- [ ] Charlotte Ribbon で和音を伸ばし、Cinnamon と Sift の変調や再発音時の音を確認する。

## Charlotte のジェネレータ表示

- [x] REAPER 7.35 で JSFX 内の模擬入力を含む 300/300。Coulis の Notch と Flour の White で非表示のノブと割り当てが操作されず、モードを戻すと接続が残る。Cinnamon の拡大中も背面の Position と変調先が変わらない。配布版は Osc A の初期画面を確認。
- [ ] 配布版で左の Sift を実マウスで選び、Cutoff・Resonance・Mix が表示されることを確認する。外部からの自動クリックでは Osc A のままだった。

## Patisserie の係数準備と平滑化

- [x] REAPER 7.35 の模擬入力で通常枠 320/320、64 枠 100/100。初期値、ブロック境界での状態維持、マクロ変更直後の 1 サンプル目、無音時のクロックを確認。配布版の Bowl 画面も確認。
- [ ] Praline Keys で和音を伸ばしながら Macro 1 を動かし、Position と Cutoff が滑らかに変わるか耳で確認する。

## ホスト分割と Recipe

`python3 -B tests/hosts.py` が出力する一時 RPP を別タブで開く。マスター送信は無効。上から 6 個の検証用 FX を順番に選び、各画面で完了まで待つ。末尾の 4 個は配布用の通常版。配布デモには検証用 FX を入れない。

- [x] REAPER 7.35 の模擬入力で Assort 264/264、Charlotte 289/289、Patisserie 312/312、64 枠版 92/92。48 kHz で単体とラック 50/50、最大絶対誤差は表示上 0.0000000000。44.1、48、96 kHz のラック試験 600/600。通常版 4 製品の初期画面も確認。
- [ ] 外部 IR を File で切り替え、同じ選択を維持したときの再読込、欠損時のドライ出力、長い素材の切り詰め表示を通常版で確認。

## マクロの接続先

- [x] REAPER 7.35 で入力を再現。Assort 263/263、Charlotte 289/289、Patisserie 312/312。Ratio B の入力、More、移動後の Sift、Synth と FX C1 の Mousse に同じマクロを割り当てた一覧と編集先を確認。
- [ ] 通常版で Charlotte の MACROS から Via と RACK 入力を開き、Assort で Macro targets から Ratio を開く。画面移動だけでは Undo が増えないことを確認する。

- [x] REAPER 7.35 の模擬入力で Patisserie 312/312、Assort 252/252、Charlotte 274/274。並べ替え後と 2 ページ目からの移動、深さ 0% と負値、閲覧時の変更通知 0 回、解除時 1 回を確認。Praline Keys の Macro 1 の一覧に Position +64% と Cutoff +24% が表示された。
- [ ] 通常版の Praline Keys で Macro 1 の右の件数を押し、Sift C を選び、Depth を変更して Unlink。Undo で接続が戻ることを実マウスで確認する。

## 平滑化とドラッグ

- [x] REAPER 7.35、48 kHz の比較で単体とラック 50/50、最大絶対誤差は表示上 0.0000000000。初回値、目標変更、対象外の値の維持も確認。Nougat 3/3。
- [x] JSFX 内の模擬入力で Mint 29/29、Bloom 24/24、Assort 252/252、Charlotte 274/274。Mint は Shift 微調整、単クリックでの値の維持、ダブルクリックでの消去を含む。
- [ ] Charlotte の変調深度を実マウスで Shift ドラッグし、0 に戻したときの Via 解除と Undo 1 回での復元を確認する。

## 共通ラックと内蔵波形

- [x] REAPER 7.35 で入力を模擬し Assort 252/252、Charlotte 274/274、Patisserie 301/301。全 12 ラックプリセットと不正なレーン ID を検査。Mille Stripe のラック内容はテーマを除き両ホストで一致。通常版で再保存した 992、2085、76 セルはそれぞれ元の値と一致。単体 Cinnamon の Table 5 も Petit Fours と表示され、再保存で値を維持。

## Undo / Redo

- [x] REAPER 7.35 の Patisserie で、JSFX 内から操作を再現。Factory、マクロ割り当て、複数フレームにわたるノブのドラッグは各 1 回通知。値を変えないノブのクリックと試聴は 0 回。別途、通知を置換しない検証版で Praline Keys の適用が Undo History の 1 件になり、直前の履歴から Redo でその項目に戻ることを確認。
- [ ] 実マウスでプリセット変更、配線、ノブ、パターンの一筆を順に試し、各操作の前後で音・表示・マクロが一緒に戻るか確認。FX チェーンを閉じると REAPER が別の履歴を作る場合があるので、開いたまま Undo History で確認する。

## Patisserie の収容数

- [x] REAPER 7.35 の JSFX 内で入力を再現。通常 12 枠 301/301、検証用 64 枠 92/92。隣接領域の境界、全 14 種の末尾枠、64 番の MIDI 配線と発音、Bowl 6 ページと一覧 11 ページを確認。保存した RPP の 64 番の接続も確認。
- [x] v2 を REAPER 7.35 で再保存し、12 枠と 64 枠の計 30 ケースを照合。デモ 6 曲、空パッチ、欠番、元の ID が 64 の部品、13 台と 64 台の容量超過、重複 ID、末尾欠損、未知の版、無効な出力番号を含む。通常版で 64 台のデータを保持する警告も確認。
- [ ] 64 枠を標準にする前に、実マウスで長い接続メニューを操作し、8 声時の CPU 負荷と保存後の再読み込みを確認する。

## 格納枠の再利用

- [x] REAPER 7.35 で JSFX 内の入力再現と内部検査を実施。Patisserie 287/287（全 14 種の末尾枠）、Charlotte 274/274（専用枠と世代番号）、Assort 244/244（不正な種類と再利用）、ラック負荷試験 600/600。

## 共通ページャー

- [x] REAPER 7.35 で入力再現。Charlotte 271/271（16 件で 4 ページを往復、末尾削除、境界の移動）、Patisserie 273/273（両端と 6・7 件目の往復）。
- [ ] 実マウスで両製品の左右ボタンを押し、表示したページの先頭と編集対象が一致することを確認する。

## モジュールの並べ替え

- [x] REAPER 7.35 で JSFX 内の入力再現を実行。Assort 242/242、Charlotte 246/246、Patisserie 271/271。ラック負荷試験 600/600。
- [ ] 実マウスで Patisserie の 6 番目を Down、続けて Up で戻す。ページをまたいでも同じオブジェクトが選択され、配線が残ることを確認する。
- [ ] Assort の Edit で満杯のレーンへ移動できないことと、空きのあるレーンへ移すと変調の割り当ても付いてくることを確認する。

## Coulis と変調元の割り当て

- [x] REAPER 7.35 で単体 Coulis の初期表示を確認。JSFX で入力とメニューの戻り値を再現し、Charlotte 246/246、Assort 240/240、Patisserie 267/267。ラック 50 種の 600 条件も通過。
- [ ] 実マウスで + Mod のメニューを閉じて既存の深さが残ること、Patisserie で深さを 0% にして別のマクロを割り当てても 0% のままになることを確認する。

## 発振器の共通ノブ

- [x] Sugar、Flour、Sift、Palmier の単体版を REAPER 7.35 で開き、初期表示を確認。入力再現で Charlotte 235/235、Patisserie 266/266。ラック 50 種を 3 種のサンプルレートと 4 条件で検査し 600/600。

- [x] REAPER 7.35 で JSFX への入力を再現。Charlotte 228/228、Patisserie 266/266、単体 Cinnamon 8/8、Flour 5/5。Cinnamon の Position は 25%、Tune は 0 st に戻る。Level は単体で −20 dB、Charlotte で 50%、Patisserie で 75%。
- [ ] 単体 Cinnamon の Position を実マウスでドラッグし、ダブルクリックで 25% に戻す。画面操作の自動化では押下を確認できなかった。

## Cinnamon ｜ Candles

- [x] REAPER 7.35 で Charlotte 224/224、Patisserie 264/264。メニューの選択結果はテストで指定。両方の Petit Fours 選択を通常版で再読込・再保存して確認。
- [x] [Candles.RPP](https://github.com/edgwitr/petit-fours/blob/f6a902889fac7b0cdc084d57cfeef6dfe137808c/Examples/Candles.RPP) のコピーで CC1 に追従する LIVE、オレンジの線、出力メーターを確認。
- [ ] TABLE をマウスで開き、6 種を聴き比べる。特にケーキの段とろうそくの境目で音量が急に変わらないか確認する。

## Patisserie ｜ マクロと FACTORY

- [x] REAPER 7.35 の模擬操作と DSP 検査 262/262。両音色の発音、負の深さ、移動と削除、空の Init、テーマ変更を確認。通常版で再保存した [PralineKeys.RPP](https://github.com/edgwitr/petit-fours/blob/f6a902889fac7b0cdc084d57cfeef6dfe137808c/Examples/PralineKeys.RPP) の旧形式 350 セルも一致。v2 は 76 セル。
- [ ] 実マウスで Macro 3 の Assign → Cinnamon の Level を押し、Depth を負にして音量を確認。Unlink と REAPER のオートメーションも試す。通常版への自動クリックでは Assign の反応を確認できなかった。

## Charlotte ｜ GLOBAL

- [x] REAPER 7.35 で Charlotte 218/218、Assort 236/236、負荷試験 600/600、単体との比較 50/50。途中の枠を削除した後の選択と、プリセット交換後のリンク解除を含む。
- [x] 通常版で [Charlotte Ribbon](https://github.com/edgwitr/petit-fours/blob/f6a902889fac7b0cdc084d57cfeef6dfe137808c/Examples/CharlotteRibbon.RPP) の両トラックの出力をメーターで確認。再保存した Charlotte の 2085 セルは一致。
- [ ] Macro 1 を上下して音色の動きを聴く。画面を縮小し、Cinnamon と FX の + Mod から同じ変調元を選ぶ操作と、負の深さの読みやすさを確認する。

## Assort と Charlotte ｜ 共通ラック変調

- [x] REAPER の模擬操作と DSP 検査で Assort 236/236、Charlotte 204/204。両ホストの Mille Stripe を通常版で再保存し、変調設定が一致した。
- [ ] 実マウスで Wafer と Icing を描き、Ratio の入力を変更する。再生途中の移動で曲位置に同期するか、Macro 1 を下げたとき共振だけが動くかを確認する。

## Charlotte ｜ Flour と Palmier

- [x] REAPER の模擬操作と DSP 検査 199/199。Flour の色変更と Tone、Palmier の出力と左右・ボイス別の状態を検査。
- [ ] Flour の Tone をマクロで動かし、Soft と Air の違いを聴く。和音で GENERATORS と Assort FX の Palmier を聴き比べる。

## Charlotte ｜ Cinnamon

- [x] REAPER の模擬操作と DSP 検査 181/181。通常版で 2 台の波形設定と Macro 5 の割り当てを読み込み、再保存した値を確認した。
- [ ] Position をマクロで動かしながら和音を弾き、波形表示と音色の変化を確認する。

## Charlotte ｜ 追加行のマクロ

- [x] REAPER の模擬入力と DSP 検査 170/170。通常版で再保存した RPP でも 4 行目の Sift に M5、深さ +25% が残る。
- [ ] 実マウスで 2 台目の Sift を選び、Cutoff 下の + Mod から Macro 5 を選択。深さを負にドラッグし、Up で移動後も同じフィルターだけが動くか聴き比べる。

## 単体の Pearl・Whisk・Cutter

- [x] REAPER で 3 つのパネルと後段の受信値、パルスの間引き、音声出力を確認した。
- [ ] [SugarKeys.RPP](Examples/SugarKeys.RPP) で Pearl の音階、Whisk の Width、Cutter の Threshold を順に動かして聴き比べる。両テーマの表示と標準プリセットの切り替えを確認する。

## Patisserie ｜ 動的な部品と配線

REAPER 上の模擬操作は 246/246。新旧デモの一時コピーは再生と再保存後のパッチ一致を確認済み。

- [ ] 新規挿入で + Sugar only → Bowl の Connect → Test A3。Tune のドラッグとダブルクリックを試す。
- [ ] + Add で Yeast と Salt を追加。Salt の Audio に Sugar、Control に Yeast を選ぶ。Sugar から Bowl への直結を切り、Salt を Bowl へ送る。Release の違いを聴く。
- [ ] [SugarPulse.RPP](https://github.com/edgwitr/petit-fours/blob/f6a902889fac7b0cdc084d57cfeef6dfe137808c/Examples/SugarPulse.RPP) の Cutter B で Threshold を 0%、30%、70% と変え、シンセだけが間引かれるのを聴く。Sprinkle E を Hold から Random に切り替え、発音位置が変わらないことを確認する。
- [ ] [PearlDrift.RPP](https://github.com/edgwitr/petit-fours/blob/f6a902889fac7b0cdc084d57cfeef6dfe137808c/Examples/TapiocaDrift.RPP) で Wafer B を描き替え、Pearl A の Major と Min pent を聴き比べる。Sugar E の Tune を −12 から 0 に戻すと Cinnamon D と同じ音程になる。
- [ ] [Clockwork.RPP](https://github.com/edgwitr/petit-fours/blob/f6a902889fac7b0cdc084d57cfeef6dfe137808c/Examples/Clockwork.RPP) を停止中に Run で試聴し、Stop で消音する。再生中は Biscuit と同期し、停止後に試聴が勝手に再開しないことを確認する。
- [ ] Wafer A の 14・15 段目をつないだ音と、14 段目をダブルクリックでゼロにした音を比べる。Wafer B で音程だけを変える。
- [ ] [Marbling.RPP](https://github.com/edgwitr/petit-fours/blob/f6a902889fac7b0cdc084d57cfeef6dfe137808c/Examples/Marbling.RPP) で Fold の Depth を 0% にしてステップの動きが止まるのを聴く。Blend の両端で Cinnamon と Flour を聴き分ける。
- [ ] 同じデモで MIDI Pitch と Velocity を片方ずつ外し、音域による明るさと打鍵による音色の変化を比べる。
- [ ] [デモ](https://github.com/edgwitr/petit-fours/blob/f6a902889fac7b0cdc084d57cfeef6dfe137808c/Examples/Patisserie.RPP) で Bowl の C と F を交互に切り、Flour の短い打鍵音と Cinnamon の余韻を確認する。
- [ ] Flour D の Soft / White / Air を切り替え、White で Tone が隠れることを確認する。
- [ ] Cinnamon A の Scan を 0 にして波形が止まることを確認する。G の Route to... で A の Position を外し、A の入力側からつなぎ直す。循環する配線は選べない。
- [ ] 6 番目の部品を Down で次のページに移し、Up で戻す。選択が維持され、音と配線が変わらないことを確認する。別名保存して開き直す。
- [ ] 2 ページ目の Sift H で Mix を 0% と 100% に切り替える。Depth の符号を反転し、和音をずらして弾いて各音の明るさの変化を聴く。
- [ ] Ratio I の Amount B を +100%、0%、−100% と動かす。0% では Sift H の揺れだけが止まり、負の値では揺れの向きが反転する。A × B と A + B でも聴き比べる。
- [ ] Wafer J の Song と Note を切り替え、打鍵をずらした和音でステップの開始位置を聴き比べる。Icing K の波形を描き換え、Cinnamon A の Pitch で深さを変える。
- [ ] B を削除すると C の Control と I の Input A が外れ、I から H の Cutoff への接続と Audio の接続は残る。別の種類を追加しても古い配線や値を引き継がない。

## Praline ｜ 変調とレイヤー

- [ ] [Praline.RPP](https://github.com/edgwitr/petit-fours/blob/f6a902889fac7b0cdc084d57cfeef6dfe137808c/Examples/Praline.RPP) の 2 小節目で Cinnamon の Position が Milk の周期で動き、最初の小節との音色の違いが聴き取れる。
- [ ] 3〜4 小節目で Flour をバイパスし、打鍵に重ねたノイズだけが消える。

## Sugar と Yeast

- [ ] [SugarYeast.RPP](Examples/SugarYeast.RPP) で Cinnamon の Position が周期的に動き、Fold の Blend が打鍵に追従する。Yeast の Release を延ばして変化を聴く。
- [ ] 空トラックで Sugar の A3 Tone を小音量で確認し、Ctrl に戻して音が止まることを確認する。

## Wafer・Icing ｜ 単体エディタ

- [ ] Wafer を 16 ステップに変更し、Icing でも右端までドラッグする。ダブルクリックで 1 点を中央に戻し、別名保存して開き直す。

- [ ] [Wafer.RPP](Examples/Sesame.RPP) で Cinnamon の Position が 2 拍で 8 段階を巡り、Fold の Blend が滑らかに動く。Wafer の 1 段目を変えると次の周回で音色が変わる。

## ほかの保留分

- [ ] [Soundcheck](Examples/Soundcheck.RPP) の Biscuit でキットを切り替える。Kick は Deep、Snare は Crisp を保ち、ほかは追従する。パッドを選んで固定を変更し、All follow kit で下線が消える。
- [ ] 同じデモの Loupe で Hold 中にカーソル位置の周波数とレベルを読み、Live で動きが戻る。標準 Loudness Meter は再生開始時に積算がやり直しになる。
- [ ] Ganache に変換後 393,216 フレームを超える IR を読み込む。単体版で TRUNCATED、ラック版で File truncated が読める。File で未選択のときは原音が通る。

## 2026-12-19　Ganache の埋め込みと Pantry

macOS arm64 のポータブル REAPER 7.86。空のプロジェクトから開始し、各回でタブを保存せずに閉じて終了する。通常のユーザー環境にはテスト用スクリプトを入れない。

1. [media_lab](tests/media_lab/README.md) と同様に専用の一時環境を作り、PF-LAB-ONLY マーカーを置く。Scripts/__startup.lua と Effects/petit-fours のない状態で `python3 tests/embedded_ir.py "$root"` を実行する。
2. 1 回目は embedded/phase が cold、2 回目は done になるまで待つ。`python3 tests/embedded_ir.py "$root" --check` で初回と元 WAV 退避後の保存データ、出力 WAV、再取り込み先の編集点を照合する。
3. `python3 tests/embedded_render.py "$root"` で検査用の処理を外す。3 回目は rendered まで待ち、`python3 tests/embedded_render.py "$root" --check` で実際の Ganache の応答を検査する。最後に専用環境の Scripts/__startup.lua を外す。

Ganache、Assort、Charlotte で 48 kHz ステレオ 48,000 フレームを保存し、再起動と再保存後にも全 PCM が一致。モノ化と読込失敗後のステレオ復元は検査用の処理で確認。Pantry で Charlotte から IR と 64 点の波形を取り込み、Undo と Redo を確認。製品版の単体 Ganache にインパルスを入力し、左の第 2 サンプルと先頭の比は Stereo で 0.25、Mono sum で 0.75、96 kHz の Stereo で 0.625。ドロップ座標、一覧やファイル選択ダイアログの手操作、他 OS での確認は含まない。

## 2026-12-19　共通 GUI のお菓子モチーフ

REAPER 7.86、macOS arm64。Glasshouse の 3 トラック目の Biscuit を原寸で表示。Chocolat と Whipped Cream でタイトルのマカロン、ジャムサブレの針と外周、パッドとステップの文字を確認。角の段差を修正し、Load ボタンを揃えた後は Whipped Cream で確認した。配色は RPP の設定で指定。自動操作ではテーマボタンでの切り替えを確認できず、手動操作と縮小時の確認を残す。

## REAPER 本体のテーマ（2026-12-19）

- [x] macOS の登録済み REAPER 7.86 で Glasshouse.RPP を開き、Chocolat と Whipped Cream のトラック、ミキサー、トランスポートを確認。
- [x] Whipped Cream で 1 番をミュート、2 番をソロにして再生。両パネルの色と再生表示を確認し、停止して両方解除。
- [x] 各テーマの 117 枚を標準画像と比較し、寸法とピンクのガイド位置を確認。生成画像の検査は `python3 tests/themes.py`。
- [x] FX 電源・位相・モニターなどを加え、各 177 枚の寸法とガイドを比較。Glasshouse の 1 番で FX バイパスを切り替え、トラックとミキサーでミントからベリーに変わることを確認し、元に戻した。
- [x] 旧仕様では Ganache は Chocolat で暗色、Whipped Cream と Default で明色。REAPER を完全終了し、手動アクション登録を外して再起動。自動起動のみで Ganache と Cinnamon が暗色、Cinnamon は Caramel、Position 43%。
- [x] 7439bf8 と全 80 製品のスライダー定義を照合。旧 Theme を除く 507 件の番号・初期値・範囲・名称が一致。
- [ ] 150・200% の実機表示と、録音待機の各モードを点検する。

### REAPER 本体のツールバーとテンポ欄

- [x] 登録済み macOS REAPER 7.86 の Glasshouse で Whipped Cream → Chocolat と切り替え、左上 16 個（範囲選択・レイザー編集を含む）、TRIM、ミキサーの i・ROUTE・MONO、選択範囲、4/4、100 BPM、OFF、再生速度 1.0 を確認。
- [x] 100・150・200% の画像を自動検査。元画像の伸縮ガイドと照合。テーマのフォント 21 設定で書体名とチェックサムを確認。
- [ ] 各倍率で全モードの操作中の表示と、日本語トラック名の代替書体を実機で確認。

### Whipped Cream と配布先のテーマ連動

- [x] macOS の登録済み REAPER 7.86、Glasshouse でトラック名、ミキサー、マスターの背景を確認。再生中に緑のメーター、停止後にピークと RMS の数値を確認。
- [x] [Lua 検査](tests/theme_setup.lua) は Lua 5.4 で REAPER API を模擬し、一時フォルダに対して導入、再実行、キャンセル、既存処理と BOM の保持、旧ローダー移行、解除、壊れた設定の拒否を確認。実行例は `d=$(mktemp -d /tmp/pf-theme.XXXXXXXX) && mkdir "$d/Scripts" && lua tests/theme_setup.lua "$d"`。
- [ ] 新しい設定アクションによるインストールから再起動までを、Windows・macOS・Linux の新規 REAPER 環境で確認する。

### Chocolat を既定にする

- [x] 登録済み REAPER 7.86 を再起動。Glasshouse の Whipped Cream で縦横のスクロールバーと拡大縮小ボタン、1 トラック目の Ganache の明色表示を確認。
- [x] Lua の模擬テストで Chocolat、Whipped Cream、Default、連動停止を確認。共通パネルはフラグが 2 のときだけ明色。
- [ ] 実機でセットアップなしの暗色表示と Default への切り替え後の暗色表示を確認。

### トラックとミキサーの枠、デモ曲の改稿

- [x] macOS の登録済み REAPER 7.86、Chocolat と Whipped Cream でトラック番号、角丸の枠、右下のケーキ、Pan、マスターと各列の区切りを確認。再起動直後の Honey Twist で 1 番の FX ボタンをクリックし、Assort が開くことを確認。
- [x] Honey Twist と Praline Sundae を各 100 BPM、4 小節ずつ通して試聴。初回の試聴後に低音と主旋律のバランスを調整し、最終版でも 3 小節目の応答と最終拍の止めを確認。曲の変更はスコアと RPP に反映した。FX ウィンドウの開閉による変更は保存しない。
- [ ] 高さを縮めたときの装飾の非表示、フォルダー階層と高 DPI の実機確認。通常表示でのドラッグ操作は自動操作の AXError.noValue で未確認。

### プロジェクトタブと時刻表示

- [x] 登録済み macOS REAPER 7.86 で HoneyTwist と CharlotteParfait を開き、Chocolat と Whipped Cream の上部 2 タブ、下部 Mixer、時刻と停止表示を確認。Whipped Cream で時刻枠の四隅に残った黒を修正し、再読込して確認。
- [x] Whipped Cream で Petals の TRIM とミキサーの I/O を開いた。Envelopes の罫線と文字、Routing の地色と文字に配色が反映される。タイトルバー、選択欄、スライダーなどには標準の外観が残る。
- [x] 追加検証で汎用横フェーダーの背景とつまみを差し替え、両テーマの Petals の Routing で音量、Pan、Width に反映されることを確認。Chocolat の Envelopes では一覧と背景が暗色になり、上部のボタンと選択欄、列見出しは標準表示のまま。

### Waffle の Lua 試作

- [x] macOS の登録済み REAPER 7.86。空のプロジェクトに 2 トラックを置き、s で Solo と Mixer を連続実行。Tracks で Solo が点灯。Tab と Enter でミュートした Send の追加、Automation の Read 切替を確認。
- [x] Grid の 67 を入力し、64 ステップを挿入。同じ位置への再挿入を拒否した。検証プロジェクトは保存せず破棄。
- [x] Glasshouse の FX 名と数、Pantry で検証用 RPP の 48 kHz ステレオ IR を新規 Ganache トラックに追加し Undo で 3 トラックに戻ることを確認。
- [x] Lua 5.4 の tests/waffle.lua で模擬クリック、別トラックの下書き、コピー、循環 Send 拒否、独自パネルと連続操作を確認。
- [ ] 自動操作のクリックでは画面上の位置と gfx.mouse_x/y が一致せず、実マウスでの動作は要確認。
- [x] Glasshouse で v → Space。Arrange に 3 トラックの MIDI が表示され、再生時に位置線と小節表示が進む。再度 Space で停止し曲頭へ戻った。

### Waffle レイアウトと Launcher

- [x] 登録済み macOS REAPER 7.86 の Glasshouse。先頭だけ Waffle に変更し、他の 2 本と比較。Chocolat と Whipped Cream の配置を確認。メーターの横位置の二重加算を修正し、明色で再生を確認。
- [x] Scene 1 → 3 を予約。Arrange に 5・6 小節目が追加され、録音した音と 6 小節目の反復、停止時の Repeat 復帰を確認。Undo 2 回で元の 4 小節。別途、上段が 2、他は 1 の組み合わせで C を試した。
- [ ] 切替時のサンプル単位の精度、重い FX 使用時の遅延、フォルダーや高 DPI での表示は未検証。

### Waffle の適用と再生状態

- [x] 登録済み macOS REAPER 7.86 で Glasshouse.RPP を起動時と再読込時に確認。Chocolat の全 3 トラックに左の色線、上段の録音と M・S・FX、下段の Route・TRIM・入力を表示。起動時に FX ウィンドウで覆われない。
- [x] 単独版 Clip Launcher で 1、3 を順に押し、1 列目に再生線、3 列目に予約表示を確認。6 小節目で 3 列目に位置線が移り、Space で停止、U 2 回で取り消した。
- [x] tests/launcher.lua で異なる 2 列の選択を別のトラックに書き出し、各音程を検査。再生中、予約中、選択中の描画を模擬テスト。実機の音声出力と位置線の時間差は未測定。
- [x] macOS REAPER 7.86、1920 × 1050。Chocolat と Whipped Cream で左の FX 欄と幅 208 のミキサーを確認。インサートを背景より前に出し、明色の黒い空欄を解消。
- [x] Glasshouse の下部ドックで 3 行 × 4 列を表示。キー 1 → 3 で 5・6 小節目に各 3 アイテムができ、6 小節目と 3 列目の再生位置が対応。停止後 U 2 回で追加分が消えた。同じタブで曲を開き直した場合も 3 行の名前を確認。

### 幅 80 の Mixer と Device Rack

- [x] macOS REAPER 7.86、1920 × 1050。Chocolat の一時プロジェクトで 24 本中マスター以外に 22 本を全幅表示。Whipped Cream で CandyRush の 8 本を確認。
- [x] CandyRush の 5 番で Sprout → Assort をドックに表示。tests/waffle.lua で選択追従とバイパス対象を検査。
- [x] [Clip Lab](Design/Waffle.md#クリップ再生の実験) で 3 周分の MIDI とアイテム数を検査。音声を試聴。
- [ ] 高いドックでの FX 一覧、150%・200% 実機、録音中の切替を確認。

### トラックとミキサーの役割分担

- [x] Glasshouse、macOS REAPER 7.86。Chocolat・Whipped Cream の通常幅と狭い幅で録音、モニター、FX、TRIM、Route、Mute、Solo を目視。トラックを狭めてもボタンの比率を固定。長い名前は省略。左上の標準ツールバーは極端に狭めると右端が切れる。
- [x] ClipManual の実機で 4・T → E・G を入力し、メロディ 4、ベース休符、ドラム 3 からメロディ 4、ベース 3、ドラム休符への遷移を表示と録音で確認。アイテム 3 個を維持して Space で停止。

### 幅 54 の Waffle ミキサー

- [x] macOS REAPER 7.86、1920 × 1050。幅 56 では 32 本目が欠けた。幅 54 で Chocolat と Whipped Cream の両方でマスターと 32 本を横スクロールなしで確認。2 桁番号、トラック色、Pan、Route、フェーダーの dB、Mute、Solo が重ならない。
- [x] Glasshouse の幅 56 試作で再生中のバーを確認。最終版は左右の余白を各 1 縮めた。マスターと TCP の数値表示は維持。150% と 200% は寸法の自動検査のみ。

### Track Search と Track Sets

- [x] macOS REAPER 7.86。CandyRush の別タブで Track Search に fx:assort を入力し、トラックとミキサーの 5〜8 番を選択。Track Sets の +Wet で保存用コピーに 4 本の GUID が記録された。再読込後に #2、Wet の順で実行し、5〜8 番の選択を目視。
- [x] tests/track_actions.lua で改名、並べ替え、一部削除、全削除、別プロジェクト、上書きと削除のキャンセル、日本語名を検査。

### Clip Lab の反復とシーク

- [x] macOS REAPER 7.86、48 kHz、512 samples。専用曲で Clip Lab PASS、12 bars / 3 items、Seek OK を確認。ClipManual も起動して 4・T を入力、Space で試験曲へ復帰。

### Clip Lab の先読みと受信 MIDI

- [x] macOS REAPER 7.86、48 kHz、512 samples。先読みありでは 219 ms 前の入力時点で次の小節が処理済み。演奏トラックの先読みを切り、101 ms 前の予約が次の小節に反映された。タブ切替後の再実行でも 101 ms 前で成功。
- [x] 3 パートに長音を送り、音源直前の Clip Monitor で各 1 音を確認。休符へのシーク後、長音中の停止後ともに各 0 音。試験中の音声も一部を録音して試聴。
- [x] ClipManual から空タブを開くと手動ウィンドウが閉じた。元の試験曲で ClipLab を再実行して合格。FX パラメーターを復元しても変更済み表示が残る。
- [x] clip_repeat.lua で別々に生成した同名曲を 2 タブに開き、片方だけに一時番号が入った。60 小節 × 3 パート、アイテム 3 個、境界 91 ms 前の予約、シークと停止で PASS。別タブ側は停止状態。

### Clip Lab の異なる周期（2026-12-20）

- [x] REAPER 7.86、48 kHz、512 samples。3・2・1 小節で開始し、6 小節目からドラムだけ 4 小節に変更。12 小節 × 3 パートでクリップ内の位置と送信ノートを照合。アイテム 3 個、境界 101 ms 前の予約、シーク、停止で PASS。
- [x] 手動で F を押し、曲が BAR 1 に戻ったとき Lead 2/3、Bass 1/2、Drums 3/4 を目視。小節数表示と進行バーを確認し、音声を試聴。独立した固定配色の画面でテーマ画像やボタン寸法は変更していない。

### ステレオ WAV と MIDI の同時再生（2026-12-20）

- [x] REAPER 7.86、48 kHz、512 samples。PetitAudioLab の 8 小節で左右別に時間で重み付けした振幅絶対値の合計を元 WAV と照合（許容差 0.2%）。ベルは最初の 1 拍の正方向ゼロ交差数も照合（±1）。ドラムの発音数・音程順、全休符、復帰、アイテム 3 個を確認。
- [x] 手動で Bells の 2 → 0 を予約し、下降からベルだけが休む遷移を画面と録音で確認。ベースと Biscuit は継続。Space で停止。
- [x] 共通の小節処理を使う PetitClipLab でも 12 小節、シーク、停止、境界 101 ms 前の予約が合格。

### 左ドックの Clips（2026-12-20）

- [x] macOS REAPER 7.86、PetitAudioLab。独立ドックを左へ移して再実行。Chocolat と Whipped Cream の両方で幅約 350 と 260 を確認。3 行の高さ、セル名とキー、進行バー、アレンジと下部ミキサーの共存を目視。別の表示倍率は未検査。
- [x] フォーカス中に 2 → 0 → Space → 1。下降、ベル休符、停止、上昇での再開を録音で確認。Space で停止しても左パネルが残る。
- [ ] セルの実マウス検査。自動操作で Down を押すと、押下は検出したが gfx の座標が領域外 (840,718) を指した。キーボードによる切替のみ実機確認済み。tests/clip_manual.lua では通常幅・狭い幅でクリック、ドラッグ時の重複防止、停止と再開を検査。
- [x] シーン追加後、両テーマの約 350・260 幅で見出しと各行を目視。左ドック右端の仕切りをダブルクリックし、下段ミキサーを左端まで表示。Chocolat でトラック最小化と復帰に追従。X と V で各列に切替、V → B の全休符を録音確認。Z → Space で停止。
- [ ] S4 の自動クリック単独では切替を確認できず。見出しのクリックと縦スクロールは Lua の模擬テストで確認。他の倍率と高負荷時の境界は未確認。

### 通常曲の Clips と上部トランスポート（2026-12-20）

- [x] macOS REAPER 7.86。Above ruler で再生バーと編集操作を上部に集約。Glasshouse のコピーで Chocolat・Whipped Cream の約 350 / 260 幅を確認。長い名前は省略し、行とトラックの位置、シーン見出し、進行線、全幅ミキサーを確認。別倍率と実マウスでのセル切替は未検査。
- [x] 3 番だけ選択して V でドラムを切替。3 本選択して X の反復、Z → B の休符を録音で確認。本体停止と Space で一時 FX が消え、カーソルとループ範囲が復帰。変更済み表示は残る。

### 空のアレンジと中央の操作欄（2026-12-20）

- [x] macOS REAPER 7.86、Chocolat と Whipped Cream。幅約 1920 と左ドック併用時の約 1568 で時計が左、再生ボタンと入力欄が中央寄りに並び、重なりとアイコンの歪みがないことを確認。狭い画面の折り返しと別倍率は未確認。
- [x] EmptyClips.RPP でアイテム 0 個。Z → V でステレオ WAV 2 本と MIDI の Biscuit を同時再生し、G → A でドラムだけが休み復帰するのを録音確認。中央へ移した停止ボタンでループが解除され、Bells と Bass の一時 FX が外れた。

### 素材を表示するセル（2026-12-20）

- [x] macOS REAPER 7.86、EmptyClips.RPP、Chocolat と Whipped Cream の約 350 / 260 幅。波形、ノート、進行線、空セル、キーと長さの表示を目視。Tab・O・L で WAV を読み込み、長さを変更。保存して開き直し、3 小節設定と 4 小節の割り当てを確認。
- [x] 2 小節の MIDI も読み込み、3・1・2 小節の同時再生を録音。曲の折り返し後に 2/3・1/1・1/2 を確認。WAV 行への MIDI 追加は元の割り当てを保って拒否。
- [ ] Finder からの実ドロップ、右クリック操作、別倍率。Lua の模擬通知では 2 列目へのドロップ、隙間・Rest への誤入力、トラック順変更、解除後のファイル保持を確認。
- [x] セルのピアノロールを macOS REAPER 7.86、Chocolat と Whipped Cream の約 350 / 260 幅で目視。Biscuit の F#2 を矢印と Space で追加し、Enter で確定。ループの出音、RPP にアイテムがないこと、開き直した後の追加音を確認。
- [ ] ピアノロールの実機マウス操作と別倍率。左クリック、右クリック選択、長さと強さの変更は Lua の模擬入力で検査。
- [x] macOS REAPER 7.86、AllTracks.RPP。1 本選択で 5 行表示。Chocolat / Whipped Cream 約 350・260 幅でセル確認。4 行目 Percussion の S1 で標準 MIDI エディターから 64 分音符を追加し、再度開いて確認。5 行目 Fill の空セルはキャンセル。WAV 2 行と MIDI 2 行の同時再生を試聴。停止・保存後の RPP に一時アイテムとプレイヤーなし。
- [ ] 別倍率、実機での既存アレンジ上の編集、Undo、極端な多トラック時の負荷を検証する。
- [x] macOS REAPER 7.86、AutoClose.RPP の Biscuit S1 で 64 分音符を追加。標準エディターを Esc で閉じて自動反映し、再度開いて位置を確認。フォーカス移動で下書きを維持。Chocolat / Whipped Cream の約 350・260 幅で案内と Cancel を確認。
- [ ] 別倍率、ドッキングした標準エディター、保存エラー後の Reopen は実機未確認。再生中の保留と再試行は Lua で検査。

## Clips の往復（2026-12-20）

- [x] macOS REAPER 7.86、Chocolat。右ドックで 3 行とアレンジの位置が揃う。Bells の 3 キーで予約色から再生色に切り替わりメーターが動く。
- [x] MixedClips の Bells S3 を 8 で配置。9 で S7 へ取り込む。ステレオ 115,200 フレームが PCM16 から float に変換後も一致。
- [ ] 実マウスでセルからアレンジへのドロップとツールチップを確認。Whipped Cream と高 DPI も確認する。

- [x] MixedClips の Bells を S5 へ左ドラッグすると REAPER の Move media items で 1 小節目から 6 小節目へ移動。Undo で元位置に復帰。
- [x] CopyClips.RPP の 5 小節目に選択済みの Copy me がある。N で空セルが Copy 表示になり、9 で S5 に取り込んだ 115,200 フレームが元の WAV と一致。Chocolat 通常幅。
- [ ] 実マウスの Copy クリック は未確認。自動入力時は異なるクリックで同じ画面外の座標が返った。クリックでの取り込みと修飾キーだけでは取り込まないことを Lua テストで確認。

## REAPER 標準プリセット（7.86、macOS arm64）

- [x] Crumb の 4 音色を再生中に切り替え、Reset で 7 bit、6400 Hz、65% に復帰。440 Hz 正弦波の入力ピーク 0.25 に対し最大 0.2704。Undo / Redo 後に保存し、再読込で PF Arcade を確認。ピーク測定はクリックの聴感評価を含まない。
- [x] Crumb を Chocolat と Whipped Cream で目視。通常は製品版、縮小は両配色を固定して 344×224 を指定した試験用複製。ノブ・値・ヘッダーに重なりなし。
- [x] Pudding Piano、Pudding Violin、Ratio の標準音色名を RPP で確認。Icing、Sesame、Ganache の部分メニューを目視。Biscuit の操作試験 77/77。
- [x] SugarKeys の試験コピーで Tune −8〜+9 st、音程不一致 0、クロック 42、ゲート 39。Sugar と Yeast は PF Pulse、PF Rise を呼び出して接続先を確認。

## 標準機能の棚卸し

2026-12-21、REAPER 7.86、macOS arm64、48 kHz。実機試験はマスターへの送信を切った一時プロジェクトで行った。

- [x] **計測器**　Soundcheck の同一チェーンで旧 Scale と Cockos Loudness Meter を比較。両方とも最大値は左右 −8.6 dBTP、積算値は順に −24.0、−23.9 LUFS。標準品の True Peak と再生開始時リセットを有効にし、差し替え後も同じ最大値と積算値を確認。旧 Scale の Target ボタンは引き継がない。逆相の正弦波では Cockos Frequency Spectrum Analyzer にピークが出ず、Loupe は 996 Hz・−6.0 dBFS。View のエンベロープで Hold にして無音に移ると表示を維持し、Live に戻すと消えた。[FFT とノイズ除去の試験](tests/meter_gui.py) は 7/7。
- [x] **Waffle**　標準のトラック、ミキサー、アレンジ、エンベロープで扱える基本操作のための 4 画面を撤去。独自の縮小一覧と書き込みモード変更前の確認はなくなる。Routing はフォルダー経由の戻りも調べ、循環する Send を作らない。[Lua 試験](https://github.com/edgwitr/petit-fours/blob/98aca71/tests/waffle.lua) で設定例を実行し、標準コマンドの呼び出し順、送信の循環拒否、ラックの選択追従を確認。REAPER API と描画はモック。
- [x] **Crumb**　996.09375 Hz、振幅 0.5、5 bit、5500 Hz。原音と処理音を直線補間した基準に対して、Wet 0・50・100%（Mix 100%）の固定値と、Wet または Mix を各 1 秒ずつ同じ順に動かしたオートメーションを比較。各段の 0.5〜0.9 秒で最大誤差は 1.2×10⁻¹⁴ 未満。遷移中の一致は対象外。Wet 50% で PF Arcade を選び保存すると Wet は 50%、Mix は 78%。音色に含まれる Mix を削るとこの設定を再現できない。
- [x] **減衰量**　試験用複製で [ext_gr_meter](https://www.reaper.fm/sdk/js/vars.php) の値を記録。振幅 0.95 で Press −11.70 dB、Crown・Shard（入力 +12、上限 −6 dB）−17.55 dB。無音に戻すと約 0 dB。Shell は開いて約 0、閉じて −60 dB。4 台とも 1 秒間のバイパス中は原音、解除後は処理音に復帰。バイパス中は通知値の記録が直前の値を保持する。ホストのテーマ別のメーター描画は未確認。
- [x] **Clips**　[既存アイテム](Actions/waffle/performance.lua) は MIDI_GetNote と CreateTakeAudioAccessor が使える。セルだけの曲には Take がなく、同じ方法を使うにはアイテムの作成・削除が増える。[バンク](tests/clip_bank.lua)・[容量](tests/clip_capacity.lua)・[演奏](tests/clip_performance.lua) を Lua 5.4 で検査し、キャンセル時の後始末と失敗時の復元を確認。[長尺 WAV 試験素材](tests/clip_stream.py) [8 本の先読み](tests/clip_pages.lua)（44.1・48・96 kHz）をアイテムなしで読み、各 1・9・16・1 小節目のフレーム数と左右の信号を照合。今回はファイル読み込みと模擬共有メモリの検査で、実時間の負荷測定は含めない。
