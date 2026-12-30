# Petit Fours 開発ロードマップ

2026-12-25 更新。第一期の設計課題は完了。第二期は、素材の移設と復元を安定させ、Patisserie の配線と発音管理を見直す。試聴は作り直した Bonbon Piano から進める。

[第二次全体監査](Design/ProductAudit.md) ｜ [実装履歴](DEVELOPMENT-HISTORY.md#第二次全体監査までの到達点) ｜ [測定結果](GUI-CHECKS.md) ｜ [検査手順](tests/README.md) ｜ [製品と端子](Effects/Recipe.md)

## 次に進める順番

| 順 | 課題 | 完了の判断 |
| --- | --- | --- |
| 1 | [FX の統廃合と時間の上限](#製品の統廃合と共通化) | Hand Mixer の実曲変調と Checkerboard Cookie の時間上限を測る |
| 2 | [素材の移設と復元](#素材と負荷) | 初回保存、同期中断、低速ディスクでの挙動を検証する |
| 3 | [Notes と声の割り当て](#patisserie-と発音管理) | 直結、和音生成、再配線で保持音や誤った離鍵が残らず、声数別の負荷が分かる |

未リリースの間は必要に応じて保存形式や製品構成を変更する。同梱 RPL・デモ・検査・説明も同時に更新し、開けなくなる旧形式を記録する。完了した作業は実装履歴へ、測定条件と結果は実機記録へ移す。

## 素材と負荷

- [ ] [分割受信の実測](GUI-CHECKS.md#pantry-の分割受信と移設2026-12-25)を踏まえ、低速の素材庫で最終書込・検証と UI の応答を個別に測る。3 ホストで実ドロップ、一覧の読込失敗、同期停止を検証。途中保存での履歴量も確認する。
- [ ] [別名保存と混在バンク](GUI-CHECKS.md#別名保存と混在バンク2026-12-25)に続き、未保存曲の初回保存直後の終了と、上書き保存直後に監視前に編集を再開した場合を確認する。Glacerie と Patisserie の RPL も標準メニューから取り込む。
- [ ] Cream Horn の Cream 波形置換、Rocky Road の Undo、最大長の複数素材と他 FX の編集を新しい一時プロジェクトで再測定。埋め込みと参照で履歴量、戻せた操作数、取り出し時間、RAM を分ける。
- [ ] 両ラックを別々に起動し、空、軽い FX 24 個、長い遅延、複数 File、交換後で常駐量とブロック時間を比較。全音源は同一条件で和音、発音上限超え、ペダル連打、極端な音域と設定、短いバッファ、96 kHz を測る。

## 製品の統廃合と共通化

- [x] [採用名](Design/NamingDecision.md)を全 93 枠で決定。
- [x] [採用名を実装に反映](Effects/Recipe.md)。ファイル名も採用名に統一し、ホストの保存 ID は維持。
- [ ] [Hand Mixer 統合後](GUI-CHECKS.md#batter-の統合2026-12-25)の Muffin Tin と SugarYeast を実再生し、変調範囲と 3/4 ch の消去を確認する。Egg Separator の分岐を標準ピン操作と比較する。
- [ ] Checkerboard Cookie の単体とラックを実際のバッファ長で比較。48 / 96 kHz、1/2、60・72・120 BPM と上限の前後で初回タップ、テンポ変更、履歴再利用と狭い幅の表示を確認。Baumkuchen の保持長も調べる。
- [ ] Glacerie の負荷対策。2026-12-27 に Linux のコンテナ、48 kHz、512 サンプルで [24 枠の実再生](tests/live_rack.py)を行い、処理が 10.667 ms に間に合わないブロックが 5624 中 423 あった。ほかの作業の後に取り組む。
- [ ] [Slice の検査](tests/slice_hosts.py)で Patisserie の speed が 1 件失敗する。改名とラック分離より前から出ている。検査の期待値と処理のどちらが古いか調べる。
- [ ] Shortcake と Palmier の初期音から同じ音色に到達する手数と 8 声の負荷を比較。Custard は単体、共通ラック、Confiserie 発音部、Patisserie の 4 経路で平滑化・保存・切替を検査。Financier と Crepe Suzette も発音前後の違いを確認する。

## Patisserie と発音管理

- [ ] [Lua の音色](Actions/README.md#patisserie-を-lua-で組む)のうち、画面で編集した音色の書き出しと、素材を入れた Chocolate の並び替えを実機で確認。作成、書き換え、Undo、再読込は合格。
- [ ] Kitchen Scale の入力と Route to、ペダル、再打鍵、保存再読込、Custard 経由の直流、切替の段差と実際の Undo / Redo を確認。
- [ ] 通常版と検査用 64 枠版で満杯時の交換、取消、素材とマクロ、保存、履歴、余韻、下流の保持値を照合。Pie Divider の Follow は Song と声別で途中再生・ループ・途中打鍵・再開を比べる。配線図と一覧の使い勝手も確認。
- [ ] [Gate と CV](Design/Patisserie.md#gate-と-cv-の統合を判断する)。48 / 96 kHz で 5 ms の切れ目、同一サンプルの再打鍵とペダルを使い、平滑前後、声の世代、Cream Puff・Chocolate・Piping Bag・Plate を記録。任意 CV → Plate Gate と Measuring Spoon 経由を試験版で比較し、型としきい値を別々に判断する。
- [ ] [Notes](Design/Patisserie.md#第二期の設計案-notes-端子)。Keyboard → Voices の直結と切断、型・循環の拒否、保存を先に検査。次に和音生成、同音の逆順離鍵、声の再利用、ペダル、分散、確率、共通クロック、再配線時の消音を試す。単体 Cookie Cutter の MIDI Snap は既存曲で再打鍵を確認。
- [ ] 部分回路の複製と入出力の公開を試し、1 / 8 声で計測。枠の拡張、ステレオ化、遅延付き帰還は具体的な回路が必要になってから決める。

## Waffle と Lua

- [ ] [Waffle](Design/Waffle.md) の手動切替・小節境界での音程誤差、ミュート同期、転送遅延、異なる素材への切替を測る。高負荷、異なるバッファ、直前予約、別タブの同時再生、演奏中の複製と変更済み表示を確認する。
- [ ] 短い小節と再生中の拍子変更、持続 MIDI と連続 WAV、休符からの復帰・途中再開を試す。Finder ドロップ、音程維持とアレンジへ戻す際の小節別伸縮を比較。
- [ ] 本体 Undo で一時 FX が戻る条件、入力 FX の変換とバス 16 の衝突を再現。ドッキングと初回フォーカス、演奏・編集の面積、録音時の表示、大規模な曲の操作を確認。
- [ ] [Lua 設定](Actions/README.md#lua-で操作を組み合わせる)の Vim キー表を標準・独自・未割当・競合に分ける。モーダル操作は個人環境で無効のまま比較。PC 鍵盤演奏の入口は暫定 m、i は編集用。Waffle の MIDI 編集キーは維持。

## 試聴を再開したら

比較と採点は[試聴の一巡](tests/README.md#試聴の一巡)を使う。Linux 版 REAPER では書き出しから Blind.RPP の作成まで確認済み。macOS の自動書き出しと実録の頭出しは初回に確認する。

### 生楽器を古い順に見直す

後から作った楽器で得た知見を、先に作った楽器へ戻す。日付は音の作りが今の形に決まった日で、負荷・画面・共通化だけの変更は数えない。1 台ずつ録音と並べて聴き、見劣りするものだけ作り直す。下の「物理モデリング」の評価は、その当時のもの。

| 順 | 楽器 | 決まった日 | 見直すところ |
| --- | --- | --- | --- |
| 1 | Strings（弦と弓は 12-26 の Cello、合奏は 12-29） | 12-26 | **作り直す。** 特に Violin は高次倍音が目立ち、謎の胴の残響がある。12-27 の版も同じ印象なので、過去の版ではなく録音と比べる。仮説は、特定の倍音の飛び出しと、84 個の鋭い共鳴で作る胴の粗さ |
| 2 | Mallet | 12-26 | Marimba は完璧の評価。Vibraphone、Glockenspiel、Xylophone を確かめる |
| 3 | Drum（Timpani・Tom） | 12-27 | Timpani は文句なしの評価。後から作った Kick・Snare と並べて打撃の迫力を比べる |
| 4 | Piano | 12-27 | 最高音の強打は、録音より打鍵音が小さい |
| 5 | Harpsichord | 12-27 | 文句なしの評価 |
| 6 | Guitar | 12-27 | Nylon と Steel の指弾き |
| 7 | Electric・Bass | 12-27 | 言うことなしの評価 |
| 8 | Kick・Snare・Hat・Cymbal | 12-28 | 気になる点が出たら |
| 9 | Saxophone | 12-28 | Tenor と Baritone の合奏の胴は 12-29 |
| 10 | Harp・Oboe・Flute・EPiano | 12-29 | 気になる点が出たら |
| 11 | Clarinet・Brass | 12-30 | 気になる点が出たら |

### 物理モデリング

- [x] [作り直した Piano](DEVELOPMENT-HISTORY.md#piano-の作り直し2026-12-26)は《木枯らし》で 90 点。直すときも全鍵共通の式を変え、音域ごとの補正は足さない。
- [ ] [独奏 8 曲](Examples/README.md#bonbon-の独奏)を楽器ごとに採点する。楽器の音と演奏（CC、テンポ）を分けて評価する。
- [ ] 擦弦の奏法を鍵で選んだときの印を実画面で確認する。
- [x] 金管のフォルティシモは Triomphe で完璧の評価。Clarinet と Timpani も完了。
- [x] Piano は完成の評価。
- [x] Harpsichord は文句なしの評価。
- [x] Guitar の Nylon は及第点。
- [x] Guitar の Steel は及第点。指弾きの音は両方の弦とも変えない。
- [x] Guitar のピックは Reel で 100 点。音を変えない。
- [x] Guitar の指弾きは完璧の評価。音を変えない。スラップとミュートの雑音の量も決まった。
- [x] Guitar の胴を叩く音は OK の評価。
- [x] [Violin・Viola・Cello の胴を叩く音](DEVELOPMENT-HISTORY.md#弦楽器の胴を叩く2026-12-27)は実用に足る評価。
- [x] [Contrabass](DEVELOPMENT-HISTORY.md#contrabass2026-12-27) を Walk で試聴する。
- [x] [Electric と Bass](DEVELOPMENT-HISTORY.md#electric-と-bass2026-12-27) は言うことなしの評価。
- [x] [Guitar のハーモニクス](DEVELOPMENT-HISTORY.md#ギターのハーモニクス2026-12-27)は OK の評価。
- [x] [Saxophone の Baritone と Alto](DEVELOPMENT-HISTORY.md#saxophone-の鳴り始めと揺れ2026-12-28) は文句なしの評価。
- [x] [Saxophone の立ち上がり](DEVELOPMENT-HISTORY.md#saxophone-の立ち上がり2026-12-28)は OK の評価。
- [x] [管楽器の音の変わり目と Clarinet の強奏](DEVELOPMENT-HISTORY.md#管楽器の音の変わり目と-clarinet-の強奏2026-12-28)、Brass の部屋の反射は決まり。
- [x] [Saxophone](DEVELOPMENT-HISTORY.md#saxophone-の完了と-strut-の仕上げ2026-12-28) は完了。
- [ ] Clarinet のキーの音を試聴する。
- [x] [擦弦の余韻](DEVELOPMENT-HISTORY.md#擦弦の余韻を元に戻して早く消す2026-12-28)は今の長さで決まり。
- [x] 管楽器の放射が最初の 1 サンプルを落とす件は、[胴の統合](DEVELOPMENT-HISTORY.md#生楽器の負荷と胴の統合2026-12-29)で全楽器に直した。
- [x] [Bonbon Kick](DEVELOPMENT-HISTORY.md#bonbon-kick2026-12-28) は良い評価だったが、あとから作った太鼓とシンバルに比べて迫力が足りなかった。打撃を録音に合わせて作り直し、試聴で合格。
- [x] [Bonbon Snare](DEVELOPMENT-HISTORY.md#bonbon-snare2026-12-28) は「史上最高傑作」の評価で完了。37 番のクローズドリムショットも試聴に合格。
- [x] [Bonbon Hat](DEVELOPMENT-HISTORY.md#bonbon-hat2026-12-28) は 12 回の試聴で合格。録音にある、シンバル本体が揺れることによる数 Hz の大きなうねりは、必要になったら加える。
- [x] [Bonbon Cymbal](DEVELOPMENT-HISTORY.md#bonbon-cymbal2026-12-28) はライドとクラッシュが試聴で合格。気になる点が出たら直す。
- [ ] 旧音を守るために残した非効率な実装を見直す。[胴の統合](DEVELOPMENT-HISTORY.md#生楽器の負荷と胴の統合2026-12-29)で生楽器の、[全体の見直し](DEVELOPMENT-HISTORY.md#全体の負荷の見直し2026-12-30)でシンセも含めた負荷は下がった。変わった管と弦の合奏を試聴で確かめる。残りで大きいのは、合奏の弦の本数と、Hat・Harp の振動の読み出し。振動を区間の中央で持って前後を 1 度に読めば半分になるが、閉じた Hat で −37 dB の誤差が出る。
- [x] [金管の強弱](DEVELOPMENT-HISTORY.md#金管の強弱のいびつさ2026-12-30合格)は、倍音の開きに任せる形に作り直して合格。
- [x] 強弱への反応が鈍かった Clarinet、独奏の弦、Oboe の[弱い側](DEVELOPMENT-HISTORY.md#木管と弦の強弱2026-12-30)を広げた。Clarinet の揺れは試聴で目立たなくなった。
- [ ] `tests/scores.py` は初期のデモしか知らず、譜面を外から取り込んだデモが増えてから失敗したままになっている。対象を見直す。
- [x] [Bonbon Harp](DEVELOPMENT-HISTORY.md#bonbon-harp2026-12-29) は完璧の評価。
- [x] [Bonbon Strings](DEVELOPMENT-HISTORY.md#bonbon-strings2026-12-29) は合格。
- [x] [金管の合奏](DEVELOPMENT-HISTORY.md#金管の合奏2026-12-29)は [ff の叫び](DEVELOPMENT-HISTORY.md#金管の-ff-の叫び2026-12-29)まで合格。
- [ ] [木管の合奏](DEVELOPMENT-HISTORY.md#木管の合奏2026-12-29)は Clarinet・Flute・Saxophone が合格。[自動 CC の分離と反射の向き](DEVELOPMENT-HISTORY.md#自動-cc-の分離と反射の向き2026-12-29)も合格。[金管を ff から作り直し](DEVELOPMENT-HISTORY.md#金管を-ff-から作り直す2026-12-29)、合格。[Bonbon Oboe](DEVELOPMENT-HISTORY.md#bonbon-oboe2026-12-29) も合格。デモ曲 [Voliere](Examples/Voliere.RPP) は OK で、シンセっぽいと指摘された [Flute の息と反射](DEVELOPMENT-HISTORY.md#flute-の息と反射2026-12-29)は、そこそこ良くなったので一区切り。
- [x] [Flute の独奏](DEVELOPMENT-HISTORY.md#flute-の独奏を作り直す2026-12-29)を、倍音が別々に揺れるように作り直した。試聴で「すごくよくなった」。スネアのように聞こえたタンギングの音も直した。
- [x] [Bonbon EPiano](DEVELOPMENT-HISTORY.md#bonbon-epiano2026-12-29)（Tine と Reed）とデモ曲 [Amber](Examples/Amber.RPP) は合格。ハンマーダルシマーは見送り。
- [x] [共通化と個別調整の点検](DEVELOPMENT-HISTORY.md#共通化と個別調整の点検2026-12-29)は合格。
- [ ] [Cello の噛みと引き継ぎ](DEVELOPMENT-HISTORY.md#cello-の噛みと引き継ぎ2026-12-26)は、CC なしの PreludePlain で目標の 70 点。全 CC の Prelude は採点待ち。
- [ ] [Violin・Viola](DEVELOPMENT-HISTORY.md#独奏曲と擦弦の音量差2026-12-26) は Bourree と Sarabande で試聴する。Viola は実録がなく、胴の特性は推定。音量を揃える仕組みが良ければ Cello にも使う。

### FX とラックの聴感

- [ ] キックとベースで Cotton Candy の Center・Q・余韻・ピーク、Fudge の Instant 3/4 と Duck のクリックと Release を比較。
- [ ] 音量を揃えたドラムと長い残響で Marshmallow・Nanaimo Bar のアタック、余韻、ノイズと初期値を確認。3 Band は漏れ、低域圧縮と高域歪みの境界、切替のクリックを確認。
- [ ] Key Pump の検出漏れ、MIDI Pump の連打、Taffy の再始動、Beat Pump / Gate の拍頭と変調量、Curve Sweep の音量差を確認。
- [ ] Churro の強い Fold と自由描画で端点ゼロ、高域の折り返し、編集時のクリックを比べる。High Band Drive は音量を揃えて原音と比較。

## 設備・別環境が必要な検査

- [ ] 先読みなしの入力監視と出力ループバックで IR・ラック切替と Waffle の遅延・欠落を測る。実鍵盤、マイク、楽器でセル録音、小節同期、停止保存、取消、設定復元を検証。標準 TCP と比較して不足する表示だけ補う。
- [ ] 両テーマの通常幅・狭い幅、150 / 200%、実マウスの微調整と連続ドラッグ、Shift+N、日本語 IME、他 OS のキー・ファイル選択・保存を確認。

## テーマの作り直し

楽器の見直しが終わったら始める。標準テーマがよい人は自分で戻せるので、Chocolat と Whipped Cream は使い方まで決めたテーマにする。

- [ ] 標準テーマを加工する[今のビルド](Themes/README.md)をやめ、配置と画像を自前にする。使う人に Python は要らず、標準テーマの素材も含まない。2 つの色違いを書き出す開発用の生成は残してよい。
- [ ] 並べ方は 1 つに絞り、毎日使うボタンだけを大きく置く。録音待機と入力の選択は隠さない。文字、余白、つまみは JSFX の画面と揃える。
- [ ] 先に Chocolat のトラックパネルだけを作り、実画面で方向を決める。画像を省いたときの REAPER の表示も、ここで確かめる。

## 音作りに使うエフェクト

以下は研究候補。既存の[単体・ラック](Effects/FX.md)と REAPER 同梱 FX で不便な手順を再現してから採否を決める。

| 用途 | 最初の比較 |
| --- | --- |
| 時間操作と歪み | ShaperBox・Gross Beat の時間操作を音量変調と分ける。RC-20・Faturator・Decapitator・Saturn 系は Flan、Peanut Brittle、Swiss Roll、Angel Cake と帯域別ラックを先に試す |
| フィルターと位相 | Ladder・Nonlinear Filter と Custard の共振・自己発振、Phase Distortion の入力依存を試聴 |
| 既存 FX の拡張 | Ensemble、Dual Delay、Channel Mixer、3-Band EQ を Trifle、Millefeuille、Lunettes、Financier で比較。Slice EQ・Carve EQ は ReaEQ で不足する編集を確認 |
| 計算量と遅延の大きい候補 | Madeleine の 4 経路 True Stereo、Filter Table の応答補間、Supermassive 系の拡散、Soothe2 系の共振抑制、Gullfoss 系の自動補正を個別に計測 |

## リリース前

- [ ] 仕様が固まった音源から音色と短いデモを作り直す。Glasshouse の旧作例を参考に主役、展開、締めを確認し、必要なら Macaron とベースを加える。単体とホストの接続、マクロ、再生中の音色変更、変調出力、ペダルと最大発音を実演する。
- [ ] 元の曲を残す移設用コピーを検討。標準 Save As の不足、標準プリセットへの戻し方、配線・オートメーション、同名の自作音色を含む更新、RPL なしの復元を新規環境で試す。手順・制約・旧曲の扱いをガイドに反映。
- [ ] [一括試験](tests/hosts.py)、[配布検査](tests/package.py)、[一時プロジェクト検査](tests/local_projects.py)を実行。作業用 RPP の混入を除き、初回導入からデモ再生、素材復旧、再保存・再読込まで確認する。
