# Petit Fours Actions

Actions → Show action list → New action → Load ReaScript で使いたい Lua または EEL ファイルを登録する。
ショートカットは任意。既存のキーマップは置き換えない。

| ファイル | 操作 |
| --- | --- |
| [Flavours.eel](Flavours.eel) | 選択トラックを上からミント、ラベンダー、アプリコット、ベリー、スカイ、ピスタチオの順に色分けする。変更は一度の Undo で戻せる |

## Touch & Assign

REAPER 7 の単体アクション。Studio や追加の拡張は不要。

1. 通常トラックかマスターの FX で変調したいノブを少し動かす。
2. アクション一覧から `Petit Fours Touch and Assign.lua` を実行する。
3. タイトルのトラック・FX・パラメータを確認し、正弦波の速さ（0.05〜10 Hz）と深さ（0.1〜100%）を入力する。初期値は 0.5 Hz、10%。対象が違えばキャンセルする。

現在値を基準に REAPER 標準の LFO を追加する。調整と解除は FX の Param → Parameter modulation/MIDI link から行える。直後なら Undo で戻せる。
既存の LFO、オーディオ信号による変調、パラメータリンクが有効な対象は変更しない。入力 FX、テイク FX、コンテナ内部は対象外。

## Studio

REAPER 7 で [Petit Fours Studio.lua](Petit%20Fours%20Studio.lua) を登録して Run。
追加の拡張は不要。左のカードを使うには [JSFX](../Effects/README.md) を先に導入する。

1. トラックをひとつ選ぶか、N で末尾に新規トラックを作る。
2. 左のカードか右上に示すキーで追加する。例えば 1 で Sprout、9 で Mousse。
   Sprout、Mint、Bloom（ピリオド）、Biscuit（+）、Patisserie（Shift+J）は先頭に入り、既に音源がある場合は追加を止める。Flour（I）、Cinnamon（O）とエフェクトは末尾に追加できる。
3. 右の一覧には他社製を含む通常のトラック FX が並ぶ。名前で開き、ON/OFF でバイパスする。
   Studio にフォーカスがある間は J/K で移動、Enter で開く、B でバイパス、Esc で終了。
4. T または右上のボタンで Studio の配色を切り替える。選択は次回も保持される。

一覧の製品名にカーソルを置くと、下端に製品名と機能を表示する。一覧に収まらない FX は左側のホイールか **Up / Down** でスクロールできる。先頭の楽器は固定され、隠れた行のショートカットも使える。

Studio は REAPER の FX チェーンを直接編集する。挿入とバイパスは Undo 可能。
音色と接続は各 FX とプロジェクト側で管理され、パネルを閉じても演奏を続けられる。

### Lagoon

音が出ているトラックをひとつ選び Studio で R を押すと、末尾に Glaze → Ripple → Mousse を追加する。
Glaze の A は両方の Mix（最大 80% と 60%）、B は Ripple の Depth、C は Mousse の Decay、D は Ripple の Rate。
Mist と Lagoon を切り替えると浅い揺れと深い残響を比較できる。追加は一度の Undo で戻せる。

G は Glaze だけを追加する。単体では音をそのまま通す。好きな後段 FX のノブを触り、
Param → Parameter modulation/MIDI link → Link from MIDI or FX parameter で Glaze の A〜D を指定する。
複数のノブから同じマクロを参照できる。リンクは REAPER が管理するため Studio は閉じてよい。

### Silk

S で Glaze → Sift → Ripple を追加する。A でカットオフとコーラスの Mix を一緒に上げる。
B はレゾナンス、C はコーラスの深さ、D は速度。F は Sift 単体を追加する。
単体で低域を残す Velvet、中域を強調する Radio、高域を通す Air を試せる。

### Fudge

D で Glaze → Press → Caramel を追加する。A は圧縮比、B は圧縮音の割合、
C は Drive、D は歪みの割合。Press の Threshold を下げると小さな音にも圧縮がかかる。
REDUCTION は原音と混ぜる前の圧縮量を示す。

@ で Shell、# で Crown、$ で Shard を追加する。
C で Press 単体を追加する。ステレオの左右で大きい方のピークを使い、両側を同じ量だけ圧縮する。外部キーはトラックの 3/4 を使う。Studio の並列レーン B も 3/4 を使うため、外部キーと併用する場合は Assort 内で並列化する。
Glue は穏やかな圧縮、Snap は立ち上がりを残す設定、Parallel は強く圧縮した音を原音に混ぜる設定。

## モジュラー編集の設計方針

目標はカードで部品を選び、リストで接続を編集して音を作ること。
Studio は配置と接続の編集を担当し、REAPER は FX の実行とパラメータリンクを担当する。
単体の JSFX は Studio を起動せずに使える。

初期ラック、Lanes、自作ラックを共通の接続データから生成する。音声は直列または並列、
制御は前段から後段のみ。1 出力から複数の入力へ分岐でき、各入力の接続元は 1 つ。
同種の部品も別の ID を持ち、生成前に並びを変えても接続先を識別できる。
モジュールや端子の欠落、重複接続、不正な深さはトラック変更前に検出する。

### Lanes

1. 音が流れるステレオトラックを 1 本選び、Studio で **+ Lanes**（Tab）を開く。
2. **+ Add effect** で各レーンに最大 6 個まで追加する。行をクリックすると上下移動、別レーンへの移動、削除ができる。Clear は下書きを空にする。
3. **Serial** は A の後に B を通す。**Parallel** は Flake で同じ音を A（1/2ch）と B（3/4ch）に送り、Fold で混ぜる。空のレーンには原音が通る。
4. **Insert rack**（Enter）で Glaze と各 FX をチェーン末尾に追加する。並列では Fold の Blend が 50% から始まる。初期配置で Blend を両端に振ると A の Sift → Ripple と B の Mousse を聴き比べられる。

Lanes は挿入前の下書き。挿入後は各 FX で調整し、L で変調を設定する。再度 Insert rack を押すと別のラックが追加される。
並列ラックの挿入・復元は 2ch トラックで行う。3/4ch の既存信号を保護するため、すでに 4ch 以上のトラックでは追加を中止する。

### My racks

1. S で Silk を追加するか、G で Glaze を追加してから好きな Petit Fours エフェクトを並べる。
2. 各 FX の画面で音を調整し、L で接続を編集する。順番は REAPER の FX チェーンで変更できる。
3. L で Studio に戻り、J/K で保存対象の Glaze または変調元を選択する。U → Save to で 4 枠のいずれかを選び、名前を入力する。使用中の枠は上書きになる。
4. 別のトラックで U → Load を選ぶと末尾に追加される。追加は一度の Undo で戻せる。

選択行から前へたどった最初の Glaze から次の Glaze の直前まで（なければ末尾まで）を保存する。
前段に Glaze がなければ最初の変調元から保存する。
音色のパラメータ、個別バイパス、同じラック内の標準マクロ接続が対象。
Lanes の B 側の 3/4ch 配線も復元する。任意のピン配線、テーマ、REAPER の Wet、オートメーションは含まない。Sprout、Mint、他社 FX、外部変調が混ざると保存を中止する。
保存先はローカルの REAPER ExtState。保存枠の上書きはプロジェクトの Undo 対象外。

### Mod links

Shift + Y は Pearl、Shift + W は Whisk、Shift + X は Cutter。Pearl の Out と Tune は別の出力として選べる。Cinnamon の tune に Pearl の Tune を割り当てる場合は深さを 100% にする。[SugarKeys.RPP](../Examples/SugarKeys.RPP) に設定例がある。

V → F → 7 の順で Milk、Sift、Ripple を追加する。各 FX を開いたら Studio に戻る。
L で一覧を開き、Sift の cutoff と Ripple の mix の行でそれぞれ A を押して Milk Out を選ぶ。
同じ波形で明るさとコーラスの量が変化する。

Studio で Silk を追加し、Studio に戻って L を押す。もう一度 L でカードに戻る。
選択トラックの対応パラメータが各行に並ぶ。番号は FX の順番を表す。

- J/K で行を選ぶ。Source 欄または A で前段の Glaze A〜D と各変調元の Out を順番に切り替える。
- 新規接続は深さ 50% から始まる。− と + で 5 ポイントずつ調整する。
- Unlink または X で解除する。External は編集対象外。
- 対応する接続先は Sift、Ripple、Mousse、Press、Caramel のラック使用端子に加え、Swirl の Mix、Bonbon の Frequency と Mix、Flour、Cinnamon の Sustain と Cinnamon の Position と Tune。Swirl の Angle は本体で設定する。
- 空のトラックで V → O → L → A と押すと Milk の Out で Cinnamon の Position を動かせる。

REAPER 側の LFO やオーディオ信号による変調が有効な行、前段の 対応する変調元以外からの接続、
深さが 0〜100% の範囲外の接続は External として保護する。
編集対象の値が読み取れないときは書き込まない。途中で失敗した場合は変更済みの項目を逆順で戻す。
復元にも失敗した場合は REAPER の Undo 履歴を確認する。

開発時はリポジトリ直下で `lua tests/studio.lua` を実行する。
接続テストは REAPER の応答を模擬し、端子名と番号は実際の JSFX ファイルと照合する。

### 並列処理

空のステレオトラックに音源を置き、P → 4 → X で Flake、Caramel、Fold を追加する。
Flake が 1/2 を 3/4 に複製し、Caramel は 1/2 だけを加工する。Fold の Blend を
0% から 100% に上げると原音に戻る。独立した音量で足す場合は X の代わりに E（Batter）。
合流後の 3/4 は無音になる。Studio は必要ならトラックを 4ch に拡張する。
3/4 をサイドチェインなどに使うトラックではこの構成を避ける。
A（Salt）は 1/2 の振幅を 0〜100% で制御する。L の画面では A は接続元の切り替え。

### 単体の変調元

Y で Sugar（発振器）、H で Yeast（MIDI ADSR）を追加できる。空のトラックでどちらかを追加し、O で Cinnamon、L で Mod links、Position の行で A を押す。前段の Out が音色を動かす。複数の変調元がある場合は A で選ぶ。

Q で Wafer、O で Cinnamon を順に追加し、L で Mod links を開く。
Position の行で A を押すと Wafer Out がつながる。初期の深さは 50%、+ で 5% ずつ増やせる。
Out は各オーディオブロックで更新され、同じトラックの後段で共有される。
Cinnamon を鳴らすには MIDI ノートが必要。

- Z の Sprinkle は Random または Input のサンプル＆ホールド。後者では前段の Milk などを Input に接続する。
- Q の Wafer は 1〜16 ステップ、= の Icing は 64 点の補間曲線。下段をドラッグして編集する。Cycle は 1 周の拍数。
- カンマの Ratio は A と B を掛ける、足す、引く、最小、最大、平均の 6 種。出力は 0〜100% に制限する。
- [Wafer.RPP](../Examples/Wafer.RPP) は Wafer → Position と Milk → Fold の接続例。Flake で分岐して Caramel と原音を混ぜる。

### 音声と MIDI に反応する変調元

- `[` の Syrup は左右の大きい方の振幅を追う。Attack と Release で追従時間、Boost で感度を変える。
- `]` の Peel は MIDI ノートごとに 4 区間を一度再生する。各区間の長さは上のノブ、終点の高さは下のグラフを上下にドラッグして調整する。ノートオフ後も最後まで進む。
- `/` の Slice と `;` の Granita は前段を録音する。My racks に録音データは含まれないため、素材はプロジェクトで保存する。
