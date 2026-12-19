# Petit Fours Actions

Actions → Show action list → New action → Load ReaScript で使いたい Lua または EEL ファイルを登録する。
ショートカットは任意。既存のキーマップは置き換えない。

| ファイル | 操作 |
| --- | --- |
| [Waffle.lua](Waffle.lua) | 選択トラックの Device Rack をドックに表示する |
| [ClipCapture.lua](ClipCapture.lua) | [曲末に MIDI を書く試作](waffle/README.md#launcher-で小節を組み替える) を独立ウィンドウで開く |
| [ClipManual.lua](ClipManual.lua) | [手動で試す](../Design/Waffle.md#手動で試す)。専用曲で各パートの小節と休符を予約する |
| [ClipLab.lua](ClipLab.lua) | [専用プロジェクトの MIDI 再生試験](../Design/Waffle.md#クリップ再生の実験) を実行する |
| [PanelLab.lua](PanelLab.lua) | [設定例と試作用パネル](waffle/README.md) を比較する |
| [Flavours.eel](Flavours.eel) | 選択トラックを上からミント、ラベンダー、アプリコット、ベリー、スカイ、ピスタチオの順に色分けする。変更は一度の Undo で戻せる |
| [Petit Fours Touch and Assign.lua](Petit%20Fours%20Touch%20and%20Assign.lua) | 最後に操作した FX パラメータに REAPER 標準の LFO を設定する |

## テーマ連動

[Theme.lua](Theme.lua) は REAPER 内蔵 Lua で 0.25 秒ごとにテーマのファイル名を確認する。
`Petit Fours - Whipped Cream.ReaperTheme` または同名の ReaperThemeZip だけがライト表示になる。未設定時、別名保存したテーマ、その他のテーマは Chocolat 表示。
共有メモリ `PetitFoursTheme` の 0 番が表示フラグ（0 は未連動、1 は暗色、2 は明色）、1 番が二重起動を避けるための番号。音声処理やプロジェクトの保存データには触れない。

### 配布先で自動起動する

1. 配布元の Actions フォルダ内で `Theme Setup.lua` と `Theme.lua` を隣に置いたままにする。旧版から移行するときは `__startup.lua` も照合に使う。Scripts 直下に手動で上書きコピーしない。
2. REAPER の Actions → Show action list → New action → Load ReaScript から `Theme Setup.lua` を読み込み、選択して Run。表示された起動ファイルの場所を確認して Yes を選ぶ。
3. REAPER を再起動し、Options → Themes で Chocolat と Whipped Cream を切り替える。設定後は配布元のフォルダを移動しても起動できる。

設定先は実行中の REAPER が返すリソースフォルダの `Scripts/__startup.lua`。既存ファイルは同じ場所に `.petit-fours.bak`（重複時は連番）として保存し、先頭に区切り付きで連動処理を追加する。起動ファイルの構文や区切りに問題があれば書き込みを中止する。旧版の単独ローダーは移行できる。既存の起動処理へ旧ローダーを手動で混ぜた場合はその部分だけを外してから使う。

- 旧版のセットアップで自動起動を設定した場合も、Effects と一緒に連動処理を更新する。更新時は新しい配布元の `Theme Setup.lua` を再実行して Yes、解除時は No を選び、REAPER を再起動する。Cancel は変更しない。
- 今回だけ使う場合は `Theme.lua` を直接実行する。停止すると Chocolat に戻る。
- JSFX 単体の利用に設定は不要。テーマ本体の導入は [Themes](../Themes/README.md) を参照。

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
