# REAPER で試すこと

手元のマウス、ディスプレイ、耳で確認したらチェックを入れる。デモを保存するときは別名で。

## Patisserie ｜ まずは 1 分

[4 小節のデモ](Examples/Patisserie.RPP) を開く。1 トラック目が Patisserie、2 トラック目が Biscuit。

- [ ] 再生しながら VCA の ADSR と Gate を切り替える。Gate では音量の減衰と余韻がなくなる。Off ではドラムだけが残り、ADSR のメーターは動く。
- [ ] Gate にして ADSR > Note Pitch を +12 st、Sustain を 0% にする。Test A3 で音程だけが下がる。MIDI Gate → ADSR を外すと次の試聴で音程の曲線が消える。線を戻し、Amount をダブルクリックで戻す。
- [ ] VCA を ADSR にして Release を延ばす。Test A3 と MIDI の両方で余韻が延びる。MIDI Gate → ADSR を外すと余韻の後にシンセが止まる。再接続する。
- [ ] 再生中に B > A と Off を交互に選ぶ。B は Mixer から外れたまま、A のビブラートだけが変わる。
- [ ] B > A にして B の Rate を 5 Hz から 100 Hz 付近へ上げ、音程の揺れが音色の変化に移るのを聴く。Sync で Beats を変え、テンポに合わせて周期が変わるか試す。
- [ ] Off にして B を Note に戻し、Connect すると低音が加わる。Mix A と Mix B を交互に 0% にすると、片方ずつ聴ける。
- [ ] Mixer → VCA、VCA → Output の線を一本ずつ外す。CV メーターは動き続ける。ドラムだけが残る。端子をひとつ押すと線が戻り、シンセがまた鳴る。Connect / Disconnect でも同じ操作ができる。
- [ ] 停止して Test A3 を押す。短い音が自然に止まる。4 波形を切り替え、波形の絵と聴こえ方が対応するか確かめる。
- [ ] Remove → + Oscillator A で Sine、0 st、未接続に戻る。Output の Level は変わらない。Connect してもう一度試聴する。

## Patisserie ｜ 操作感と保存

- [ ] デモで B の Move → A の枠を押す。B が左上に移り、5 Hz、B > A、音の揺れが変わらない。もう一度 Move → 同じ枠でキャンセルできる。
- [ ] 新規挿入で右下から発振器を追加し、Move → 空き枠で移動。配置を入れ替えた後も Remove と各ノブが表示中の部品に効く。
- [ ] 新規挿入時は発振器、VCA、ADSR が空。+ Oscillator A → Connect → Test A3 で DIRECT のまま音が鳴る。Tune と Level をドラッグしたあとダブルクリックすると、それぞれ 0 st と −18 dB に戻る。
- [ ] + ADSR だけを追加して Amount を +12 st、Sustain を 0% にする。音程だけが下がる。+ VCA で音量にも同じ変化が付く。
- [ ] ADSR の Remove で VCA が Gate に戻る。VCA の Remove で DIRECT に戻る。別名保存して開き直しても両方が空のまま。
- [ ] MIDI 鍵盤を押したまま切断しても大きなクリック音が出ない。切断中に鍵盤を離し、少し待って再接続しても音が残らない。
- [ ] B を Free、Pulse にして Rate、B > A、Depth と Mix A / Bを変更し、ADSR の各値と VCA の制御元を変更し、VCA → Output を切断したまま別名保存。開き直すと設定が残り、接続するまで無音。
- [ ] LIGHT / DARK を切り替え、普段の表示倍率で端子と線を狙いやすいか、文字や値が欠けないかを見る。
- [ ] Studio で空のトラックを選び、Shift+J で先頭に挿入。もう一度押しても音源が重複しない。一覧の説明とフッターが重ならない。

REAPER 7.35 で入力を模擬した 92 項目は通過済み。デモ読み込み時の 2 基の波形、B の 5 Hz、B > A、Depth、ADSR、VCA と配線を確認済み。

## ほかの保留分

- [ ] [Soundcheck](Examples/Soundcheck.RPP) の Biscuit でキットを切り替える。Kick は Deep、Snare は Crisp を保ち、ほかは追従する。パッドを選んで固定を変更し、All follow kit で下線が消える。
- [ ] 同じデモの Parfait で Hold 中にカーソル位置の周波数とレベルを読み、Live で動きが戻る。Meringue の Reset meter で積算がやり直しになる。
- [ ] Ganache に 1 秒以上の IR を読み込む。単体版で TRUNCATED、ラック版で File truncated が読める。File で未選択のときは原音が通る。
