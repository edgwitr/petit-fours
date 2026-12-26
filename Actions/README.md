# Petit Fours Actions

Actions → Show action list → New action → Load ReaScript で使いたい Lua または EEL ファイルを登録する。
ショートカットは任意。既存のキーマップは置き換えない。

| ファイル | 操作 |
| --- | --- |
| [TrackSearch.lua](TrackSearch.lua) | 名前、番号、FX の条件でトラックを選ぶ |
| [TrackSets.lua](TrackSets.lua) | 選択したトラックの組み合わせに名前を付けて曲に保存する |
| [Rhythm.lua](Rhythm.lua) | 1 小節のユークリッドリズムを MIDI アイテムまたは Waffle の空セルに作る |
| [FavoriteFX.lua](FavoriteFX.lua) | 選択トラックのうち指定の FX がないものにだけ追加する |
| [SetFX.lua](SetFX.lua) | 選択トラックの同じ FX で一つのノブを同じ位置に揃える |
| [FXFlow.lua](FXFlow.lua) | 選択した各トラックの FX をコンテナの中まで処理順に一覧する |
| [Pantry Bank.lua](Pantry%20Bank.lua) | サンプラー・Baked Alaska・ラックの RPL を軽量版または配布用に変換する |
| [Pantry Save.lua](Pantry%20Save.lua) | 停止中に標準保存を実行し、Pantry の参照素材をその場で収集する |
| [Pantry Save As.lua](Pantry%20Save%20As.lua) | 標準の別名保存ダイアログで保存し、新しい保存先に参照素材を収集する |
| [Pantry Sync.lua](Pantry%20Sync.lua) | 保存済みの曲と Pantry の間で不足している WAV を補う |
| [Extract Media.lua](Extract%20Media.lua) | 保存済み RPP の埋め込み素材を選んで取り込む |
| [Waffle.lua](Waffle.lua) | 右ドックの Waffle で [MIDI と WAV](../Design/Waffle.md#空のアレンジで試す) を演奏・編集する。[通常曲](../Design/Waffle.md#通常の曲で試す) では選択に関係なく全トラックを表示する |
| [Flavours.eel](Flavours.eel) | 選択トラックを上からミント、ラベンダー、アプリコット、ベリー、スカイ、ピスタチオの順に色分けする。変更は一度の Undo で戻せる |
| [Petit Fours Touch and Assign.lua](Petit%20Fours%20Touch%20and%20Assign.lua) | 最後に操作した FX パラメータに REAPER 標準の LFO を設定する |

旧 Clips.lua の登録は [Waffle.lua](Waffle.lua) に移す。[移行方法](waffle/README.md#旧版からの移行) を参照。

## Pantry

Truffle・Rice Pudding・Rocky Road・Baked Alaska の直接ドロップとプリセットに対応する。Dobos Torte・Sweets 内の Baked Alaska と Sweets・Patisserie の Chocolate・Rice はドロップと曲の同期に対応する。Pantry Bank は Sweets・Patisserie・Dobos Torte のラック全体も変換できる。配布元を信頼できる素材だけを使う。REAPER リソースの `Scripts/petit-fours/` に Actions 一式を置き、Effects も同じ版に更新する。

1. 配布音色を使う場合は素材を埋め込んだ標準 RPL を **Pantry Bank** で選び、Yes で設定先（既定は `Data/Pantry/`） に展開する。入力と同じ場所にできた ` - Pantry.rpl` を FX の **＋ → Import preset library** で取り込む。以後は標準一覧で選ぶ。元の RPL と登録済みの音色は変換処理で変更しない。
2. **Pantry Sync** をセッションごとに一度実行する。自動起動する場合は下記の設定を起動用 Lua に追加する。Waffle とは別アクションで動作する。
3. 通常どおり保存する。停止中に同期させてから RPP と隣の `Media/` を一緒に渡す。受け手も同じ JSFX と同期を有効にする。既存の WAV は削除しない。
4. 音色を配布するときは軽量 RPL を **Pantry Bank** で選び、No で ` - Portable.rpl` を生成する。曲で変更したノブを含めるには変更後の音色を保存して標準機能で書き出した対応 RPL を使う。

```lua
local pf = reaper.GetResourcePath() .. "/Scripts/petit-fours/init.lua"
if reaper.file_exists(pf) then dofile(pf).setup { pantry = true } end
```

保存先を選ぶ場合は `Scripts/__startup.lua` の既存の setup 内で `pantry = true` を次のように書き換える。他の設定は残す。

```lua
pantry = { path = "/Volumes/Samples/Pantry" },
```

指定先は作成済みのフォルダーの絶対パス（900 バイト以内）。外付けドライブの未接続時に同名のフォルダーを作らない。変更時は既存の WAV を自分でコピーしてから REAPER を起動する。指定するのは素材庫の親となるフォルダーで、以下の子フォルダーは必要時に自動作成する。

| 用途 | 素材庫の中 | 曲の隣 |
| --- | --- | --- |
| Baked Alaska のドロップ IR | `IR/` | `Media/IR/` |
| Truffle・Rice Pudding・Rocky Road・Chocolate・Rice | `Samples/` | `Media/Samples/` |

ドロップした WAV は元の名前と音声識別子を組み合わせて保存する。たとえば `ベル Room 01.wav` の参照は `Pantry/Samples/ベル Room 01 - PF-a6f99911a40143cf.wav` になる。Media Explorer で元の名前を検索できる。親フォルダー名は含めず、使えない記号は置換し、名前部分は UTF-8 で最大 88 バイトに収める。手動で改名するとリンクが切れる。

同名でも音声が異なれば別ファイルになる。同じ用途で同じ音声を取り込んだ場合は最初に保存した名前を再利用する。元の名前が記録されていない埋め込み素材は、別環境での展開時に識別子だけの名前になる。用途はドロップ先で決まる。同じ音声を両方に使うと用途ごとに一つ保存する。以前の `Pantry/PF-….wav` もそのまま読み込む。旧ファイルは移動しない。任意の WAV をこのフォルダーに置いても自動登録されない。

`pf.setup { pantry = false }` は次の監視周期で自動取り込みと曲の同期を止める。設定を省略すると実行中の同期は変わらない。いずれもファイルは削除しない。停止後も同一セッション中は指定済みの保存先を読み込める。再起動後にカスタム保存先を使うにはパスを再指定する。既定の Data/Pantry は同期なしでも参照できる。同期停止中は曲の Media から自動復旧しない。

同期中に FX へ音声をドロップするか、Baked Alaska（Dobos Torte・Sweets 内を含む）の一覧で IR を選ぶと、取り込んだ範囲を WAV にして保存する。Truffle・Rice Pudding はモノラル、Rocky Road・Baked Alaska・Chocolate・Rice はステレオにも対応。同じ音声は再利用する。同時に 6 件まで受け付ける。Lua が少しずつ順番に受信し、照合済みの WAV だけを参照に切り替える。一覧から読み込んだ IR の送信中に保存すると、その時点で読み込み済みの IR 本体が曲に入る。完了後の保存で短い参照に切り替わる。1 か所への複数ファイルの一括投入には対応しない。同期停止中、6 枠が使用中、転送が 5 秒間進まない場合、書き込み失敗時は元ファイルへのリンクを残す。元ファイルを移動せず、復旧後に再ドロップする。一覧からの IR は Data からの相対参照が残るので、同じ候補を Read list で取り込み直す。

標準保存は通常 0.3 秒ごとに検出し、再生中は停止まで待つ。同期に失敗すると、約 1 秒、4 秒、16 秒の間隔で最大 3 回再試行する。未保存の編集があっても保存済みの曲を対象とし、再生中は停止まで待つ。最初と最後の失敗をコンソールに表示する。終了時にも把握済みの保存先を再確認する。初回保存・別名保存の直後に終了すると新しいパスを取得できないことがある。保存直後に編集を再開した場合も検出が遅れることがある。

**保存後すぐに曲を閉じる場合**は取り込み完了後に再生を停止し、上書きには **Pantry Save**、別名保存には **Pantry Save As** を使う。別名保存では新しい保存先を選ぶ。どちらも保存後に参照素材を収集してから戻る。標準のショートカットは変更しない。Lua からは `pf.pantry().save()`、別名保存には `pf.pantry().save(true)`。REAPER の保存後にコピーが失敗しても保存済み RPP は残る。元 WAV への直接リンクは収集対象外。

配布前は停止して Media を確認する。再同期は Pantry Sync の再起動、または `pf.pantry().project(path)` で保存済み RPP を指定する。未保存の変更、既存の絶対パス、通常の埋め込みは自動変換しない。Pantry Bank は同一製品の RPL 内で埋め込みと Pantry 参照が混在していても、指定した形式に揃える。Rocky Road のゾーンごと、ラックのサンプルと IR ごとに形式が異なってもよい。元 WAV への直接リンクは変換前に再ドロップで Pantry に取り込む。衝突時は上書きせず、同期エラーはコンソールに表示する。

## Lua で操作を組み合わせる

Actions フォルダの中身をまとめて REAPER リソースフォルダの `Scripts/petit-fours/` に置く。個人用 Lua をその外に保存し、アクションとして登録する。[init.lua](init.lua) を読み込むだけでは画面も常駐処理も起動しない。

```lua
local pf = dofile(reaper.GetResourcePath() .. '/Scripts/petit-fours/init.lua')
pf.setup {
  favorites = { hall = 'JS: Petit Fours Reverb - Pavlova' },
}
pf.fx.add('hall')
```

この別名は同じ Lua 内の追加・変更だけに有効。テーマ連動は起動時に別途設定する。

画面なしなら次のように検索の成功を確認してから変更する。空振りでも直前の選択が残るため、検索結果を確認せずに続行しない。保存した選択は `pf.tracks.sets('名前')` で呼べる。

```lua
local pf = dofile(reaper.GetResourcePath() .. '/Scripts/petit-fours/init.lua')
if pf.tracks.select('fx:Pavlova') then
  local n, err = pf.fx.set('room', 'Mix (%)', 0.25)
  if err then reaper.ShowMessageBox(err, 'Set FX', 0) end
end
```

### 個人設定から他の操作を呼ぶ

| 目的 | Lua の入口 |
| --- | --- |
| リズムを書く | `pf.rhythm(36, 8, 3, 0, 2)` で 2 列目のセルへ、最後を 0 にするとアレンジへ |
| Patisserie の音色を組む | [`pf.patch { ... }`](#patisserie-を-lua-で組む) |
| FX の処理順を調べる | `pf.fx.flow(track)` で一覧を取得。引数なしなら選択トラックをコンソールに表示 |
| 最後に触ったノブに LFO を設定する | `pf.fx.assign()` |
| 保存曲から素材を探す | `pf.media().scan(path, callback)` |
| Waffle を画面なしで鳴らす | `pf.clips.launch(2, 3)`、`pf.clips.scene(3)`、`pf.clips.stop()` |
| モーダル操作で Waffle を開く | 別のアクションで `pf.clips.open { modal = true }` |

入力欄を使う場合は独立したアクションから `pf.rhythm()`、`pf.fx.assign()`、`pf.tracks.sets()` を呼ぶ。

Flavours.eel は登録済みアクションのコマンド ID を使い、`pf.command(id)()` で実行できる。

## Patisserie を Lua で組む

部品に名前を付け、入力に相手の名前を書く。ケーブルの番号や並び順は書かない。

```lua
local pf = dofile(reaper.GetResourcePath() .. '/Scripts/petit-fours/init.lua')

pf.patch {
  osc    = { 'Butter', 'Saw' },
  env    = { 'Piping Bag', release = 330 },
  filter = { 'Chiffon Cake', audio = 'osc', cutoff = { 'env', 600 } },
  vca    = { 'Cream Puff', audio = 'filter', control = 'env' },
  out    = 'vca',
}
```

Patisserie が 1 台あるトラックを 1 本選んで実行すると、その音色を書き換える。Patisserie がないトラックを選んだときと、何も選んでいないときは、新しいトラックに作る。1 回の Undo で戻る。書いた部品だけの音色になり、画面で足した部品は消える。トラック FX 直下が対象で、コンテナ内、入力 FX、テイク FX は変更しない。

| 書くもの | 書き方 |
| --- | --- |
| 部品 | `名前 = { '部品名', ... }`。部品名は画面と同じ。最大 12 個 |
| 選択肢 | 部品名の後に `'Saw'`、`'Sync'`、`'Odd Harmonics'` のように画面の表記で書く |
| 入力とノブ | 画面の名前を小文字にし、空白を `_` にする。`cv_amount = 40`、`input_a = 'lfo'` |
| 同じ名前の入力とノブ | 数値ならノブ、文字列なら配線、両方なら `cutoff = { 'env', 600 }` |
| 2 番目以降の出力 | `'osc.raw'`、`'keyboard.pitch'`、`'keyboard.velocity'` |
| 鍵盤の Gate | Piping Bag、Cream Puff などは画面と同じく最初からつながる。切るには `gate = false` |
| Bowl | `mix = { 'osc', 'noise' }`。`out` を省くと Bowl が出力になる |
| Plate | `out`、`cv`、`gate` |
| Macro | `macros = { ['filter.cutoff'] = { 1, 40 } }` で Macro 1 を +40%。`macro = { 50 }` でつまみの位置 |
| 全体 | `level = -18`（dB）、`mode = 'Auto'`。省くと書き換え前の値が残る |
| 波形 | Muffin Tin は `points = { 1, -0.3, 0.7 }`（1〜16 個）。Pastry Brush は 64 個か `points = function(p) return 2 * p - 1 end`（p は 0〜1） |

Chocolate の In は Lua の予約語なので `['in'] = 10` と書く。Sugar と Filo の 2 つのメニューは `timbre`（0〜8）にまとまっていて、左の選択 + 3 × 右の選択。どちらも 0 から数える。

名前の間違い、範囲外の値、型の合わない配線、循環は、曲を変更する前に理由を出して止まる。端子、範囲、初期値は Effects の宣言から読むので、Effects/petit-fours も同じ版を置く。

### 画面で作った音色を Lua にする

```lua
pf.patch.save('/保存先/lead.lua')   -- 選択トラックの Patisserie を書き出す
pf.patch(dofile('/保存先/lead.lua')) -- 読み込んで適用する
```

初期値と違うところだけを書き出す。`order` は画面の並び順で、消しても音の配線は変わらない。`pf.patch.text()` は文字列で返す。保存は、この機能で書いたファイル以外を上書きしない。

サンプルと User 波形は Lua に書き出さない。同じトラックで書き換えるときは、1 台目の Chocolate の素材は 1 台目の Chocolate に、という順で引き継ぐ。素材を持つ部品を減らす変更は止まるので、先に画面で外す。

## FX のノブを揃える

選択したトラックに Pavlova がある状態で [SetFX.lua](SetFX.lua) を実行する。初期値の `room`、`Mix (%)`、`25` を確定すると、トラック直下の Pavlova 全台の Mix が 25% になる。スロット位置や FX の改名は問わない。未挿入のトラックには追加しない。戻すには Undo を 1 回。継続的な連動は作らない。

パラメーター名は単位を含めた完全一致。指定するのはノブの位置（入力欄は 0〜100、Lua は 0〜1）で、Hz や秒の実数値とは異なる。段階式の値は FX が丸める場合がある。対象にオフライン、同名パラメーター、エンベロープ、検出した LFO・リンク・音声変調があれば全体を中止する。マスター、入力 FX、コンテナ内部は対象外。戻り値は書き込んだ台数、失敗時は false と理由、キャンセル時は nil。

## アイテムと MIDI ノートを探す

どちらも REAPER 標準で使える。検索だけなら選択と分けて操作する。

- **アイテム** — View → Project Media/FX Bay → Media Items で Filter に名前の一部を入力する。Options → Filter on で検索対象を確認する。現在の選択を保って探すときは Mirror selection in bay and project をオフにしておく。一覧とアレンジの選択を連動させたいときだけオンにする。0 件なら Clear で条件を消す。
- **MIDI ノート** — MIDI エディターの Filter で Event type を Note にする。例えばスネアが 38 番なら、音程を 38〜38、ベロシティを 1〜64 にして弱い打音だけを探せる。長さや小節内の位置も指定できる。Show only events that pass filter で先に確認し、候補があるときだけ Set selection で置き換える。今の選択を広げるなら Add to selection、除外するなら Remove from selection。作業後は Filter をオフに戻す。

[REAPER User Guide 7.62 の MIDI フィルター（237〜238 ページ）](https://dlz.reaper.fm/userguide/ReaperUserGuide762x.pdf#page=237) も参照。

## 足りない FX だけを追加する

通常トラックを複数選び、[FavoriteFX.lua](FavoriteFX.lua) を実行する。`eq` は ReaEQ、`room` は Pavlova、`delay` は Millefeuille。[個人設定](#lua-で操作を組み合わせる)で別名を追加できる。REAPER のお気に入りフォルダとは独立した表。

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

選択した先頭トラックのバイパス中の FX だけを列挙する例。

```lua
local pf = dofile(reaper.GetResourcePath() .. '/Scripts/petit-fours/init.lua')
local rows, err = pf.fx.flow(reaper.GetSelectedTrack(0, 0))
if not rows then return reaper.ShowConsoleMsg(err .. '\n') end
for _, fx in ipairs(rows) do
  if not fx.enabled then reaper.ShowConsoleMsg(fx.path .. ' ' .. fx.name .. '\n') end
end
```

## トラックを探して覚える

各ファイルは単独で登録できる。SWS、Waffle、専用テーマは不要。[Octet.RPP](../Examples/Octet.RPP) では次のように試せる。

1. Track Search に `fx:bonbon` を入力して 8 トラックを選ぶ。
2. Track Sets で `+Wet` を入力する。次にプロジェクトを保存すると、各トラックの識別子が RPP に残る。
3. Track Search に `#2` を入力して移動し、Track Sets に `Wet` と入力すると 8 本に戻る。`-Wet` は登録の削除。上書きと削除は確認してから行う。

検索は空白で区切った全条件に一致する通常トラックを選ぶ。単語はトラック名の部分一致、`#番号` は 1 始まり、`fx:単語` は通常の FX チェーンの直下にある表示名の部分一致。英字の大小は区別しない。マスター、入力 FX、コンテナ内部は検索しない。セット名は 72 バイト以内。先頭の + と - は操作に使う。削除されたトラックは読み飛ばし、該当が 0 本なら現在の選択を保つ。自動録音待機など選択に連動する設定は REAPER に従う。

条件検索には `pf.tracks.select("berry fx:dobos")`、保存セットには `pf.tracks.sets("Wet")` を使う。

どちらも成功時は件数、該当なしは `false, メッセージ`、キャンセルや空入力は `nil` を返す。検索後に別の処理を続けるときは、結果が正の件数であることを確認する。

## テーマ連動

[Theme.lua](Theme.lua) は REAPER 内蔵 Lua で 0.25 秒ごとにテーマのファイル名を確認する。
`Petit Fours - Whipped Cream.ReaperTheme` または同名の ReaperThemeZip だけがライト表示になる。未設定時、別名保存したテーマ、その他のテーマは Chocolat 表示。
共有メモリ `PetitFoursTheme` の 0 番が表示フラグ（0 は未連動、1 は暗色、2 は明色）、1 番が二重起動を避けるための番号。音声処理やプロジェクトの保存データには触れない。

### 配布先で自動起動する

1. 配布元の Actions フォルダ内で `Theme Setup.lua` と `Theme.lua` を隣に置いたままにする。旧版から移行するときは `__startup.lua` も照合に使う。Scripts 直下に手動で上書きコピーしない。
2. REAPER の Actions → Show action list → New action → Load ReaScript から `Theme Setup.lua` を読み込み、選択して Run。表示された起動ファイルの場所を確認して Yes を選ぶ。
3. REAPER を再起動し、Options → Themes で Chocolat と Whipped Cream を切り替える。設定後は配布元のフォルダを移動しても起動できる。

設定先は実行中の REAPER が返すリソースフォルダの `Scripts/__startup.lua`。既存ファイルは同じ場所に `.petit-fours.bak`（重複時は連番）として保存し、先頭に区切り付きで連動処理を追加する。起動ファイルの構文や区切りに問題があれば書き込みを中止する。先頭にある旧版ローダーは末尾の追加設定を残して移行できる。既存の起動処理へ旧ローダーを手動で混ぜた場合はその部分だけを外してから使う。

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

## Extract Media

旧 Pantry.lua の登録は Extract Media.lua に入れ替える。media.lua は同じディレクトリに置き、アクション登録は不要。Lua からは `pf.extract()` で開く。

[Extract Media.lua](Extract%20Media.lua) は REAPER 7 標準の Lua だけで動作する。通常の再生や保存には登録不要。Baked Alaska・Truffle・Cream Horn の単体版で音色ごと繰り返し使う場合は、[標準プリセットに保存](../Guide.md#お気に入りを別の曲で使う) しておけば曲を探す手間も省ける。

1. 取り込み先の曲でアクションを実行し、素材が入った保存済みの RPP を選ぶ。元の曲を開く必要はない。
2. メニューで素材を選ぶ。番号は対象 FX の出現順。Chocolate と Rice が共有する同じバンクは一度だけ表示する。
3. 下表の取り込み先から選ぶ。新規トラックには素材だけを移し、音色設定は初期値を使う。追加は一度の Undo で戻せる。
4. 録音と IR は「Export float WAV...」で新しいパスに書き出せる。既存ファイルは上書きしない。IR は正規化前のデータを使う。

| 保存元 | 新規トラック |
|---|---|
| Truffle・Rice Pudding のモノ録音 | Truffle・Rice Pudding・Rocky Road |
| Sweets・Patisserie 内の Chocolate・Rice、Rocky Road の埋め込みスロット | Rocky Road。モノの場合は Truffle・Rice Pudding も選べる |
| Baked Alaska・Dobos Torte・Sweets の IR | Baked Alaska。処理する音をこのトラックへ送る |
| Cream Horn・Patisserie・Sweets の編集波形 | 選択すると直接 Cream Horn を追加 |

Rocky Road は 576,000 フレーム以内の素材を中央のド（MIDI 60）基準で全鍵に割り当てる。これを超える Truffle・Rice Pudding の録音はそのまま両者間で移せる。

対象は標準配置の FX が RPP に保存したデータ。外部リンク、ファクトリー波形、通常のメディアアイテムは対象外。元 WAV のタグ、切り詰めた部分、モノ化前の左右の音は復元できない。元の曲を保存し直した場合は一覧を開き直す。

## Waffle のキーと単独アクション

### セルの交換と録音

- 演奏中もファイルのあるセルを別セルにドラッグして移動・交換できる。右クリックの Undo live edit / Redo live edit で戻す。停止時にまとめて確定し、直後は標準 Undo / Redo を使う。演奏中の本体 Undo と保存は避ける。
- トラックの MIDI 入力を選択し、空セルを右クリック → Record MIDI → 1・2・4・8・16 小節。停止中は最初の音、Waffle 演奏中は次の小節頭から録音する。[対象と制限](../Design/Waffle.md) を参照。
- 演奏中に同じ音源で鍵盤を聴くには、再生前に MIDI 入力、録音待機、入力モニターを設定する。Waffle は MIDI バス 16 を使用する。
- MIDI セルを右クリック → Overdub MIDI。演奏中は対象セルの次の先頭から 1 周分、停止中は最初の音から 1 周分を重ねる。Esc でキャンセル。

### フォルダ単位で演奏する

REAPER で空の親トラックを一番小さい状態まで折り畳む。親行の S1〜S4 またはその行の演奏キーで、入れ子を含めて子だけをまとめて切り替える。ページを送れば S5 以降も使える。停止中はそのグループだけで開始し、演奏中は外側のループを保つ。Rest は子だけを休ませる。親行の強調は共通の選択先で、子の選択が分かれると消える。

親を展開すると通常のセル操作に戻る。親にアイテムやクリップ（リンク切れを含む）がある場合は常に通常の行として扱う。Lua の `clips.folder` は開閉状態を問わず使える。

### REAPER 本体の移動モード

任意の [Move.ReaperKeyMap](Move.ReaperKeyMap) で Main の標準アクションセクション Alt-16 を使う。常駐スクリプトは不要。Actions 一式を Scripts/petit-fours に置き、Main の b と Alt-16 の既存割り当てを確認し、Action List で現在の設定をエクスポートしてからキーマップを追加インポートする。既存のキーと重なる場合は先に配列を変更する。元に戻すには保存した設定を復元する。

| 場所 | キー | 動作 |
| --- | --- | --- |
| アレンジ | b | 移動モードに入る |
| 移動モード | j / k | 次 / 前のトラックを選択 |
| 移動モード | h / l | 再生位置を飛ばさず編集カーソルを前 / 後ろの小節へ |
| 移動モード | f / Space | Track Manager / 再生・停止 |
| 移動モード | w | [Waffle Keys.lua](Waffle%20Keys.lua) をフローティングで開く |
| 移動モード | i / b / Esc | セクションの上書きを解除 |

例として先頭行から b → j → w → l → Enter で 2 行 2 列目を演奏。Space で止め、Waffle の MOVE で Esc を押して閉じると本体の移動モードに戻る。そこで i を押すと通常操作に戻る。標準の入力欄や MIDI エディターには専用配列を追加しない。移動モードのまま録音や別作業に移る前に i で解除する。

### 移動と演奏を切り替える

次の短い Lua を新しいアクションとして登録する。通常の Waffle.lua は従来の演奏キーで起動する。同じプロジェクトで開く Waffle は一つだけ。

```lua
local pf = dofile(reaper.GetResourcePath() .. '/Scripts/petit-fours/init.lua')
pf.clips.open { modal = true }
```

| モード | キー | 操作 |
| --- | --- | --- |
| MOVE（起動時） | h / j / k / l | 左・下・上・右。再生は変えず、保存済みの曲では横方向にページをまたぐ |
| MOVE | `/` → 条件 → Enter | 次に一致するトラックの同じ列へ移動。再生や REAPER のトラック選択はそのまま |
| 検索中 | Backspace / Esc | 末尾を 1 文字削除 / 検索を中止。該当なしなら入力を修正できる |
| MOVE | n / Shift+N | 前回の条件で次 / 前の行を探す。端で折り返す |
| MOVE | Enter | フォーカス中のセルを演奏。空セルでは開始しない。他の行の選択は維持 |
| MOVE | i | LIVE に入る。再生は開始しない |
| MOVE | m / o / Shift+L / Shift+H | 編集・読み込み・長さ変更・演奏履歴をアレンジに書き出し |
| LIVE | 行とシーンの演奏キー | 下記の rows と scenes を使用。編集用キーは無効 |
| LIVE | Esc | 再生を続けたまま MOVE に戻る |
| 共通 | Space / [ / ] | 再生停止の切替・前ページ・次ページ |
| MOVE | Esc | Waffle を閉じる。編集中やドラッグ中はまずその操作を取り消す |

起動時に通常トラックを 1 本だけ選んでいればその行の 1 列目から始まる。複数選択・選択なしでは先頭から始まる。全トラックの行を保つ。右ドックでは最初に余白をクリックする場合がある。クリックを省くには `pf.clips.open { modal = true, dock = false }` または Waffle Keys.lua を使う。後者の LIVE は 4 行目に `uijk;` を追加する。

たとえば `/ba` → Enter → `l` → Enter で Bass の 2 列目を鳴らす。最初の Enter は移動だけ。Space で停止し、Esc で閉じる。検索は Track Search と同じく名前、`#12`、`fx:alaska` を空白で組み合わせる。MOVE のページ移動には `[` と `]` を使う。通常版の N は従来どおり次ページ。

上部にモードと「行 / 列」を表示する。移動先と再生中のセルは別々に表示する。Tab は次のセルに移動する。

### ドックのキーを変える

Actions 内で別名の Lua ファイルに次の例を保存し、Waffle.lua の代わりに登録する。初期の 3 行を残し、4 行目に U・I・J・K・セミコロンを追加する例。

```lua
local dir = debug.getinfo(1,'S').source:match('^@(.+[/\\])')
assert(loadfile(dir..'Waffle.lua')){
  rows = { '12340', 'qwert', 'asdfg', 'uijk;' },
  scenes = 'zxcvb',
}
```

- 各文字列は表示中の左から 4 セルと休符。scenes は列全体を操作する。省略したグループは初期設定を使う。rows を指定すると行の割り当てを丸ごと置き換える。`rows = { [12] = ' u' }` なら 12 行目の左から 2 番目だけが U。空白は飛ばす。`rows = {}, scenes = ''` で演奏キーをすべて外せる。
- ドックにフォーカスがある間はスクロール外の行も操作できる。半角の英数字と記号を使い、英字の大小は区別しない。重複と編集・ページ移動用の `8 9 H L M N O P Y [ ]` は起動時に検出する。Space は再生・停止、Tab はセル移動、Esc は終了。
- クリックと個別キーは他の行の選択を保つ。初回は各行の第 1 列が選択済み。

### 画面なしで演奏する

Actions 内に次の 3 行を保存し、アクションリストでキーや MIDI を割り当てる。音源や WAV の用意は[通常の Waffle](../Design/Waffle.md#空のアレンジで試す)と同じ。通常再生中は次の小節から参加し、停止中は編集カーソルから再生する。REAPER のリピート設定は維持する。

```lua
local dir = debug.getinfo(1,'S').source:match('^@(.+[/\\])')
local clips = dofile(dir..'waffle/launcher.lua')
clips.launch(4, 2)
```

別の操作を登録するときは末尾の行を差し替え、別名で保存する。行はプロジェクト上のトラック番号、列はページに関係なく 1 から数える。

| 呼び出し | 効果 |
| --- | --- |
| `clips.launch(4, 2)` | 4 行目を 2 列目に切り替える。通常再生へ参加するときは他の行がアレンジを続ける。停止中に画面なしで始めると他の行は休符 |
| `clips.scene(3)` | 全行を 3 列目の先頭から開始する。同じ列を指定しても先頭に戻る |
| `clips.folder(1, 2)` | 1 番のフォルダ内を次の小節で 2 列目に切り替える。入れ子の子も含む。親自身と外側の行、同じセルの再生位置は維持 |
| `clips.folder(1, 0)` | フォルダ内だけを休ませる。演奏全体は停止しない |
| `clips.arrange(4)` | 次の小節から 4 行目だけアレンジに戻す |
| `clips.stop(4)` | 次の小節から 4 行目だけ休ませる |
| `clips.stop()` | Waffle を終了して一時 FX を取り除く。途中参加なら本体の再生は続く |

ドックが開いていればその選択を使う。ドックがなければ最初に再生したスクリプトが停止まで動き、ほかのアクションからの要求を受け取る。最初のスクリプト自体を再実行すると REAPER の再起動確認が出る場合がある。繰り返し同じキーで演奏するときはドックを先に開く方法もある。プロジェクトを切り替えると終了する。画面なしではトラックの追加・削除・並べ替えでも終了する。共有メモリを使うため同時に演奏できる曲は 1 曲。曲を保存する前に停止する。

ドックのエディター表示中、プリント中、本体の録音中・一時停止中は外部からの新しい演奏予約を受け付けない。画面なしでは H の演奏履歴と Y のプリントは使えない。


## リズムを作る

Actions フォルダをまとめて置き、Rhythm.lua を登録する。曲の拍子に合わせて 1 小節を分割する。停止中に通常トラックを 1 本選ぶ。Waffle の画面は開かなくてよい。

Macaron の MIDI モードなら `36,13,5,-1,5` で 13 分割にキックを 5 打、1 ステップ前にずらしてシーン 5 に入れる。最後の値を 0 にすると、編集カーソルから 4 拍の標準 MIDI アイテムを作る。セルへの保存は保存済みの曲で行う。既存のセルや重なるアイテム、0 打は書き込まずに止まる。各操作は 1 回で Undo できる。セル用の MIDI ファイルは Redo 用に Clips/Media に残る。

Lua からは Lua の入口を読み込み、`pf.rhythm(36, 13, 5, -1, 5)` で実行する。失敗を扱うには pcall を使う。

### 打点だけを使う

[リズム部品](waffle/rhythm.lua) は REAPER を起動せずに使える。Actions フォルダを作業ディレクトリにして以下を実行する。

```lua
local rhythm = dofile('waffle/rhythm.lua')
local steps = rhythm.euclid(8, 3)       -- 0, 3, 6
local kick = rhythm.notes(36, 8, 3)     -- Macaron のキック
local hat = rhythm.notes(42, 16, 7, 1)  -- 1 ステップ後ろへずらす
```

[ユークリッドリズム](https://ehess.modelisationsavoirs.fr/atiam/biblio/Toussaint-BRIDGES2005.pdf) の打点を均等に散らす。分割数は 1〜128、打数は 0〜分割数、回転は整数。打点は 0 始まり。notes は 1 小節を Waffle のノート形式で返す。チャンネル 1、強さ 100、長さは半ステップ。0 打は休符で、空のままでは Waffle に保存できない。セルや曲には自動で書き込まない。

開発時はリポジトリ直下で `lua tests/rhythm.lua beat.mid` を実行すると、3 パートを重ねた試聴用 MIDI を新規出力できる。Macaron を MIDI モードにして読み込む。
