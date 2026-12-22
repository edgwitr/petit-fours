# Petit Fours Actions

Actions → Show action list → New action → Load ReaScript で使いたい Lua または EEL ファイルを登録する。
ショートカットは任意。既存のキーマップは置き換えない。

| ファイル | 操作 |
| --- | --- |
| [TrackSearch.lua](TrackSearch.lua) | 名前、番号、FX の条件でトラックを選ぶ |
| [TrackSets.lua](TrackSets.lua) | 選択したトラックの組み合わせに名前を付けて曲に保存する |
| [Biscuit.lua](Biscuit.lua) | Biscuit のパターンを MIDI アイテムまたは Clips の空セルにコピーする |
| [Rhythm.lua](Rhythm.lua) | 1 小節のユークリッドリズムを MIDI アイテムまたは Clips の空セルに作る |
| [FavoriteFX.lua](FavoriteFX.lua) | 選択トラックのうち指定の FX がないものにだけ追加する |
| [SetFX.lua](SetFX.lua) | 選択トラックの同じ FX で一つのノブを同じ位置に揃える |
| [FXFlow.lua](FXFlow.lua) | 選択した各トラックの FX をコンテナの中まで処理順に一覧する |
| [Pantry.lua](Pantry.lua) | 保存済み RPP の埋め込み素材を選んで取り込む |
| [Waffle.lua](Waffle.lua) | 選択トラックの Device Rack をドックに表示する |
| [Clips.lua](Clips.lua) | 右ドックの Clips で [MIDI と WAV](../Design/Waffle.md#空のアレンジで試す) を演奏・編集する。[通常曲](../Design/Waffle.md#通常の曲で試す) では選択に関係なく全トラックを表示する |
| [Flavours.eel](Flavours.eel) | 選択トラックを上からミント、ラベンダー、アプリコット、ベリー、スカイ、ピスタチオの順に色分けする。変更は一度の Undo で戻せる |
| [Petit Fours Touch and Assign.lua](Petit%20Fours%20Touch%20and%20Assign.lua) | 最後に操作した FX パラメータに REAPER 標準の LFO を設定する |

旧 ClipManual.lua は Clips.lua に改名した。アクションを手動登録した場合は新しいファイルを登録し、必要なショートカットを移す。旧 ClipCapture と PanelLab は廃止。自動演奏テストは [tests/ClipLab.lua](../tests/ClipLab.lua) に移した。通常の演奏には登録不要。Clips の更新時は Actions と Effects を一緒に更新する。

## Lua で操作を組み合わせる

Actions フォルダの中身をまとめて REAPER リソースフォルダの `Scripts/petit-fours/` に置く。個人用 Lua をその外に保存し、アクションとして登録する。[init.lua](init.lua) を読み込むだけでは画面も常駐処理も起動しない。

```lua
local pf = dofile(reaper.GetResourcePath() .. '/Scripts/petit-fours/init.lua')
pf.setup {
  favorites = { hall = 'JS: Petit Fours - Mousse (Reverb)' },
  waffle = {
    dock = 1, panels = { 'rack', 'routing', 'pantry' },
    keys = {
      f = pf.prompt(pf.tracks.select),
      a = pf.prompt(pf.fx.add),
      v = pf.prompt(pf.fx.set),
      n = { 'next_track', 'stop', 'home', 'play' },
    },
  },
}
```

この例では Waffle にフォーカスがある間だけ、f で検索、a で FX 追加、v で一括変更、n で次のトラックを選んで曲頭から再生する。別名はこの Lua で呼ぶ追加・変更にだけ有効。単独アクションの既定値や別のスクリプトには影響しない。テーマ連動は従来どおり起動時に別途設定する。

画面なしなら次のように検索の成功を確認してから変更する。空振りでも直前の選択が残るため、検索結果を確認せずに続行しない。保存した選択は `pf.tracks.sets('名前')` で呼べる。

```lua
local pf = dofile(reaper.GetResourcePath() .. '/Scripts/petit-fours/init.lua')
if pf.tracks.select('fx:Mousse') then
  local n, err = pf.fx.set('room', 'Mix (%)', 0.25)
  if err then reaper.ShowMessageBox(err, 'Set FX', 0) end
end
```

### 個人設定から他の操作を呼ぶ

| 目的 | Lua の入口 |
| --- | --- |
| リズムをセルに書く | `pf.rhythm(36, 8, 3, 0, 2)` で 2 列目、`pf.biscuit(0)` でアレンジへ |
| FX の処理順を調べる | `pf.fx.flow(track)` で一覧を取得。引数なしなら選択トラックをコンソールに表示 |
| 最後に触ったノブに LFO を設定する | `pf.fx.assign()` |
| 保存曲から素材を探す | `pf.pantry().scan(path, callback)`。Waffle のパネル名は `pantry` |
| Clips を画面なしで鳴らす | `pf.clips.launch(2, 3)`、`pf.clips.scene(3)`、`pf.clips.stop()` |
| モーダル操作で Clips を開く | 別のアクションで `pf.clips.open { modal = true }` |

Waffle の keys には、入力欄を開く `r = pf.run(pf.rhythm)`、`b = pf.run(pf.biscuit)`、`l = pf.run(pf.fx.assign)`、コンソールを開く `x = pf.run(pf.fx.flow)`、選択セット用の `t = pf.prompt(pf.tracks.sets)` を指定できる。`pf.run` は Waffle の引数を渡さずに実行する。

Flavours.eel と単独の Pantry.lua は登録済みアクションのコマンド ID を Actions 一覧からコピーし、`pf.command(id)` をキーに割り当てる。EEL の実装や別ウィンドウの描画は元のアクションに任せる。ID は個人設定に置く。

## FX のノブを揃える

選択したトラックに Mousse がある状態で [SetFX.lua](SetFX.lua) を実行する。初期値の `room`、`Mix (%)`、`25` を確定すると、トラック直下の Mousse 全台の Mix が 25% になる。スロット位置や FX の改名は問わない。未挿入のトラックには追加しない。戻すには Undo を 1 回。継続的な連動は作らない。

パラメーター名は単位を含めた完全一致。指定するのはノブの位置（入力欄は 0〜100、Lua は 0〜1）で、Hz や秒の実数値とは異なる。段階式の値は FX が丸める場合がある。対象にオフライン、同名パラメーター、エンベロープ、検出した LFO・リンク・音声変調があれば全体を中止する。マスター、入力 FX、コンテナ内部は対象外。戻り値は書き込んだ台数、失敗時は false と理由、キャンセル時は nil。

## アイテムと MIDI ノートを探す

どちらも REAPER 標準で使える。検索だけなら選択と分けて操作する。

- **アイテム** — View → Project Media/FX Bay → Media Items で Filter に名前の一部を入力する。Options → Filter on で検索対象を確認する。現在の選択を保って探すときは Mirror selection in bay and project をオフにしておく。一覧とアレンジの選択を連動させたいときだけオンにする。0 件なら Clear で条件を消す。
- **MIDI ノート** — MIDI エディターの Filter で Event type を Note にする。例えばスネアが 38 番なら、音程を 38〜38、ベロシティを 1〜64 にして弱い打音だけを探せる。長さや小節内の位置も指定できる。Show only events that pass filter で先に確認し、候補があるときだけ Set selection で置き換える。今の選択を広げるなら Add to selection、除外するなら Remove from selection。作業後は Filter をオフに戻す。

[REAPER User Guide 7.62 の MIDI フィルター（237〜238 ページ）](https://dlz.reaper.fm/userguide/ReaperUserGuide762x.pdf#page=237) も参照。

## 足りない FX だけを追加する

通常トラックを複数選び、[FavoriteFX.lua](FavoriteFX.lua) を実行する。`eq` は ReaEQ、`room` は Mousse、`delay` は Madeleine。[個人設定](#lua-で操作を組み合わせる)で別名を追加できる。REAPER のお気に入りフォルダとは独立した表。

トラック直下に同じ FX がなければ末尾に 1 台追加する。改名やバイパスをしても既存の FX として数える。コンテナ内、入力 FX、マスターは判定外。全トラックの追加を 1 回の Undo で戻せる。未導入、正式名の重複、対象なしの場合は選択も FX も変えない。

たとえば Actions フォルダに次の Lua を置くと、選択したトラックのうち並列処理があるものだけに、未挿入の EQ を追加できる。

```lua
local dir = debug.getinfo(1, 'S').source:match('^@(.+[/\\])')
local add = assert(loadfile(dir .. 'FavoriteFX.lua'))
local scan = assert(loadfile(dir .. 'FXFlow.lua'))
local n, err = add('eq', nil, function(track, found)
  if found then return false end
  for _, fx in ipairs(assert(scan(track, true))) do
    if fx.parallel > 0 then return true end
  end
  return false
end)
if err then reaper.ShowMessageBox(err, 'Favorite FX', 0) end
```

第 2 引数には独自の表を渡せる。第 3 引数の関数は挿入前に全対象について呼ばれ、既存の FX があっても true を返せば重ねられる。条件判定中はプロジェクトを変更しない。

## FX の処理順を比べる

複数のトラックを選んで FXFlow.lua を実行すると、ReaScript コンソールにトラック別の一覧が出る。単体で使え、選択や配線は変えない。個々の FX の編集には標準の FX チェーンを使う。

`1.1.2` は先頭のコンテナの中の先頭のコンテナにある 2 番目の FX。`serial` は直列、`parallel` は同じ階層の直前の FX と並列、`parallel + MIDI` は並列で MIDI もマージする。`[bypass]` はその FX 自体のバイパスを示す。通常トラックの通常 FX が対象で、マスター、入力 FX、各ピンの配線は含まない。コンテナ内部の取得には REAPER 7.06 以降を使う。

[Waffle.lua](Waffle.lua) の冒頭 2 行に続けて書くと、選択した先頭トラックのバイパス中の FX だけを列挙できる。

```lua
local rows, err = waffle.fxflow(reaper.GetSelectedTrack(0, 0))
if not rows then return reaper.ShowConsoleMsg(err .. '\n') end
for _, fx in ipairs(rows) do
  if not fx.enabled then reaper.ShowConsoleMsg(fx.path .. ' ' .. fx.name .. '\n') end
end
```

## トラックを探して覚える

各ファイルは単独で登録できる。SWS、Waffle、専用テーマは不要。[Octet.RPP](../Examples/Octet.RPP) では次のように試せる。

1. Track Search に `fx:pudding` を入力して 8 トラックを選ぶ。
2. Track Sets で `+Wet` を入力する。次にプロジェクトを保存すると、各トラックの識別子が RPP に残る。
3. Track Search に `#2` を入力して移動し、Track Sets に `Wet` と入力すると 8 本に戻る。`-Wet` は登録の削除。上書きと削除は確認してから行う。

検索は空白で区切った全条件に一致する通常トラックを選ぶ。単語はトラック名の部分一致、`#番号` は 1 始まり、`fx:単語` は通常の FX チェーンの直下にある表示名の部分一致。英字の大小は区別しない。マスター、入力 FX、コンテナ内部は検索しない。セット名は 72 バイト以内。先頭の + と - は操作に使う。削除されたトラックは読み飛ばし、該当が 0 本なら現在の選択を保つ。自動録音待機など選択に連動する設定は REAPER に従う。

短い設定から呼ぶには、同じフォルダに置いた Waffle.lua の setup より前で必要なファイルだけを読み込む。下の例では F が毎回の検索、W が保存した組み合わせの呼び出しになる。キーはラックにフォーカスがあるときに有効。

```lua
local search = assert(loadfile(dir .. 'TrackSearch.lua'))
local recall = assert(loadfile(dir .. 'TrackSets.lua'))
waffle.setup {
  dock = 1, title = 'Device Rack', panels = { 'rack' },
  keys = {
    f = function(w) local n, err = search('berry fx:assort') w.message = err end,
    w = function(w) local n, err = recall('Wet') w.message = err end,
    [' '] = 'play',
  },
}
```

どちらも成功時は件数、該当なしは `false, メッセージ`、キャンセルや空入力は `nil` を返す。検索後に別の処理を続けるときは、結果が正の件数であることを確認する。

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
2. メニューで素材を選ぶ。[Waffle](waffle/README.md) では Pantry の「Open RPP...」から曲を選び、各行の「Use...」を押す。番号は対象 FX の出現順。Oat と Ice が共有する同じバンクは一度だけ表示する。
3. 下表の取り込み先から選ぶ。新規トラックには素材だけを移し、音色設定は初期値を使う。追加は一度の Undo で戻せる。
4. 録音と IR は「Export float WAV...」で新しいパスに書き出せる。既存ファイルは上書きしない。IR は正規化前のデータを使う。

| 保存元 | 新規トラック |
|---|---|
| Tart・Granita のモノ録音 | Tart・Granita・Tiramisu |
| Charlotte・Patisserie 内の Oat・Ice、Tiramisu の埋め込みスロット | Tiramisu。モノの場合は Tart・Granita も選べる |
| Ganache・Assort・Charlotte の IR | Ganache。処理する音をこのトラックへ送る |
| Churro・Patisserie・Charlotte の編集波形 | 選択すると直接 Churro を追加 |

Tiramisu は 576,000 フレーム以内の素材を中央のド（MIDI 60）基準で全鍵に割り当てる。これを超える Tart・Granita の録音はそのまま両者間で移せる。

対象は標準配置の FX が RPP に保存したデータ。外部リンク、ファクトリー波形、通常のメディアアイテムは対象外。元 WAV のタグ、切り詰めた部分、モノ化前の左右の音は復元できない。元の曲を保存し直した場合は一覧を開き直す。

## Clips のキーと単独アクション

### 移動と演奏を切り替える

次の短い Lua を新しいアクションとして登録する。通常の Clips.lua は従来の演奏キーで起動する。同じプロジェクトで開く Clips は一つだけ。

```lua
local pf = dofile(reaper.GetResourcePath() .. '/Scripts/petit-fours/init.lua')
pf.clips.open { modal = true }
```

| モード | キー | 操作 |
| --- | --- | --- |
| MOVE（起動時） | h / j / k / l | 左・下・上・右。再生は変えず、保存済みの曲では横方向にページをまたぐ |
| MOVE | Enter | フォーカス中のセルを演奏。空セルでは開始しない。他の行の選択は維持 |
| MOVE | i | LIVE に入る。再生は開始しない |
| MOVE | m / o / Shift+L / Shift+H | 編集・読み込み・長さ変更・演奏履歴をアレンジに書き出し |
| LIVE | 行とシーンの演奏キー | 下記の rows と scenes を使用。編集用キーは無効 |
| LIVE | Esc | 再生を続けたまま MOVE に戻る |
| 共通 | Space / [ / ] | 再生停止の切替・前ページ・次ページ |
| MOVE | Esc | Clips を閉じる。編集中やドラッグ中はまずその操作を取り消す |

上部にモードと「行 / 列」を表示する。移動先と再生中のセルは別々に表示する。Waffle の keys に `c = pf.clips.dock(id)` を加えると、上記アクションのコマンド ID で別ドックを開ける。Waffle にフォーカスが残ってもキーが Clips に届く。転送中は Tab で Waffle に戻り、再度 c で同じ Clips を操作する。Clips 自体にフォーカスがあるときの Tab は従来のセル移動。

### ドックのキーを変える

Actions 内で別名の Lua ファイルに次の例を保存し、Clips.lua の代わりに登録する。初期の 3 行を残し、4 行目に U・I・J・K・セミコロンを追加する例。

```lua
local dir = debug.getinfo(1,'S').source:match('^@(.+[/\\])')
assert(loadfile(dir..'Clips.lua')){
  rows = { '12340', 'qwert', 'asdfg', 'uijk;' },
  scenes = 'zxcvb',
}
```

- 各文字列は表示中の左から 4 セルと休符。scenes は列全体を操作する。省略したグループは初期設定を使う。rows を指定すると行の割り当てを丸ごと置き換える。`rows = { [12] = ' u' }` なら 12 行目の左から 2 番目だけが U。空白は飛ばす。`rows = {}, scenes = ''` で演奏キーをすべて外せる。
- ドックにフォーカスがある間はスクロール外の行も操作できる。半角の英数字と記号を使い、英字の大小は区別しない。重複と編集・ページ移動用の `8 9 H L M N O P Y [ ]` は起動時に検出する。Space は再生・停止、Tab はセル移動、Esc は終了。
- クリックと個別キーは他の行の選択を保つ。初回は各行の第 1 列が選択済み。

### 画面なしで演奏する

Actions 内に次の 3 行を保存し、アクションリストでキーや MIDI を割り当てる。音源や WAV の用意は[通常の Clips](../Design/Waffle.md#空のアレンジで試す)と同じ。録音や通常再生を止めてから使う。

```lua
local dir = debug.getinfo(1,'S').source:match('^@(.+[/\\])')
local clips = dofile(dir..'waffle/launcher.lua')
clips.launch(4, 2)
```

別の操作を登録するときは末尾の行を差し替え、別名で保存する。行はプロジェクト上のトラック番号、列はページに関係なく 1 から数える。

| 呼び出し | 効果 |
| --- | --- |
| `clips.launch(4, 2)` | 4 行目を 2 列目に切り替える。画面なしの新規演奏ではほかの行は休符 |
| `clips.scene(3)` | 全行を 3 列目の先頭から開始する。同じ列を指定しても先頭に戻る |
| `clips.stop(4)` | 次の小節から 4 行目だけ休ませる |
| `clips.stop()` | 演奏を終了し、一時 FX、ループ範囲、リピートとカーソルを復元する |

ドックが開いていればその選択を使う。ドックがなければ最初に再生したスクリプトが停止まで動き、ほかのアクションからの要求を受け取る。最初のスクリプト自体を再実行すると REAPER の再起動確認が出る場合がある。繰り返し同じキーで演奏するときはドックを先に開く方法もある。プロジェクトを切り替えると終了する。画面なしではトラックの追加・削除・並べ替えでも終了する。共有メモリを使うため同時に演奏できる曲は 1 曲。曲を保存する前に停止する。

ドックのエディター表示中、プリント中、通常再生中は外部からの新しい演奏予約を受け付けない。画面なしでは H の演奏履歴と Y のプリントは使えない。


## リズムを作る

Actions フォルダをまとめて置き、Rhythm.lua を登録する。テンポ・拍子マーカーのない固定 4/4 の曲で、停止中に通常トラックを 1 本選ぶ。Clips の画面は開かなくてよい。

Biscuit の MIDI モードなら `36,13,5,-1,5` で 13 分割にキックを 5 打、1 ステップ前にずらしてシーン 5 に入れる。最後の値を 0 にすると、編集カーソルから 4 拍の標準 MIDI アイテムを作る。セルへの保存は保存済みの曲で行う。既存のセルや重なるアイテム、0 打は書き込まずに止まる。各操作は 1 回で Undo できる。セル用の MIDI ファイルは Redo 用に Clips/Media に残る。

Lua からは Waffle.lua の dir 定義に続けて `local rhythm = assert(loadfile(dir .. 'Rhythm.lua'))` と置き、`rhythm(36, 13, 5, -1, 5)` で実行する。失敗を扱うには pcall を使う。

### Biscuit のパターンを書き出す

1. Actions 一式を置き、Biscuit.lua を登録する。テンポ・拍子マーカーのない固定 4/4 で停止し、通常のトラック FX 直下に Biscuit を 1 台置いたトラックを 1 本選ぶ。コンテナ内、入力 FX、テイク FX は対象外。
2. Biscuit.lua を実行する。0 は編集カーソルから 4 拍の MIDI アイテム、1 以上は同じトラックの Clips のシーン番号。セルに書く前に曲を保存する。重なるアイテムや使用中のセルは上書きしない。Undo / Redo は 1 回ずつ。
3. 書き出したノートを Biscuit で鳴らすときは **Source を MIDI** に切り替える。Pattern のままでは内蔵ステップが鳴る。書き出しは元のキット、パターン、Source を変更しない。

10 パート × 16 ステップの強弱をそのままベロシティにし、現在の Swing を偶数番目（2、4、…、16）の開始位置に反映する。長さは 32 分音符。Swing のオートメーションは追わない。Lua からは `assert(loadfile(dir .. 'Biscuit.lua'))(5)` でシーン 5 に送れる。

### 打点だけを使う

[リズム部品](waffle/rhythm.lua) は REAPER を起動せずに使える。Waffle.lua の dir 定義に続けて以下を実行する。

```lua
local rhythm = dofile(dir .. 'waffle/rhythm.lua')
local steps = rhythm.euclid(8, 3)       -- 0, 3, 6
local kick = rhythm.notes(36, 8, 3)     -- Biscuit のキック
local hat = rhythm.notes(42, 16, 7, 1)  -- 1 ステップ後ろへずらす
```

[ユークリッドリズム](https://ehess.modelisationsavoirs.fr/atiam/biblio/Toussaint-BRIDGES2005.pdf) の打点を均等に散らす。分割数は 1〜128、打数は 0〜分割数、回転は整数。打点は 0 始まり。notes は 4/4 の 1 小節を Clips のノート形式で返す。チャンネル 1、強さ 100、長さは半ステップ。0 打は休符で、空のままでは Clips に保存できない。セルや曲には自動で書き込まない。

開発時はリポジトリ直下で `lua tests/rhythm.lua beat.mid` を実行すると、3 パートを重ねた試聴用 MIDI を新規出力できる。Biscuit を MIDI モードにして読み込む。
