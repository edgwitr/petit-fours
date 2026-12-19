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

## Launcher で小節を組み替える

[Glasshouse.RPP](../../Examples/Glasshouse.RPP) を開き、Waffle で **L** を押す。各行はトラック、左から第 1〜4 小節。セルの短い線は音程とタイミングの抜粋。Space は標準の再生・停止で、Launcher からの開始は数字キーか C を使う。

1. **1** で Scene 1 を再生。再生中に **3** で次の境界に Scene 3 を予約する。数字キー 1〜4 は列全体を選んで即座に実行する。
2. 組み合わせを変えるときは、各行のセルか Rest を選び、**C** で実行する。上部の Scene ボタンは列の選択だけ。Tab と Enter でも選べる。ミント色は選択、+ は予約、> は再生中。
3. **V** で曲全体を確認し、**Space** で停止。起動のたびに曲末へ 1 小節の MIDI アイテムを追加する。繰り返し回数は記録しない。停止後に **U** で REAPER の直前の編集を戻せる。ほかの編集を挟んだ場合は Undo 履歴を確認する。

試作は 4/4 固定。曲頭から 16 拍のアクティブテイクの MIDI ノートを読む。小節をまたぐ音は切り、CC、オーディオ、テイク FX、ループソースの反復展開は扱わない。編集後は停止して Reload notes を押す。末尾の空き区間で既存トラックの音源とオートメーションがそのまま働く。複製したプロジェクトで試す。

切替先を先に標準 MIDI として配置し、次の小節に入ったらループ開始点を更新する。境界の 250 ms 前からは予約を受け付けない。これは暫定値。停止時に自分が設定したループ範囲と Repeat を戻す。編集カーソルは試奏位置に残る。再生中はタブ切替、Undo、録音、テンポ変更を避ける。

単独で使う場合は Waffle.lua の setup を以下に置き換える。

```lua
waffle.setup {
  panels = { 'launcher', 'arrange' },
  keys = { ['1']='scene1', ['2']='scene2', c='launch', v='arrange', l='launcher', [' ']='play' },
}
```
