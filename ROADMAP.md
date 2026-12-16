# Petit Fours 開発ロードマップ

2026-12-16 棚卸し。以下の順序は提案。実装済みの機能と未決定の候補を分けて記録する。

## いまの到達点

| 製品 | できること | 次に解きたい制約 |
| --- | --- | --- |
| Patisserie | 9 種を共通 12 枠に配置。表示順から独立した配線。Note / Song 対応の Wafer と Icing | 1 部品の入力は最大 2 つ。MIDI Gate と音程は鍵盤に依存し、外部から触れるのは Plate と Theme |
| Charlotte Preview | 16 行の GENERATORS、6 枠の RACK、発音後の Assort FX | 変調表の対象は Osc A・B、最初の Noise と Sift、Output。追加した行の個別変調が限られる |
| Assort | 50 FX、4 レーン、直列・並列、8 マクロ、最大 6 LFO | FX パラメータごとに変調元を 1 つ選ぶ。ステップや演算をラック内で組めない |

## 次の開発順案

1. **共通基盤を先に整える**
   既存の tools/rack.py の定義を活かし、まず Patisserie の 9 種について、保存用 ID、表示名、入出力端子の ID・名前・信号種別、パラメータの範囲・単位・初期値を整理する。追加メニュー、接続候補、初期化、保存値の検査が同じ定義を参照するようにする。Sift のようにホストによって初期値が異なる場合は差分を明記する。DSP と固有の編集画面は各部品に残す。既存 11 部品のデモの再保存と GUI 回帰テストで動作を確認する。
2. **Patisserie で入出力を自由化する**
   部品ごとの端子定義に沿って、配線を送信元と受信先の部品 ID・端子 ID で管理する。最初の検証は Fold の音声 A・B と変調用 Blend の 3 入力。Cinnamon と Flour を混ぜ、Wafer で比率を動かす。複数出力は鍵盤の Pitch・Gate・Velocity で試す。並べ替え、削除、循環検査、保存と再読込を検証する。枠数の変更は実例と負荷を見て決める。
3. **Charlotte の追加行も演奏できるようにする**
   安定した行 ID とパラメータで変調先を指定する。2 台目の Sift だけに Macro を割り当て、移動・削除・再読込で別の行に移らないことを確認する。その後 Cinnamon、Flour の色と Tone、Palmier を候補にする。Slice と Granita はサンプルの保存と共有を設計してから。RACK 側の発振器と GENERATORS の役割も整理する。
4. **Assort と Charlotte の FX 変調を広げる**
   両方が使うラックに Wafer、Icing、Ratio を導入する。最初の目標は、Wafer と Macro の積で Sift の Cutoff を動かし、両ホストで同じラックを再現すること。単体版と Charlotte にある Sprinkle 相当の Random / Hold も共通化候補。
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
- [x] **Ratio / Math**　2 つの変調を符号付きで演算し、複数の変調先や別の Ratio に送る。
- [x] **Wafer / Step・Icing / Draw LFO**　単体版と Charlotte の共通エディタで 1〜16 ステップと 64 点を編集し、Note / Song を選択する。

Flour と Cinnamon の単体版は MIDI と ADSR を残し、Patisserie では共通の発音処理だけを使う。聴き比べは [GUI-CHECKS.md](GUI-CHECKS.md) にまとめた。
