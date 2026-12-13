# Petit Fours の部品を使う

単体の JSFX を移すときはヘッダーにある import のファイルも同じディレクトリに置く。
他の音源を作る場合も同じ順序で必要な部品を読み込める。各ファイルは関数を定義し、音声処理の呼び出しは親が行う。

| 部品 | 役割と条件 |
| --- | --- |
| math | dB から振幅、平滑化係数、1 極ローパスの係数 |
| osc / filter | 発振器、ノイズ、状態変数フィルター。スタックに連続 3 スロット、フィルターにチャンネルごと 2 スロット |
| env / lfo | ADSR と周期変調。各ボイスのエンベロープと共通の位相を分ける |
| voice → midi | 1 音源につき 1 プール。下記のメモリ配置を共用する |
| mod / matrix | 個別の深さの平滑化と、複数ルートの加算。matrix は順に変調元番号、変調先番号、深さ (%) を読む |
| delay | 書き込み位置とバッファを指定して小数サンプルの遅延を補間。Skipper と Ripple を参照 |
| saturation | 3 種のカーブと 2 倍オーバーサンプリング。左右別インスタンスと各 192 スロット、遅延補正 16 サンプル |
| math → reverb | 8 本の帰還経路とステレオ出力。Halo が最小例 |
| preset → panel | 音色の照合・復元と画面部品。テーマは音色から独立させる |
| mint-bank | Mint 専用のデータ。preset の後に読み込む |

## MIDI とボイス

```eel
import voice.jsfx-inc
import midi.jsfx-inc

@init
pf_midi_init(8,16,0);
slew = 1-exp(-1/(0.006*srate));

@block
pf_midi_block();

@sample
pf_midi_sample(slew);
// この後にボイスを処理する。実装例は sprout.jsfx を参照。
```

初期化の引数は発音数、ボイス幅、ノートごとの乱数スロット（0 で無効）。
ボイス幅は最低 14、発音数 × 幅は 256 以下にする。先頭 256 スロットを音源用に使い、
256〜335 はチャンネル状態、336〜511 は作業用、512〜131583 は MIDI キュー。
MIDI はそのまま次段へ渡す。他の大きなバッファを併用する場合は 131584 以降に置く。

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
