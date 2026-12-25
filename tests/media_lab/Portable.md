# 曲内の JSFX と相対参照

2026-12-23、macOS arm64、REAPER 7.86。検証用。製品の保存形式やノブは変更していない。

**フォルダごと運ぶ場合は成立した。** Truffle と Rice Pudding をそれぞれ 1 ファイルにまとめ、曲の `Effects/` 直下に固有名で置く。そこから `Samples/Test.wav` を読む。再生に Lua や C++ は使わない。標準の Save As で Copy all media を有効にしても、別の空フォルダにできたのは RPP だけだった。現段階では既定方式にしない。

## 同じ WAV の比較

48 kHz モノ 768,000 フレーム。各 1 台、MIDI 60。後段 Peanut Brittle の Bits を 7 → 8 → 9 → 10 と 3 回変更した。各編集を Undo_BeginBlock2、TrackFX_SetParam、TrackFX_EndParamEdit、Undo_EndBlock2（フラグ 2）で確定。全条件で初期状態と 3 件の履歴を確認した。単位は Undo History の表示で、0.00 は丸めを含む。実メモリは未測定。

| 音源 | 保存 | 初期 → 編集後（MB） | 再保存した RPP（バイト） |
| --- | --- | ---: | ---: |
| Truffle | Embedded | 3.9 → 15 | 4,420,089 |
| Truffle | 曲内 Linked | 0.00 → 0.00 | 4,103 |
| Rice Pudding | Embedded | 3.9 → 15 | 4,420,093 |
| Rice Pudding | 曲内 Linked | 0.00 → 0.00 | 4,108 |

外部の float WAV は 3,072,044 バイトで両音源が共有。曲内 JSFX は各約 30 KiB。レンダーは先頭 1 秒、48 kHz、24 bit、ステレオ。初期、3 編集、Undo、Redo ごとに同じ製品の両方式で PCM が全バイト一致。REAPER 終了後にフォルダを移動し、再起動して両 Local 版の保存先を開いても Redo と一致。Peanut Brittle は通常インストール版を使用。別 OS や Petit Fours 未導入機は未検証。

別の試験で通常版 Truffle 自身の Level を −15 から −18 dB へ 3 回変更した。Embedded は 3.9 → 15 MB、絶対パスの Linked は 0.00 → 0.00 MB。初期、編集後、Undo、Redo の音が方式間で一致した。原本の移動後は絶対パスのままだと無音。

### 再測定

既存曲を使わず、リポジトリ直下で Lua 5.4 の検査を実行する。生成先は毎回新しく作る。

```sh
lab=$(mktemp -d)
mkdir -p "$lab/Effects/Samples"
lua tests/media_lab/portable.lua "$lab"
printf '%s\n' "$lab"
```

1. 通常版 Petit Fours のある REAPER で各 RPP を開く。Full が埋め込み、Local が相対参照。Edit → Undo History の初期値を読む。FX ウィンドウを開閉すると別の履歴が入るため避ける。
2. 後段 FX のインデックス 1、パラメータ 0 を上の条件で変更し、初期と編集後、Undo と Redo 後をそれぞれ別ファイルにレンダー。先頭 1 秒の PCM を照合する。
3. Local の各曲を同じ場所に保存し、終了後に親フォルダごと移動して再度比較する。別途、Truffle の Local を空フォルダに Copy all media で別名保存し、JSFX と WAV の有無を調べる。原本は残す。

## プリセットの展開と素材の交換

通常の Truffle で埋め込み A を標準プリセットに保存。別の曲で TrackFX_SetPreset を使い、その状態の RPP を [media.lua](../../Actions/media.lua) の scan と export で float WAV に展開した。検証用 Lua で単一 FX のトラックの JS 名と JS_SER を曲内版と相対リンクに変更し、同じ設定で A と B を別名保存した。曲内版は直下に置いた本体と共有 include 一式。テスト用プリセットを削除し原本を退避、曲フォルダを移動して REAPER を再起動。両曲とも対応する埋め込み基準と一致した。元の標準プリセットの自動展開機能はまだない。

別の曲内版で A → B → Undo → Redo の PCM は A → B → A → B。さらに Level を 3 回変更しても履歴は 0.00 MB のまま。異なる 2 曲で同じ相対名に異なる音を置き、両タブを開いた状態でも各曲の音と一致した。素材は上書きせず、古い参照先も残した。

## 配置と参照解決の対照

- [file_open の探索規則](https://www.reaper.fm/sdk/js/file.php) を踏まえ、曲の Effects 直下に固有名の本体を置くと同階層と下位フォルダは成功。親をたどる ../Media は無音。Effects のサブフォルダに固有名の本体を置いた条件では FX 未検出の警告。インストール版と同じファイル名を使った条件も無音。通常版の Media/… と Effects/Samples/… も無音。探索順の一般則は断定しない。
- 曲内の WAV を通常アイテムにも使うだけでは Truffle の切れた参照は直らなかった。バイパスした RS5k の FILE0 は移動に追従した。通常アイテムあり・なしとも、Truffle の参照を Lua でそのパスに更新すれば A と一致した。RS5k の追加だけでは無音。
- RS5k もアイテムもない曲で [resolve_fn2](https://www.reaper.fm/sdk/reascript/reascripthelp.html#resolve_fn2) に移動前の絶対パスと Media を渡すと移動先が戻った。更新後は A と一致。一方、同名・同じ長さの別素材 B を置いた対照でもそのパスが戻り、B が鳴った。名前や長さだけで自動修復しない。

## 判断と残る課題

- **第一候補は手動で選べる曲フォルダへの書き出し。** 通常版の音色と曲を保持し、別の新規フォルダで変換を検証する。生成する実行コードは信頼できる手元の製品から作る。既存 JSFX を上書きしない。固有名によるプリセット一覧の分離、更新の固定、元の FX と配線・オートメーションの維持、別名保存時の再収集が課題。曲内 Linked のまま保存した音色には WAV が含まれないので、標準版の埋め込みへ戻す経路も必要。
- **標準の別名保存が必須なら** [以前の C++ 登録試験](README.md) の file_in_project_ex2 を再検討する。登録とコピー通知だけでは JSFX の読み込み先は変わらない。全 OS の配布と拡張なしでの復元を要検証。今回 C++ は再ビルドしていない。
- **RPP 単体なら** 小さい波形は埋め込みを維持。大容量の [別トラックと gmem](transfer/README.md) は他タブから欠損素材を拾った。プロジェクト拡張データは Lua の準備前に無音になった。どちらも曲の取り違えや起動順の条件を解消するまで保留。
