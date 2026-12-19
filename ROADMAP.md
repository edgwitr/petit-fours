# Petit Fours 開発ロードマップ

2026-12-19 更新。**[素材管理](#素材をプロジェクトと一緒に持ち運ぶ)の初版を実装。IR は曲に直接保存し、IR と自作波形は必要なときだけ Pantry で取り出す。[Waffle](Design/Waffle.md) で REAPER の GUI 改変を進める。**

[実装記録と設計の経緯](DEVELOPMENT-HISTORY.md) ｜ [REAPER 実機確認](GUI-CHECKS.md) ｜ [制作・試奏のルール](AGENTS.md)

## 開発順

| 優先度 | 対象 | 最初に確かめること |
| --- | --- | --- |
| 完了 1 | Charlotte | [Sorbet](Examples/CharlotteSorbet.RPP) で LFO D が Draw C の速度を変調 |
| 完了 2 | Cinnamon | 自作波形を読み込んで弾き、曲を開き直して同じ音が出るか |
| 完了 3 | Biscuit | ドラム単体でも、ベースと組んでも使いたいキットになるか |
| 完了 4 | Ganache | 長い IR の末尾まで他の FX に干渉せず鳴り、差し替え時に大きなポップ音が出ないか |
| 完了 5 | Tiramisu | 多数のゾーンから弾いた層を見つけ、境界を編集できるか |
| 初版完了 5 続き | 素材管理 | 曲だけで復元でき、選んだ素材を他の曲でも使えるか |
| 5.5 | 共通 GUI | サブレのノブとチョコのボタンで、値・選択状態・文字を読み取れるか |
| 次 6 | Waffle | トラックの高さを縮めても名前、録音待機、Mute、Solo、FX が扱えるか |
| 独自性の検討 | Bloom・旧 Studio | 既存の楽器や REAPER 標準機能で手間のかかる演奏を一つ示せるか |
| 各段階と配布前 | プリセット・デモ・導入 | 新しい環境で開き、演奏・編集・保存まで再現できるか |

配布前の確認は既存の楽器を優先する。Bloom は機能追加を凍結中。Studio は削除済み。どちらも企画の比較まで進め、再開は試奏結果で判断する。

## 設計の軸と現在地

- **Patisserie** は端子をつないだとおりに鳴る。表示順で音を変えない。初期配線は見えて外せる。Gate・Velocity の暗黙処理は廃止済み。複数の CV は Ratio などで組む。[設計](Design/Patisserie.md) と [Madeleine](Examples/Madeleine.RPP) を回帰確認に使う。12 枠の拡張は具体的に収まらないパッチと負荷を見て判断する。
- **Charlotte** は Phase Plant を手本に、音源を足すとすぐ弾けるシンセにする。グループ内は上から自動で加算・処理し、境界で分ける。移動しても接続は部品を追う。Osc A・B、Flour、Sift の共通項目はノブから編集できる。[Prism](Examples/CharlottePrism.RPP) で Macro 1 と 2 を試せる。
- **Assort** は 50 種の FX を 4 レーンに組み、8 マクロで演奏する。Charlotte と合算後の FX 処理を共有する。両ホストで FX の 2 本目以降の変調が消える問題を修正し、[保存・復元を検証済み](tests/macro_restore.py)。
- 新しい部品は[単体版から作る](Effects/README.md#モジュールは単体版から作る)。DSP、単位、ノブ、Undo、保存の検査を共有する。配置と接続は製品ごとの操作に合わせる。

## 1. Charlotte の音源と変調

[Phase Plant の公式資料との比較・3 製品のコード点検](Design/Hosts.md) ｜ [公式マニュアル](https://kilohearts.com/docs/phase_plant) ｜ [変調](https://kilohearts.com/docs/modulation)

- [x] **C1　音源を選べば鳴る。** 新規発振器は [GEN の Oscillator](README.md#発振器を選ぶ) に統合。16 行使用中は理由を表示する。
- [x] **C2　同じ音源を変調元にも使う。** [Pollen](Examples/CharlottePollen.RPP) で Osc A から Phase と Ring へ分岐。Linear FM、Sync、Mod only、グループを越える接続に対応。接続は行 ID を追い、循環を拒否する。
- [x] **C3　発振処理を一本化する。** Pollen・Orchard・Parfait を GEN に移し、RACK の発振器、入力行、専用画面を撤去。[6 曲で PCM 一致を確認](GUI-CHECKS.md)。
- [x] **必要な変調器だけ追加する。** Init は空の RACK。固定 LFO A/B と MOD ADSR を撤去し、[追加 LFO と Env](README.md#lfo-の選び方) に統一。31 音色と 13 デモを v14 に更新。AMP と演奏情報、マクロ、FX と共有する Global は残す。
- [x] 最初の Flour の Tone と Sift の Mix に追加行と同じ変調を使う。White で Tone が隠れても接続を保持する。
- [x] **GEN の専用枠を減らす。** Osc A/B・Flour・Sift のグリッドと追加行で変調先の定義を共有する。移動、削除、Undo、[ホスト自動化](tests/charlotte_automation.py) を[実機で確認](GUI-CHECKS.md)。
- [x] **グループ末尾の出力を選ぶ。** v15 で To FX・Direct・Mod only を保存。[Duo](Examples/CharlotteDuo.RPP) の陶器音を直通にし、Cinnamon だけを Mousse に送る。Assort と遅延補正・原音の合成を共有。[実機で確認](GUI-CHECKS.md)。
- [x] 8 声・16 グループで 48 kHz のオフラインレンダーを計測。実時間の 1.9 倍。連続的な送信量、任意位置の出力、Curve Out、Aux は具体的な音作りで必要になった時点で検討する。
- [x] **変調元同士の接続。** RACK の LFO / Draw に Rate と Restart を追加。接続と復元時に自己参照・間接循環を拒否。外部音声からのトリガーは用途が決まった時点で検討。

完了の目安は、音を作る場所、変調の範囲、最終出力が画面で追え、既存デモを開き直しても経路と音が保たれること。[Glaze](Examples/CharlotteGlaze.RPP) では和音中の編集も試す。

### 3 製品の整理を各変更に組み込む

- [x] [固定枠と未使用関数の点検](Design/Hosts.md) を更新。Charlotte の予約は 35 件、素材参照まで 449,715 セル。
- [x] **Charlotte の変調改修**　専用ノブと追加行の割当操作を共有し、MATRIX と二重に値を持たない。発振処理の変更前後で 1 声・8 声の負荷を比較する。
- [x] **3 製品の重複整理**　Patisserie の未参照の判定関数 2 個と共通 FX の読み手のないフラグを削除。直列・並列の切替、IR 上限、同期時間、メーター、LFO の基本波形名とメニューを共通化。
- [x] **Patisserie**　未配線の 12 台と再接続を比較。時計・メーター・発振を保ち、各行のアドレス計算を簡略化。Gate・Velocity と表示順も検査。
- [x] **Assort と Charlotte**　空の変調枠と 24 FX を比較。使用中の変調器だけを処理し、空のラックのレーン処理を省略。末尾削除、直列・並列、外部キー、遅延補正を検査。

## 2. Cinnamon のユーザーウェーブテーブル

ファクトリーは今後もコードだけで生成する。内蔵 6 種の番号を維持し、自作データは別に扱う。[操作方法](README.md#自分の波形を作る) ｜ [実機確認](GUI-CHECKS.md)

- [x] **一周期を弾く。** 単体版でモノ WAV を読み、長さと発音用波形を表示。DC を除き、帯域別に再構築する。無音・不正な入力は直前の音を保持する。
- [x] **複数フレームを走査する。** 一周期の長さを指定し、最大 25 枚と端数を表示。Position の両端と中間を検査。CC1 で 9 枚を往復する試奏版を生成。
- [x] **直接描く。** 内蔵波形の一断面を複製するか、読み込んだ各フレームを 64 点で描き直す。Icing のエディターを共有し、複製、消去、削除、内蔵との切り替えに対応。
- [x] **曲に保存する。** 最大 6,408 バイトの編集データを埋め込み、外部参照を持たずに復元する。元 WAV がなくても開けることを確認。
- [x] **保存と演奏の検証。** 単体版で描画の Undo / Redo、44.1 kHz と 96 kHz での A4 とフレーム往復、両ホストで Slice と User の同時復元を確認。
- [x] 9 枚から 1 枚への実 WAV 差し替えで Undo / Redo を照合。毎サンプルの位置変調で高音域の第 3 倍音を除去。25 枚のテーブル再構築は 5 回平均 2.08 ms。
- [x] Finder からモノ WAV を直接ドロップし、[元 WAV なしでの再読込と保存データの一致](GUI-CHECKS.md)を確認。停止中も取り込んだ波形を表示する。
- [x] 両ホストの波形表示で 1 周期を直接受け取る。Slice、Granita、Tiramisu とドロップ受付を共有し、[範囲外・不正な素材・取り込み中の動作を検査](tests/drops.py)。
- [x] **両ホストへ展開する。** シンセごとに User を 1 つ共有し、選択・Position・位相は発振器ごとに独立。Patisserie で片方を削除後も発音を確認。両ホストの試奏版を [コードから生成](tests/cinnamon.py)。

## 3. Biscuit のキットと演奏性

- [x] 同じ MIDI で Crisp、Deep、短い打音の Dry、金属的な Alloy を比較。4 キットを採用。
- [x] キックの減衰、スネアの胴鳴り、ハットの明るさをパッド単位で調整。既存の Kit 追従と固定指定、開閉ハットの消音、MIDI ノート番号を維持する。キット変更で打ち込みを消さない。
- [x] MIDI と内蔵 Pattern の両方でゴーストノート、スウィング、フィル、停止・再開を検証。パッド別の指定を保存・復元し、過去の [Biscuit](Examples/Biscuit.RPP) と [CharlottePrism](Examples/CharlottePrism.RPP) が同じ設定で鳴ることを確認する。
- [x] [KitFlight](Examples/KitFlight.RPP) は 1 小節ずつ 4 キットを比較。[Glasshouse](Examples/Glasshouse.RPP) に旧 Molasses の混成キットと Cinnamon ベースを統合。

## 4. Ganache の長い IR とステレオ

[Glasshouse](Examples/Glasshouse.RPP) で短い Cab を試せる。[実測値と再現手順](GUI-CHECKS.md) を参照。

- [x] G1 / G2　旧版、512 固定分割、2 段分割を 44.1 / 48 / 96 kHz で比較。上限を 32,768 から 393,216 フレームに拡張。末尾と分割境界を照合。
- [x] G3 / G4　単体、Assort、Charlotte で係数をホスト内共有し、履歴は独立。並列・バイパス・欠損・同名差し替え・再保存後の左右応答、Stereo と Mono sum を検査。
- [x] 内蔵 IR は最大 512 タップの Cab だけをコード生成する。単体、Assort、Charlotte の選択肢は Cab と File。合成残響は Mousse が担う。
- [x] 長い IR の再読込は同期処理で古い残響をリセットする。4 秒のステレオ IR で [再生中の Reload IR と 48 → 96 → 48 kHz の切替](GUI-CHECKS.md)を確認。大きなポップ音は検出せず。短い音切れは許容する。
- [x] [単体・Assort・Charlotte の IR ドロップ](README.md#ganache-で外部-ir-を使う)。絶対パスの復元、欠損時の原音、List での一覧復帰を確認。
- [ ] 4 経路の True Stereo は別途負荷を測って判断する。

## 5. Tiramisu と素材管理

- [x] [マップ](Design/Tiramisu.md)の拡大、スクロール、Follow を追加。和音と連打で発音中の鍵域・強弱層を追い、手動選択と編集中のゾーンを奪わないようにする。
- [x] 分割時にクロスフェード幅を各ゾーンの範囲に収める。境界の音量、ラウンドロビン、離鍵音は模擬入力で、Undo / Redo は [After Dinner](Examples/AfterDinner.RPP) で確認する。
- [x] 長いステレオ素材の読込時間とメモリを測り、相対パスと移動先での再指定を試す。Slice・Granita との素材管理の共通部分も検査する。

### 素材をプロジェクトと一緒に持ち運ぶ

- [x] [JSFX 単体の範囲](Design/Media.md)を確認。最大長のステレオ IR を検査用 FX で埋め込み、元 WAV を外して移動・再保存まで照合。
- [x] [Save As の収集範囲](tests/media_collect.py)を実測。通常アイテムはコピー済みでも、同じ WAV を参照する Slice は移動後にリンク切れ。
- [x] [C++・Lua・標準機能の比較と試作計画](Design/Media.md)を整理。IR もサンプルも曲に取り込み、選んだ素材だけ独立したライブラリにも追加する方針。
- [x] [REAPER 7.86 の Project Bay で明示コピーと移動を実測](Design/Media.md)。同じ WAV を参照する RS5k は移動先で波形を復元、Linked の Slice は原本を参照したまま。
- [x] [直接保存と共有メモリを比較](tests/pantry/README.md)。別タブの参照が同じ ID で鳴る問題を確認し、直接保存を採用。C++ 拡張や Data の再構築は導入しない。
- [x] [Ganache・Assort・Charlotte](tests/embedded_ir.py) で正規化前の IR を保存。元ファイルを外した再起動、再保存、Mono sum、差し替え失敗、Charlotte の波形との同時保存を検査。
- [x] [Pantry](Actions/README.md) で別の曲から Ganache の IR と Cinnamon の編集点を新規トラックに取り込み、IR の WAV 出力と Undo / Redo を確認。
- [ ] 配布前に別 OS でのファイル選択と保存を確認。大きな曲で取り出し時間とメモリを測る。Slice・Granita・Tiramisu の抽出対応を別途検討。
- [x] [最大構成の Tiramisu 1 台で Undo を測定](Design/Media.md)。パンだけでも独立した履歴 1 件につき約 41 MB 増加。
- [x] [履歴の増加範囲を確認](Design/Media.md)。通常スライダーと同じチェーンの別 FX でも増加。別トラックの FX 編集では初期状態 1 個分に収まった。
- [ ] Tiramisu のリンク時・複数台の Undo を比較する。外部リンク廃止は保留。
- [ ] 元の WAV と Data がない別環境で再生とレンダーを照合。手順と制限を README に反映。

## 大掃除

各項目は再現条件と期待する動作を先に決め、変更した製品で検査する。実測値と試奏結果は [GUI-CHECKS](GUI-CHECKS.md) に記録する。行数に削減目標は置かない。

### 1. 演奏と素材の意図しない干渉をなくす

- [x] Tiramisu の画面鍵盤と MIDI のラウンドロビンを独立させる。Carousel で同じ鍵を交互に弾き、どちらも順番に鳴り、Panic で両方が先頭に戻ることを確認する。
- [x] Ganache の外部 IR は有効な File がある場合だけ読む。単体・Assort・Charlotte で内蔵モデル、バイパス、複数台、再読込を照合する。
- [x] Tiramisu・Slice・Granita で相対化前後の素材を照合する。同名・同一形式で中身が違う場合は切り替えず、元のリンクと再生音を保つ。
- [x] 同音を二度押して一度離す MIDI を共通発音部と Tiramisu で比較する。ペダル、別チャンネル、声の再利用、全音停止も含め、同じチャンネル・鍵では押した順に一音ずつ離鍵する。

### 2. 使わない処理と互換分岐を減らす

- [x] CC1 を読まない楽器で16チャンネルの毎サンプル平滑化を省く。使用する楽器ではホイールの応答を比較する。
- [x] Tiramisu の v1〜v3 読込分岐を点検。現行のデモと保存データを確認し、廃止する形式と影響を明記する。
- [x] 固定枠、未参照関数、重複した計算を点検。生成コード・検査・利用例からの参照を[照合済み](GUI-CHECKS.md)。

### 3. 単体モジュールの責務を確認する

- [x] [80 本の役割と依存先](Effects/Recipe.md)を点検。23 本から不要な import を 42 件削除。Turntable の Depth は単体とラックで同じ初期値を使う。ラック 50 種の代表設定で波形を照合。
- [x] 音色バンク・生成用定義を別に検査し、[単体 80 本の音声処理・パラメーター変更・保存復元](tests/standalone.py)を REAPER で確認。[検査の範囲](GUI-CHECKS.md)を記録。

### 4. ホストの負荷を測って整理する

- [x] [3 ホストの処理時間と予約セル数](Design/Hosts.md)を比較。空の Assort は 53.43 → 5.88 µs、24 段の Sift は両ホストで短縮。予約範囲は変更なし。
- [x] [旧 Ganache の Hall](Design/Hosts.md) は初回と定常時を分け、残響末尾と 2 台の独立性を確認。初回生成は 19.435 → 17.107 ms。

### 5. 配布物と記録を揃える

- [x] [配布物検査](tests/package.py)で単体 80 種、Init を除く 308 音色、共有ラック 11 種、53 プロジェクトと参照素材を照合。[導入手順](README.md#インストール)と音色一覧を更新。
- [x] [CafeCreme の試奏・Undo・保存・再読込](GUI-CHECKS.md)を確認。新規の REAPER 環境への導入と素材復旧は第 8 節の配布前検査に残す。
- [x] 操作ごとに単体版とホストを再比較。ドロップ、メニュー、数値のドラッグ、素材の保存方法を切り替える処理を共有。[確認範囲と残した違い](GUI-CHECKS.md)を記録。
- [x] Waffle はトラック画面から進める。ループ編集は別途検討する。

## 5.5 共通 GUI をお菓子の意匠で揃える

- [x] [共通パネル](Effects/panel.jsfx-inc) のタイトルにマカロンを添え、ノブにジャムサブレ、選択ボタンにチョコの形を使う。製品色、値の目盛り、操作範囲は維持する。
- [x] [Biscuit](Effects/biscuit.jsfx) のフェーダー、パッド、ステップにも共通の丸みと縁を使う。
- [x] [Chocolat と Whipped Cream](Themes/README.md) のトラック、ミキサー、トランスポートにお菓子の操作部品を追加。標準の配置を維持。
- [x] Whipped Cream のラベル、スクロールバー、メーターの暗い背景を修正。配布先で連動を導入・更新・解除できる [Lua 設定](Actions/README.md#テーマ連動) を追加。
- [x] 上下のタブと中央の時刻表示に伸縮する角丸枠を追加。タブの選択と時刻表示のエラーを色で区別。
- [x] メインツールバー、Automation、ミキサーメニュー、ROUTE、MONO、選択範囲・拍子・BPM・再生速度を両テーマで統一。macOS の丸い欧文書体を利用。
- [x] 電源・位相・モニターの画像を追加。全 JSFX の個別テーマを廃止し、[Whipped Cream の自動判定](Actions/README.md#テーマ連動)に統一。
- [x] [Examples](Examples/README.md) を曲、音色比較、操作例に分類。Glasshouse を最初に聴く曲にする。
- [x] 両テーマのトラックとミキサーに伸縮する枠を追加。レイアウト A の名前欄、Pan、メーター、ミキサー幅を調整。
- [x] Molasses を Glasshouse に統合。Honey Twist と Praline Sundae にベースを追加し、フレーズの応答、フィルと締めを改稿して試聴。
- [ ] その他の曲も Glasshouse と聴き比べ、紹介する音色を聴き分けにくい曲を見直す。
- [ ] ラック固有の操作と小型ノブを縮小表示で再点検。波形や配線は装飾と区別する。

## 6. Waffle で REAPER の GUI を改変する

- [x] [小さな部品の試作帳](Design/SmallActions.md) に方針と着想元を記録。Track Search と Track Sets をそれぞれ単体で実装。
- [ ] お気に入り FX の挿入、FX の処理順の表示、ループ練習を一つずつ標準操作と比較する。

- [x] [Waffle の Lua 試作](Actions/waffle/README.md)。7 パネルと共通トランスポート、キーごとの操作列、独自画面、標準 MIDI への書き出しを実装。既存テーマと並行して試す。
- [ ] 実マウスと高 DPI、テーマ切替、ドッキング、大規模プロジェクト、録音中の挙動を確認。既存 MIDI の読み戻しと再生位置の同期を検討。
- [x] Waffle の選択式 TCP と [Launcher](Actions/waffle/README.md#launcher-で小節を組み替える) の 4/4 MIDI 試作。Glasshouse で小節の組み替え、予約、曲末への追加、Undo を確認。
- [ ] [一度は試す GUI 案と評価方法](Design/Waffle.md#一度は試す-gui-案) の Focus、Recording、Scene Folder、Inspector、Command Palette をそれぞれ試作する。
- [x] [Waffle レイアウト](Themes/README.md#waffle-レイアウト案)の幅 54 の Mixer と Device Rack を下部で切り替える。
- [x] [専用曲での独立 MIDI 再生](Design/Waffle.md#クリップ再生の実験)。曲末に追加せず 3 パートのうち 1 つを次の小節で変更。
- [x] [手動予約と休符](Design/Waffle.md#手動で試す) を専用曲で確認。Waffle の録音・編集操作とミキサー操作を分離。
- [x] Clip Lab の 12 小節反復、全休符からの復帰、シーク前のノートをまとめて鳴らさないことを送信側で確認。
- [ ] クリップ統合前に境界直前の先読み、停止・シーク時の受信音源の消音、長時間反復、別プロジェクトとの分離を確認。
- [ ] 演奏と編集でクリップとアレンジの表示面積を切り替える。階層、録音入力、縮小時、150・200% 表示、マスターとトランスポートの配置も検証する。
- [ ] 短いループの格子編集は別の試作にする。Biscuit の 1 小節にベースと和音を重ね、4 小節の変化を作る。既存アイテムを壊さず、同期・停止・Undo が成立し、標準編集より手順が減るかを比べる。

## 7. Bloom と旧 Studio の独自性を探る

### Bloom ｜ 和音の弾き方で音色を育てる案

[現行の Bloom](README.md#bloom-を弾く) には既に 3 基の発振器と Cascade、Parallel、FM、Scan などがある。Sprout の軽さと Mint の即応性を保ちつつ、Bloom では**押さえている音同士の関係**を演奏に使う案を試す。

- [ ] 同じ 3 音を一斉に弾く場合と、低音を保持して上声を足す場合を比較。最低音を芯に残し、後から加えた音だけに倍音や走査の動きが開く案と、音程間隔で変調量が変わる案を聴き比べる。
- [ ] [Bloom.RPP](Examples/Bloom.RPP) と同じ MIDI で Mint と比較する。ペダル、同音連打、最低音の交代、8 声超過でも音量が跳ねず、奏者が狙って変化を再現できるかを確認。既存の音色を保てる案だけを再開候補にする。

### 旧 Studio ｜ お菓子の詰め合わせを試聴する案

統合パネルは削除済み。[Touch & Assign と Flavours](Actions/README.md) は単独で維持する。再検討する役割は、**同じフレーズのまま、楽器・変調・ビートを一緒に聴き比べること**。仮称は Bonbonnière（菓子箱）。

- [ ] 「一粒」に Charlotte または Patisserie の音色、Assort、Biscuit のパターン、試奏 MIDI、聴きどころのマクロをまとめる。まず既存 RPP のコピーで 3 粒を作り、音量を揃え、同じフレーズで切り替えて試す。
- [ ] REAPER のトラックテンプレート・FX チェーン・プロジェクトタブと手順を比較。元の曲へ戻れること、描画波形・ステップ・録音素材・外部参照まで復元できることを検証する。
- [ ] 標準機能で十分ならデモ集として配布する。独自の操作が必要な場合だけ独立した試作へ進む。各楽器は単独で動作し、旧 Studio への依存は復活させない。

## 8. 演奏・導入・リリース

- [ ] 各機能の完成時に短い曲を本気で作る。冒頭のフック、展開、締めまで作り、ビートが合う曲は Biscuit とベースを組む。主役の変化が聴き取れるか REAPER で通して確認する。
- [ ] 単体版と各ホストの接続、マクロ操作、プリセットの切り替えをデモで確認。実マウスの微調整、Undo / Redo、ペダル、最大発音、負荷、表示倍率は [GUI-CHECKS](GUI-CHECKS.md) に記録する。
- [ ] [一括検査](tests/hosts.py)と配布物の検査を行い、作業用 RPP を除外する。新しい環境で導入、デモ再生、素材の復旧、保存・再読込を確認し、既知の制約と旧曲の扱いを明記する。
