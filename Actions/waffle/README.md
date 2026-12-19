# Waffle 🧇

REAPER 7 の内蔵 Lua と gfx で動く試作。Actions フォルダをまとめて置き、Actions → Show action list → New action → Load ReaScript で [Waffle.lua](../Waffle.lua) を登録する。起動時の読み込みや既存テーマの変更は不要。Chocolat が基本色で、Whipped Cream に切り替えると明色になる。

## 自分の操作を作る

Waffle.lua を同じ場所に別名で複製する。最初の dir と waffle の定義を残し、setup 以降を置き換える。各ファイルを別のアクションに登録すれば、録音と打ち込みで違う画面を起動できる。変更は閉じて開き直すと反映される。設定は実行可能な Lua なので内容を確認して使う。

ドラムを打ち込むときは Grid を先頭にして、キック、スネア、ハットだけを出す。s で選択トラックをソロに切り替え、そのままミキサーを開く。

```lua
waffle.setup {
  panels = { 'grid', 'mixer' },
  pitches = { 42, 38, 36 },
  keys = { g = 'grid', s = { 'solo', 'mixer' }, [' '] = 'play' },
}
```

録音テイクを聴き比べるときは、次のトラックを選んで曲頭から再生する操作を n にまとめる。実行順は左から右。

```lua
waffle.setup {
  panels = { 'tracks', 'arrange' },
  transport = { 'play', 'stop', 'next' },
  actions = { next = function(w)
    local i = w.track and reaper.GetMediaTrackInfo_Value(w.track, 'IP_TRACKNUMBER') or 0
    local t = reaper.GetTrack(0, i)
    if t then
      reaper.SetOnlyTrackSelected(t)
      w.run { 'stop', 'home', 'play' }
    end
  end },
  keys = { n = 'next', v = 'arrange' },
}
```

独自画面も関数ひとつから作れる。表示関数は毎フレーム呼ばれる。プロジェクトを変更する処理はボタンを押したときに実行する。

```lua
waffle.setup {
  panels = { 'listen', 'mixer' },
  custom = {
    listen = function(w)
      w.button(32, 122, 160, 'Solo + mix', function() w.run { 'solo', 'mixer' } end)
    end,
  },
}
```

## 同梱の操作

Waffle にフォーカスがある間は Tab と Enter でも操作できる。Esc は終了。Space は再生と停止、u は REAPER の Undo、m はミュート、s はソロの切り替えと Mixer 表示。複数操作の Undo はそれぞれの操作単位。

| キー | パネル | 試せること |
| --- | --- | --- |
| t | Tracks | トラックを選び、録音待機、Mute、Solo、FX、Route、Auto を操作 |
| x | Mixer | 音量を 1 dB、Pan を 5% ずつ調整。インサートを開く |
| r | Routing | 通常のトラック間 Send をミュート状態で作る。音量、ミュート、削除。戻り経路を検出したら作成を中止 |
| a | Automation | トラックのモード変更、既存のエンベロープ選択。書き込みを伴うモードは確認してから切り替える |
| p | Pantry | 保存済み RPP を選び、埋め込み IR と波形を [Pantry](../README.md#pantry) で新規トラックに取り出す |
| g | Grid | 1〜12 音の 16 ステップ × 4 小節。セルで休符 → 88 → 116 → 休符。Copy to next は次の小節の下書きを置換、4 の次は 1 |
| v | Arrange | 全曲のアイテムと再生位置を概観し、アイテム先頭に編集カーソルを移す。MIDI の表示は最大 384 音の抜粋 |

Grid の下書きは曲・トラックごとに分かれ、終了時に消える。停止中、選択トラックの空き区間に編集カーソルを置き Insert at cursor で標準 MIDI アイテムにする。4/4 換算で 4 小節、チャンネル 1 固定。既存アイテムとの重なりは拒否。挿入後の変更は標準エディターで行う。

標準のトラック・ミキサーと並べて使う。高度な入出力設定、オートメーションの書き込みやポイント編集、アイテムの重なりやフェードは標準画面で確認する。試作のため大規模プロジェクト、録音中の使用、外部コントローラーとの同時操作は未検証。閉じた後も確定した編集は REAPER に残る。
