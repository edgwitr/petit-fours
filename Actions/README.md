# Petit Fours Actions

Actions → Show action list → New action → Load ReaScript で使いたい Lua または EEL ファイルを登録する。
ショートカットは任意。既存のキーマップは置き換えない。

| ファイル | 操作 |
| --- | --- |
| [Flavours.eel](Flavours.eel) | 選択トラックを上からミント、ラベンダー、アプリコット、ベリー、スカイ、ピスタチオの順に色分けする。変更は一度の Undo で戻せる |
| [Petit Fours Touch and Assign.lua](Petit%20Fours%20Touch%20and%20Assign.lua) | 最後に操作した FX パラメータに REAPER 標準の LFO を設定する |

## テーマ連動

[Theme.lua](Theme.lua) は REAPER 内蔵 Lua で 0.25 秒ごとにテーマのファイル名を確認する。
`Petit Fours - Chocolat.ReaperTheme` または同名の ReaperThemeZip だけがダーク表示になる。別名保存したテーマはライト表示。
共有メモリ `PetitFoursTheme` の 0 番が表示フラグ、1 番が二重起動を避けるための番号。音声処理やプロジェクトの保存データには触れない。

- 今回だけ使う場合は Theme.lua をアクション一覧から実行する。停止するとライト表示に戻る。
- 自動起動する場合は REAPER のリソースフォルダに `Scripts/petit-fours/Theme.lua` を置く。
  `Scripts/__startup.lua` がなければ [__startup.lua](__startup.lua) を Scripts 直下にコピーして再起動する。既存の起動ファイルがある場合はその内容を残し、読み込み処理だけを追加する。
- 解除する場合は追加した読み込み処理を外して再起動する。JSFX は単独でも使える。

## Touch & Assign

REAPER 7 の単体アクション。追加の拡張は不要。

1. 通常トラックかマスターの FX で変調したいノブを少し動かす。
2. アクション一覧から `Petit Fours Touch and Assign.lua` を実行する。
3. タイトルのトラック・FX・パラメータを確認し、正弦波の速さ（0.05〜10 Hz）と深さ（0.1〜100%）を入力する。初期値は 0.5 Hz、10%。対象が違えばキャンセルする。

現在値を基準に REAPER 標準の LFO を追加する。調整と解除は FX の Param → Parameter modulation/MIDI link から行える。直後なら Undo で戻せる。
既存の LFO、オーディオ信号による変調、パラメータリンクが有効な対象は変更しない。入力 FX、テイク FX、コンテナ内部は対象外。

## Pantry

[Pantry.lua](Pantry.lua) は REAPER 7 標準の Lua だけで動作する。通常の再生や保存には登録不要。

1. 取り込み先の曲でアクションを実行し、素材が入った保存済みの RPP を選ぶ。元の曲を開く必要はない。
2. メニューから素材を選ぶ。番号は対象 FX の出現順。同じ Charlotte の IR と編集波形は同じ番号で表示する。
3. IR の場合は Yes で新規 Ganache トラックを作る。処理したい音をそこへ送る。No で正規化前の float32 WAV を新しいパスに書き出す。既存ファイルは上書きしない。
4. 波形を選ぶと Cinnamon を新規トラックに追加する。ユーザー波形の編集点だけを移し、他の音色設定は初期値を使う。トラック追加は一度の Undo で戻せる。

対象は標準配置の Ganache・Assort・Charlotte の埋め込み IR と Cinnamon・Patisserie・Charlotte の保存済み編集波形。旧版の外部リンク、ファクトリー波形、通常のメディアアイテムは対象外。処理は選択時のみ。元の WAV のタグや取り込み時に切り詰めた部分は復元できない。
