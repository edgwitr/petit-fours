# Waffle の Lua 部品

REAPER 7 の内蔵 Lua と gfx で動く試作。Actions フォルダをまとめて置き、Actions → Show action list → New action → Load ReaScript で [Waffle.lua](../Waffle.lua) を登録して実行すると Device Rack が開く。試作一式の比較には [PanelLab.lua](../PanelLab.lua) を登録する。[Waffle 全体の方針と GUI 案](../../Design/Waffle.md) も参照。起動時の読み込みや既存テーマの変更は不要。Chocolat が基本色で、Whipped Cream に切り替えると明色になる。

## Device Rack

[CandyRush.RPP](../../Examples/CandyRush.RPP) の 5 番を選ぶと、Sprout、Assort の順に設定値を表示する。名前で個別の編集画面を開き、On / Off でバイパスを切り替える。値とバーは読み取り専用。先頭の選択トラックに追従し、長いチェーンは左右の矢印で送る。標準の Mixer へはドックのタブで戻る。閉じるときはラックにフォーカスして Esc。曲のレイアウトや選択状態は変更しない。

Waffle.lua の setup 内で `parameters = { Sprout = { 3, 1, 2 }, Assort = { 2, 3 } },` のように、表示するパラメーターの番号を 0 起点で指定できる。高さに収まる分だけ表示する。単独表示は `dock = 0`。旧 Waffle.lua をキーに登録していた場合も動作がラックに変わる。以前の曲末追加を使う場合は ClipCapture.lua を登録する。

## 自分の操作を作る

PanelLab.lua を同じ場所に別名で複製する。最初の dir と waffle の定義を残し、setup 以降を置き換える。各ファイルを別のアクションに登録すれば、録音と打ち込みで違う画面を起動できる。変更は閉じて開き直すと反映される。設定は実行可能な Lua なので内容を確認して使う。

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

## Panel Lab の操作

Panel Lab にフォーカスがある間は Tab と Enter でも操作できる。Esc は終了。Space は再生と停止、u は REAPER の Undo、m はミュート、s はソロの切り替えと Mixer 表示。複数操作の Undo はそれぞれの操作単位。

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

## Launcher で小節を組み替える

[ClipCapture.lua](../ClipCapture.lua) は独立ウィンドウで起動する。下記の操作はこのウィンドウにフォーカスがあるときに有効。

[Glasshouse.RPP](../../Examples/Glasshouse.RPP) を開き、ClipCapture.lua を実行する。各行はトラック、左から第 1〜4 小節。セル内の短い線は音程とタイミングの抜粋。

1. Scene ボタンか **1〜4** で列全体を再生する。再生中は次の小節へ予約する。
2. 各行のセルまたは Rest を選び **C** で組み合わせを実行する。クリックだけではまだ鳴らない。Tab と Enter でも選べる。ピンクは選択、オレンジは予約、ミントは再生中。位置線は REAPER の再生位置を示す。
3. 単独版の **Space** は停止中なら選択を実行し、再生中なら停止する。Panel Lab では L で Launcher を開き、C で実行する。Panel Lab の Space は標準再生・停止。
4. **実行するたびに曲末に 1 小節の MIDI が追加される。** 繰り返し回数は記録しない。停止後に U で直前の編集を戻せる。ほかの編集を挟んだ場合は Undo 履歴を確認する。

試作は 4/4 固定。曲頭から 16 拍のアクティブテイクの MIDI ノートを読む。小節をまたぐ音は切り、CC、オーディオ、テイク FX、ループソースの反復展開は扱わない。編集後は停止して Reload notes を押す。末尾の空き区間で既存トラックの音源とオートメーションがそのまま働く。複製したプロジェクトで試す。

切替先を先に標準 MIDI として配置し、次の小節に入ったらループ開始点を更新する。境界の 250 ms 前からは予約を受け付けない。これは暫定値。停止時に自分が設定したループ範囲と Repeat を戻す。編集カーソルは試奏位置に残る。再生中はタブ切替、Undo、録音、テンポ変更を避ける。
