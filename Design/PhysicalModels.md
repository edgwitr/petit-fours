# Pudding のための物理モデリング調査

2026-12-22 時点。対象は [Pudding 全 10 楽器](../Effects/Names.md) と、楽器を横断して使えるモデル。市販品の実機比較は未実施。操作説明、開発者の解説、特許・研究を分けて読む。製品で調整できる項目から内部の方程式は確定できない。以下の実験は Petit Fours 側の提案。

## これまでの根拠

- [試作帳](SmallActions.md#擦弦の独奏) には STK Bowed の公開説明と Bavu らのねじれ波研究。[試奏記録](../DEVELOPMENT-HISTORY.md#pudding-の試奏補正記録) には弓弦摩擦の総説、放射の研究、摩擦と胴を別々に変えた比較がある。ねじれの試作は保留した。
- Iowa MIS の実録音を使い、開放弦や押弦の倍音を複数の時間窓で比較した。例えば A 線 D4 で第 1〜16 倍音のうち第 5〜16 倍音が占める割合は約 8% から 38% に変わり、参照録音は 35%。この録音に対する一指標で、楽器全体の再現度は表さない。調整に使った音と検証用の音を分ける。
- [発音試験](../tests/physical.py) と [Piano 負荷試験](../tests/piano_load.py) は自作モデルの検査。既存製品の比較とは区別する。今回以前の追跡文書・履歴では SWAM、Pianoteq の比較記録は見つからなかった。記録のない調査回数は不明。

## 製品から何を取り出すか

| 製品と公開根拠 | 公開範囲で分かること | Pudding で比較すること |
| --- | --- | --- |
| [SWAM Solo Strings 3.5.2](https://static.audiomodeling.com/manuals/strings/SWAM%20Solo%20Strings%20-%20User%20Manual%20-%20v3.5.2.pdf) | サンプルを用いない擦弦モデル。弓速に関わる Expression、弓圧、接点、弦の減衰、開放弦の共鳴を区別する | Cello・Viola・Violin の弓速と圧を別々に固定。移弦時だけ出る成分と単音にも残る成分を分ける。摩擦式の詳細は未確認 |
| [SWAM Solo Woodwinds 3.8.0](https://static.audiomodeling.com/manuals/woodwinds/SWAM%20Solo%20Woodwinds%20-%20User%20Manual.pdf) ／ [Solo Brass 1.6.3](https://static.audiomodeling.com/manuals/brass/SWAM%20Solo%20Brass%20-%20User%20Manual%20-%20v1.6.3.pdf) | 木管の当該版はサンプル変形と物理合成の併用。金管ではベル共鳴や息の音を個別に調整できる | Flute・Clarinet・Brass ではまず息の雑音を止めて発振のしきい値を調べる。サンプルを必須にしない |
| [Yamaha VL1](https://ca.yamaha.com/files/download/other_assets/9/321049/VL1E1.pdf) | 発振を駆動する部分と管・弦の組み合わせ、駆動部・管や弦・途中の観測点の出力を説明している | 管内の戻り波、リードや唇の応答、最終出力を別々に記録。楽器ごとに発振開始と音程の安定を調べる |
| [AAS Strum GS-2 §5.3](https://www.applied-acoustics.com/strum-gs-2/manual/) | ピック形状、深さ、速度、剛性、減衰で励振を構成。手で弦を止める効果も分ける | Guitar の現在の三角形の初期変位と、弦がピックから離れるまで力を加える方式を比較 |
| [IK MODO BASS](https://www.ikmultimedia.com/joomla/images/ik_images/news/news_attachments/modo_bass_shipping_pr.pdf) | メーカーはモード合成の利用を明記 | 低音弦の余韻を導波路と少数の振動モードで比較。製品のモード数や係数は未確認 |
| [Modartt Pianoteq](https://www.modartt.com/user_manual?product=pianoteq) | 響板の機械インピーダンスと音の長さ、周波数ごとの減衰の関係を説明 | Piano の低音・中音・高音で基音と高次成分の減衰を別々に測る。ペダル共鳴を切ってから比較 |
| [Roland V-Piano 開発者談](https://articles.roland.com/roland-engineering-v-piano/) | 同じ鍵に対応する 3 本の弦を分けてモデル化し、仮想響板と組み合わせた | Piano の同音弦に微小な調律差を与え、うなりと二段階の減衰を別々に測る。単なる離調と結合を比較 |
| [IK MODO DRUM](https://cn.ikmultimedia.com/products/mododrum/index.php?p=specs) | 打点を指定できる。ドラムの物理合成とシンバルのサンプルを併用 | Drum は現在の 6 モードで打点と接触時間を独立に変える。シンバルまで同方式で再現できるとは仮定しない |
| [AAS Chromaphone 3](https://www.applied-acoustics.com/chromaphone-3/manual/) | 二つの共鳴体を並列に鳴らす場合と、片方を叩いて接点からエネルギーを交換する場合を明確に区別 | Mallet の音板と共鳴管、Drum の表裏の膜で、並列・片方向・双方向の 3 条件を比較 |
| [Physical Audio Preparation 2](https://physicalaudio.co.uk/products/preparation-2/) ／ [Modus](https://physicalaudio.co.uk/products/modus/) | 弦、棒、板、ばね、接触する物体を組み合わせる。振幅とすき間によって接触の有無が変わる | Guitar のフレット接触、Drum の響き線に同じ接触計算を使えるか検証。常時つながるばねと衝突を区別 |

## 計算方法まで追える資料

1. [Modartt が明示する特許](https://www.modartt.com/about) [US7915515B2](https://patents.google.com/patent/US7915515B2/en) には、物理パラメータから音色係数を準備し、演奏時に部分音を合成する実施例がある。現行全製品の内部仕様とは断定できない。[modes.jsfx-inc](../Effects/modes.jsfx-inc) は既に係数を更新する条件を絞っている。次は打鍵時にだけ必要な計算と、演奏中も追従する音程・減衰を分けて負荷を測る。
2. [Ducceschi ほか、2021](https://doi.org/10.1121/10.0005008) はハンマーと弦、弦と指板、膜と響き線、リード閉鎖などの衝突を扱う。非線形な接触のエネルギーを二次形式に変換して解く手法を提示。まず 1 自由度で接触前後のエネルギーを検査する。離散化の条件を外れた系での安定性や、特定製品での採用は仮定しない。弓の接線方向の摩擦は別の課題。
3. [Faust physmodels](https://faustlibraries.grame.fr/libs/physmodels/) では導波路、リード、唇などの入出力を調べられる。[既存の導波路](../Effects/waveguide.jsfx-inc) と比較する。外部コードや録音を製品へ取り込まない。

## 最初の比較実験

1. **Cello の原因分離**。[現行の弓弦モデル](../Effects/bowed.jsfx-inc) は既に駒の動きを弦へ戻し、開放弦の状態を保持する。同じ A 線の単音、同一弦の指替え、移弦を同じ強さで鳴らす。駒への入力、戻り、放射音を分け、指替え前後の倍音間の成分と持続後半の第 6 倍音を比較。既存の C4・E4 に加え調整に未使用の録音でも確認する。
2. **Mallet を最小の打撃試験にする**。[現行の 4 モード](../Effects/canele.jsfx) と打点を固定し、単発の衝撃だけを有限時間の接触に替える。弱・中・強で最初の 30 ms の高域比と、その後の減衰を比較する。次に [Piano](../Effects/financier.jsfx) で同じ接触計算が必要か判断する。
3. **結合を独立に検査**。打撃条件を固定して共鳴体を一つ加え、接点の力と速度を記録する。無入力でエネルギーが増え続けないことを確認し、ピーク、減衰、CPU を 48 / 96 kHz で比較する。二つの楽器で必要性を示せた計算だけを共有する。

聴感比較用は音量を合わせる。エネルギーや出力レベルの差を調べる測定には正規化前のデータを残す。実録音との差、従来版との差、負荷を別々に記録し、改善しなかった条件も残す。
