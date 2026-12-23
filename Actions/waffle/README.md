# Waffle 🧇

[Waffle.lua](../Waffle.lua) は REAPER の右ドックで MIDI と WAV のセルを演奏・編集するクリップランチャー。テンポと予約の小節頭は REAPER に従う。セルごとの拍子表示とループ長は L で設定する。WAV は長尺も含めて停止中のセルの右クリックで Preserve pitch を選べる。停止中または通常再生中に開く。トラックごとに行があり、シーンを横に並べる。

- [初めてのセルを作る](../../Design/Waffle.md#空のアレンジで試す)
- [移動と演奏を切り替える](../README.md#移動と演奏を切り替える)
- [アクションや MIDI から演奏する](../README.md#画面なしで演奏する)

## 個人設定

Actions フォルダの中身を REAPER リソースフォルダの `Scripts/petit-fours/` に置く。次の Lua を別の場所に保存してアクションに登録すると、移動モードで起動し、演奏モードの 4 行目にもキーを割り当てられる。

```lua
local pf = dofile(reaper.GetResourcePath() .. '/Scripts/petit-fours/init.lua')
pf.setup {
  waffle = { modal = true, rows = { '12340', 'qwert', 'asdfg', 'uijk;' } },
}
```

## 旧版からの移行

旧 Clips.lua の登録を Waffle.lua に移す。旧 Waffle.lua が開いていた FX ラックと統合パネル、独自 Routing は廃止。FX と送信は REAPER 標準画面で扱う。別の曲から埋め込み素材を取り出すときだけ [Extract Media.lua](../README.md#extract-media) を使う。既存の `Clips/` フォルダや RPP のセル情報はそのまま読み込める。
