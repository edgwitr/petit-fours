# Petit Fours 開発ロードマップ

2026-12-16 棚卸し。以下の順序は提案。実装済みの機能と未決定の候補を分けて記録する。

新しいモジュールは[単体版で動作を確認してから各ホストへ組み込む](Effects/README.md#モジュールは単体版から作る)。Patisserie の追加可能な 14 種はすべて単体でも使用できる。

[Recipe](Effects/Recipe.md) に全製品の登録情報を集約済み。Studio、共通ラック、Patisserie のカタログと Charlotte のフィルター設定を生成する。共通ラック全 50 種の DSP 分岐、スロット初期化、遅延補正と外部入力の判定を生成。Patisserie と Charlotte の発音処理の分岐、音ごとの状態確保・初期化、Charlotte の行追加メニューも生成済み。Charlotte の既存 10 列はノブ、メニュー、変調の計算と範囲表示を共通定義から生成。追加行の個別変調とその保存は次の段階。

[単体版の生成](Effects/README.md#単体-jsfx-の生成) は 25 種を移行済み。ID 33〜50 は各 FX の DSP を単体とラックから直接呼ぶ。残り 54 種は段階的に移行する。特殊な描画や音声処理は EEL2 で保つ。

## いまの到達点

| 製品 | できること | 次に解きたい制約 |
| --- | --- | --- |
| Patisserie | 14 種を共通 12 枠に配置。MIDI 8 声と Auto 1 声。CV Gate、絶対音程、音階補正 | 外部操作は Plate、Theme、Voice mode |
| Charlotte Preview | 16 行の GENERATORS、6 枠の RACK、発音後の Assort FX | 変調表の対象は Osc A・B、最初の Noise と Sift、Output。追加した行の個別変調が限られる |
| Assort | 50 FX、4 レーン、直列・並列、8 マクロ、最大 6 LFO | FX パラメータごとに変調元を 1 つ選ぶ。ステップや演算をラック内で組めない |

## 次の開発順案

1. **完了 ｜ Patisserie の登録・端子・パラメータ定義を共通化**
   [9 種の部品定義](tools/recipe.py) から追加メニュー、入出力の信号種別、入力名、ノブと選択肢、初期値、保存値の検査を生成。REAPER で 159 項目と 11 部品のデモの再保存を確認した。
2. **完了 ｜ Patisserie の入出力を端子ごとに配線**
   [Marbling](Examples/Marbling.RPP) で Fold の音声 A・B と Blend、鍵盤の Gate・Pitch・Velocity を使用。REAPER で 183 項目と新旧デモの再保存を確認した。枠数の変更は実例と負荷を見て決める。
   [Clockwork](Examples/Clockwork.RPP) で MIDI に依存しない発音と CV Gate を追加。[PearlDrift](Examples/PearlDrift.RPP) で絶対音程と Quantizer を追加。[SugarPulse](Examples/SugarPulse.RPP) で Clock、Comparator、Sample & Hold を組み合わせた。
3. **Charlotte の追加行も演奏できるようにする**
   安定した行 ID とパラメータで変調先を指定する。2 台目の Sift だけに Macro を割り当て、移動・削除・再読込で別の行に移らないことを確認する。その後 Cinnamon、Flour の色と Tone、Palmier を候補にする。Slice と Granita はサンプルの保存と共有を設計してから。RACK 側の発振器と GENERATORS の役割も整理する。
4. **Assort と Charlotte の FX 変調を広げる**
   両方が使うラックに Wafer、Icing、Ratio を導入する。最初の目標は、Wafer と Macro の積で Sift の Cutoff を動かし、両ホストで同じラックを再現すること。Random / Hold の保持処理は単体版・Charlotte・Patisserie で共通化済み。
5. **作った音を演奏・共有する**
   Patisserie のマクロ割り当てと少数の FACTORY パッチを検討する。空の Init を残し、各パッチで一つの配線技法を聴き取れるようにする。単体版、各ホスト、Studio の接続をデモで検証する。

## 別枠の候補と保留事項

| 対象 | 現状と判断材料 |
| --- | --- |
| Biscuit | Crisp / Deep とパッド別指定は実装済み。追加音色やキットを検討。MIDI と Pattern の区別を維持する |
| Ganache | IR は変換後 32768 サンプル、ステレオ素材はモノ合成。長い IR とステレオ対応を別々に計測する |
| Waffle / Studio | Waffle は [レイアウト案](Themes/README.md) まで。Touch & Assign と Mod links は実装済み。新しい操作に価値がある場面を選び、短ループの格子 UI は低優先に置く |
| Sprout / Mint / Bloom | Sprout の軽さを維持。Bloom は Mint と異なる演奏・音作りの軸が決まるまで凍結 |
| 導入と検証 | [実機確認リスト](GUI-CHECKS.md) を消化する。作業用 RPP と配布デモを分け、現行の配線を再読込して比較する |

[FX 計画](Effects/FX.md) の第 1〜11 段階は基本機能を実装済み。音ごとの処理は発音部、長い残響などは発音後のラックを優先する。

## Patisserie で完了した部品

- [x] **Flour / Noise**　Soft、White、Air を切り替え、ボイスごとに独立したフィルターでノイズを生成する。
- [x] **Cinnamon / Wavetable**　テーブルを共有し、位相をボイスと部品ごとに分ける。Pitch と Position を個別に変調できる。
- [x] **Sift / Filter**　音声とカットオフ変調を受け、鍵盤の各音を独立して処理する。
- [x] **Whisk / Clock・Cutter / Comparator・Sprinkle / S&H**　拍や CV で値を取り込んで次の立ち上がりまで保つ。
- [x] **Pearl / Quantizer**　CV を 4 種の音階に合わせ、Sugar と Cinnamon の Absolute に送る。
- [x] **Fold / Crossfade**　2 音の混合比をボイスごとに変調する。
- [x] **Ratio / Math**　2 つの変調を符号付きで演算し、複数の変調先や別の Ratio に送る。
- [x] **Wafer / Step・Icing / Draw LFO**　単体版と Charlotte の共通エディタで 1〜16 ステップと 64 点を編集し、Note / Song を選択する。

Flour と Cinnamon の単体版は MIDI と ADSR を残し、Patisserie では共通の発音処理だけを使う。聴き比べは [GUI-CHECKS.md](GUI-CHECKS.md) にまとめた。
