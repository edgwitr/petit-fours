# Patisserie の初期配線と発音管理

2026-12-18。変更前の比較基準は `21e75e6`。新規は As Wired、既存の v2 は Classic で開く。

## 同じ鍵を離したときの違い

[検証用パッチ](../tests/patisserie_gui.py) は MIDI ノート 69、Sugar の Level 100%、Plate の音量は共通。直結は打鍵値 32、Salt 経由は 127 で、離鍵後に音が残るかを調べる。発振器の Pitch 入力はどちらも空で、Note モードのため 440 Hz になる。

| 経路 | Classic の動作 | 離鍵から 30 ms 後 |
| --- | --- | --- |
| Sugar → Bowl → Plate | 出力直前にホストが短いゲートを掛ける | 声が解放され無音 |
| Sugar → Sift → Salt → Bowl → Plate | MIDI Gate → Yeast → Salt の Control。Release は 500 ms | MIDI Gate がゼロでも Yeast の余韻が続く |

もう一つの違いは打鍵の強さ。Classic では MIDI Velocity を配線しなくても、声の出力に打鍵値を 127 で割った値の平方根が掛かる。打鍵値 32 なら約 50%。Velocity 端子から出る値は約 25% で、これを Salt にも送ると強弱が二重に掛かる。

## 新しいパッチでの役割分担

| 項目 | 担当 | 編集したときの約束 |
| --- | --- | --- |
| 鍵盤追従 | 発振器のモード | Note は鍵盤を基準に Pitch で変調。Absolute は Pitch が音程そのもの。外せば無音。Free と Sync は鍵盤から独立 |
| 音量と余韻 | Salt の Control と Yeast の Gate | 追加時の MIDI Gate は通常の接続として表示する。外した入力は無信号のまま。別の CV に差し替えたらその信号に従う |
| 強弱 | MIDI Velocity 端子 | As Wired では手動配線と自動の強弱を二重に掛けない。従来の感度が必要な場合は明示的に選べるようにする |
| 声の確保と解放 | ホスト | MIDI 8 声と Auto 1 声、ペダル、ボイスの再利用、停止時のクリック防止を管理する。離鍵後に有効な Release を切らず、余韻のない声は速やかに解放する |

## 実装済みの初期配線

[FirstKeys](../Examples/FirstKeys.RPP) は空の Init から始まる。MIDI モードで部品がなく Plate が Bowl を受けているときだけ、Bowl に 2 枠の選択肢を出す。Sugar → Salt → Bowl と MIDI Gate → Salt Control を通常の配線として一度に作り、Salt を選択する。Sugar だけの追加は 1 枠で、出力をつながない。

## 声の終わりと経路の終わり

As Wired は Salt の Control に端子の値をそのまま渡す。Ratio で合成した CV、Fold の各入力、Bowl の送りにも経路ごとのゲートを加えない。Velocity は打鍵値 ÷ 127。音量を作るには [Madeleine](../Examples/Madeleine.RPP) のように Yeast と掛け合わせて Salt へ送る。

このため、直結音と長い Release を混ぜたときは直結音も残る。初期案の「直結音だけが自動で止まる」動作は Classic に残した。As Wired で同じ効果が欲しいときは、短い枝にもう一つ Salt を置き、Control に MIDI Gate をつなぐ。外せば無音になる。

[配線をコンパイルするとき](../Effects/patisserie-plan.jsfx-inc)、Plate から依存順を逆にたどり、Bowl の送信と各入力を経由して届く部品を記録する。出力経路から外れた Yeast は声を延ばさない。離鍵後は Yeast の再発音を止め、最後の有効な Release が終わってから声全体を短くフェードする。Auto はトランスポート停止時のフェードを使う。

## 互換性

Classic は v2、As Wired は v3。版番号以外の構造を共通にし、切り替えで部品の追加や配線の書き換えを行わない。旧版で使う場合は Classic に戻して保存する。FACTORY は新規と同じ As Wired で作り直す。

[比較テスト](../tests/patisserie_migration.py) では旧版の処理を Git から読み出し、[Patisserie](../Examples/Patisserie.RPP) と [Clockwork](../Examples/Clockwork.RPP) のシンセ部分を復元する。Flour への乱数列をそろえ、MIDI は A3・打鍵値 72・250 ms、Auto は先頭から再生。各 1 秒間の全サンプルを比較する。実測値と手順は [GUI-CHECKS](../GUI-CHECKS.md) に記録する。
