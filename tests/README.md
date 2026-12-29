# Petit Fours の検査

リポジトリのルートで実行する。Python は開発用で、製品の再生には不要。

| 目的 | コマンド | 確認するもの |
| --- | --- | --- |
| 全製品の棚卸し | `python3 -B tests/inventory.py` | Recipe と追跡中のファイルから各製品のホスト対応、スライダー、依存数、保存、RPL、曲中の配置を集計。Patisserie の v6 と Confiserie の v17 はデモがなくても小さな保存データで確認。使い方は[全体監査](../Design/ProductAudit.md)を参照 |
| Patisserie の保存 | `python3 -B tests/patisserie_file.py` | 一時 RPP を REAPER で再保存し、同じスクリプトに `--check 一時RPPのパス` を渡す。通常版と 64 枠版で計 66 件。Undo の操作順は [patisserie_undo.py](patisserie_undo.py) 冒頭を参照 |
| サンプラーの移設 | `python3 -B tests/sampler_move.py` | 初回生成時に `--ice` を付けると両ラックの Rice、同名・異レートの素材と Rocky Road の 2 ゾーンを検査。`--mixed` でさらに Glacerie の Madeleine と満杯時の追加要求を検査。移設版では初回読込を意図的に失敗させ、編集中の再試行を確認する。停止中に Samplers.RPP で [receive.lua](media_lab/receive.lua) を実行。results が PASS なら同じ Python に `--move 元RPP` を渡す。移設版を開いて同じ Lua を実行後、`--check 元RPP 移設RPP` で全 PCM を比較。元と移設先の一時 RPP を保存し、各フォルダに Response.wav を生成する |
| 混在 RPL と別名保存 | `python3 -B tests/handoff.py 元Samplers.RPP lua` | 上記 `--mixed` の移設前の保存済み RPP と Lua 5.4 のコマンドを指定。Handoff.RPP の一時 FX で ＋ → Import preset library から Mixed.rpl を読み、FX 画面を閉じて [handoff.lua](media_lab/handoff.lua) を実行。別名保存時は作成済みの Copy フォルダで Handoff.RPP のまま保存する。results に PASS が出たら同じ Lua をもう一度実行。Edit と Close に保存し、検査タブを閉じる。native で収集数を確認。元の Handoff.RPP を開き一時 FX の QA 音色 4 件を削除する |
| 4 ch ミキサー | `python3 -B tests/fold_mix.py` | FoldMix.RPP の表示で 65536 frames、PASS 1 と最大誤差を確認。`--panel` は Batter.RPP で A + B を選択する。Switched を確認し、曲を保存して開き直す。FX を再表示して Restored を確認 |
| Pantry の受信と移設 | `python3 -B tests/ganache_hosts.py --pantry` | 新規 Walls.RPP を停止中に開き、REAPER の Run ReaScript で [receive.lua](media_lab/receive.lua) を実行。検査用の曲を 2 回保存する。隣の results 末尾が PASS になったら同じ Python スクリプトに `--check-pantry 一時RPPのパス` を渡し、出力された Pending と Restored を再起動後に開く。各 2 台で OK 1 を確認 |
| リスト再選択と転送 | `python3 -B tests/ir_transfer.py` | Transfer.RPP を 48 kHz で開いて停止中に 24/24、Early publications 0、Guards 8/8。専用の共有メモリを使い、Lua・保存・実再生を含めない |
| Pantry の失敗時と競合 | Lua 5.4 で `lua tests/media_lab/check_pantry.lua 一時ディレクトリ` | 空の Pantry と Media サブディレクトリを作ってから実行。転送取消、期限切れ、枠の再利用、不正 PCM、既存素材 ID、バンク変換と同期を照合 |
| 静的検査 | `python3 tests/lint.py`（製品名を付けるとその製品だけ） | REAPER は不要で 1 秒ほど。全 JSFX を部品ごと読み、ない関数や後で定義される関数の呼び出し、引数の数の違い、二重定義、一度も設定しない変数、空の部品、画面にない楽器のつまみ、`a \|\| b && c`（EEL2 では `(a \|\| b) && c` になる）を見つける。配布内容の検査からも呼ぶ |
| 配布内容 | `python3 -B tests/package.py` | 製品一覧、プリセット、依存ファイル、デモの参照 |
| 検査用プロジェクトの分離 | `python3 -B tests/local_projects.py` | 一時フォルダに各条件を2回生成し、参照先と製品側の変更有無を検査。REAPER は起動しない |
| FX の処理時間とメモリ配置 | `python3 -B tests/rack_profile.py` | 停止中に 55/55。Lava Cake の漏れと遅延、Conversation Tart の経路切り替えの各誤差がゼロ。セル数は最後に変更した位置までの範囲 |
| IR 切り替え | `python3 -B tests/ir_cost.py` | Cost を 48 kHz で開き 12/12。各素材の初回と続く 5 回の平均を比較。Read はファイルを開いてデコードするまで、Copy は検証と PCM 退避を含む |
| ディレイの左右配置 | `python3 -B tests/echo_ring.py` | Echo が PASS。書き込み済みの長さ、分数遅延、テンポ変更、リング境界を従来の左右別計算と比較 |
| 歪みの処理倍率 | `python3 -B tests/drive_cost.py` | Drive を 48 kHz で開き、実装と試作 2 案のピーク位置、基本波、残差 RMS、計算時間を比較 |
| 実再生の複合負荷 | `python3 -B tests/live_rack.py` | Live.RPP を新規タブで開き、48 kHz、512 samples、リピートなしで先頭から 120 秒再生。下記手順を参照 |
| ラック負荷 | `python3 -B tests/load.py` | 各 FX を Done まで表示。Glacerie で空、変調のみ、Custard 24 個、Conversation Tart 24 個、Confiserie で空と 8 声を比較。条件は [測定記録](../GUI-CHECKS.md) を参照 |
| 統合試験 | `python3 -B tests/hosts.py` | 子プロジェクト削除後も検査 6 件とインストール済み 4 製品が開けること |
| テープ停止と音量変調 | `python3 -B tests/tape.py` | 48 kHz、120 BPM、停止中に先頭の FX が 10/10。約 3 秒後に Glacerie で PASS を確認 |
| 帯域別レーン | `python3 -B tests/band_lanes.py` | Glacerie が Case 9 で PASS。48 kHz、512 samples で検査。別途 `--stock` で同梱 3BandSplitter と 3BandJoiner を通し、最後の FX で Stock PASS を確認 |
| 帯域別レーンの保存 | `python3 -B tests/band_controls.py` | PASS を確認。一時 RPP を保存して開き直し、RESTORED を確認 |
| 高速ダッキング | `python3 -B tests/duck.py` | 2 つの FX が PASS。通常と即時の初動、210 ms 後の減衰、左右連動を確認 |
| 外部トリガー | `python3 -B tests/pump.py` | 2 段目で Audio 2/2、MIDI 2/2、Timing 1 を確認 |
| 描画式 Waveshaper | `python3 -B tests/shaper.py` | Math は 14/14。Morph の 401 点、4 枚の位置、連続編集と高域の残差を含む。Draw の 2 つの FX を順に選び、すべて PASS になってから保存。開き直して各 FX が RESTORED になることを確認 |
| ラック操作 | `python3 -B tests/glacerie_gui.py --stripe` | 最後に 305/305。Fudge の検出メニュー、Attack の表示条件、並列結合後のキーの遅延を含む |
| 上下圧縮 | `python3 -B tests/compression.py` | 3 本を別タブで開く。Curve 18/18、Glacerie は PASS、Menu 1 を確認 |
| Cotton Candy | `python3 -B tests/ribbon.py` | 3 本を別タブで開き各 PASS。左インパルスのエネルギー・中心応答・群遅延・右出力を確認。`--panel` はノブを逆方向に動かし 207 Hz、Q 2 を確認 |
| 発振器 | `python3 -B tests/ingredients.py` | 両 FX を選択し、保存・再読込の前後で各 19/19 |
| Gate と CV | `python3 -B tests/gate_design.py` | 全数値を開放した場合の接続候補、Level の前後、置換時の端子、平滑化・しきい値の反例。実機の遅延測定は含まない |
| Notes 端子の設計 | `python3 -B tests/notes.py` | Python の参照モデルで MIDI の先入れ順と発音 ID を 24 通り比較し、声の再利用も検査。製品の実機試験は別途行う |
| MIDI 比較 | `python3 -B tests/midi_compare.py` | MIDI.RPP を先頭から再生。先頭トラックの QA output が PASS 6 events。右表はスクリプトの順に件数と先頭 2 イベント。SnapTest.RPP で両配色・2 幅を確認 |
| 単体製品 | `python3 -B tests/standalone.py` | 出力された RPP を開き、保存・再読込・再保存してから同じコマンドに `--check RPPのパス` を追加 |
| 物理モデル | `python3 -B tests/physical.py 48000` | 楽器ごとに出力された RPP を開き、FX の検査結果を見る |
| Strings の独奏 | `python3 -B tests/bowed.py violin 48000`（`viola`、`cello`、`contrabass` も） | REAPER を終了してから実行。書き出した音の音程、強弱、CC11・16・17・18、スラー、和音、左右差、余韻を測る |
| Electric・Bass | `python3 -B tests/electric.py electric 48000`（`bass` も） | REAPER を終了してから実行。音程、強弱、奏法、Legato と Slide のつなぎ目、ベンド、ピックアップ、Tone と、後ろに挿した Lava Cake の歪みの伸びを測る |
| Guitar・Violin・Viola・Cello・Contrabass の胴 | `python3 -B tests/taps.py guitar 48000`（`violin`、`viola`、`cello`、`contrabass` も） | REAPER を終了してから実行。低い黒鍵 5 つの明るさの順、強弱、連打、余韻を測る |
| Kick | `python3 -B tests/kick.py 48000` | REAPER を終了してから実行。ファンク、ジャズ、ポップの強弱、余韻、高さ、連打、つまみの両端での安定を測る |
| Snare | `python3 -B tests/snare.py 48000` | REAPER を終了してから 1 つずつ実行。強弱、線の音の遅れと長さ、弱い音での線の残り、縁を叩いたときの胴の響き、クローズドリムショットのスティックの響きと手で膜が止まること、高さ、連打、つまみの両端での安定を測る |
| Hat | `python3 -B tests/hat.py 48000` | REAPER を終了してから 1 つずつ実行。強弱、強打ほど増える高音、開き具合ごとの余韻、フットクローズ、44 と CC4 での消音、連打、つまみの両端での安定を測る |
| Cymbal | `python3 -B tests/cymbal.py 48000` | REAPER を終了してから 1 つずつ実行。強弱、強打ほど増える高音、ボウとベルの違い、エッジの強打で遅れて開く高音と割れ、チョーク、余韻、連打の積もり方、つまみの両端での安定を測る |
| Strings | `python3 -B tests/strings.py violins 48000`（`violas`、`cellos`、`basses` も） | REAPER を終了してから実行。音程、スラーの谷、強弱、左右差、和音の人数配分、6 つの奏法、つまみの両端での安定を測る |
| Guitar・Harpsichord・Harp・管 5 種・EPiano・Mallet・Drum | `python3 -B tests/voices.py guitar 48000`（`steel`、`harpsichord`、`harp`、`flute`、`oboe`、`clarinet`、`saxophone`、`tenor`、`brass`、`mallet`、`epiano`、`reed`、`drum` も） | REAPER を終了してから実行。音程、隣の音との音量差、強弱と明るさ、連打、左右差、余韻、つまみの両端での安定を測る。Guitar は 5 つの弾き方、Hardness、ハーモニクスの音程も比べる。管は CC11 とスラーも見る。Brass は合奏の和音、鍵が重なる速い音形、左右の幅も見る |
| Piano | `python3 -B tests/piano.py 48000` | REAPER を終了してから実行。全 88 鍵の音量の揃い、強弱、音程、減衰、連打、ペダルと 70 鍵の発音、ノブの両端での安定を測る |
| Patisserie の Lua | `lua tests/patch.lua` | 同梱プリセットの往復がバイト単位で一致すること、24 素材、誤記と循環の拒否、書き換え、素材の引き継ぎ、失敗時の復元。REAPER の代わりに保存データだけを持つ模型を使う |
| Patisserie の Lua（実機） | REAPER で [patch_reaper.lua](patch_reaper.lua) を実行 | Patch PASS。新規作成、書き換え、Undo / Redo、保存と再読込、全 24 素材。最後に不正な値を渡し、音源が拒否することも確認 |
| 試聴の一巡 | `python3 -B tests/listen_check.py` | 合成音で AIFF の読込、立ち上がり、音量、名前の秘匿、採点と記録を検査。使い方は[下記](#試聴の一巡) |

## 検査用 JSFX の置き場所

[LocalProject](probe_project.py) は実行ごとに一時フォルダを作り、RPP の隣の Effects に検査用 JSFX と必要な import・include をまとめる。試験後はフォルダごと破棄できる。再実行前の `--clean` は不要。比較用に以前の JSFX を渡した場合も、共通部品には現在の作業ツリーを使う。

新しい検査は、マスターに送らない FX チェーンなら `muted`、単音付きなら `note` を使う。インストール済み製品の検査には従来の `project` を使う。[REAPER のプロジェクト内 JSFX](https://www.reaper.fm/download-old.php?ver=5x) を使うため、保存後も RPP と Effects は同じフォルダに置く。

[IR 移設試験](portable_ir.py) は Import OK を確認して上書き保存し、タブを閉じてから `python3 -B tests/portable_ir.py --check 保存先.RPP` を実行する。元の検査用 WAV は拡張子を .offline に変更する。移設先には RPP、検査用 JSFX と元のプロジェクト内の依存ファイルだけをコピーする。移設先のトラック FX で Restore OK、relative 0、absolute 0 を確認する。自動検査では WAV から保存状態を組み立ててコピー範囲を検査する。REAPER での保存・復元は別途確認する。

## 試聴の一巡

係数を変えたら、コミットする前に実行する。最後にコミットした版と作業中の版を比べる。

```sh
python3 -B tests/listen.py make bonbon-piano --label "低音の倍音を 40 本に" \
  --notes 24,36,48 --velocities 40,90 --reference Examples/Media/Steinway-B
```

1. REAPER を終了してから実行する。両方の版を REAPER で書き出し、Blind.RPP と Scores.csv を作る。REAPER の場所が標準と違うときは環境変数 `REAPER` に実行ファイルを指定する。見つからないときは、表示された 2 つの Render.RPP を手で書き出し、`listen.py mix フォルダ` を実行する。
2. Blind.RPP を聴く。試行ごとに Ref（実録）、A、B の順。鍵の順序と A・B の割り当ては毎回混ぜ、音量は揃えてある。
3. Scores.csv に 0〜100 点と感想を書く。迷った試行は A・B とも空欄でよい。
4. `python3 -B tests/listen.py log フォルダ` で正体と点差を表示し、Design/Listening.csv に足す。採用した変更と一緒にコミットする。

音源のつまみだけを比べるなら `--old-settings` と `--settings` に値を並べる。以前の版と比べるなら `--old コミット`。実録は index.csv に MIDI、Dynamic（pp / mf / ff か強さの数値）、File を書いたフォルダを渡す。一つのファイルに複数の音が入っているときは Start 列に開始秒を書く。無い鍵は Ref なしで比べる。

自動で止めるのは無音、クリップ、途中で切れた書き出しだけ。音の良し悪しは数値で判定しない。各音は初期設定で 2 秒、離鍵後の余韻は比べない。フォルダは Git の対象外の Examples/Media/Listening に作る。

## 画面操作の保存と復元

1. `python3 -B tests/biscuit_gui.py`、`pattern_gui.py`、`nougat_gui.py` をそれぞれ実行し、出力された RPP を REAPER で開く。順に 77/77、20/20、4/4 を確認し、FX チェーンを閉じて上書き保存する。
2. `python3 -B tests/panel_restore.py 元の.RPP` で、保存値をそのままに自動操作のない製品コードで開くコピーを作る。元のプロジェクトを閉じ、コピーを開いて表示を確認する。FX チェーンを閉じてコピーを上書き保存する。
3. `python3 -B tests/panel_restore.py --check 元の.RPP コピー.RPP` でノブとパターンを比較する。Pastry Brush の Out は再生位置で変わるので除く。

## 実再生の複合負荷

live_rack.py は Glacerie のブロック処理とサンプル処理を一時 JSFX に取り込み、検査用の初期設定とメーターを加える。起動ごとに別の一時フォルダを作る。IR の絶対パスはこの検査内でだけ使用する。保存せず閉じ、再試験には新しい一時プロジェクトを使う。

1. Performance Meter で停止時、発音中、ラック作動後の CPU、FX CPU、RAM use を読む。プロジェクトを複数開いたままのメモリ比較は避ける。
2. 先頭からノコギリ波 8 本を鳴らす。30 秒で外部キーを使う Conversation Tart、Churro、ステレオ WAV を読む Madeleine、1/2 同期の Checkerboard Cookie 21 個を追加する。90 秒で音とキーを止める。マスター送信は切り、計測後の出力もゼロにする。
3. 先頭 2 区間で Key 0.200、RMS が非零、IR 96000 × 2、Slots 24 を確認。Invalid は範囲外・非数、Gaps は再生位置が予測から 2 サンプルを超えて外れたブロック数。Step は左右の隣接差の最大値、>.25 は片方でも 0.25 を超えたサンプル数。無音の最長値は 2〜90 秒に両側の絶対値が 1e-7 未満になった連続サンプル数。End peak は最終ブロック内のピーク。
4. Switch は追加準備と最初の処理を合わせた時間。Avg、Max、Late、Blocks はこの 1 ブロックを除外する。Late は測定処理込みの経過時間が 1 ブロック分を超えた回数。先読み再生やデバイスのバッファがあるため、Late と実際の出力欠落は別途評価する。Max at は最大値が出たブロックの再生位置。
5. Through fade は設定開始から Mix 復帰を含むブロックの末尾まで。First read はファイルを開いて最初の最大 98304 フレームを処理する時間。先頭を含め全ブロックの Worst と Late を確認し、Pending 0 で終了を判定する。検査はリスト選択のファイルを一時 WAV に固定し、Pantry への送信を省く。長い素材は `python3 -B tests/live_rack.py --long` で同じ試験を行い、IR 384000 × 2 を確認する。
6. どちらの長さでも `--reselect` を追加すると、40 秒に送信なし、50 秒に送信ありで同じ IR を再読込。Copy Off / On の両方で OK 1 を確認し、復帰までのブロック数・最大時間・超過数を記録。専用の共有メモリで送信までを試す。Lua とディスク保存は含まない。
