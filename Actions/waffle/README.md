# Waffle の Lua 部品

REAPER 7 の内蔵 Lua と gfx で動く試作。Actions フォルダをまとめて置き、Actions → Show action list → New action → Load ReaScript で [Waffle.lua](../Waffle.lua) を登録して実行すると Device Rack が開く。[Waffle 全体の方針と GUI 案](../../Design/Waffle.md) も参照。起動時の読み込みや既存テーマの変更は不要。Chocolat が基本色で、Whipped Cream に切り替えると明色になる。

## Device Rack

[GingerSnap.RPP](../../Examples/GingerSnap.RPP) の先頭トラックを選ぶと、Biscuit、Assort の順に設定値を表示する。名前で個別の編集画面を開き、On / Off でバイパスを切り替える。値とバーは読み取り専用。先頭の選択トラックに追従し、長いチェーンは左右の矢印で送る。標準の Mixer へはドックのタブで戻る。閉じるときはラックにフォーカスして Esc。曲のレイアウトや選択状態は変更しない。

ラックは [FX Flow](../FXFlow.lua) と同じ処理で最上位の FX を読む。番号の後の `||` は直前と並列、`||M` は並列で MIDI もマージする。印のない FX は直列。FXFlow.lua のアクション登録は不要。

自作の操作では `waffle.fxflow(track)` でコンテナ内部を含む一覧、`waffle.fxflow(track, true)` で最上位だけを取得する。各行に REAPER の FX 番号 index、表示用の path、深さ depth、名前 name、子の数 children（通常の FX は nil）、並列モード parallel（0 / 1 / 2）、有効状態 enabled が入る。未選択や読み取り失敗では false と理由を返す。[使用例](../README.md#fx-の処理順を比べる)

Waffle.lua の setup 内で `parameters = { Scone = { 3, 1, 2 }, Assort = { 2, 3 } },` のように、表示するパラメーターの番号を 0 起点で指定できる。高さに収まる分だけ表示する。単独表示は `dock = 0`。旧 Waffle.lua をキーに登録していた場合も動作がラックに変わる。

## 自分の操作を作る

Waffle.lua を同じ場所に別名で複製する。最初の dir と waffle の定義を残し、setup 以降を置き換える。各ファイルを別のアクションに登録すれば、録音と打ち込みで違う画面を起動できる。変更は閉じて開き直すと反映される。設定は実行可能な Lua なので内容を確認して使う。

録音テイクを聴き比べるときは、次のトラックを選んで曲頭から再生する操作を n にまとめる。実行順は左から右。

```lua
waffle.setup {
  panels = { 'routing' },
  transport = { 'play', 'stop', 'next' },
  actions = { next = { 'next_track', 'stop', 'home', 'play' } },
  keys = { n = 'next' },
}
```

独自画面も関数ひとつから作れる。表示関数は毎フレーム呼ばれる。プロジェクトを変更する処理はボタンを押したときに実行する。

```lua
waffle.setup {
  panels = { 'listen' },
  custom = {
    listen = function(w)
      w.button(32, 122, 160, 'Solo + mix', function() w.run { 'solo', 40078 } end)
    end,
  },
}
```

## 組み合わせて使えるパネル

Tab と Enter でも操作できる。Esc は終了。次の例で使うキーは keys で変更できる。旧 tracks・mixer・arrange・automation は panels と keys から外し、標準のトラック、ミキサー、アレンジ、エンベロープを使う。panels を省略すると Device Rack が開く。ラックは横長のドック専用に単独で開く。キーや操作列には REAPER の数値コマンド ID を直接書ける。上の 40078 はミキサーの表示切り替え。

```lua
waffle.setup {
  panels = { 'routing', 'pantry' },
  keys = { r = 'routing', p = 'pantry', x = 40078 },
}
```

| キー | パネル | 試せること |
| --- | --- | --- |
| x | REAPER 標準ミキサー | 表示と非表示を切り替える |
| r | Routing | 通常のトラック間 Send をミュート状態で作る。音量、ミュート、削除。戻り経路を検出したら作成を中止 |
| p | Pantry | [Pantry](../README.md#pantry) で保存済み RPP の録音・IR・編集波形を新規トラックへ。録音と IR は WAV 出力も可能 |

標準のトラック・ミキサーと並べて使う。高度な入出力設定、オートメーションの書き込みやポイント編集、アイテムの重なりやフェードは標準画面で確認する。試作のため大規模プロジェクト、録音中の使用、外部コントローラーとの同時操作は未検証。閉じた後も確定した編集は REAPER に残る。

## パネルを開かずに実行する

Waffle.lua の先頭 2 行に続けて `waffle.run { 'next_track', 'stop', 'home', 'play' }` と書く。上の next ボタンと N キーと同じ操作列を使える。選択なしなら先頭のトラックへ進み、最後のトラックではそこで操作列を終える。標準コマンドを順に実行するだけなら REAPER の Custom Actions でも組める。選択状態による分岐や自作の Lua 関数と組み合わせたいときに run が使える。

[Clips の演奏操作](../README.md#画面なしで演奏する) は `waffle.clips.launch(4, 2)` のようにも呼べる。パネルからは `actions = { verse = function(w) w.clips.scene(2) end }` と定義し、transport と keys に同じ verse を指定する。
