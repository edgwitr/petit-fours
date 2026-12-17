# Patisserie の初期配線と発音管理

2026-12-18。変更前の基準は `185c136`。以下の設計は次の実装に向けたもの。現行版の音と保存形式は維持している。

## 同じ鍵を離したときの違い

[検証用パッチ](../tests/patisserie_gui.py) は MIDI ノート 69、Sugar の Level 100%、Plate の音量は共通。直結は打鍵値 32、Salt 経由は 127 で、離鍵後に音が残るかを調べる。発振器の Pitch 入力はどちらも空で、Note モードのため 440 Hz になる。

| 経路 | 現行版の動作 | 離鍵から 30 ms 後 |
| --- | --- | --- |
| Sugar → Bowl → Plate | 出力直前にホストが短いゲートを掛ける | 声が解放され無音 |
| Sugar → Sift → Salt → Bowl → Plate | MIDI Gate → Yeast → Salt の Control。Release は 500 ms | MIDI Gate がゼロでも Yeast の余韻が続く |

もう一つの違いは打鍵の強さ。現在は MIDI Velocity を配線しなくても、声の出力に打鍵値を 127 で割った値の平方根が掛かる。打鍵値 32 なら約 50%。Velocity 端子から出る値は約 25% で、これを Salt にも送ると強弱が二重に掛かる。

## 新しいパッチでの役割分担

| 項目 | 担当 | 編集したときの約束 |
| --- | --- | --- |
| 鍵盤追従 | 発振器のモード | Note は鍵盤を基準に Pitch で変調。Absolute は Pitch が音程そのもの。外せば無音。Free と Sync は鍵盤から独立 |
| 音量と余韻 | Salt の Control と Yeast の Gate | 追加時の MIDI Gate は通常の接続として表示する。外した入力は無信号のまま。別の CV に差し替えたらその信号に従う |
| 強弱 | MIDI Velocity 端子 | 新方式では手動配線と自動の強弱を二重に掛けない。従来の感度が必要な場合は明示的に選べるようにする |
| 声の確保と解放 | ホスト | MIDI 8 声と Auto 1 声、ペダル、ボイスの再利用、停止時のクリック防止を管理する。離鍵後に有効な Release を切らず、余韻のない声は速やかに解放する |

## 実装済みの初期配線

[FirstKeys](../Examples/FirstKeys.RPP) は空の Init から始まる。MIDI モードで部品がなく Plate が Bowl を受けているときだけ、Bowl に 2 枠の選択肢を出す。Sugar → Salt → Bowl と MIDI Gate → Salt Control を通常の配線として一度に作り、Salt を選択する。Sugar だけの追加は 1 枠で、出力をつながない。保存形式は v2 のまま。直結時の短いゲートと声全体の強弱は従来どおり。

## 移行前に確認すること

- 同じ Sugar を直結と長い Release の経路に分岐する。直結側の離鍵処理が Salt 側を切らず、逆に直結側が余韻の間鳴り続けないこと。Bowl や Fold で合流する前後も比較する。
- Yeast の Gate を外し、並べ替え、MIDI / Auto の切り替え、保存・再読込を経ても Off のままであること。次に Wafer を接続し、正のステップで発音すること。
- [Patisserie](../Examples/Patisserie.RPP) と [Clockwork](../Examples/Clockwork.RPP) は旧動作の比較用に残す。旧形式を開いただけで配線を追加したり、枠を消費したりしない。旧版の再生経路と新方式の切り替え、Undo、再保存を確認してから既定値を切り替える。
