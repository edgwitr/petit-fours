# REAPER で試すこと

手元のマウス、ディスプレイ、耳で確認したらチェックを入れる。デモを保存するときは別名で。

## Patisserie ｜ 3 パネル

REAPER 上で模擬入力による QA 113/113 を確認済み。以下は手動での確認用。

- [ ] 新規挿入で + Sugar A / OSC → Mixer の Connect → Test A3 で鳴る。Tune をドラッグし、ダブルクリックで 0 st に戻す。
- [ ] Mixer を選び、A の端子をクリックして切る。A を選ぶと出力側も切れている。Connect で戻し、試聴する。
- [ ] + Add を開いて Cancel。再度開き ADSR を追加する。中央がカーブに切り替わり、右に MIDI Gate が見える。ライトとダーク両方で文字やノブが重ならない。
- [ ] [デモ](Examples/Patisserie.RPP) で B を選び Up / Down。選択が B のまま、5 Hz と C → B → A が保たれる。再生中に Pitch From の C を切り替え、ビブラートの速さを聴き比べる。
- [ ] D を追加し Mixer に接続。C の Pitch To で D も選び、B と D の FM depth を別々に調整。C の Pitch From では A を選べない。B を削除しても C → D は残る。
- [ ] VCA の Gate と ADSR を切り替えて余韻を聴く。Off ではドラムだけが残る。Gate で ADSR の Sustain を 0%、Note Pitch を +12 st にして音程の変化を聴く。
- [ ] 並べ替えて別名保存し、開き直して表示順、配線、音を確認する。A を Remove して再追加すると Sine、0 st、未接続に戻る。

## Praline ｜ 変調とレイヤー

- [ ] [Praline.RPP](Examples/Praline.RPP) の 2 小節目で Marble の Position が Whisk の周期で動き、最初の小節との音色の違いが聴き取れる。
- [ ] 3〜4 小節目で Dust をバイパスし、打鍵に重ねたノイズだけが消える。

## Sugar と Souffle

- [ ] [SugarSouffle.RPP](Examples/SugarSouffle.RPP) で Marble の Position が周期的に動き、Fold の Blend が打鍵に追従する。Souffle の Release を延ばして変化を聴く。
- [ ] 空トラックで Sugar の A3 Tone を小音量で確認し、Ctrl に戻して音が止まることを確認する。

## Wafer ｜ ステップ変調

- [ ] [Wafer.RPP](Examples/Wafer.RPP) で Marble の Position が 2 拍で 8 段階を巡り、Fold の Blend が滑らかに動く。Wafer の 1 段目を変えると次の周回で音色が変わる。

## ほかの保留分

- [ ] [Soundcheck](Examples/Soundcheck.RPP) の Biscuit でキットを切り替える。Kick は Deep、Snare は Crisp を保ち、ほかは追従する。パッドを選んで固定を変更し、All follow kit で下線が消える。
- [ ] 同じデモの Parfait で Hold 中にカーソル位置の周波数とレベルを読み、Live で動きが戻る。Meringue の Reset meter で積算がやり直しになる。
- [ ] Ganache に 1 秒以上の IR を読み込む。単体版で TRUNCATED、ラック版で File truncated が読める。File で未選択のときは原音が通る。
