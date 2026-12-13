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
