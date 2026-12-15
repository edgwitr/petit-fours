# Petit Fours for REAPER 7

**Chocolat** はショコラ色の背景にバニラの文字を、**Whipped Cream** はクリーム色の背景にカカオの文字を使う。
再生位置はミント、編集カーソルはベリー、マーカーはアプリコット。トラックに指定した色はそのまま生かす。

## 作成と切り替え

REAPER 7 の Default_7.0 と Python 3 を使用する。macOS ではリポジトリのルートから以下を実行する。

```sh
python3 Themes/build.py
python3 tests/themes.py
```

標準テーマが別の場所にあるときは `--source "/path/to/Default_7.0.ReaperThemeZip"` を指定する。
アーカイブを展開しておく必要はない。標準の WALTER レイアウト、複数の表示倍率、画像、フォントを継承し、
配色とトラック、マスター、ミキサー、エンベロープ、トランスポートの既定値を変更する。
生成物には自分の環境の REAPER 素材が含まれるので、Git には生成コードだけを収録している。

1. `Themes/build` 内の 2 つの ReaperThemeZip をそれぞれ REAPER で開く。macOS なら Finder でダブルクリックする。
2. Options → Themes から Petit Fours - Chocolat または Petit Fours - Whipped Cream を選ぶ。
3. 元に戻すには同じメニューで Default など以前のテーマを選ぶ。

同名のテーマを自分で編集した場合は再導入前に別名で保存する。
テーマ調整画面で個別に指定した色、OS のウィンドウ枠、プラグイン独自の UI や一部の固定画像は別管理。
Petit Fours の各 JSFX は引き続きパネル右下で切り替えられる。

## 配色の編集

[build.py](build.py) の COLORS は左から役割、Chocolat の RGB、Whipped Cream の RGB、対応する REAPER のキー。
変更後は再生成して開き直す。テストは ZIP の整合性と主な文字・背景のコントラスト、WALTER のパラメーターを検査する。

## Waffle レイアウト案

[Chocolat](waffle-dark.svg) ・ [Whipped Cream](waffle-light.svg)

REAPER 7 での実装を検討するための原寸モック。操作や音声再生には対応しない。
`python3 Themes/waffle.py` で build.py の配色から再生成できる。既存のテーマには組み込んでいない。

- トラックは幅 284、高さ 58 を基準にする。上段の名前、録音待機、Mute、Solo、FX は常に同じ順で並べる。下段は音量、Pan、入出力、オートメーション。高さを縮めたら下段から隠す。横幅が足りないときは名前から短縮する。
- ミキサーはトラック名の直下にインサートを並べる。図の 2 枠は表示例で、実際の FX 数に上限を設けない。フェーダーとメーターは全列で上下を揃え、選択や録音待機で列幅を変えない。マスターの録音位置にはモノ切替を置く。
- トランスポートは再生操作、現在位置、選択範囲、テンポ・拍子・速度の順に置く。狭いときは選択範囲と速度から省略する。
- 左端とミキサー上端の色は同じトラックを表す。選択状態は背景、録音待機は REC の着色でも示す。図の MIDI、ツールバー、インサート名は使用例。

実装は [WALTER](https://www.reaper.fm/sdk/walter/walter.php) の TCP、MCP、Transport に分ける。
現行テーマの Default 7 由来の幅調整ではミキサー幅は最大 140。図の 164 は専用レイアウトで検証する。
最初に TCP だけを別レイアウトで試し、フォルダー階層、録音入力、縮小表示、100・150・200% 表示を確認する。
既存のテーマ、ツールバー設定、ドッカー配置、reaper.ini は変更しない。
