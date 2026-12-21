# Petit Fours の部品を使う

単体の JSFX を移すときはimport と include が参照するファイル（参照先の依存も含む）も同じディレクトリに置く。
他の音源を作る場合も同じ順序で必要な部品を読み込める。各ファイルは関数を定義し、音声処理の呼び出しは親が行う。

## 発音部品の境界

[ingredients](ingredients.jsfx-inc) が両ホスト用の FM の接続と倍音の初期配分を定義する。各ホストは起動時に 32 セルを確保し、ボイスごとに発音状態だけを持つ。Ice は安定した行 ID から [素材バンク](sample-bank.jsfx-inc) を参照する。独立音源は個別の設定を直接 DSP に渡す。

`python3 -B tests/ingredients.py` で一時 RPP を作る。REAPER で両 FX を選び、各 3/3 を確認して保存する。再度開いて両方が Reload 3/3 なら 3 種の ID が復元され、初期値で再構築した行が発音している。閉じてから同じコマンドに `--clean` を付けて検査用 FX を消す。

- 発音部品は 1 声の状態と音程・制御値を受け取り、1 サンプルを返す。MIDI、スライダー、画面、保存先を参照しない。倍音や各オペレーターの減衰は音色の一部なので発音部品が進める。
- 独立シンセは打鍵を処理し、各声の領域を確保する。ノブの単位変換、全体の ADSR、合算、出力補正、プリセット、素材の読込と保存を担当する。
- ホストは配線、変調、表示、保存 ID を決める。Charlotte はグループ出力、Patisserie は明示配線を使う。Assort は入力音の処理に専念する。ホストに組み込むときも独立シンセの MIDI 処理を二重に呼ばない。

| 素材 | 呼び出し | 1 声の状態 |
| --- | --- | --- |
| [Cacao](fm.jsfx-inc) | lfo の後に読み込む。`pf_fm_tick(v,ops,step,trigger,depth,feedback)`。ops は倍率、音量、1 サンプルの減衰係数、送り先の各 4 セル。送り先は `pf_fm_route` で 0（出力）から先行段までに収める | 13 セル。位相 4、減衰 4、帰還 1、一時バス 4 |
| [Almond](additive.jsfx-inc) | lfo の後に読み込む。`pf_additive_tick(v,weights,step,trigger,damping,even)`。even は偶数倍音の係数。Torte は 1 に固定。16 個の係数は `pf_additive_weight` に倍音番号 1〜16、振幅、dB/oct を渡して作る。合算後の正規化は親が行う | 2 セル。位相と減衰 |
| [Ice](grain.jsfx-inc) | math、media の後に読み込む。`pf_grain_tick(v,data,n,position,span,ratio,trigger,ch)`。PCM、フレーム数、位置 0〜1、粒長（出力サンプル数）、読取速度、再打鍵、チャンネル数を渡す。ステレオは交互配置で読み、左右を平均する | 3 セル。位相と 2 粒の開始点 |

状態領域は初期化時にゼロにし、trigger は発音開始の 1 サンプルだけ 1 にする。step は 1 サンプルあたりの周期数。FM と加算では再打鍵時に位相を保つ。旧版との照合は `python3 -B tests/source_parity.py af2d8f2` で生成した無音 RPP を REAPER で開き、4 件の PASS を確認して閉じ、同じスクリプトの `--clean` を実行する。

## 共有部品一覧

| 部品 | 役割と条件 |
| --- | --- |
| math、dynamics、filter、delay → bands | ID 25〜32 の単体・ラック共通処理。正規化した値を渡す。状態は 16 セル、Taffy は続けて左右のリング 2 本を使う |
| time、fx-map | ID 33〜41。time は実単位の値を受け取り、fx-map がラックの値を変換。先頭 64 セルが状態、続く左右各 160000 セルが録音領域 |
| space、fx-map | ID 42〜46。各枠の先頭 512 セルを初期化。Roulade は +512 と +160512 から 2 組のステレオリングを使う |
| cleanup、fx-map | ID 48〜50。DC カット、ハム除去、8 帯域のエキスパンダー |
| fft、impulse、fx-map | ID 47。先頭 512 タップは直接計算。後半は幅 512 と 4096 の実数 FFT で分割畳み込み |
| biscuit-kit | 10 音 × 4 キットの 24 kHz 波形を生成。声部は 0〜159、波形は 4096 から。親の Biscuit は 256〜415 にステップを保存し、波形の直後から MIDI キューを置く |
| math | dB と振幅、半音・セントと周波数比、パン、線形ミックス、クロスフェード、ソフトクリップ、量子化、平滑化、振幅追従、ピーク検出 |
| math → stereo | pf_rotate はステレオ回転。pf_stereo は幅・極性・左右入替用に 4 セル。pf_meter はピークと相関の計算に 5 セル。pf_crush は 3 セルで先頭を 1 に初期化 |
| math → osc / filter | 発振器、ノイズ、状態変数フィルター。スタックに連続 3 スロット、フィルターにチャンネルごと 2 スロット |
| osc → generator | 発振器間の位相変調、リング変調、FM、Sync、ステレオ加算。Charlotte Pollen で使用 |
| env / lfo | ADSR と周期変調。各ボイスのエンベロープと共通の位相を分ける |
| wavetable | pf_table_build(base) が 6 種 × 25 フレーム × 5 帯域（第 16 / 8 / 4 / 2 / 1 倍音まで）× 129 セルを生成する。各楽器内で 96,750 セルを共有し、pf_table_bank(base,k) の戻り値を pf_table_tick に渡す。位相はボイスごとに保持する |
| wavetable-user | 単体 Churro の User は 1〜25 枚 × 64 点。pf_wave_import がモノ入力を第 1〜16 倍音へ射影し、pf_wave_build が編集点から共通の 5 帯域を再構築する。保存順は User 選択、枚数、点列。空なら選択のみ |
| wavetable-host | Charlotte と Patisserie の User はシンセ内で 1 つ。選択 0〜5 は内蔵、6 は User。Oat の作業領域の後ろに編集点と 2 バンクを配置し、WAV 読み込み時だけ Oat の一時領域を借りる。保存時は Oat の参照・音声の後ろに枚数と 64 点 × 枚数を 1 回書く。両方が空なら追加データなし |
| cinnamon-panel | Icing と同じ ui_pattern_editor を使う。編集時は裏側のバンクに合成し、ブロック境界で切り替える。User の走査範囲は (枚数−1)/24 |
| wavetable-panel | ui_table_select と ui_table_view で発音用テーブルを選択・表示する。Charlotte は行の q[5]、Patisserie は Cinnamon のレコードに選択を保存する |
| voice / midi / env → layer-voice | Puff、Churro、Truffle、Torte の 8 音管理、ADSR、出力平滑化。各音の幅は順に 16、16、28、16 セル |
| generator / wavetable → layer | Puff、Churro の共通発音処理。ボイスの 6〜7 番を発振位相またはノイズのフィルター状態に使用 |
| math → voice → midi | 1 音源につき 1 プール。下記のメモリ配置を共用する |
| env / lfo / pattern → rack | C〜H の固定 ID、周期計算、位相、関連接続の解除。使用中の LFO だけを毎サンプル進める |
| mod / matrix | 個別の深さの平滑化と、複数ルートの加算。matrix は順に変調元番号、変調先番号、深さ (%) を読む |
| contour | pf_segments は時間と到達値の組を線形補間する |
| math → media、pool → zones | モノラル素材を共有する鍵域と発音ごとの再生位置。領域はホストが確保する |
| math / media / env / voice / midi / panel → capture | Tart と Granita の共通録音、補間、8 声の再生、保存。MIDI キュー直後に 768002 セル、取り込み用に 1536000 セルを確保する |
| route | REAPER の 3/4 への複製 |
| math → delay | 書き込み位置とバッファを指定して小数サンプルの遅延を補間。Popcorn と Ripple を参照 |
| math → saturation | 3 種のカーブと 2 倍オーバーサンプリング。左右別インスタンスと各 192 スロット、遅延補正 16 サンプル |
| math、lfo、delay、saturation → motion | ラック ID 19〜24 の共通処理。ホストは物理単位で値を渡し、Mix を適用する。状態は 10 セル、可変遅延用の 2 本のリングは別領域 |
| math → dynamics | Press、Shell、Crown、Shard の共通処理。単体のメーターは panel の後に dynamics-panel を読み込む |
| math → reverb | 8 本の帰還経路とステレオ出力。Mousse が最小例 |
| preset → panel | 音色の照合・復元と画面部品。テーマは音色から独立させる |
| charlotte-bank | Charlotte 専用のデータ。preset の後に読み込む |

## 共通処理の追加と検証

全 50 種で単体とラックのパラメータ定義を共有する。Press の Mix は単体の 6 番をラックの 3 番に配置する。ラック独自の初期値には override を使う。ホストのオートメーションとラックのドラッグには別々のカーブを指定できる。

mod を filter-map より先に読み込む。pf_mod_linear は線形、pf_mod_octaves はオクターブ単位の変調を範囲内に制限する。pf_mod_span は表示用の low / high をゼロにしてから各経路の符号付きの深さを加算する。単極は 0 から深さまで、双極は正負の両側に広がる。

Sift と Coulis は filter-map でラックの値を実単位へ変換する。Charlotte の発音部の初期値は stack_defaults で生成する。発音部の Sift は Charlotte の slider14 に合わせて Resonance を 18% にする。単体とラックは 15%。変調範囲の描画と音声処理は同じ関数を呼ぶ。

音の計算は単体、ラック、発音部から同じ関数を呼ぶ。ホスト側でスライダーの単位換算、変調、処理順、保存、バッファの割り当てを行う。状態は各ボイス・各 FX ごとに分ける。たとえば Ripple と Cassata のコーラスは同じ pf_chorus を呼び、インスタンスの pos、phase、age を初期化する。ラック内で複数の Ripple を扱うときは各 ID の状態を呼び出し前に復元し、直後に保存する。

- pf_delay_pair は入力を書いてから読み、0 サンプルの遅延にも対応する。age は今回の書き込みより前の有効サンプル数。再利用時は 0 に戻す。帰還系の読み出しには書き込み前に pf_echo_read を使う。
- pf_semitones と pf_cents は比率を返す。pf_pan_gain は左右にそれぞれ -pan と pan を渡す。中央で各チャンネルが 1 になる。
- ルートで `python3 tests/package.py` を実行すると import 順に pf_ 関数の未定義と重複を検査する。
- `python3 tests/fx_parity.py` が表示する一時 RPP を REAPER の別タブで開く。全件終了後に 50 of 50 を確認し、閉じて `python3 tests/fx_parity.py --clean` を実行する。単体の初期化・ブロック・サンプル処理を抽出し、代表値を固定してラック 1 枠と左右の出力を先頭から比較する。最大絶対誤差の許容値は 0.000001 未満。Popcorn は同じ短いタップとバッファ長で比較する。オートメーション時の平滑化と長い残響の一致はこの検査の対象外。

## MIDI とボイス

```eel
import math.jsfx-inc
import voice.jsfx-inc
import midi.jsfx-inc

@init
pf_midi_init(8,16,0);
slew = pf_slew(0.006);

@block
pf_midi_block();

@sample
pf_midi_sample(slew);
// この後にボイスを処理する。実装例は sprout.jsfx を参照。
```

CC1 を使わない場合は pf_midi_sample(slew) の代わりに pf_midi_events() を呼ぶ。CC1 の受信は両方で行い、平滑化は前者だけで行う。

同じ鍵の Note Off はチャンネル別に先入れ先出しで処理する。各声の p[11] は離鍵までの残り回数。発音終了や声の再利用で未離鍵数を減らさない。Tiramisu はゾーンに当たらない Note On も数える。CC123 はペダルを尊重し、CC120 は声と未離鍵数を直ちに消す。

初期化の引数は発音数、ボイス幅、ノートごとの乱数スロット（0 で無効）。
ボイス幅は最低 14、発音数 × 幅は 256 以下にする。先頭 256 スロットを音源用に使い、
256〜335 はチャンネル状態、336〜511 は作業用、512〜2559 はチャンネル・鍵別の未離鍵数、2560〜133631 は MIDI キュー。
MIDI はそのまま次段へ渡す。追加バッファは @init で pf_midi_init の後に pf_reserve(セル数) で順に確保する。
固定長の正整数を指定し、合計がローカルメモリに収まることを呼び出し側で確認する。
確保時に内容は消去しない。Charlotte は @init より先に @serialize が呼ばれても復元できるよう、
最初の 812 セルを音色専用にし、その先頭を pf_midi_end() で求める。

Puff、Churro は pf_layer_sample の第 1 引数でノイズ (1)、テーブル (2) を選ぶ。
4 音源とも layer_controls(y) で slider3〜7 のノブを生成する。Truffle と Torte は layer_defaults で slider8 以降の繰り返し操作のリセット値を取得する。

### 発振器とエンベロープ

- `pf_osc_tick(buf,kind,step)` は 1 セルの位相から現在のサンプルを返し、位相を進める。step は 1 サンプル当たりの周期数。波形は 1〜4 が正弦、三角、鋸歯、矩形。位相を進めずに読む場合は `pf_wave` を使う。
- `pf_env_tick` は ADSR の段階とレベルを更新する。Gate と再トリガーが必要なら `pf_adsr_gate` に独立した 3 セル（段階、レベル、トリガー ID）を渡す。新しい声を無音から始めるかは呼び出し側が決める。
- どちらも MIDI、ボイス確保、出力先を持たない。Patisserie はボイス別に処理する。単体の Sugar は pf_osc_tick、Yeast は pf_env_tick を呼び、REAPER への Out はブロック末に更新する。Yeast が各声の最大値を取るのは単体版だけ。

## ステレオ残響

```eel
import math.jsfx-inc
import reverb.jsfx-inc

@init
room.pf_room_init(0);
ext_tail_size = -1;

@block
room.pf_room_set(24,3.2,5600,28);

@sample
room.pf_room_tick(spl0,spl1);
spl0 = room.out_l;
spl1 = room.out_r;
```

init は先頭アドレスから 10 × ceil(0.16 × srate) スロットを初期化する。
set はプリディレイ (0〜150 ms)、残響時間 (0.2〜12 秒)、減衰周波数 (Hz)、Mix (%) の順。
複数の残響を使用するときはインスタンス名と領域の両方を分ける。

## Cassata の発音処理

poly は panel と matrix の後に読み込む。スライダー 1〜43、変調先 16 列、ADSR、LFO、ドライブ、フィルター、コーラス、ディレイを扱う。

## 単体 FX の平滑化

Recipe の smooth_sliders(n) は slider1〜n、smooth_targets(n) は @block で換算した target1〜n を使う。@init で first=1 と slew を設定し、@sample の冒頭で一度だけ展開する。初回は目標値へ直接移動し、以降は係数 slew を使う。smooth_range("slider",1,4,2) は 2 番を除く 1〜4 番を処理する。Hold など即時に切り替える値は DSP に直接渡す。検証は tests/fx_parity.py で出力の一致と Smoothing step 1/1 を確認する。

## GUI 編集と Undo

複数の値をまとめて編集する画面では、@gfx の ui_begin より前に ui_edit_begin()、最後に ui_edit_end() を 1 回ずつ呼ぶ。内部状態の変更は ui_changed() で知らせる。同じ描画中の通知を最後にまとめるため、プリセットから複数の部品を追加しても履歴は 1 件になる。ドラッグは値を随時更新し、通知だけをボタンを離すまで待つ。選択、ページ移動、試聴には通知しない。

内部の数値欄は ui_cell_drag で押下、移動量、Shift、リセット、終了通知を共有する。正のセルアドレスを渡し、編集中だけ値を更新する。整数欄は ui_integer_drag で範囲と 2 倍になるまでの移動距離を指定する（0 は線形）。読み込みや音色変更では ui_cell を 0 に戻す。

プリセットに含める公開スライダーはこの区間内で ui_patch_value(id,value) を使う。公開ノブの直接操作にはオートメーション用の ui_write を使う。履歴の保持と復元は REAPER と各 JSFX の @serialize が担当する。

## Cassata の変調と保存形式

mint-bank は preset の後に読み込む。スライダー 1〜39 は音色、40〜43 は演奏用マクロ。旧 44 は欠番。
保存形式はバージョン 6 と pf_midi_end() から始まる 12 行 × 16 列の符号付き深さ。
先頭 8 行は変調元、次の 3 行はマクロの加算分、最後は LFO B と Motion の積。
pf_matrix_compile でブロックごとに加算分と有効な経路を分ける。
osc の pf_unison と pf_pwm、delay の pf_chorus と pf_echo を使用する。

`python3 tests/mint.py --demo` でデモ 2 本を再生成する。
`python3 tests/mint_gui.py` が出力する RPP を別タブで開き、停止中に GUI 29/29（通常画面 17 件、埋め込み 3 配置 × 4 マクロ） を確認する。
テスト用タブを閉じてから `python3 tests/mint_gui.py --clean` で一時 FX を削除する。

## Charlotte の変調と保存形式

Charlotte は v15 のみを扱う。先頭の形式番号に続けてpf_midi_end() から 812 個の値を保存する。slider21〜26 は廃止。MATRIX の選択値は 0 が Off、1〜5 が Amp A から Key、6〜11 が Global。
その後に Assort の 584 セル、ジェネレーターの 184 セル、行の変調 190 セル、ラック変調の 408 セル、グループの 134 セル、行の拡張 570 セルと FX の拡張 864 セル、発振器の接続 84 セル、使用中の Oat・Ice 素材を保存する。

各項目の 1 本目は従来の位置に置く。2〜4 本目は ID 順、項目順に変調元と符号付き深さを 3 組ずつ並べる。単体 Assort は従来の 992 セルの後に FX の拡張を保存する。削除時は後続を前に詰める。各深さの寄与を合計してから値域を制限する。旧版での読み込みは保証しない。
[panel.jsfx-inc](panel.jsfx-inc) の ui_pager は一覧の実件数と 1 ページの行数からページ数を決める。
ページ番号は内部で 0 始まり、画面では 1 始まり。Charlotte は 5 行、Patisserie は 6 行ずつ表示する。
ページ切替時は先頭行を選択し、並べ替え時は ui_page_for で移動先の行を追う。

[pool.jsfx-inc](pool.jsfx-inc) は固定長の設定レコードを 1 始まりの ID で参照する。
先頭セルが 0 の枠を追加時に指定範囲内で探し、空きがなければ 0 を返す。
Charlotte は専用枠を優先し、Assort は全レーンで空き枠を共有する。
両者は削除時に末尾の世代番号を残し、初期化時に増やして同種の再追加でも DSP 状態を更新する。
Patisserie は全セルを設定用に使い、変更回数を別配列で持つ。
追加時は pf_order_tail で一覧の空きを確認し、設定を初期化した後に ID を書き込む。

[order.jsfx-inc](order.jsfx-inc) は正の ID を先頭から詰め、空きを 0 とする。
位置は 0 始まり。追加、隣との交換、削除、別レーンへの移動は成功時に対象 ID を返し、
失敗時は配列を変えず 0 を返す。移動先が満杯でも元の ID は残る。
Charlotte と Assort はこの順に音を処理し、Patisserie は表示順にだけ使う。
設定と配線は各製品が ID に紐付けて管理し、削除が成功したときに片付ける。

[group-output.jsfx-inc](group-output.jsfx-inc) は行 ID → グループ ID の対応表 22 セルと 16 組の ADSR、Gain、Pan、出力先（0 To FX、1 Direct、2 Mod only）を持つ。A の ADSR は slider17〜20 が優先。ブロックごとに同じグループの連続行をまとめ、各グループに独立したステレオ信号を作る。各声の MIDI ゲートと Yeast の状態を分離し、各声 × 16 組に 3 セルずつ使う。離鍵後のボイス選択には有効な出力の最大エンベロープ値を使う。

stack.jsfx-inc は先頭 16 セルに処理順、その後に 21 枠 × 8 セルの設定を持つ。
ID 1〜4 は Osc A、Osc B、Flour（Noise）、Sift。5 は未使用、6〜21 は自由枠。ID 3 以降は共通の変調領域を持ち、最初の Flour の Tone と Sift の Mix にも使う。
ブロック先頭で順序を読み取り、位相とフィルター履歴を ID とボイスごとに分離する。

[行定義](recipe-stack-rows.jsfx-inc) を [Recipe](recipe-stack.jsfx-inc) が読み込み時に展開する。ノブの初期値は stack_field から取得し、波形やモードなどの追加設定だけ stack_init で補う。

- stack_prepare_pass は変調を加えた作業用の行 q を係数へ変換する。Osc A/B の波形・声数・Spread と固定 Sift のモードはスライダーから読む。自由枠の変調元 ID は 1〜8 が Macro、9〜14 が Global、18〜22 が Synth、23〜28 が Rack。Macro のみならブロックごと、Global はサンプルごと、Synth / Rack を含む行は声ごとに変換前の値から再計算する。
- stack_voice_pass はボイスごとの状態 b を使って left と right に加算するか、そこまでの出力を加工する。共通の実行ループが発音開始時に状態をクリアし、fresh を渡す。

Assort のオフセット 2 は Charlotte の表示ページ。変調とエフェクトの作業領域は保存しない。
assort-panel.jsfx-inc の candy_editor に単体版は slider4、Charlotte は slider41 を先頭マクロとして渡す。

| オフセット | 内容 |
| --- | --- |
| 0〜159 | 先頭 30 は未使用。演奏情報と Amp A の 5 行、Macro 8 行に各 10 個の深さ |
| 160〜219 | C〜H 各 10 個の深さ |
| 220〜359 | 先頭 30 は未使用。SOURCES と RACK の深さ制御 |
| 360〜367 | 先頭 2 は未使用。C〜H の波形 |
| 368〜373 | C〜H の速度。0 は空き枠、−1 は ADSR |
| 374〜379 | C〜H のテンポ同期フラグ |
| 380〜403 | C〜H 各 4 セル。Env は ADSR、LFO / Draw は入力元（0 で解除、1〜6 で C〜H）、深さ、Restart、未使用 |
| 404〜811 | 68 個 × 6 枠。種類、入力 A、入力 B、演算番号または長さ、64 点 |

位相や発音中のボイスは保存しない。デモは `python3 tests/charlotte.py --demo` で生成する。
REAPER で別の場所に同名で保存したコピーは `python3 tests/charlotte.py --check-rack <コピーのパス>` で照合できる。

[curve.jsfx-inc](curve.jsfx-inc) で Icing と追加 LFO の速度、位相、波形の読み出しを共有する。Charlotte の RACK LFO / Draw は 68 セルの先頭に種類（0 / 3）、位相角、フラグ（1 は Note、2 は Uni）、描画長（未作成なら 0、作成後は 64）を置く。残りは符号付きの描画点。Free は全声共通、Note は 6 枠 × 8 声に発音番号、位相、前回のゲートを保持する。実行状態は保存しない。

[rack.jsfx-inc](rack.jsfx-inc) はブロックごとに入力元から順に Free と Note の実行順を決める。各サンプルで Free を一度、各声で Env → Note → Math / 入力付き Hold の順に処理する。LFO / Draw は現在の位相を読んでから進める。接続時と復元時は同じ判定で循環と声別信号の Free への流入を防ぐ。

Step のクロックとパターンを全ボイスで共有する。各ボイスの ADSR を更新してから Hold と Math を
C〜H の順に処理する。入力はその枠より前の ID に制限する。Hold の Noise は全ボイス共通、
入力信号の保持はボイス別で、発音番号が変わると直ちに取り直す。

[GEN の接続](oscillator-links.jsfx-inc) は行 ID ごとに送り側 ID、方式、量、Mod only の 4 セル。ブロックごとに依存順を決め、声ごとに一度だけ発振する。変調先はモノ信号か折り返し時刻を参照し、グループは従来の行順でステレオ加算する。未接続なら行処理内で直接発振する。

共通関数 pf_generator_tick は位相 1 セル、波形、1 サンプルの位相増分、方式、入力値を受け取る。

### Charlotte の GUI テスト

リポジトリのルートで `python3 tests/charlotte_gui.py` を実行し、最後に表示された一時 RPP を
REAPER の新しいタブで開く。REAPER の Effects/petit-fours に導入しておく。
画面下の QA の分子と分母が一致し と Fail 欄が空であることを確認する。失敗時は番号をターミナルの一覧と照合する。
最後に Cinnamon の Position に Env D、Tune に Draw C、右下の GLOBAL + FX に LFO A が表示される。
テスト用 JSFX が入力座標とボタン状態、メニューの返り値を再現する。
OS のポインター座標や実際のポップアップは別途、通常版で確認する。
検証タブを閉じてから `python3 tests/charlotte_gui.py --clean` でテスト用 JSFX を取り除く。

## 単体 JSFX の生成

全 80 製品のソースはこのディレクトリにある。REAPER が読み込み時に EEL2 の `<? ... ?>` を展開する。編集後は FX を再読み込みする。外部のビルド手順はない。

1. [Sift](sift.jsfx) のように desc、ピン、import、各処理セクションを JSFX に書く。[共通関数](recipe.jsfx-inc) の include は独立したブロックに置き、次のブロックから関数を使う。
2. `control(番号,名前,初期値,下限,上限,刻み,選択肢)` がスライダーを出力する。表示連動にはヘッダーで `options:gmem=PetitFoursTheme` を指定する。単体専用なら JSFX に直接書ける。共通ラックで使う場合は [recipe-sift.jsfx-inc](recipe-sift.jsfx-inc) のように切り出す。
3. `initial(項目数)` は先頭から指定数の初期値で Init を作る。`knob(番号,x,y,表示名,書式,カーブ)` は同じ値域とリセット値を使う。特殊な操作やプリセットは各製品の EEL2 で記述する。

## Recipe への登録

[対応表](Recipe.md) に掲載する前に、単体版で音と操作を確認する。共通の演算は import で読み込む。ホストごとの接続方法は以下に定義する。

### 共通ノブのサイズと変調表示

[panel](panel.jsfx-inc) の標準ノブは外径約 55、操作範囲 86 × 104。中型は外径約 37、操作範囲 80 × 80。どちらもラベルと値を含めてドラッグでき、等倍換算で全幅 150 px、Shift で 1500 px。標準は `knob(...)`、中型は Recipe の `sized_knob(...,1)` を使う。保存セルを扱う場合は `ui_knob_sized(...,size)`、割り当て時の判定には同じ中心とサイズを渡す `ui_knob_hit(x,y,size)` を使う。

Charlotte の Oat、Cinnamon、Cacao、Almond、Ice は `generator` の直後に `stack_compact()` を指定する。追加行の変調幅と現在位置は `stack_field` の幅、上下限、カーブから求める。橙の弧は Macro では片極、GLOBAL では両極を想定した最大範囲。点は現在の入力による位置。AMP と MOD、RACK の ADSR は `ui_adsr` で概形を示す。時間は平方根で圧縮し、Sustain に表示幅の 30% を割り当てる。

### 発振器とエフェクトのノブを共有する

[recipe-voice.jsfx-inc](recipe-voice.jsfx-inc) の voice_field に表示名、書式、初期値、下限、上限、刻み、カーブを登録する。レコードはプリプロセッサ内だけで使う。各製品が保存番号と配置を決める。

- 単体版は voice_slider にスライダー番号、定義、ホスト表示名、オートメーションのオプション、初期値を渡す。通常は定義の [2] を使う。voice_knob は GUI 用のカーブを参照する。Sift の Cutoff はホストでは線形、ノブとラックでは対数。Sift、Coulis、Palmier のラックも同じ定義から初期位置を求める。
- Charlotte は stack_field に種類、スロット、保存セル、横位置、変調幅、定義、初期値を渡す。stack_defaults が挿入時の値、stack_fields がノブ列を生成する。stack_hide はモードによってノブと変調ボタンを一緒に隠し、割り当ては保持する。変調幅が 0 の Cinnamon の Pan と Palmier の Tone は手動専用。
- Patisserie は voice_dial で保存セルに結び付ける。既存の dial と同じ経路でマクロや保存値の検査にも反映される。Sugar と Cinnamon の Rate は 5 Hz、単体 Sugar は 1 Hz。Sift の Resonance は単体版と Patisserie で 15%、Charlotte で 18%。
- Puff と Churro の単体出力は dB。両者の layer_controls はスライダー 3〜7 の値域と初期値から ADSR と出力ノブを生成する。シンセ内の発振器は % で、Flour は 20%、Cinnamon は Charlotte で 50%、Patisserie で 75%。

### 発音部の追加と状態管理

- [Patisserie](recipe-pastry.jsfx-inc) の定義から端子とパラメータの検索関数を展開する。詳しくは下の Patisserie 節を参照。
- [Charlotte の行定義](recipe-stack-rows.jsfx-inc) の generator には保存 ID、表示名、状態セル数、入力の要否、見出し、描画関数名の一部を指定する。標準ノブだけなら plain を使う。波形やモードボタンなどは [行ごとの描画関数](charlotte-lane-panel.jsfx-inc) に置く。関数が 0 を返すと Recipe がノブと変調ボタンを描く。Cinnamon の拡大中は 1 を返し、背面の操作も止める。最大幅と声数から行の領域を確保する。

### 変調元の割り当て

[links.jsfx-inc](links.jsfx-inc) は変調元と深さの組を扱う。接続の更新、値の検査、指定した変調元の件数集計、削除した変調元の一括解除を行う。組の間隔は追加ジェネレータと Patisserie が 2 セル、ラックが 3 セル。ラックでは隣のパラメータ値を残す。

Assort は Factory presets 横の Macro targets、Charlotte は MACROS タブの Macro N targets から M1〜M8 を選ぶ。FX はレーン順に並び、行を選ぶと C/D の切り替えや More の選択も行う。Ratio の入力は Source と表示し、演算後の接続は件数に含めない。Charlotte では Synth、追加ジェネレータ、RACK の入力、Via も表示する。Via の数字はマクロが制御する変調経路の深さ。

Patisserie の Assign 右の数字を押すと、そのマクロの接続先をオブジェクトの表示順で 8 件ずつ確認できる。行を押すと対象のページに移り、Depth と Unlink が開く。深さ 0% も接続として数える。名前は Recipe から、深さは現在のパッチから読み取る。一覧専用の保存データはない。

[link-panel.jsfx-inc](link-panel.jsfx-inc) の ui_link_assign は変調元と深さの 2 セルを更新する。キャンセル（−1）は何も変更せず、解除（0）は両方を消す。新規接続時だけ初期の深さを使い、変調元の差し替えでは 0 や負の深さも保つ。Charlotte の追加行で Assign を使った場合は、同じマクロを再指定すると解除する。

Charlotte の追加行と Assort の FX は candy_link で変調元メニューと深さのドラッグを表示する。初期の深さは追加行で +25%、FX では現在値が中央を超えると −40%、それ以外で +40%。どちらも内部値は −1〜1。Patisserie は −100〜100 で保存し、Assign と Unlink から同じ更新処理を呼ぶ。

### Charlotte の変調先

[recipe-targets.jsfx-inc](recipe-targets.jsfx-inc) が保存列、表示名、スライダー番号と対応する行 ID・スロットを定義する。列順は保存形式の一部。先頭行も追加行も [recipe-stack-rows.jsfx-inc](recipe-stack-rows.jsfx-inc) の stack_field でパラメータ位置、ノブ位置と変調範囲を指定する。ID 3 以降は最大 5 項目にそれぞれ 4 組の変調元と深さを持つ。1〜8 はマクロ、9〜14 は GLOBAL。ブロックごとに元の値と接続を読み、GLOBAL を使う行だけをサンプルごとに全ボイス共通で再計算する。

Assort と Charlotte はブロックごとに pf_box_plan で使用中の変調器を ID 順に並べ、削除した出力と位相を消す。pf_box_mod_tick は毎サンプル 1 回、空のラックでも動く。Charlotte は発音前に追加行と MOD MATRIX へ値を渡す。両ホストとも pf_box_render で FX と原音を混ぜる。MOD MATRIX の 9〜14 は GLOBAL を参照し、別の配列を使う SOURCES の Via や RACK のマクロ番号には影響しない。FX も並列接続もないときはレーンと遅延補正を省き、入力ゲインと Mix は維持する。

[alignment.jsfx-inc](alignment.jsfx-inc) はステレオ信号を整数サンプルだけ遅らせる。呼び出し側が左右のリング、書き込み位置、有効長を渡す。遅延 0 で有効長をクリアする。Assort と Charlotte は pf_box_mix で遅延補正した原音と FX 音を混ぜる。Charlotte の Direct は別のリングで同じ遅延を与え、FX Mix の後、pf_soft の前に一度だけ加える。

### 単体版と対応表の検査

単体 JSFX を追加したら [Recipe](Recipe.md) に製品名・役割・対応するホストの保存 ID や端子を記入し、[名前の一覧](Names.md) に加える。共通ラックの保存 ID は [recipe-rack.jsfx-inc](recipe-rack.jsfx-inc) の登録順に合わせる。

`python3 tests/products.py` は単体版の名前、スライダー、プリセットを検査する。`python3 tests/package.py` は Git 管理下の JSFX と両表を照合し、共通ラックの保存 ID、依存ファイル、デモの参照先も確認する。これらは開発用で、配布や実行には不要。

## Assort 共通ラック

1. [一覧](recipe-rack.jsfx-inc) に製品の include を保存 ID 順に追加する。unit は ID、名前、分類、初期化セル数、遅延、外部キー、IR を指定する。
2. field はラックの枠（0〜5）を単体のスライダーに結びつける。modes と option は選択肢を定義する。
3. rack_pass が 0 の単体ではスライダー、1 の [カタログ](rack-catalog.jsfx-inc) では表示用の情報、2 の [ラック](assort.jsfx-inc) では処理分岐を展開する。入力は x・y、出力は u・v。内部で Mix 済みなら w を 1 にする。登録処理はサンプルごとに走らない。
4. 交換時にスロット固有の状態を最大 512 セル初期化する。24 段直列の遅延は合計 400 サンプル未満に収める。

[assort-layout.jsfx-inc](assort-layout.jsfx-inc) は共通ラック v4 の配置とレーン検査を担当する。FX の ID は 1 始まり、レーンと変調枠は 0 始まり。保存時と復元時は pf_box_file_main と pf_box_file_mods をこの順に呼ぶ。Charlotte は両者の間にジェネレーターと割り当てを挟む。レーン内の欠番、ID の範囲・重複、FX レコードとの対応、種類を確認し、異常なら Assort は初期プリセット、Charlotte は空ラックに戻す。

[assort-mod.jsfx-inc](assort-mod.jsfx-inc) が両ホストの変調を処理する。v4 の先頭 344 セルは基本設定、レーン、変調ヘッダー、並列ウェイト。320 から各枠に種類、速度、LFO 波形を持つ。584 からの 6 × 68 セルは pattern.jsfx-inc の共通形式。Global LFO はそのうち各枠の +1 に位相角、+2 に拍同期（1）と Uni（2）のフラグを持つ。Ratio は入力 A、B と演算番号を使う。入力 0 はゼロ、1〜8 はマクロ、9〜14 は先行する A〜F。削除時に参照を解除し、読み込み時に入力順とパターンを検査する。
344 からの 24 × 10 セルは各 FX のモードと、追加 3 項目の値・変調元・深さ。
`python3 tests/assort_gui.py` が出力する RPP を別タブで開き、QA 244/244 と空の Fail 欄を確認する。
タブを保存せずに閉じ、`python3 tests/assort_gui.py --clean` で検証用ファイルを片付ける。

各 FX の ID に 320512 セルのアドレス範囲を割り当てる。先頭 512 は小さな状態、残りを
Ripple、Popcorn または Mousse のバッファに使う。交換時は書き込み済みサンプル数をリセットし、
古い音が混ざらないようにする。Mousse の各ラインは最大 32000 サンプル。
ブロックの先頭で有効な Caramel と Brioche の総数からレーンごとの遅延を求める。並列部分では最長レーンとの差を
補い、直列部分の合計を原音と REAPER の PDC に適用する。全 24 段を直列にした場合は 384 サンプル。

外部キーは 3/4 の左右ピークを合成し、状態領域の 4512〜4911 に 400 サンプル保存する。
Chantilly 用に 4912〜5311 に左右平均の波形も保存する。Press と Chantilly は手前の Caramel と Brioche の累積遅延だけ過去のキーを参照する。並列合流後は最長経路に合わせる。

### Ganache のメモリと検証

[impulse](impulse.jsfx-inc) の先頭 512 タップは直接計算。512〜4095 は幅 512、それ以降は幅 4096。各段は幅と同じ位置から始まり、直前の入力ブロックを変換した時点で次の出力が揃う。古い入力との積は 128 ビン単位で分散する。DC と Nyquist は独立に積算。FFT は 65536 セル境界をまたがない。最大長で後段は 95 区間、古い 94 区間の積は 94 × 32 = 3008 サンプルで終わる。

Cab は最大 512 タップを枠内に生成し、直接計算だけで処理する。File は先頭 10 × 2²⁰ セルのラック・クリップ・波形領域の後ろに置く。以下は 2²⁰ セル単位の相対位置。maxmem は単体 16、ラック 62 単位で、全領域の事前確保はしない。

| 位置 | 用途 |
| --- | --- |
| 0、1 | File の正規化済み PCM、保存用の正規化前インターリーブ PCM |
| 2、3 | File の左右係数。左側を再構築前の取り込み・レート変換にも使う |
| 4 + 2 × ID | 各枠の左右入力履歴。最大 16384 + 95 × 16384 = 1572864 セル |

File の読み込みは @block で行う。履歴は保存せずモデル変更と再読込でリセットする。[測定条件と結果](../GUI-CHECKS.md) を参照。

### サンプルを発振源にする

[sampler](sampler.jsfx-inc) は Tart と Tiramisu 共通の最小ジェネレータ。math、media、sampler の順に読み込む。各声に一度だけ `pf_reader_width()` セルを確保する。PCM はヘッダを除いた先頭アドレスで、ステレオは LR 交互。再生中は呼び出し側が素材を保持する。

```eel
// Trigger
pf_sampler_start(v,pcm,frames,channels,source_rate/srate);
pf_sampler_loop(v,0);
// Each sample
voice.pf_sampler_tick(v,1);
spl0=voice.left;
spl1=voice.right;
```

開始時はループなし。フェード長は元音声のフレーム数で指定する。負で解除、0 で単純反復、正で末尾と先頭を重ねる。tick の第2引数は速度倍率。MIDI、音量、エンベロープはホストが担当する。

[sample-bank](sample-bank.jsfx-inc) は Patisserie と Charlotte の各 Oat に安定した ID で素材を割り当てる。ID の参照先 0 は内蔵 Cup。8,388,608 セル以降に Cup、ステレオ 4 素材、取り込み用 1 素材を置く。@gfx でレート・チャンネル・PCM を比較し、@block で参照を更新する。共有中の素材は上書きしない。使用中の素材があればパッチ末尾にタグ -1801、参照表、参照中の素材の長さ・レート・チャンネル・PCM を保存する。

各声の 12 セルは Reader 8 セル、素材アドレス、世代、Scrub の直流除去用 2 セル。pf_clip_tick の戻り値はモノ、left と right はステレオ。Patisserie は立ち上がり検出と打鍵 ID にもう 2 セル、Charlotte は打鍵 ID に 1 セル使う。

### 鍵域で素材を共有する

[zones](zones.jsfx-inc) はホスト内で音声を共有する。math、media、sampler、pool、zones の順に読み込む。次は読み込み済みの tape を MIDI 59 と 60 の間で分ける例。tape は正のアドレスにフレーム数、元のレート、モノラル PCM の順に置く。領域は pf_midi_init の後に一度だけ確保する。

```eel
bank=pf_reserve(pf_source_width());
rows=pf_reserve(2*pf_zone_width());
reader=pf_reserve(pf_reader_width());
pf_source_bind(bank,1,1,tape);
pf_zone_set(rows,1,0,59,1,127,48,0,128);
pf_zone_set(rows+pf_zone_width(),1,60,127,1,127,60,128,0);
```

- 素材は ID ごとに 3 セル。アドレス、世代、チャンネル数を持つ。ステレオは `pf_source_audio(bank,1,1,tape,2)` で登録する。差し替え時は同じ ID に再登録する。取り外す場合はアドレスを 0 にする。音声スレッドで変更し、同じ領域を上書きするときも世代を更新する。
- 鍵域は 8 セル。素材 ID、最低音、最高音、最小・最大ベロシティ、基準音、開始位置、終了位置。鍵盤とベロシティは両端を含む。フレームは 0 始まりで終了位置を含まない。終了位置 0 は素材末尾。保存対象はこの設定と素材ごとのデータで、実行時アドレスは保存しない。
- 打鍵時に `pf_zone_next(rows,2,0,note,velocity)` で一致する行番号を得る。0 は該当なし。重ねる場合は第 3 引数に直前の行番号を渡す。各行に対し `pf_zone_start(reader,bank,1,pf_pool_row(rows,pf_zone_width(),i),note)` で再生を開始する。
- 再生中の各声・各レイヤーに独立した 8 セルを割り当てる。毎サンプル `voice.pf_zone_tick(reader,1)` で voice.left と voice.right を読み、音量とエンベロープは呼び出し側で適用する。reader[0] が 0 になったら終了。鍵域編集は次の打鍵に反映し、素材の世代が変わると古い声は止まる。

`pf_zone_fade(value,lo,hi,rise,fall)` は鍵番号または強さに対する振幅係数を返す。範囲内でだけ呼ぶ。重なり幅を両側で揃えると、各段の中心で正弦と余弦の二乗和が 1 になる。鍵と強さを併用するときは係数を掛け合わせる。

### 素材の取り込み

[media](media.jsfx-inc) はファイルを閉じるまでを担当する。`clip.pf_media_load(fd,dst,raw,limit,target,1)` は元のチャンネル数を clip.channels に保持する。pf_media_read はモノに変換する。作業領域は上限の 2 倍。target が 0 の場合は元のレートを返し、IR ではホストのレートを要求する。読み切れないときは長さ 0 を返す。録音用バッファへの反映はブロックの先頭で行う。ドロップ時は画面側で先にデコードし、リンクの復元は画面を開かずに最初のブロックで行う。

[capture](capture.jsfx-inc) の保存列はフレーム数、レート、モノラル PCM の順。先頭が −1 の場合だけ file_string でパスを保存する。復元時にはデータを読み切るまで長さを公開しない。欠損時もパスを保持する。

### ステレオ計測の検証

Loupe は 4096 点の Hann 窓を 1024 サンプルずつ移動する。左右を複素入力にまとめ、正負の周波数のパワーを合わせて逆相でも測れるようにする。

Scale の K 特性と 4 倍補間は [ITU-R BS.1770-5](https://www.itu.int/rec/R-REC-BS.1770/en) の Annex 1、2 を参照。積算は −70 LUFS と相対 −10 LU のゲートを使い、再集計用のエネルギーを 0.1 LU 刻みでまとめる。

48 kHz で `python3 tests/meter_gui.py` の一時 RPP を別タブで開き、72 フレーム以降に 14 of 14 と空の Failed 欄を確認する。逆相正弦波、997 Hz の基準音、無音、サンプル間ピーク、DC、ハム、微小信号、Range 0 の初期出力を検査する。閉じて `python3 tests/meter_gui.py --clean` を実行する。

### ラックの安定性検査

`python3 tests/rack_stress.py` が表示する一時 RPP を別タブで開く。600 / 600、Failed 0 を確認し、閉じて同じコマンドに `--clean` を付ける。単体とラックの比較には別途 fx_parity.py を使う。

- 50 種 × 3 レート × 4 条件。検査用のコード内だけで srate を 44100、48000、96000 に切り替える。ホストのレート変更やデバイス再初期化は対象外。
- 各 4096 サンプルで無音、全ノブ下限、全ノブ上限、マクロ急変を試す。無音時の残留、絶対値 1000 以上や非数、隣接スロットの先頭への書き込みを検出する。長い残響や複数枠の組み合わせは別途検証する。
- 最大所要時間は初回の DSP 初期化と検査コードを含む。描画スレッドでの目安で、再生時の CPU 使用率とは異なる。

## モジュールは単体版から作る

1. 新しいモジュールは共通 DSP と単体 JSFX を先に作る。入出力、FACTORY、両テーマを整え、[対応表を更新して検査する](#単体版と対応表の検査)。
2. 単体で REAPER に読み込み、変調元は後段 FX で受信値を測る。音声を加工しない部品は入出力をそのまま通す。
3. 動作を確認してから Patisserie、Charlotte、Assort などに組み込む。共通のノブや選択肢は単体の slider 宣言から取得し、DSP と描画を共有する。Patisserie の追加メニューに登録する部品は、同名の単体版がないと生成検査に通らない。

単体の Tapioca・Poppy・Cutter は `python3 tests/keys_gui.py` で作る一時プロジェクトを再生し、末尾の計測用 FX で PASS を確認する。タブを閉じたら `python3 tests/keys_gui.py --clean` を実行する。RPP の PARAMBASE は接続先の実単位で指定する。Churro の Tune は下限が −24 なので、全域を使うには −24 を指定する。

## Patisserie

[部品定義](recipe-pastry.jsfx-inc) の node に保存 ID、名前、役割、声ごとの状態セル数、追加可否を書く。inlet と outlet の端子番号は 1 から始まり、信号種別は Audio 1、CV 2、Gate 4 のビット和で表す。dial と choice の番号は保存レコード内の位置。node に続く adapter で発音処理と描画関数を指定する。たとえば Sugar と Cinnamon はどちらも `adapter(engine_oscillator,"osc")` を使い、Sesame、Icing と Poppy は同じ engine_cycle で異なる画面を持てる。

[実行と描画の対応](recipe-pastry-map.jsfx-inc) は読み込み時に展開する。[ボイス](patisserie-voice.jsfx-inc) の handles が実行対象を決め、描画時には [各部品の画面](patisserie-views.jsfx-inc) の関数を呼ぶ。固定端子は engine_fixed を使う。

[部品の登録](recipe-pastry.jsfx-inc) で adapter の後に係数処理を宣言する。各段階の中では宣言順に実行する。係数 c[0]〜c[7] は部品ごとに使え、c[8] は表示用、c[9] は編集世代用に予約している。

- `prepare` は [ブロックごとの準備](patisserie-plan.jsfx-inc) でマクロ適用後の行 s を読む。Sift はここで共振量を減衰係数に換算する。
- `smooth(4,"s[4]*0.01",fade_from_zero)` はリセット時にゼロから音量を上げる。Cutoff などは `start_at_target` で目標値から始める。以降はどちらも毎サンプル、同じ式で求めた目標値に追従する。
- `per_sample` は平滑化後の値を使う処理などに使う。サンプル処理は編集用 model を参照せず、全ボイスの前に一度だけ走る。共有クロックは無音時も進む。

共通 FX ラックでは `hidden_in(フィールド番号,モード番号)` で特定のモードだけ使わない項目を登録できる。編集画面では隠れ、マクロ一覧には inactive と表示される。モードの切り替えで割り当ては消えない。

[patisserie-catalog.jsfx-inc](patisserie-catalog.jsfx-inc) の `pastry_slots` が収容数 N を決める。Bowl、MIDI、Plate は順に N+1、N+2、N+3。出力ごとの間隔は N+4。各領域の位置は初期化前にも計算できる。オブジェクト一覧は 6 件、Bowl は音声出力のある部品を 12 件ずつ表示する。

通常版は N=12。保存形式は収容数に依存しない。別容量を試すには `python3 tests/patisserie_gui.py --wide` で独立した 64 枠の検証用 FX と RPP を作る。テスト後は同じコマンドに `--clean` を追加して FX を片付ける。

[patisserie-patch.jsfx-inc](patisserie-patch.jsfx-inc) がオブジェクトの追加・削除、接続候補とメモリ上の配置を管理する。通常版の ID 1〜12 は共通枠、13 は Bowl、14 は MIDI Keyboard、15 は Plate。0 は未接続。表示順と実行順は別に管理する。送信元は ID + 16 × (出力番号 − 1) で表す。MIDI の Gate は 14、Pitch は 30、Velocity は 46。接続の可否は端子ごとに判定し、循環は部品 ID で検査する。

[recipe-tables.jsfx-inc](recipe-tables.jsfx-inc) の table_entry が Churro、Charlotte、Patisserie の名前、選択範囲、必要なメモリ量、保存 ID の検査を決める。既存の ID を維持して末尾に追加し、波形そのものは wavetable.jsfx-inc の pf_partial などに実装する。

Flour は pf_noise_tick のフィルター状態 2 セル、Cinnamon は pf_table_tick の位相 1 セルをボイスと ID ごとに持つ。波形テーブルはインスタンス内で共有する。変調には Level 適用前の値を使う。

Sift は単体版、Charlotte と同じ pf_sift_tick を呼ぶ。ボイスと ID ごとに 2 セルの積分器を持つ。発振器から Sift を通って Bowl や Plate に直結する経路には出力時に MIDI ゲートを掛ける。Salt の前後では Salt 側が余韻を管理する。

Ratio はセル 5 に pf_math の演算番号、6 と 7 に符号付きの入力倍率（%）を保存する。変調にはボイスごとの符号付き出力を使う。Salt の Control に届く経路では発振器成分だけに MIDI ゲートを掛けてから演算し、Yeast の余韻を残す。

単体版、Charlotte、Patisserie は pattern.jsfx-inc の読み出しと pattern-panel.jsfx-inc の描画・編集を共有する。レコードは種類（2 または 3）、予約 2 セル、長さ、符号付き 64 点。単体版は pattern-source.jsfx-inc で保存とプリセットを扱い、Out を 0〜100% に変換する。Patisserie の Song は全ボイス共通で 1 サンプルにつき 1 回だけ進み、Note は発音 ID ごとにリセットする。Charlotte の Step は 1 ステップ単位で速度を指定する。

slider3 は MIDI（0）と Auto（1）を切り替える。Auto は試聴と排他的に同じ DSP 状態行を使い、MIDI の 3 出力をゼロにする。再生または手動 Run で始まり、停止時は出力を短くフェードする。Yeast は CV の正負を毎サンプル判定する。MIDI モードでは鍵盤を離すと CV が正でもリリースに入り、余韻中に再起動しない。

[pitch.jsfx-inc](pitch.jsfx-inc) は MIDI ノート番号と正規化 CV の変換、音階の判定、Tapioca の量子化を共有する。Tapioca（種類 14）のセル 5〜8 は音階、ルート、中心音、幅。中心音 + CV × 幅から範囲内の最寄りの音を選び、同距離なら上を取る。音階かルートが変わったら各声のキャッシュをクリアする。[Pitch](Recipe.md#patisserie-の端子と信号) 接続時は入力を MIDI ノート番号に戻す。発振器は pf_note_step で位相増分を求め、Oat は C4 との差を再生速度に反映する。音名と音階の表示は pitch-panel、パルスと符号付きメーターは pulse-panel を共有する。

[trigger.jsfx-inc](trigger.jsfx-inc) にパルス判定、比較、立ち上がり検出、値の保持をまとめた。Poppy（種類 15）は Sesame と Icing の Note / Song 位相処理を使い、パターン用の保存領域は使わない。Cutter（16）は Signal 未接続時に 0 を出す。Sprinkle（17）は各声の 3 セルに前のゲート、保持値、発音 ID を持つ。入力の配線とモードの変更時には状態をクリアする。pf_sample_hold は単体版、Charlotte、Patisserie で共有し、各ホストが更新のタイミングを決める。単体版はブロック単位で 0〜100% を出力する。

### パッチの保存形式 v4

v4 は Sugar と Cinnamon の第 3 入力に FM を追加。v2・v3 の第 1 入力は旧 Absolute なら Pitch に残し、それ以外なら FM に移す。旧 Absolute は配線を外したときや未接続のまま読み込んだときに Note で鳴る。Oat の旧 Speed は同じ端子のまま FM に改名した。

[patisserie-file.jsfx-inc](patisserie-file.jsfx-inc) が @serialize で使用中の部品だけを読み書きする。先頭は版番号、部品数、一覧順の格納 ID、Plate の入力元。格納 ID は表示名を維持するために使い、収まらない ID があれば一覧順に 1 から振り直す。入力元は「一覧の位置と出力番号」の組で、位置 0 は未接続、−1 は Bowl、−2 は MIDI。出力番号は 1 から始まる。空き枠、実行順、ボイス状態は保存しない。

各部品を一覧順に書く。種類、Bowl 送信、Level、設定 7 値、Recipe にある入力端子ごとの配線が続く。Sesame と Icing は 68 セルのパターン、Cinnamon はテーブル番号を追加する。最後にセル 4〜11 の割り当てを 8 ビットで示し、割り当てたノブだけマクロ番号と符号付きの深さを記録する。全レコードの後に終端値 −2 を置く。

部品数が上限を超える場合と未対応の版では発音と編集を止める。8192 セル以内なら元のデータを保持したまま再保存できる。Factory を選ぶと置き換わる。破損や退避領域を超える場合は上書きせずに閉じる。未対応の版は変換しない。

容量間の検証は `python3 tests/patisserie_file.py` で作った一時 RPP を REAPER で開き、保存して閉じる。`python3 tests/patisserie_file.py --check <保存したRPP>` で各 JS_SER を照合し、`python3 tests/patisserie_file.py --clean` で検証用 FX を片付ける。

Recipe の dial がマクロの対象。pastry_apply はブロックごとにオーディオ用のコピーへ変化量を加え、表示用にも同じ計算を行う。深さはノブの可動範囲に対する割合で、対数ノブは比率で変化する。上下限と刻みは dial の定義に従う。choice や入力端子は割り当てられない。部品を消すと該当 ID の割り当ても消える。

リポジトリ直下で `python3 tests/patisserie_gui.py` を実行し、表示された一時 RPP を REAPER で開く。GUI の入力とメニュー選択を模擬して DSP を検査する。正常なら QA の合格数と総数が一致する。タブを閉じて `python3 tests/patisserie_gui.py --clean` でテスト用 JSFX を削除する。`python3 tests/patisserie.py --demo` は Patisserie のパッチを更新し、Marbling、Clockwork、TapiocaDrift、SugarPulse を生成する。

### 配線表と実行順

[patch.jsfx-inc](patch.jsfx-inc) は各ノードの出力と入力端子を管理する。ID は 1 から始まり、入力の接続元が 0 なら未接続。出力は複数の入力に分岐できる。各入力は接続元を 1 つだけ持ち、合流には別々の入力を使う。

| 信号 | ビット | 出力の例 | 受け取る端子の例 |
| --- | --- | --- | --- |
| Audio | 1 | 発振器、Bowl、VCA | Bowl、VCA の音声入力、Plate |
| CV | 2 | 発振器、ADSR | 発振器の音程、VCA の制御入力 |
| Gate | 4 | MIDI Gate | ADSR、VCA の制御入力 |

発振器は 3、VCA の制御入力は 6 のように複数の種別を許せる。出力端子ごとに値を持つ。接続時は種別の共通部分を調べ、自己接続、入力の重複、範囲外の ID を拒否する。
全接続を登録してから `pf_patch_compile` で上流からの最長距離を求める。ノード数と同じ回数だけ走査しても距離が伸びる場合は循環なので採用しない。接続に失敗した場合も呼び出し側で候補全体を無効にする。

端子の予約数は N ×（最大入力数 + 1）+ Plate の 1。現状は 12 × (5 + 1) + 1 = 73。候補の検査用と音声処理用に別々の表を持つ。ブロック先頭で接続と種類の変更を検出し、依存順に実行リストを作り直す。同順位は ID 順。ノブの調整や並べ替えでは再構築しない。無効な配線では音声を止める。

8 声と試聴用 1 声に各 12 × 14 セルを確保する。Sugar は位相、Yeast は段階・値・トリガー ID を持つ。追加・削除時に対象 ID の状態を初期化する。各経路の信号をそのまま使い、Plate に到達する Yeast の Release 後に声全体をフェードする。[発音方式の設計](../Design/Patisserie.md) を参照。

### Biscuit の音色

MIDI、Pattern、パッド試聴は同じ打音処理を通す。発音時にキットと調整値を確定し、減衰は読み出し位置、ハットの明るさは低域との差分で調整する。スネアだけは同じパッドの空き領域に胴鳴り成分も置く。
