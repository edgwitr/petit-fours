# Patisserie の初期配線と発音管理

## 新しいパッチでの役割分担

| 項目 | 担当 | 編集したときの約束 |
| --- | --- | --- |
| 鍵盤追従 | [端子の共通仕様](../Effects/Recipe.md#patisserie-の端子と信号) | Pitch は絶対音程、FM は相対変調。Pitch を外すと Sugar・Cinnamon は Note / Free / Sync に戻る |
| 音量と余韻 | Salt の Control と Yeast の Gate | 追加時の MIDI Gate は通常の接続として表示する。外した入力は無信号のまま。別の CV に差し替えたらその信号に従う |
| 強弱 | MIDI Velocity 端子 | 配線したところにだけ打鍵の強さが掛かる |
| 声の確保と解放 | ホスト | MIDI 8 声と Auto 1 声、ペダル、ボイスの再利用、停止時のクリック防止を管理する。離鍵後に有効な Release を切らず、余韻のない声は速やかに解放する |

## 実装済みの初期配線

[FirstKeys](https://github.com/edgwitr/petit-fours/blob/f6a902889fac7b0cdc084d57cfeef6dfe137808c/Examples/FirstKeys.RPP) は空の Init から始まる。MIDI モードで部品がなく Plate が Bowl を受けているときだけ、Bowl に 2 枠の選択肢を出す。Sugar → Salt → Bowl と MIDI Gate → Salt Control を通常の配線として一度に作り、Salt を選択する。Sugar だけの追加は 1 枠で、出力をつながない。

## 声の終わりと経路の終わり

Patisserie は Salt の Control に端子の値をそのまま渡す。Ratio で合成した CV、Fold の各入力、Bowl の送りにも経路ごとのゲートを加えない。Velocity は打鍵値 ÷ 127。音量を作るには [Madeleine](https://github.com/edgwitr/petit-fours/blob/f6a902889fac7b0cdc084d57cfeef6dfe137808c/Examples/Madeleine.RPP) のように Yeast と掛け合わせて Salt へ送る。

このため、直結音と長い Release を混ぜたときは直結音も残る。直結音だけを離鍵で止めるには、短い枝にもう一つ Salt を置き、Control に MIDI Gate をつなぐ。外せば無音になる。

[配線をコンパイルするとき](../Effects/patisserie-plan.jsfx-inc)、Plate から依存順を逆にたどり、Bowl の送信と各入力を経由して届く部品を記録する。Audio と CV の経路を別々のビットで追う。CV にだけ届く Yeast や Peel は、音声のフェードを延ばさず制御値だけを最後まで更新する。離鍵後は Yeast の再発音を止め、最後の有効な Release が終わってから声全体を短くフェードする。Auto はトランスポート停止時のフェードを使う。

## 保存

v2・v3 の相対音程の配線を FM に読み替え、外部変調なしでは v4、Plate の CV または Gate を使うときだけ v5 で保存する。v5 は Audio の直後に CV と Gate の接続を同じ形式で記録する。旧版では v5 を演奏できない。自動の強弱や経路別のゲートを使っていた旧曲は音が変わる。部品や配線の自動追加はしない。
