# Petit Fours 素材保存の実験

2026-12-19、macOS arm64、REAPER 7.86、ベース be37941。製品の保存形式に変更なし。配布用プラグインではない。検証専用のポータブル環境だけで実行する。

[続編の実機比較](transfer/README.md) で JSFX 素材専用トラック、C++ の EEL VM 経由転送、曲内の Effects を検証した。

## 比較

同じ 48 kHz、16 bit、モノ、1 秒の WAV（96,044 バイト）を 1 トラックの JSFX 2 台に渡した。どちらも 48,000 点を検算し、後段の出力を 24 bit ステレオでレンダー。先頭から左右の全サンプルを生成式と比較した。比較するのは PCM で、WAV のメタデータは含まない。FX 画面は開かない。

| 検証名 | 永続化と転送 | 保存した RPP のバイト数 | 移動後の復元 | 転送用 Lua なしの即時レンダー |
|---|---|---:|---|---|
| embedded | 各 JSFX に float32 を保存 | 555,266 | 一致 | 一致 |
| lua | SetProjExtState に WAV を分割保存、Lua から gmem | 196,441 | 一致 | 無音 |
| folder | 曲の Library から Lua が Data にコピー | 3,216 | 一致 | 無音 |
| bank | C++ のプロジェクト領域に WAV 1 本、ロード時に Data へ展開 | 203,335 | 一致 | 一致 |
| bus | C++ のプロジェクト領域から一時 ExtState、Lua、gmem の順で転送 | 203,333 | 一致 | 無音 |
| file | C++ でファイル登録、曲の Media から Data にコピー | 3,252 | 一致 | 一致 |
| hybrid | file と同じ WAV ＋ 各 JSFX に 64 点の波形 | 4,072 | 一致 | 一致 |

file と hybrid は別名保存後、ほかは最初の保存後のサイズ。外部 WAV と一時キャッシュは除く。embedded は 32 bit を 2 台分、bank 等は 16 bit WAV を 1 本分保存し、符号化も異なる。サイズ比をそのまま重複排除の効果とみなさない。hybrid は製品の pf_wave_file で編集点を検算。出音の比較は各方式とも WAV のみ。

- 初回と移動後は準備を最大 1 秒待ち、パラメータを 5 回変更、Undo で 4、Redo で 5 に戻ることを確認後レンダー。移動時は原本と旧ディレクトリを退避し、Data キャッシュを削除、REAPER を再起動。即時試験は別起動で再びキャッシュを外し、ロード後に出力先だけ指定してレンダーした。Lua はこの回も試験の進行に使う。転送処理は呼ばない。
- bank のプロジェクト保存コールバックは通常保存で 200,121 バイト、Undo 用で 14 バイトを書いた。後者は固定の参照マーカーだけ。5 編集後の履歴表示は 0.00/256 MB。表示の丸めがあり、履歴全体が 14 バイトという意味ではない。素材の差し替え、複数 ID の寿命、履歴保存後の再起動は未検証。
- file_in_project_ex2 の登録で、アイテムなしでも Project Bay に tone.wav が現れた。FX 親情報を渡していないため Track -9、offline 表示。Save As の Copy all media は Media/PFMedia/、Bay の手動コピーは Media/ に保存。いずれも保存前に名前変更通知があり、コピーはバイト一致。移動後の両経路で PCM 一致。別名保存直後の曲切替で Bay に旧パスが一時表示された。登録解除と実 FX への関連付けは要検証。
- 拡張とキャッシュを外すと embedded、lua、folder は転送用 Lua を含む試験で一致。bank は未認識の PF_LAB 警告、無音。別ファイルに再保存すると 203,335 バイトが 3,194 バイトになり PF_LAB が消えた。**独自領域だけに原本を置くと、未導入環境での保存で失う危険がある。**
- 別途、eel_gmem_attach の返すメモリを C++ 側で直接操作する試作は、一時環境でクラッシュ 1 回と異常値を観測。クラッシュ原因までは特定していない。直接操作コードは破棄した。bus は公開 API を介した別方式。
- C++ は [公開ヘッダー](https://github.com/justinfrankel/reaper-sdk/blob/main/sdk/reaper_plugin.h) の必要部分を参照した最小 ABI 宣言でビルド。SDK 一式を取得できなかった。出荷するなら公式ヘッダーでのビルド、署名、各 OS の検証が必要。キャッシュ名、素材名、サンプル形式、配置、転送先は試験用に固定。任意の曲、異なる素材を持つ複数タブ、未保存曲、競合、失敗からの復旧には対応しない。

## ポータブル環境の準備

Pantry や IR の試験には初回設定までを共用し、以降は各試験の手順に従う。

空の一時ディレクトリに REAPER.app をコピーし、その隣に reaper.ini を作成する。初回起動でポータブル版と確認し、オーディオデバイスを選び、空のプロジェクトで終了する。通常の REAPER は同時起動しない。以下はこのディレクトリから実行する。

```sh
lab=$(mktemp -d /tmp/PFHost.XXXX)
cp -R /Applications/REAPER.app "$lab/"
printf '[REAPER]\n' > "$lab/reaper.ini"
open "$lab/REAPER.app"
```

## 再現手順

素材保存の比較スクリプトは検証を終えて削除した。再現には [試作を含む版](https://github.com/edgwitr/petit-fours/tree/9e384a2f2b590ca8512652bbe1331a10d72992f7/tests/media_lab)（`9e384a2`）のリポジトリ一式を使う。初回設定後に終了してから旧版の tests/media_lab で `python3 prepare.py "$lab"` を実行する。

1. コピーしたアプリを起動。起動スクリプトは約 9 秒後に空のタブで始まる。results/warm/run.log の done を確認。file.RPP が開いた状態で Save project as を使い、cases 内に Relocated.RPP として保存。Create subdirectory と Copy all media をオン、変換と移動はオフ。
2. cases/file.RPP を開き直し、Project Bay の Source Media で tone.wav を右クリック。Move/copy file → Copy file to project media directory。保存。cases/hybrid.RPP を開き、手順 1 と同じ設定で Mixed.RPP を別名保存。毎回、検証後は空の新規曲にしてから終了する。
3. `python3 verify.py "$lab" warm --next` で照合と移動を実行。再起動し、results/cold/run.log の done を確認して終了。最後の検証曲の未保存編集は破棄。
4. `python3 verify.py "$lab" cold --next` で拡張を外す。再起動して検証用 bank の警告を確認。results/bare/run.log の done 後に終了。原本には上書きしない。
5. `python3 verify.py "$lab" bare --next` で拡張を戻し、転送をしない試験に変更。再起動し、phase が done になったら終了。`python3 verify.py "$lab" immediate` で確認する。

各段階は新規の検証出力を前提とする。再試験には別の空のポータブル環境を使う。試験の JSFX は決まった波形を出すため、手動再生や実際の曲での使用は避ける。
