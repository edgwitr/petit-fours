# Waffle の Lua 部品

REAPER 7 の内蔵 Lua と gfx で動く試作。Actions フォルダをまとめて置き、Actions → Show action list → New action → Load ReaScript で [Waffle.lua](../Waffle.lua) を登録して実行すると Device Rack が開く。[Waffle 全体の方針と GUI 案](../../Design/Waffle.md) も参照。起動時の読み込みや既存テーマの変更は不要。Chocolat が基本色で、Whipped Cream に切り替えると明色になる。

## Device Rack

[GingerSnap.RPP](../../Examples/GingerSnap.RPP) の先頭トラックを選ぶと、Biscuit、Assort の順に設定値を表示する。名前で個別の編集画面を開き、On / Off でバイパスを切り替える。値とバーは読み取り専用。先頭の選択トラックに追従し、長いチェーンは左右の矢印で送る。標準の Mixer へはドックのタブで戻る。閉じるときはラックにフォーカスして Esc。曲のレイアウトや選択状態は変更しない。

Waffle.lua の setup 内で `parameters = { Scone = { 3, 1, 2 }, Assort = { 2, 3 } },` のように、表示するパラメーターの番号を 0 起点で指定できる。高さに収まる分だけ表示する。単独表示は `dock = 0`。旧 Waffle.lua をキーに登録していた場合も動作がラックに変わる。

## 自分の操作を作る

Waffle.lua を同じ場所に別名で複製する。最初の dir と waffle の定義を残し、setup 以降を置き換える。各ファイルを別のアクションに登録すれば、録音と打ち込みで違う画面を起動できる。変更は閉じて開き直すと反映される。設定は実行可能な Lua なので内容を確認して使う。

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

## 組み合わせて使えるパネル

Tab と Enter でも操作できる。Esc は終了。次の例で使うキーは keys で変更できる。旧 launcher と grid の指定は外す。

```lua
waffle.setup {
  panels = { 'tracks', 'mixer', 'routing', 'automation', 'pantry', 'arrange' },
  keys = { t = 'tracks', x = 'mixer', r = 'routing', a = 'automation', p = 'pantry', v = 'arrange' },
}
```

| キー | パネル | 試せること |
| --- | --- | --- |
| t | Tracks | トラックを選び、録音待機、Mute、Solo、FX、Route、Auto を操作 |
| x | Mixer | 音量を 1 dB、Pan を 5% ずつ調整。インサートを開く |
| r | Routing | 通常のトラック間 Send をミュート状態で作る。音量、ミュート、削除。戻り経路を検出したら作成を中止 |
| a | Automation | トラックのモード変更、既存のエンベロープ選択。書き込みを伴うモードは確認してから切り替える |
| p | Pantry | 保存済み RPP を選び、埋め込み IR と波形を [Pantry](../README.md#pantry) で新規トラックに取り出す |
| v | Arrange | 全曲のアイテムと再生位置を概観し、アイテム先頭に編集カーソルを移す。MIDI の表示は最大 384 音の抜粋 |

標準のトラック・ミキサーと並べて使う。高度な入出力設定、オートメーションの書き込みやポイント編集、アイテムの重なりやフェードは標準画面で確認する。試作のため大規模プロジェクト、録音中の使用、外部コントローラーとの同時操作は未検証。閉じた後も確定した編集は REAPER に残る。
