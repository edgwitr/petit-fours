# REAPER で試すこと

手元のマウス、ディスプレイ、耳で確認したらチェックを入れる。デモを保存するときは別名で。

## Patisserie ｜ 動的な部品と配線

REAPER 上の模擬操作は 64/64。デモの一時コピーは再生と再保存後のパッチ一致を確認済み。

- [ ] 新規挿入で + Sugar / OSC → Mixer の Connect → Test A3。Tune のドラッグとダブルクリックを試す。
- [ ] + Add で Souffle と Ribbon を追加。Ribbon の Audio に Sugar、Control に Souffle を選ぶ。Sugar から Mixer への直結を切り、Ribbon を Mixer へ送る。Release の違いを聴く。
- [ ] [デモ](Examples/Patisserie.RPP) で Mixer の C と F を交互に切り、短い上の音と余韻のある下の音を確認する。
- [ ] G の Route to... で A の Pitch を外し、A の入力側からつなぎ直す。循環する配線は選べない。
- [ ] 6 番目の部品を Down で次のページに移し、Up で戻す。選択が維持され、音と配線が変わらないことを確認する。別名保存して開き直す。
- [ ] B を削除すると C の Control だけが外れる。別の種類を追加しても古い配線や値を引き継がない。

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
