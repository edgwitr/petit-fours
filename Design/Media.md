# Petit Fours の素材を曲と一緒に持ち運ぶ

2026-12-18 検討記録。製品への適用は[ロードマップ](../ROADMAP.md)で追う。

**取り込んだ音は曲の一部とする。** 同じ版の Petit Fours を導入した環境で、元の作業環境に依存せず、RPP と曲のメディアフォルダを一緒に移せば再生できることを目標にする。対象は Petit Fours が内部で使う素材。REAPER の通常のメディアアイテムや他社製 FX は各自の管理に従う。

## JSFX でできること

- [File I/O](https://www.reaper.fm/sdk/js/file.php) の `file_open` は通常ファイルの読み取り用。絶対パスを指定できる。相対名の通常の検索先はエフェクトの場所と JS Data。ファイルスライダーも [REAPER/Data のサブディレクトリ](https://www.reaper.fm/sdk/js/js.php)を使う。現行の Relative や amp_models も別環境では元の素材が要る。
- [@serialize](https://www.reaper.fm/sdk/js/js.php) のハンドル 0 へ `file_var` と `file_mem` で値と配列を書ける。保存時の数値は 32 ビット。音声ファイルのコンテナ、タグ、元のビット深度の保全は目的に含めない。
- [export_buffer_to_project](https://www.reaper.fm/sdk/js/advfunc.php) は描画部から音声を書き出して曲にアイテムを挿入する。ドロップで編曲を変更しないため採用しない。公開 JSFX API に RPP の場所を取得し、任意のファイルをコピーし、移動後に RPP 基準で解決する一連の機能は確認できなかった。
- [ReaScript](https://www.reaper.fm/sdk/reascript/reascripthelp.html) の GetProjectPathEx は録音先を返す。RPP の親と一致する保証はない。外部管理を再検討するときは未保存曲、別名保存、複数タブ、移動後の解決も必要になる。録音先は素材のコピー先候補であり、移動後の参照解決には使えない場合がある。

## 保存する最小単位

ファクトリーは引き続きコードで生成する。ユーザー素材は再生・再編集に必要なデータをインスタンス内で共有し、上限を超えた場合も自動で外部参照に切り替えない。

| 対象 | 現在 | 埋め込む場合の容量の目安 |
| --- | --- | --- |
| Cinnamon | 編集点を埋め込み | 維持。最大 25 × 64 点と管理値 |
| ホスト内 Slice | 使用中の素材を埋め込み | 維持。最大 4 × 192,000 × 2、約 5.86 MiB |
| 単体 Slice・Granita | 初期は埋め込み。リンク可 | モノ 768,000 サンプルまで、約 2.93 MiB |
| Tiramisu | 初期は埋め込み。リンク可 | 参照中の追加素材を各 1 回。最大 7 × 576,000 × 2、約 30.76 MiB |
| Ganache 単体・Assort・Charlotte | 外部パスまたは一覧 | 1 インスタンスに IR 1 本。393,216 × 2 で 3 MiB |

PCM は 1 値 4 バイトで、管理値と RPP の文字列化を除く。全台分が加算される。複数台での操作負荷とバックアップの影響は未測定。

## Undo の実測と判断

2026-12-18、macOS、REAPER 7.35。[undo_media.py](../tests/undo_media.py) で Tiramisu の保存処理と変更通知を使い、48 kHz・ステレオ・576,000 フレームの疑似乱数素材を 7 本生成。各条件を新しい無音の曲で試し、FX チェーンを 1 回閉じた直後の Undo History を読んだ。履歴上限は 256 MB。件数は Edit FX のみ、容量は初期状態と Close FX chain を含む画面表示。

| 条件 | Edit FX | Undo 表示 |
| --- | ---: | ---: |
| 一括取り込み | 1 | 82 MB |
| 取り込み＋パン 5 回、12 描画フレーム間隔 | 3 | 164 MB |
| 同上＋素材 1 本を差し替え | 4 | 205 MB |
| 取り込み＋パン 5 回、48 描画フレーム間隔 | 6 | 288 MB |

PCM を変更しないパンでも独立した履歴 1 件あたり約 41 MB 増えた。短い間隔では操作がまとまる場合がある。表示値はプロセスの実メモリ使用量と区別する。上限超過後の履歴整理は未検証。

### どの操作で増えるか

同じ環境で、上の Load を保存して閉じ、検査用 FX を --clean で外してから `python3 -B tests/undo_media.py --scope /path/to/UndoMediaLoad.RPP` を実行。4 曲とも同じ素材を復元した状態で開始。48 描画フレーム間隔で 3 件の編集を確定し、表示中の FX チェーンを一度閉じた。再保存した 4 曲の Tiramisu の JS_SER は 32,259,448 バイトで SHA-256 が一致した。

| 編集内容 | 履歴の合計表示 |
| --- | ---: |
| 編集せずトラック 1 の FX を閉じる | 82 MB |
| Tiramisu の通常スライダーを変更 | 205 MB |
| 同じチェーンの軽量な別 JSFX を変更 | 205 MB |
| トラック 2 の同じ軽量 JSFX を変更し、トラック 2 の FX を閉じる | 41 MB |

トラック 1 に対する操作では、他の FX の変更でも 1 件あたり約 41 MB 増えた。別トラックの操作では初期状態 1 個分に収まった。これは REAPER 7.35 の表示からの観測で、内部の差分形式や全操作の保存単位を断定しない。

[JSFX の保存仕様](https://www.reaper.fm/sdk/js/js.php)では読み書きを判定できるが、通常保存と Undo 保存を区別する公開フラグは確認できない。[sliderchange と slider_automate](https://www.reaper.fm/sdk/js/advfunc.php) は変更の通知方法を選べる。通常スライダーへの置き換えだけでは今回の負荷は下がらない。素材と操作部を同じチェーンの別 FX に分ける案も採らない。

**大容量素材の Embedded 専用化は保留。** 一操作につき変更確定時に 1 回通知する方針を守る。通常の編集を Undo できなくする対策は採らない。次はリンク状態と複数台の配置を比較する。持ち運びのための保存と制作中の履歴負荷を両立できるまで既存のリンク機能を残す。

## REAPER のメディア収集と JSFX の境界

[media_collect.py](../tests/media_collect.py) で、無音の試験曲に Linked の Slice を 2 台置いた。macOS、REAPER 7.35 の Save project as で Copy all media into project directory を有効にし、移動・変換・トリミングは無効にした。保存前は両方で波形と 1.00 s を確認。原本フォルダを退避し、コピーしたフォルダを移して開き直した。

| 参照 | コピー先 | 移動後 |
| --- | --- | --- |
| 通常アイテムの Shared.wav | Media/Shared.wav に原本と同じバイト列 | アイテムは復元 |
| Slice 1 の同じ Shared.wav | 上記のコピーが存在。JS_SER には元の絶対パス | Missing file |
| Slice 2 専用の SliceOnly.wav | コピーなし。JS_SER には元の絶対パス | Missing file |

ファイルの収集と、保存先を変えた後の参照更新は別の仕事になる。通常アイテムを追加するだけでは後者が残る。実測した製品は Slice のみ。ほかの音源に同じ結果を仮定して検査を省略しない。

### 選択肢

- **通常アイテムと Project Bay**　[ユーザーガイド](https://www.reaper.fm/userguide.php) の Source Media には Retain で素材を残せる。いずれも Slice 内の参照との対応が必要。無音のトラックは編集対象と曲長を増やし得る。保管のためだけには追加しない。Project Bay の収集挙動は未測定。
- **ReaScript**　[公式 API](https://www.reaper.fm/sdk/reascript/reascripthelp.html) の EnumProjects で RPP 名、GetMediaItemTake_Source と GetMediaSourceFileName で通常アイテムの元ファイルを取得できる。RS5k の FILE や ReaVerb の ITEM は製品別の機能。自作 JSFX の素材も同様に取得できるとは限らない。単発アクションで収集と移動後の再接続を分ける場合は、JSFX と素材 ID・参照先を交換する手段が要る。常駐処理や RPP の文字列置換を前提にしない。
- **ネイティブ拡張**　[公式 C/C++ SDK](https://github.com/justinfrankel/reaper-sdk/blob/main/sdk/reaper_plugin.h) の file_in_project_ex2 にはプロジェクト別のファイル登録・解除、リネーム通知、希望サブフォルダの指定がある。ProjectStateContext には PROJSTATECTX_UNDO_REDO と PROJSTATECTX_SAVE_LOAD がある。これらは拡張側の仕組みで、JSFX の @serialize には直接渡されない。登録だけで素材のコピーや JSFX のパス更新まで完了するかは未検証。OS ごとのビルド・配布、拡張がない環境での挙動も評価する。

### 次の試作案

1. Factory はコード生成、Cinnamon は編集点を保存。大きな PCM は曲の Media 以下に置き、曲ごとに同じ素材を一度だけ管理する案を優先。現行の保存形式は維持する。
2. **標準の別名保存に追従できるか**を 1 本の WAV と 1 台の Slice で検証する。候補はネイティブ拡張の登録とリネーム通知。プロジェクト相対の所在と素材 ID を対応させ、移動後に実パスを JSFX に渡す。UI を一度も開かず初回発音・オフラインレンダーまで届くかを先に調べる。事前の再接続操作や追加インストールが必要なら、JSFX 単体で完結する場合と区別する。
3. 別名保存時のコピー・改名、同名異内容、未保存曲、複数タブ、Undo での登録解除と再登録、使用中ファイルのクリーンアップ保護を検査する。原本は削除せず、異なる同名ファイルへの自動接続を避ける。追加の導入負担が大きい場合は、配布時だけの収集と移動後の明示的な再接続を比較する。

## 実測と合格条件

[portable_ir.py](../tests/portable_ir.py) は無音の検査用 FX。REAPER 7.35、macOS で RPP と同じ場所の WAV は相対名で開けず、絶対パスで開けた。48 kHz、ステレオ、393,216 フレームで状態は 3,145,740 バイト、RPP 内の符号化部分は空白込み 4,522,008 バイト、試験曲全体は 4,524,707 バイト。元 WAV の名前を変え、RPP だけを別フォルダにコピー。両方のパスが開けない状態で全長を読み、正規化と FFT 構築を実行し、再保存した状態は元とバイト単位で一致した。

これは埋め込み経路の検査。製品版では単体と両ラックで、未保存から初回保存、別名保存、別環境への移動、オフラインレンダー、Undo / Redo、44.1・48・96 kHz の切り替えを試す。元 WAV と Data を外し、同名の別音声を置いても再生が変わらず、保存状態に絶対パスが残らないことを確認する。Charlotte は Slice と Cinnamon の有無を組み合わせ、各素材の復元と保存順を照合する。
