# Petit Fours 実装記録と設計の経緯

以下の進捗、候補、保留事項は整理前のもの。現在の優先順位と未完了の作業は [開発ロードマップ](ROADMAP.md) を参照。

## 擦弦の奏法と金属弦のギター（2026-12-27）

Piano は完成。Guitar は胴の鳴らない安いギターにナイロン弦を張ったようで、Nylon は胴を強く、Steel は弦から見直しが必要との評価。擦弦には低音の鍵で奏法を切り替える仕組みを足す。

**Violin・Viola・Cello**　C1〜A1 の白鍵で、弓・跳ね弓・トレモロ・ピチカート・ハーモニクス・グライドを選ぶ。どれも同じ弦と胴を鳴らし、弓や指の動かし方だけを変える。

- 弓で弾く音は、変更前と 1 ビットも違わない（3 種の比較用フレーズ）。
- 跳ね弓は動いた弓を弦に落とし、すぐ離す。毎秒 16 回でも、粒の山と谷に 15 dB の差がある。
- ピチカートは指で弦を引いて離す。長さと帯域を実録の単音に合わせた。
- ハーモニクスは鍵の高さで鳴る。2 オクターブ下を押さえ、4 分の 1 の位置に触れた弦を軽く速い弓で弾く。胴からの戻りを弦に入れると特定の音で発振したので、この奏法だけ戻さない。ほぼ純音なので胴の山谷がそのまま出て、音ごとの音量差は大きい。基音だけで弓を加減する補正も試したが、差が縮まらず外した。
- トレモロは低い音で音程がやや不安定。

**Guitar**　同じ環境で録った鋼弦とナイロンの単音（FluidR3、分析のみ）と比べた。

- Steel の高い倍音は、実録の 2〜3 倍の速さで消えていた。2.5 kHz より上で毎秒 80〜150 dB のところ、実録は 30〜45 dB。別に使ってきたもう 1 組の鋼弦の実録は毎秒 65〜140 dB で、以前のこちらに近い。弦の新しさの差と推測し、ナイロンと差の付く前者に合わせた。Steel だけ高域の損失を減らし、弦の硬さによる倍音のずれを加え、弾く幅を狭めた。
- 両方の胴で 200 Hz 付近を強め、1〜2 kHz の箱鳴りを 8〜12 dB 下げた。低い音は以前より長く残る。
- 《Etude》の Acoustic guitar の判定値は Nylon で 0.05 → 0.19、Steel で 0.13 → 0.14。Steel の変化は判定器ではほとんど区別できない。

[Variations](Examples/Variations.RPP)（自作）を奏法切り替えのデモにした。新しい音は未試聴。鍵で選んだ奏法の印は、音声装置のない環境では表示を確認できていない。

## Piano の高音とギターの立ち上がり（2026-12-27）

金管は完璧。Piano は、実物なら高音ほど打鍵音が目立ち、弦が共鳴に隠れていくのに、今の高音は撥弦楽器に近い。Guitar はアコースティックの指弾きにしては少しまろやか。Violin は音を変えなくてよい、との評価。

**Piano**　実録の単音を、弦の倍音とそれ以外に分けて鍵ごとに比べた。

- 実録の打鍵音はどの鍵でもほぼ同じ強さで、高音ほど弦が弱くなって相対的に目立つ。こちらの打鍵音は 4 ms の鈍い山で、800 Hz より下が 10 dB ほど大きく、その上が 10〜20 dB 足りなかった。長さを 1 ms に縮めた。
- 強打した最高音の弦は大きすぎ、弱打では小さすぎた。フェルトの硬さと弦の音量に、鍵の番号だけで決まる滑らかな項を 1 つ加えた。中央の硬さは以前と同じ。
- 響板の長く残る共鳴を 3 倍にした。
- 800 Hz より上の打鍵音と弦の比は、MIDI 93 の強打で -18 → -11 dB（実録 -7）、弱打で -17 → -4 dB（実録 -6）。《木枯らし》のオクターブごとのバランスは 125 Hz〜8 kHz で実録との差 3 dB 以内。最高音 C8 の強打は、まだ実録より打鍵音がかなり小さい。

**Guitar**　実録の弦は弾いた瞬間から鳴るが、こちらは最初の 20 ms の低い倍音が 5〜13 dB 弱かった。胴の共鳴が鋭すぎ、鳴り出すまでに時間がかかっていた。

- 胴の共鳴の幅を 2〜4 倍に広げた。隣どうしの向きを交互にしたままでは、重なった共鳴が中央で打ち消し合ったので、向きは固定の散らばりで決める。
- 胴の曲線を実録から求め直し、2 kHz 付近より上を 4〜5 dB 明るくした。胴を叩く音は弱めた。
- 《Etude》を判定器にかけると、Acoustic guitar の値は Steel で 0.06 → 0.13。同じ曲を実録の単音で並べた音は 0.12。Nylon は 0.05 で変わらず、実録の 0.16 に届いていない。

**Violin** の技巧を今の音源で測った。3 度・6 度・オクターブの重音、G 線だけで弾く高い音、毎秒 14 音の音階、ピッチベンドでのポルタメントは出る。毎秒 8 回の跳ね弓は粒が立つが、16 回では音が弓より遅れる。弦に軽く触れるハーモニクスとピチカートの仕組みはない。

Piano と Guitar の新しい音は未試聴。

## フォルティシモの煌めき（2026-12-27）

Clarinet と Timpani は文句なし。金管のファンファーレは優雅で華やかだがフォルテの華やかさで、フォルティシモはもっと煌めくとの指摘。

- 《Triomphe》の息の強さは中央値 0.74 で、フォルティシモのしくみは 3 割ほどしか働いていなかった。強打と CC11 を最大近くまで使い、中央値を 0.88 にした。終わりの Trumpet は最高音の D6 へ上がる。
- 音も 5 kHz より上が暗かった。フォルテの輝きは残し、それを超えた息の 3 乗で立ち上がる高い帯域（2.5〜12 kHz）を足した。
- 高い倍音が毎周期同じに揃うと Synthesizer や Accordion と判定されやすい。輝きの強さを毎秒 30 回ほどまでの速さで揺らすと減った。1 周期ごとに揺らすと Trumpet の判定が下がった。
- 《Triomphe》では 4〜16 kHz が前回より 10〜15 dB 強い。強さ 85 の音はほぼ変わらない。[Parade](Examples/Parade.RPP) は Brass が大きくなったので 4 dB 下げた。

未試聴。フォルティシモの録音との比較はできていない。

## 金管のフォルティシモと面の響き（2026-12-27）

試聴では Clarinet と、金管のメゾフォルテが完璧。Clarinet は B でリードミスが多く、Timpani は破裂音が紙っぽくて目立つ。

| 楽器 | 原因 | 変更 |
|---|---|---|
| Clarinet | 高い音から低い E などへ跳ぶと、管に残る前の音に引かれて第 3 倍音に乗り、12 度上の B で鳴り続けた。跳躍 45 通りのうち 10〜15 通りで起きた | 指が大きく跳ぶほど、切り替え中の前の響きを弱める。0 通りになった。全音程に同じ式 |
| Brass | 強さ 90 から 127 で音色がほぼ変わらず、大きいだけのメゾフォルテだった（Trumpet の重心 1030 から 1100 Hz） | 強さ 90 付近を超えると唇の開閉が鋭くなり、管の中で崩れた波がベルからまっすぐ出る。127 で重心は約 2070 Hz。それより弱い音はほぼ変わらない（強さ 85 で 4 kHz までの差が 1 dB 以内） |
| Drum（Kettle） | 録音の強打は 400〜1200 Hz、つまり面の響きが約 7 dB 強かった | 強打で面全体の振動を起こし、裂ける音は約 7 dB 下げて低くした。Kettle 0 は変わらない |

判定の度合いは、強さ 125 の Timpani が 0.39 から 0.47、《Timpani》全体が 0.46 から 0.62。[Triomphe](Examples/Triomphe.RPP) の Trumpet だけを鳴らすと 0.70。金管のフォルティシモは録音が手元になく、弱音から強音への変わり方を延ばして決めた。

未試聴。

## 管を通る息とティンパニの破裂音（2026-12-26）

Clarinet は「キュポン」が薄くなったがそれらしくなく、Brass とともに細い管を息が通る音が足りないとの指摘。録音から倍音を除いて残る音を測ると、発音の 20 ms 前から息が鳴り、弱い音ほど息の割合が大きく、Clarinet では舌を離した瞬間に強まった。こちらは弱い音の息が録音より 10〜20 dB 小さく、発音時のはじけもなかった。

- [wind.jsfx-inc](Effects/wind.jsfx-inc) に `wind_air` を足し、Clarinet と Brass が別々に持っていた息の雑音を置き換えた。Brass は以前「雑音が多すぎる」とあったので、録音に合わせた量より控えめにした。Flute の出力は変わらない。
- Clarinet はリードから直接出る高い音を減らし、部屋の反射を少し増やした。Clarinet と判定される度合いは《Capriccio》で 0.22 から 0.32。
- Brass の判定は上がっていない。Trumpet の単音は息を増やすほど下がる（息なし 0.36、録音に合わせた量 0.28）ので、耳で確かめる。
- Kettle を上げた Drum は、打つ力が一定を超えると皮が紙のように裂ける音を出す。Mallet 50 では強さ 110 付近から出始め、127 で最大。硬いばちほど弱い打鍵から出る。Kettle 0 の太鼓では鳴らない。録音の最強音より意図して派手にしてある。[Timpani](Examples/Timpani.RPP) のアクセントで聴ける。

未試聴。

## 3 回目の採点と「シンセらしさ」の正体（2026-12-26）

採点は Marimba が完璧、Violin はヴァイオリンに聞こえるが少し苦しそうで拙い演奏、金管は方向は良いがまろやかでクリアすぎてフィルタで作ったシンセと変わらない、Clarinet は 40 で音の切り替わりが「キュポン」と鳴る、Timpani は鉄板のよう。Marimba、Flute、Viola、Cello の出力は変えていない。

録音を倍音に分解し、性質を 1 つずつ抜いて音の種類の判定（YAMNet）に掛けた。倍音の強さと音程を止めると、本物の録音も Synthesizer や Alarm と判定された。雑音を抜いても点は落ちない。足りなかったのは雑音でなく、倍音ごとにばらばらな動きだった。録音では倍音どうしの動きの相関が 0.2〜0.3、こちらは 0.97 で全部が一緒に動いていた。

| 楽器 | 原因 | 変更 |
|---|---|---|
| Brass、Clarinet、Violin | 部屋の反射と奏者の揺れがなく、倍音が一体で動いた | [air.jsfx-inc](Effects/air.jsfx-inc) を新設。床と壁を回る 10 本の経路がゆっくり動く |
| Brass | 高域をベルのフィルタで削り、強弱の差が小さかった | 強い波ほど山が先に進む変形を式で解き、明るさを音源側に移した。Trumpet の強音は録音と 3 dB 以内 |
| Clarinet | 偶数倍音が 10〜20 dB 強く、指を替えると管の長さが滑り、舌で切ると前の音と二重に鳴った | 管の中の圧力を放射し、小さな穴が低音を出しにくいことを入れた。長さは滑らせずに切り替え、舌で切っても同じ管を鳴らし続ける |
| Timpani | 1.5〜4 倍の成分が 6〜15 dB 強く、10 倍より上がほぼ無かった | 主の振動以外を弱め、打つ力の 4 乗で増える皮のざらつきを足した |
| Violin | 弓を返すたびに弓速が 0 に落ち、約 11 dB 凹んだ | 返した直後から弓が流れる。凹みは平均約 7 dB。ビブラートを録音の幅へ狭めた |

判定の度合い（その楽器名、1 が最大）は、Timpani の単音が 0.24 から 0.77、《Bourree》の Violin が 0.39 から 0.53、《Quatuor》冒頭の Trumpet が 0.17 から 0.41、全員の部分の Brass が 0.22 から 0.55。判定は目安で、良し悪しは表さない。未試聴。

独奏曲に [Csardas](Examples/Csardas.RPP)（自作）、金管のフォルテに [Promenade](Examples/Promenade.RPP) を足した。残る差は、Tuba と、《Capriccio》の Clarinet（0.22）が録音ほどはっきり判定されないこと、Timpani の強打で紙が破れるような音がまだ弱いこと。

## 2 回目の採点と金管 4 種（2026-12-26）

採点は Flute が文句なし、Timpani と Marimba が 90、Brass と Clarinet が 70。Violin は低音域以外が苦しそうな音のままで、前回の高域の持ち上げは的外れだった。Flute と Viola、Cello の出力は変えていない。

| 楽器 | 指摘 | 分かった原因 | 変更 |
|---|---|---|---|
| Violin | 低音域以外がチープで苦しそう | 高い音は 1 周期が数十サンプルしかなく、弓の計算が粗くて振動が乱れた。弱く弾いても暗くならず、ビブラートは約 10 セントと浅く、離した音がすぐ止まった | 弦と弓を 4 倍細かく計算する。弱いほど高域を丸め、自動ビブラートを深く速くする。余韻の標準を 300 ms にし、胴の特性を録音に合わせ直した |
| Brass | 華やかさの芯がなく雑音が多い。ほかの金管も欲しい | 音の揺れが速すぎて雑音に聞こえていた | 揺れと息の音を減らした。Trumpet、Trombone、Horn、Tuba を選べる。唇の速さと管の特性だけが違う |
| Clarinet | Brass と同じ | 同上 | 揺れと息の音を減らし、管の特性を録音に合わせ直した |
| Marimba | マレットが硬すぎる | 標準の接触時間が短かった | 同じ Hardness で接触時間を 1.9 倍にした。以前の 50 は今の約 70 |
| Timpani | どこかおかしい | 推測: 基音より 5 度上のほうが長く残り、音程の芯が余韻の途中で入れ替わっていた | 基音がいちばん長く残るようにした |

Violin の《Bourree》は弾き方も直した。短い音にもビブラートをかけ、音の間を詰めた。音の種類を判定する YAMNet では、冒頭 32 秒が Violin と判定される度合いが 0.06 から 0.39 に上がり、Accordion は 0.40 から 0.06 に下がった。金管は [Quatuor](Examples/Quatuor.RPP) で 4 種を順に聴ける。

比較には前回の録音に加え、[VSCO 2 CE](https://github.com/sgossner/VSCO-2-CE)（CC0）を使った。録音は同梱していない。

互換性: Brass に Instrument（9 番目の値）が増え、標準の音量は -5 dB。古い Horn プリセットは Horn を選ぶ音に置き換えた。Violin は計算が約 1.5 倍重い。どれも未試聴。

残る差は、Tuba と Clarinet が録音ほどはっきりその楽器と判定されないこと、Trumpet の弱音が 1.6 kHz より上で 10 dB 以上明るいこと。

## 独奏の試聴と実録音に合わせた作り直し（2026-12-26）

独奏 8 曲の試聴評価は、Viola が満点、Violin 80、Marimba 70、Guitar・Flute の中高音・Clarinet が 60、Brass と Timpani が 0。Viola と、低音が満点だった Flute の発音方式は基準とし、Viola と Cello の出力は変えていない。原因は実録音と同じ音を並べて探した。

| 楽器 | 分かった原因 | 変更 |
|---|---|---|
| Brass | 低音がこもり、強弱で音色が動かなかった | 唇が開く時間を周期の割合でなく秒で決める。低い音ほど倍音が多く、強く吹くと時間が縮んで輝く |
| Flute | 中高音の 2 倍音が弱く、倍音が揺れず正弦波に近かった | 息の当たる位置をずらし、そのずれを揺らす。短い管ほど反射を弱める |
| Clarinet | リードのうなりが出ず、倍音が止まっていた | リードの開きを揺らし、1.5 kHz より上はリードの息を直接鳴らす。強く吹くと音程が上がる誤差も直した |
| Marimba | 実物にない 5.3 倍のねじれが金属的に響き、10 倍の「コッ」がなかった | ねじれを弱め、10 倍を短く強く鳴らす。管の空気が基音を遅れて膨らませる。枠の打音を強めた |
| Timpani | 強打で音程が落ち、強弱で音色が変わらず、高いモードがすぐ消えた | 音程の落ちを 1/3 にし、モードを 24 から 64 に増やし、弱打ではばちが長く触れる。空気を押すモードは 125 Hz 付近に固定した |
| Guitar | 高音が低音と同じ速さで減り、胴の打音がなかった | 音が高いほど、また胴の共鳴に近いほど早く減る。指が胴を叩く音を足した |
| Violin | 高音域の 2〜10 kHz が足りなかった | 胴の放射をその帯域で 2〜5 dB 持ち上げ、残りを 2 dB 下げた |

どれも全音域で同じ式を使い、音域ごとの補正はない。比較には tonejs-instruments（CC BY 3.0）と、Marimba・Timpani・Tom・木琴類に [VCSL](https://github.com/sgossner/VCSL)（CC0）を使った。録音は同梱していない。

Timpani の曲は連打が続いて余韻が聞こえなかったため書き直した。Etude はスチール弦にした。[voices.py](tests/voices.py) は 6 楽器を 44.1 / 48 / 96 kHz、[bowed.py](tests/bowed.py) は Violin を 48 / 96 kHz、Viola を 48 kHz で通過。同じつまみでも以前とは音が違う。未試聴。

残る差は、Brass と Clarinet の倍音の揺れが実録音より小さいこと、2 倍音以上の細かい凹凸が録音ごとの個体差まで再現されないこと、Vibraphone と Glockenspiel を減衰だけしか合わせていないこと。

## 独奏曲と擦弦の音量差（2026-12-26）

作り直した Piano は《木枯らし》で 90 点。残りの 8 楽器にも独奏曲を 1 曲ずつ用意した。曲名と出典は [Examples](Examples/README.md#bonbon-の独奏)。スラー、アクセント、スタッカートは楽譜から読み取り、テンポ、強弱、息継ぎ、CC を付けた。

実曲で弾くと、Violin と Viola は音ごとの音量差が大きかった。同じ強さの長い音で、隣の半音との差が最大で約 16 dB あり、Violin の最高音域は低音より約 9 dB 小さかった。胴の共鳴の隙間に基音が落ちるため。胴の特性から各音の鳴りやすさを計算し、鳴りにくい音ほど弓を速く、鳴りやすい音ほど遅くする「手」を [bowed.jsfx-inc](Effects/bowed.jsfx-inc) に加えた。全音域で同じ式を使い、差の 7 割を埋める。弓側で直すので、胴の音色は変わらない。

| 長い音の音量（弦 7 半音ごとの平均） | 変更前 | 変更後 |
|---|---|---|
| Violin | −15.3〜−26.6 dB | −19.8〜−23.6 dB |
| Viola | −16.6〜−22.0 dB | −19.0〜−20.2 dB |

Cello にも同じ傾向がある（低音 −19 dB、最高音域 −29 dB）。試聴で楽器として高い評価だったため 0 にしてあり、出力は変わらない。8 曲とも全音符が鳴り、音割れはない。未試聴。

## Mallet と Drum の作り直し（2026-12-26）

どちらも強く叩いても音色がほとんど変わらず、左右が同じだった。Piano のハンマーの接触計算を [strike.jsfx-inc](Effects/strike.jsfx-inc) に切り出して 3 楽器で共有した。Piano の出力は切り出し前と完全に一致する。

- **Mallet**　音板ごとに曲げ 5、ねじれ 3 のモード。ばちの力で枠も短く鳴る。Decay は秒から割合に変え、50% を楽器ごとの標準にした。シロフォンの減衰は tonejs-instruments の [xylophone](https://www.npmjs.com/package/tonejs-instrument-xylophone-wav)（CC BY 3.0）の分析を参考にした。録音は同梱していない。ほかの 3 種は実録と比べていない。
- **Drum**　円形膜の 24 モード。打点での揺れはベッセル関数から求める。強打は膜の張りで音程が上がってから落ち着く。Kettle は空気の重さで低いモードを下げ、振動の比を 1:1.47:1.95:2.43 にする（ティンパニは約 1:1.5:2:2.5）。実録とは比べていない。

[voices.py](tests/voices.py) で 44.1 / 48 / 96 kHz の音程、強弱、連打、余韻、極端な設定での音割れを検査した。旧来のつまみの値とは互換性がない。未試聴。

## Flute・Clarinet・Brass の作り直し（2026-12-26）

3 つとも、息を強めても音量が変わるだけで音色が動かず、CC11 も効かず、左右が同じだった。息、舌、ビブラート、スラー、CC の受け方を [wind.jsfx-inc](Effects/wind.jsfx-inc) で共有し、発音のしくみだけを楽器ごとに置いた。

- **Clarinet**　リードの隙間と圧力差から流れを毎サンプル解く。強く吹くとリードが管を塞ぐ。
- **Flute**　息の振れで流れの向きが切り替わる。弱い息ではなめらかに、強い息では急に切り替わる。
- **Brass**　唇が 1 周期に 1 回だけ息を通し、強く吹くほど通る時間が短い。大きな波ほど管の中を先に進む変形も加えた。

放射の曲線は tonejs-instruments の [flute](https://www.npmjs.com/package/tonejs-instrument-flute-wav)・[clarinet](https://www.npmjs.com/package/tonejs-instrument-clarinet-wav)・[trumpet](https://www.npmjs.com/package/tonejs-instrument-trumpet-wav)（CC BY 3.0）の分析から決めた。録音は同梱していない。普通の強さでの倍音の強さの差は平均で Flute 約 5 dB、Clarinet 約 7 dB、Brass 約 4 dB。録音は 1 段階の強さしかないため、弱音と強音の音色は楽器の一般的な性質に合わせた推定。

舌で始める音は、最初の約 40 ms だけ弾いた高さの波で発振を助ける。検査の範囲で音程の誤差は 8 セント以内、強弱の幅は 30 dB 以上。旧来のつまみの値とは互換性がない。未試聴。

## Guitar の作り直し（2026-12-26）

全楽器を調べると、Guitar は強く弾いても明るくならず、胴の共鳴が 3 つしかなく、左右が同じで、96 kHz では高音が 4 dB 大きかった。Piano と Cello で効いたやり方に揃えた。

- **弦**　減衰を 1 秒あたりの量で決めるので、サンプルレートで音が変わらない。44〜96 kHz で音程の誤差は 0.2 セント以内。
- **弾き方**　指が離れる瞬間を 2 つの山として弦に入れる。強く弾くほど山が鋭くなる。
- **胴**　104 の共鳴を左右へ別々の向きで放つ。計算は Piano の響板から切り出した [bank.jsfx-inc](Effects/bank.jsfx-inc) を共有する。切り出しの前後で Piano の出力は波形まで一致した。

減衰と放射の曲線は、tonejs-instruments の [ナイロン弦](https://www.npmjs.com/package/tonejs-instrument-guitar-nylon-wav)と[鉄弦](https://www.npmjs.com/package/tonejs-instrument-guitar-acoustic-wav)（CC BY 3.0）の分析から決めた。録音は同梱していない。倍音ごとの強さの差は平均 5.8 dB。弾く位置が録音ごとに違うため、これ以上は合わせていない。Decay と Damping は秒と旧来の量から、50 を実録の値とする % に変わった。未試聴。

## Violin と Viola を Cello の模型へ（2026-12-26）

Cello の弦・駒・胴・弓を [bowed.jsfx-inc](Effects/bowed.jsfx-inc) に移し、3 つの楽器で共有した。楽器ごとに違うのは、開放弦、胴の大きさ、弦の損失、弓の重さ、低い 7 つの共鳴、放射の 15 点の曲線だけ。乱数を固定した Cello の出力は、移す前と波形まで一致した。

Violin の曲線は [tonejs-instruments](https://www.npmjs.com/package/tonejs-instrument-violin-wav) の 15 音（CC BY 3.0）を分析して決めた。最大 40 本の倍音の強さを比べた差は平均 4.0 dB。録音は同梱していない。Viola は手元に録音がなく、同じ曲線を胴の大きさの比 1.27 で下げた推定。

Violin で弓圧を強めると音程が最大 100 セント下がったため、弓の重さを楽器ごとの値にした。強めても下がるのは 20 セント以内。Violin と Viola のつまみは Cello と同じ 11 個になり、CC も共通。Contact の値の意味が変わり、和音は 1 弦 1 音の 4 声になった。両方とも未試聴。

## Piano の強弱（2026-12-26）

作り直した Piano は、強く弾いても明るくならなかった。C4 を弱打から最強打まで変えると、実録では 2〜5 kHz の比率が約 27 dB 増えるのに 8 dB しか増えない。実録の素材は録音時に音量差が縮められていて、その音量にハンマーの速さを合わせたのが原因。層ごとの録音音量を切り離して当て直し、ハンマーの速さをベロシティに比例させた。同じ比較で約 24 dB になった。

響板は変位ではなく速さを放射する形に直した。高い共鳴の裾が低域へ漏れて左右が同じ音に固まる問題がなくなった。鍵ごとの整音は、響板の山谷に当たった倍音を一つずつ均す計算に替えた。隣の鍵との音量のばらつきは標準偏差 1.2 dB、実録は 1.1 dB。

## Piano の作り直し（2026-12-26）

《木枯らし》で弾くと酷い、C6 付近だけを直し続けた結果ではないか、という指摘を受けて一から書き直した。旧版は鍵の範囲で切り替わる補正が約 20 か所あった。実録と比べると、高音は 1 秒後に 20 dB 以上早く消え、最低域は明るすぎ、左右の差は全くなかった。

全鍵を同じ滑らかな式で決める。実際のピアノ（Salamander Grand、Yamaha C5、CC BY 3.0）の 30 鍵・3 段階の強さを、分析だけに使って式の係数を求めた。録音も測定値の表も同梱しない。

- **弦**　倍音ごとに、速く消える強い成分と、残る弱い成分を持つ。倍音のずれと減衰は鍵の番号の式で決まる。鍵ごとの違いは固定の散らばりだけ。
- **ハンマー**　フェルトの反発を弦の動きと同時に解く。1 サンプルの間にフェルトへ与えた仕事と返ってくる仕事を一致させた。以前の解き方では最高音の強打が 44.1 kHz で 8 dB 膨らんだ。
- **響板**　全鍵共通の 420 個の共鳴。左右へ別々の向きで放つ。響板の凹凸で鍵ごとの音量が揃わないため、全鍵を同じ計算で均す（整音）。
- **負荷**　32 サンプルごとに共鳴の状態を進め、間は内積で読む。同時発音は 16 から 64 に増えた。《木枯らし》全曲 188 秒の書き出しに使う CPU 時間は約 53 秒。旧版は 100 秒でも終わらなかった。

《木枯らし》の 3 か所を実録の単音を並べた音と比べると、オクターブごとのバランスの差は 100 Hz〜8 kHz でおおむね 4 dB 以内。1 秒までの減衰も低音から高音まで近い。2 秒を過ぎた高音は実録より数 dB から十数 dB 小さい。録音の残響や雑音も含まれるため、合わせ込みは止めた。隣の鍵との音量差は最大 4.4 dB（MIDI 87）。

Hammer・Strike・Decay・Stiffness は 50 が中央の値になり、Decay の単位は秒から % に変わった。Resonance と Width を追加。保存済みの曲では音色を選び直す必要がある。出力のピーク制御はなくした。音の良し悪しは未試聴。

## Cello の噛みと引き継ぎ（2026-12-26）

弾き始めを直した版の評価は「中級者」。音源ではなく演奏の問題で、噛ませる音と滑らかにつなぐ音の区別がないという指摘だった。CC なしの初心者でも 70 点、CC を書き込めば 100 点、を目標に置いた。

- **噛みの軸**　CC16 と Bite。最初の 9 周期の導きを短くし、弓のざらつきと、弾き始めに弦をつかむ重さを増す。差を作るのは主に重さだった。
- **引き継ぎ**　CC1・11・16・17・18 は、書かれた項目だけ自動の値と入れ替わる。以前の CC1 は自動の揺れに足していたため、揺れなしを書けなかった。
- **自動の表情**　重ねると滑らか、離すか強く弾くと噛む。長い音ほど揺れが深まり、一弓ごとに膨らむ。

検査の短い連打で、倍音と倍音間の比は CC16 が 0 のとき 27〜29 dB、127 で 12〜14 dB。CC17 は強めすぎると音程が約 30 セント上ずったので、上半分の幅を狭めた。導きを 12 周期に延ばすと YAMNet の Cello の値が下がり、9 に戻した。全曲の値は CC なし 0.33、全 CC 0.27。表情の良し悪しを測る値ではない。両版とも未試聴。

## Cello の弾き始め（2026-12-26）

作り直した Cello は試聴で「楽器としては 100 点、ただし下手な人の演奏」。弓の擦れ始めが雑音に近いという指摘を受けた。

弓の下の弦の速さを調べると、弓の返しに約 60 ms、次の弓が乗るまでさらに約 50 ms かかり、その間は 1 周期に何度も細かく滑っていた。返しを時定数 8 ms に速め、最初の 9 周期だけ滑る時点を 1 周期に 1 回へ導く。以後は摩擦だけで決まる。鳴っている弦へのスラーでは残り 5 周期だけ導く。

[cello.py（現 bowed.py）](tests/bowed.py) の短い連打で、発音 50〜140 ms の倍音と倍音間の比は平均 11.7 → 28.5 dB。導く長さを 7・8・10・12 周期とも比べた。短いと濁りが戻り、長いと YAMNet の Cello の値が下がったため 9 とした。検査は 24 dB を下限にする。改善後の音は未試聴。

## Cello の作り直し（2026-12-26）

抑揚を付けても評価は 20 点のままだった。原因は弾き方でなく音色と判断し、[Cello](Effects/bonbon-cello.jsfx) を独立した模型として書き直した。互換性はない。

実物の単音から各倍音の平均の強さだけを写し、揺れを除いて鳴らすと、音の種類を判定する YAMNet の Cello の値が 0.50 から 0.00 に落ちた。音程の揺れだけ、雑音だけを戻しても 0.01 以下。倍音ごとの 40 Hz 以下の強弱を戻すと 0.36、音程の揺れも戻すと 0.47 になった。実物の強弱はビブラートの速さとその倍数に集中する。特定の音の倍音比を録音に寄せてきた従来の補正は、この動きを作っていなかった。

- 4 本の弦が 1 つの駒と胴を共有する。胴は 96 の共鳴で左右に放射する。個別の音に合わせた補正はない。
- 小さなビブラートが鋭い共鳴を横切り、倍音ごとの強弱になる。
- 弓の重さを弓速と接点から決め、弦が 1 周期に 1 回滑る範囲に保つ。

7 音の平均は実物 0.50、試作 0.46。探索に使わない 10 音では、同じ作りの途中版が 0.12〜0.20、実物 0.24。単音は揺れが大きく、JSFX 版の 10 音は短い響きを加えて 0.28 だった。Prelude 全曲は Pavlova 込みで 0.38、旧版の冒頭は上位 9 種に Cello が入らなかった。判定器の値であり、聴感の点数ではない。係数の探索でも同じ判定器を使ったため、独立した評価は試聴で行う。

係数は [tonejs-instruments](https://www.npmjs.com/package/tonejs-instrument-cello-wav) のチェロ録音（CC BY 3.0）を分析して決めた。胴の放射は全音域の平均から求めた 15 点の曲線。録音は同梱していない。

[Prelude](Examples/Prelude.RPP) は全 42 小節に広げた。音符とスラーは [Jan Vogler 版](https://tonebase-cello-client.s3.amazonaws.com/enrichment/editions/bach_-_cello_suite_no._1_in_g_major_--_jan_vogler_-_tonebase_cello_edition.pdf#page=1)の音符の座標から読み取り、指番号は使っていない。抑揚とテンポは自作。

[bowed.jsfx-inc](Effects/bowed.jsfx-inc) からチェロ専用の処理を外し、353 行を 117 行にした。Violin と Viola の出力は変更前と完全に一致。[cello.py（現 bowed.py）](tests/bowed.py) は 44.1・48・96 kHz で合格（Linux 版 REAPER 7.86）。画面は Chocolat と Whipped Cream の通常幅と狭い幅を確認した。

## Cello の抑揚（2026-12-26）

これまで Cello が受ける CC は CC1 のビブラートだけで、発音後の強弱を変えられなかった。Prelude にも CC はない。CC11 で弓を動かせるようにした。

弱い弓では D・A 線の接触幅を広げ、音を暗くする。以前は A3 の明るさ（12 kHz までのパワーの重心）がベロシティ 20 と 127 で 1294 / 1426 Hz とほぼ同じだった。変更後は 546 / 1426 Hz。C・G 線は元から変わるのでそのまま。録音に合わせたベロシティ 95 以上の持続音は変わらない。それより弱い音を含む既存曲は少し静かで暗くなる。

CC11 で弓を遅くすると、弓圧が残って弦を押さえすぎ、戻したときに 7・8 倍音の強い大きな音へ移ったまま戻らないことがあった。弓圧も一緒に抜き、ほぼ止まった弓は最初の滑りからつかみ直す。8 つの音高と 7 通りの動かし方で、戻した後の音量か倍音が 3 dB を超えてずれた数は、対策なし 40、つかみ直しのみ 17、弓圧のみ 14、両方 0（56 件中）。Violin と Viola でも同じずれが出るため未対応。

Linux 版 REAPER 7.86、48 kHz で測定。擦弦 3 種の [physical.py](tests/physical.py) は 48 / 96 kHz で合格。音の良し悪しは未試聴。

## Patisserie の Lua と試聴の記録（2026-12-26）

[patch.lua](Actions/patch.lua) で Patisserie の音色を[名前付きの表](Actions/README.md#patisserie-を-lua-で組む)から組み立て、画面で作った音色を同じ形に書き出せるようにした。保存形式は v6 のまま。端子と範囲は Effects の宣言を読み、Lua 側に写しを持たない。REAPER 標準の API は FX のパラメータだけを扱い、配線は保存データの中にあるため独自に実装した。

[listen.py](tests/listen.py) は変更前後の音源を書き出し、名前を隠した比較用の曲と採点表を作る。点数は Design/Listening.csv に残す。初版は同名のインストール済み音源を新旧両方で鳴らしていたため、曲の隣のファイルを `<Project>/` で指定し、書き出しが同一なら止まるように直した。使い方は[試聴の一巡](tests/README.md#試聴の一巡)を参照。

Chocolate の In を 99.9% にして保存すると、32 ビットの丸めで上限を超え、開き直したときに音色全体が空になる不具合を修正した。Patisserie の全ノブで、読込時の範囲検査が丸め誤差を許す。Butter と Cream の Rate にあった個別の例外は不要になり削除。修正前の版で保存した 99.9% の音色も、ファイルに残っていれば開ける。

パターンを書き出す Macaron.lua（旧 Biscuit.lua）と Lua の入口 `pf.macaron()` を削除した。REAPER に登録済みなら Action List から外す。書き出し済みの MIDI とセルには影響しない。

Lua 5.4 と Python の検査に加え、Linux 版 REAPER 7.86 で [patch_reaper.lua](tests/patch_reaper.lua) が合格。新規作成、書き換え、Undo / Redo、保存と再読込、全 24 素材、不正な値の拒否を確認した。Bonbon Piano と Cello の書き出しから Blind.RPP の作成まで通した。macOS での自動書き出し、実録の頭出し、画面で編集した音色の書き出しは未確認。

## ファイル名を採用名に統一（2026-12-26）

製品の JSFX、同梱 RPL、製品別の共有ファイルを採用名に揃えた。小文字にし、空白はハイフンにする。JSFX の処理、RPL の中身、ホストの保存 ID は変更なし。同梱曲、Actions、検査、文書のリンクも更新した。以下の履歴のリンクは新しいファイルを指す。

素材抽出と Pantry の同期は、FX 名の判定がハイフンに対応していなかったため修正した。

以前の曲と FX チェーンは自動移行しない。**旧名のいくつかは別の製品の新名になった**ため、差し替えないとエラーにならず違う FX が開く。例えば旧 `macaron.jsfx` はピッチシフト、新 `macaron.jsfx` はドラムマシン。該当する名前は太字で示す。一括置換では順番に置き換えず、全体を一度に変換する。

| 旧 | 新 |
| --- | --- |
| assort | dobos-torte |
| batter | hand-mixer |
| biscuit | macaron |
| bonbon | doughnut |
| brioche | lava-cake |
| brittle | gingersnap |
| caramel | creme-brulee |
| **cassata** | flan |
| chantilly | conversation-tart |
| charlotte | sweets |
| chime | canele |
| cinnamon | cream-horn |
| clarify | blancmange |
| confetti | granita |
| coulis | financier |
| crown | florentine |
| crumb | peanut-brittle |
| cutter | measuring-spoon |
| decaf | hummingbird-cake |
| domino | battenberg |
| fizz | lemon-drop |
| flake | egg-separator |
| **flan** | ribbon-candy |
| flour | lamington |
| fondant | mud-pie |
| ganache | baked-alaska |
| gelato | sorbet |
| glaze | rolling-pin |
| **granita** | rice-pudding |
| honeycomb | honeycomb-toffee |
| icing | pastry-brush |
| **macaron** | floating-island |
| **madeleine** | millefeuille |
| marzipan | churro |
| meringue | marshmallow |
| milk | whisk |
| **millefeuille** | croquembouche |
| millet | pie-divider |
| mint | palmier |
| mochi | molasses-cookie |
| molasses | spatula |
| **mousse** | pavlova |
| nougat | whoopie-pie |
| opera | cassata |
| **palmier** | crepe-suzette |
| parfait | rainbow-cake |
| pearl | cookie-cutter |
| peel | decorating-pen |
| pinch | pound-cake |
| popcorn | checkerboard-cookie |
| pralinette | baumkuchen |
| press | fudge |
| pudding-bow | bonbon-bow |
| pudding-brass | bonbon-brass |
| pudding-cello | bonbon-cello |
| pudding-clarinet | bonbon-clarinet |
| pudding-drum | bonbon-drum |
| pudding-flute | bonbon-flute |
| pudding-guitar | bonbon-guitar |
| pudding-mallet | bonbon-mallet |
| pudding-piano | bonbon-piano |
| pudding-viola | bonbon-viola |
| pudding-violin | bonbon-violin |
| quince | souffle |
| ratio | kitchen-scale |
| ribbon | cotton-candy |
| ripple | trifle |
| roulade | cinnamon-roll |
| salt | cream-puff |
| scoop | funnel |
| shard | biscotti |
| shell | fortune-cookie |
| sherbet | mousse |
| sift | chiffon-cake |
| skim | shortbread |
| slice | truffle |
| **spatula** | lunettes |
| sprinkle | cookie-scoop |
| sprout | madeleine |
| strudel | banana-split |
| sugar | butter |
| swirl | pinwheel-cookie |
| syrup | thermometer |
| taffy | sandwich-cookie |
| tatin | tarte-tatin |
| tiramisu | rocky-road |
| toffee | swiss-roll |
| torte | baklava |
| **trifle** | nanaimo-bar |
| **truffle** | sugar-plum |
| turntable | panna-cotta |
| twist | marble-cake |
| wafer | muffin-tin |
| **whisk** | kitchen-timer |
| yeast | piping-bag |

## 第二次監査後の変更（2026-12-25）

- 旧 Fold を [Batter](Effects/hand-mixer.jsfx) に統合。Blend は先頭、独立 A・B は 2・3 番、Mode は 4 番。Patisserie は 13 番の名前を Batter に変更し、Blend 端子と Depth を維持。単体の旧パスと旧 Batter の設定は自動移行しない。4 音色と 2 曲の変調先を更新。[検査](GUI-CHECKS.md#batter-の統合2026-12-25)
- Pudding 11 楽器と付属 RPL 10 本を `pudding-楽器名` に揃え、同梱曲と検査の参照を更新した。音源と RPL の内容は同一。旧ファイル名の対応は Piano＝financier、Mallet＝canele、Guitar＝linguette、Drum＝savarin、Viola＝croissant、Flute＝souffle、Brass＝cornet、Clarinet＝choux、Violin＝violin、Cello＝cello、Bow＝bow。
- [Pantry Save As](Actions/README.md#pantry) を追加。Pantry Bank は単体製品でも埋め込みと参照が混在する RPL を変換できる。保存形式は変更なし。[実機記録](GUI-CHECKS.md#別名保存と混在バンク2026-12-25)
- Pantry の自動同期で、一時的な読込失敗を検出済みの保存先ごとに最大 3 回再試行。別名保存を検出すると新しいパスを優先。[混在時の実機検査](GUI-CHECKS.md#ir-とサンプルの混在2026-12-25)
- サンプラーの転送取消で Pantry 枠を解放。Tart・Granita は再生開始時に取り込みを維持し、Tiramisu と両ラックは復元時に長さ・レート・チャンネルを照合後、格納先へ直接読み込む。[移設前後の比較](GUI-CHECKS.md#サンプラーの移設とレンダー2026-12-25)
- Pantry Sync は 1 回に最大 32768 個の値を受け取り、6 枠を順番に処理する。識別子と既存の WAV 形式を維持。IR 一覧からの転送中だけ、保存時点の完全な PCM を埋め込む。[移設と処理時間](GUI-CHECKS.md#pantry-の分割受信と移設2026-12-25)
- IR のリスト再選択時は再生中のみ、Pantry へのコピーを 1 ブロック最大 32768 フレームに分割。送信元の PCM を共有し、全量が揃ってから Lua に公開する。成功応答までは元のリンクを保持。停止中の選択とドロップは即時コピーを維持。[再生と転送の測定](GUI-CHECKS.md#リスト再選択と-pantry-送信2026-12-25)
- Patisserie は v6 のみ演奏・保存する。PF Honey Steps と Honey Room は既存の行・マクロを保ち、未接続の Plate CV と Gate を明記。Plate 出力試験も同じグラフから作る。v2〜5 の自動変換を撤去。未対応版の退避上限は 8192 セル。[保存試験](GUI-CHECKS.md#patisserie-の-v6-統一2026-12-25)

## 第二次全体監査までの到達点

2026-12-25。[整理前の計画と実験条件](https://github.com/edgwitr/petit-fours/blob/9dec172d8e7601a3e4579089189074607afe5ab3/ROADMAP.md)には、番号付きリストと下位項目を含め完了 156 件、未完了 62 件があった。以下は完了分の要約。現行の優先順位は [ROADMAP](ROADMAP.md)、統廃合の判断は[第二次全体監査](Design/ProductAudit.md)に置く。

- 第一期は絶対音程 Pitch と相対変調 FM、外せる初期配線、Charlotte の発音部の統一、素材の再利用と録音処理を整理。独自計測器 Scale は同梱 Loudness Meter に、FX 編集とルーティングは標準画面に戻した。独自 Mix は音色とラック内の操作に残した。[実機確認](GUI-CHECKS.md#標準機能の棚卸し)
- 第一次監査後に Bloom と専用曲 Bloom、Lilac、Unfold を撤去。5 曲の 6 か所を当時の Mint に差し替えた。元の Bloom は fa8e394 に残る。旧 Launcher、ClipCapture、PanelLab、Grid を撤去。Waffle の演奏履歴は H から復元し、通常の編集は右クリックと M に揃えた。JSFX の初期化はダブルクリックに統一した。
- 検査プロジェクトを製品から分離。Almond の減衰、Cacao・Almond の位置計算、依存探索を共有。Patisserie で音源 7 種の Out と Raw を分離し、枝への Sift 挿入、Ratio の Gate 入力と部品交換を追加。[配線仕様](Design/Patisserie.md)
- 55 FX の単体・ラック差を調査。Ribbon、Meringue、Trifle、Mochi、Marzipan を追加し、3 Band、Icing の外部トリガー、4 枚の曲線、4 倍処理と遅延補正を実装。IR と 24 枠の同時起動を分散。[測定記録](GUI-CHECKS.md)
- Pantry の IR と Samples を分け、曲、RPL、Undo、保存時の同期を比較。[素材管理](Design/Media.md)。Waffle は小節先読みとアレンジの併用へ移行。Rhythm と Biscuit は標準 MIDI とセルへの書き出しを共用。[操作](Actions/README.md)

### MIDI の標準機能との比較

REAPER 7.86、[同一入力による無音比較](tests/midi_compare.py)。チャンネル 2 の 61・62 と 3 の 61 を保持し、離鍵と CC64 を送った。タイミング精度と確率の分布は対象外。

| 用途 | 単体の判断と設定例 | Patisserie 内部での判断 |
| --- | --- | --- |
| 分散和音・和音生成 | 単一チャンネルなら同梱 Arpeggiator の Up、Rate 1、Chorderizer の +4 / +7。どちらも今回の出力は ch 1。 | 優先。和音全体を声の割り当て前に加工する。 |
| 音階補正 | Map To Key の C では 3 音とも ch 1 の 62。複数チャンネルを保持する用途に単体 [Tapioca](Effects/cookie-cutter.jsfx) の MIDI Snap を採用。同じ ch の同音だけを束ねた。Patisserie とは [音階と最近音の計算](Effects/pitch.jsfx-inc) を共有。 | 既存の声別 CV 補正は維持。分散前の和音補正は別途検討。 |
| 強弱・タイミング | 同梱 Velocity Control の倍率 0.5 で 83 → 41、87 → 43。揺らぎは Velocity and Timing Humanizer、一定の遅れは MIDI Delay の 50 ms。 | 強弱は既存の CV 演算を先に試す。発音時刻の移動は Notes の予約処理待ち。 |
| 反復 | 同梱 Note Repeater の Size 1 beat。出力は ch 1。複数 ch の反復は保留。 | 分散とクロック・再発音を共有できるか検証。 |
| 振り分け | 同梱 Note Filter の下限 62、CC 通過。特定音の移送は Route Note To Channel で 61 → ch 5、トラック間は標準 Send。 | Notes の分岐と条件付きの振り分けを区別。後者は用途待ち。 |
| 確率 | 自前のステップ列には Megababy の確率指定を使う。空パターンでは入力が通過。外部入力を確率で間引く処理は用途待ち。 | 優先。Gate の間引きと押鍵単位の採否を分ける。 |

### 旧 Waffle の容量試験

- 旧 Waffle のファイル上限は 8 MiB。Lua から JSFX に録音可能なフレーム数を渡す。全セルの再生には別に 8,388,608 個の共有メモリ枠があり、収まらないと再生用のサンプル数を減らす。元ファイルには変更を加えない。
- Lua で上限だけを一時的に 16 MiB にし、48 kHz のステレオ float32、32 秒（120 BPM、4/4 の 16 小節、12,288,044 バイト）の WAV を別ファイルとして各行に読み込んだ。録音領域の予約なしで bank.layout が返す比率は 1〜2 本で 100%、3 本で 91.0%、4 本で 68.3%。音質や実時間負荷は未測定。現在の長尺 WAV は[小節先読み](Design/Waffle.md#長い-wav-の小節先読み試験)に移行した。

### Opera の声数

声数はラックのモード選択で切り替える。Main に A、B、Mix、More に Window、C、D。使わない声のつまみを隠す。単体版も 7 番目のパラメーターが声数。旧 5 番の Balance は C に置き換わる。以前の設定を開いたときは追加声を使う前に C と D の値や変調を確認する。

REAPER 7.86、48 kHz の `tests/fx_parity.py` で 48,000 サンプルを各 1 回計測。Macaron は 6.14 ms、Opera は 2 声 11.65 ms、3 声 15.40 ms、4 声 20.20 ms。描画内で直接呼んだ移調関数の経過時間で、ホストの CPU 使用率とは異なる。全声を原音と同じ高さにして 2 → 3 → 4 → 2 声に変更し、左右の定数入力と出力の差が 0.000001 以内に収まった。追加声の重みは約 8 ms で変化し、合計で割る。異なる音程の聴感上の音量までは揃わない。

## Cello の C4 の中域

[Prelude](Examples/Prelude.RPP) 第 2・3 小節の C4 を対象に、A 線の前処理を全て外す案、1045 Hz の共鳴を弱める案、胴と駒の配分を変える案を比較。全撤去では短音で第 3 倍音がさらに強まり、第 4 倍音が弱まった。弓位置と MIDI は維持し、Body 76 で 785 Hz 付近の放射を弱め、A 線の 263、520、1045 Hz 付近を調整した。固定音名による分岐はないため、他の音にも影響する。

48 kHz、Velocity 90、Prelude のノブ、残響なし、C4 単音。第 1〜16 倍音の投影パワー合計に占める比率（%）。各 190 ms の Hann 窓で平均律の周波数を使用。[Iowa MIS](https://theremin.music.uiowa.edu/MIScello.html) の mf sul A は窓ごとに基音を推定。各条件の一例。

| 発音後 | 第 3 倍音 旧 → 新（録音） | 第 4 倍音 旧 → 新（録音） |
| --- | --- | --- |
| 30〜220 ms | 14.3 → 4.8（8.3） | 11.7 → 24.7（13.3） |
| 180〜370 ms | 16.2 → 5.1（3.9） | 9.1 → 16.4（20.3） |
| 740〜930 ms | 15.3 → 4.7（5.8） | 9.1 → 16.5（23.2） |

第 2 小節を新旧で試聴。持続中は両成分が録音に近づいたが、立ち上がりの第 4 倍音は増えすぎた。短音と持続音で共鳴の励起を分ける余地がある。48 / 96 kHz のチェロ実機検査に合格。

## Cello の弦選択と運弓

[Cello](Effects/bonbon-cello.jsfx) は C・G・D・A 線ごとに相対インピーダンス、駒側と指板側の損失、接触幅を指定。係数は G 線を基準にした仮値。弓の荷重を相対インピーダンスで割り、駒へ渡す力には掛ける。弦別に状態を固定した 4 本のシミュレーションではなく、従来の 8 声に発音時の弦を記憶させる。String と Bow を末尾に追加。[Prelude](Examples/Prelude.RPP) は Slur で試奏。指替えでは弦の往復波を保持し、移弦では波をコピーせず弓の動きの一部だけを引き継ぐ。胴と弓の動きは全声で共有する。

[実機検査](tests/physical.py) は REAPER 7.86、48 / 96 kHz。チェロの 6 音、同時打鍵、再打鍵、弦指定の保持、同じ弦での弓返しと移弦時のスラーを確認。Violin・Viola も両レートで音程と離鍵の検査に合格。Chocolat と Whipped Cream の通常幅と狭い幅で 2 列の表示を確認。

E4、velocity 100、初期ノブ、740〜930 ms の Hann 窓。第 6 倍音の基音に対する振幅比（dB）。各条件 1 回の観測。戻りと放射は並列。以前の実録音比較と分母が異なる。

| 弦・kHz | 接触幅処理前 | 処理後 | 胴への入力 | 駒の戻り | 放射 |
| --- | ---: | ---: | ---: | ---: | ---: |
| D・48 | −13.9 | −14.0 | −14.0 | −12.8 | −3.2 |
| A・48 | −12.9 | −13.0 | −5.3 | −4.3 | +5.3 |
| D・96 | −15.0 | −15.1 | −15.1 | −13.9 | −4.0 |
| A・96 | −17.6 | −17.6 | −10.0 | −8.9 | +0.9 |

A 線の前処理を通ると比が約 7.6〜7.7 dB 上がった。補正はフィードバックにも入るため、補正を無効にした際の出力差は別途測る。現段階では実録音に近づいたとは判断しない。

## シロフォンの高域とグロッケンの音域

シロフォン Hard が金属的に聞こえたため、Hardness 74% 超で接触時間の短縮を緩め、打撃共鳴の周波数・振幅・減衰時間を下げ、第 4 モードを最大 30% 抑えた。通常の 74% は維持。D4、velocity 100、発音後 5 ms の隣接サンプル差の二乗和は通常版に対して 48 / 96 kHz で +4.91 / +5.03 dB から +2.80 / +2.63 dB に変化。

グロッケンは音源の移調を行わず、Facets の通常版・Hard 版と Inlay のソロ・合奏を全て 12 半音上げた。比較旋律は C6〜E7。検査も D6 に変更し、両レートで合格。Facets を REAPER で試奏。

## Mallet の硬いばち

マリンバとグロッケンは柔らかいばちを想定して各 60 点という試聴結果。旧グロッケンでは 48 kHz、velocity 100 で Hardness 88〜100% の接触時間がすべて 6 サンプルだった。シロフォンは 74%、グロッケンは 88% を超える部分で接触を短くし、1 ms の立ち上がりを緩和。接触力で短い 2 モードを励起し、28 ms で計算を終える。共鳴周波数と減衰は試作用の推定値。既存の標準プリセットを維持し、Hardness だけを 100% にした 2 音色を追加した。過去の曲で上記の境界を超える設定は音が変わる。

[Facets](Examples/Facets.RPP) の 1〜2 小節はシロフォン、3〜4 小節はグロッケン。各組で通常 → Hard の順。REAPER で全 4 小節を試奏した。[実機検査](tests/physical.py) は D4 / D5、velocity 100。48 kHz の接触時間は 9 → 3 / 6 → 3 サンプル。最初の 5 ms の出力の隣接サンプル差の二乗和は、通常版比でシロフォン +4.91 / +5.03 dB、グロッケン +3.83 / +4.71 dB（48 / 96 kHz）。この指標には音量変化も含む。硬さの知覚や実録音への近さを直接測るものではない。

## Mallet の音板 4 種

試聴でシロフォン 70 点、ヴィブラフォン 50 点となった Maple と Bronze の音を基準に、[Mallet](Effects/bonbon-mallet.jsfx) の第 1 パラメーターを Metal から Instrument に変更した。旧 Metal の連続値は非互換。同梱曲とライブラリは更新済み。既存の打撃、4 モード、共鳴管を共有し、楽器ごとに音板の周波数比、損失、ばちの応答を設定した。

- [Inlay](Examples/Inlay.RPP) の前半 4 小節は同じ旋律を 4 台で順に演奏。マリンバは 1 オクターブ下、グロッケンは 1 オクターブ上。後半 2 小節で掛け合いと合奏を確認する。
- REAPER の [単音検査](tests/physical.py) は C4、velocity 100。打撃 300 ms 後の第 2 モードの基音比は 48 / 96 kHz でマリンバ −36.19 / −36.26 dB、グロッケン −3.72 / −3.73 dB。音板内部の測定値。実録音との比較は未実施。
- Chocolat と Whipped Cream の通常幅と狭い幅で選択ボタンとノブを確認。4 台の音色設定は [ガイド](Guide.md#pudding-guitar-と-pudding-mallet) に記載。

## Bronze の打音と余韻

初回の試聴評価は木琴 60 点、鉄琴 10 点。旧 Bronze は 2.76 倍のモードを強く励起し、減衰時間も約 3.46 秒と長かった。[ヴィブラフォンの実測例](https://val.npust.edu.tw/wp-content/uploads/2021/11/259-ICSV-Discussions-of-Sound-Characteristics-of-Vibraphone-by-Different-Playing-Techniques.pdf)の C4 で測られた 262.5 Hz と 1050 Hz を参考に第 2 モードを 4 倍へ変更。上の 2 モードは試聴で 7.3、12.1 倍に設定。最初の試作は木琴に近づきすぎたので打撃直後の高域を戻した。Metal 0% の Maple は維持。中間値と Bronze の音は変わる。

REAPER で旧版と新版を Inlay の同一旋律で比較。C4、velocity 100、Bronze の音板内部で第 2 モード対基音は 10 ms 後に −10.03 / −10.02 dB、300 ms 後に −38.87 / −38.87 dB（48 / 96 kHz）。両方で音程・離鍵・8 声と再打鍵が合格。録音スペクトルとの一致は未検証。

## Mallet の打撃と共鳴管

2026-12-23。[Inlay](Examples/Inlay.RPP) は 112 BPM の 4 小節。REAPER 7.86 で Maple、Bronze、掛け合いの順に通して再生した。旧 6 パラメーターの順番は維持し、7 番に Tube を追加。既存曲も音が変わる。同梱の 3 プリセットと Octet、Dulcet を更新。

- 4 モードに総和 1 の半正弦波を与える。Hardness と打鍵速度で接触時間を決め、基音周期の 36% を目安に上限を設ける。最低 2 サンプル。反発から離れる瞬間を解く処理は未実装。
- Tube は基音と同じ周波数の減衰振動を一つ追加。減衰前に音板と管の複素振幅を直交回転で交換する。0% で交換も管の出力も止まる。管の寸法や複数の共鳴は扱わない。
- [実機検査](tests/physical.py)で 48 / 96 kHz とも MIDI 40・64・88 の音程、離鍵、8 声と再打鍵を確認。和音のピークは 0.5315 / 0.5332。Metal 0%、A3、velocity 100、Hardness 20 → 90 で 10 ms 後の第 2 モードの振幅は 0.286 → 0.470 / 0.283 → 0.471。Hardness 90 のまま Tube 0 → 100% で 300 ms 後の基音と管の振幅二乗和は両レートとも −20.78 dB。打撃終了後にこの和が増えないことも検査した。放射音の音量差とは異なる。
- 48 kHz で打点・硬さの重みを除き、同じ力積で 0.25 / 0.5 / 1 ms の接触を比較。打撃終了時の第 2 モードの振幅は A3 で 0.953 / 0.826 / 0.439、A4 で 0.827 / 0.440 / 0.063。試験では製品の接触時間上限を外した。実録音との比較は未実施。
- 通常表示と検査用の配色・サイズ指定で Chocolat と Whipped Cream の 604×220、450×164 相当を目視。7 個のノブ、数値、ラベルの重なりなし。

## 2026-12-21 の整理

旧ロードマップから完了項目と試奏記録を移した。製品名、曲、数値、検討中の案は各作業時点のもの。Bloom、旧 Launcher、Grid は撤去済み。演奏用の入口は Waffle.lua に統一した。

## 当時の開発順

| 優先度 | 対象 | 最初に確かめること |
| --- | --- | --- |
| 完了 1 | Charlotte | [Sorbet](https://github.com/edgwitr/petit-fours/blob/f6a902889fac7b0cdc084d57cfeef6dfe137808c/Examples/CharlotteSorbet.RPP) で LFO D が Draw C の速度を変調 |
| 完了 2 | Cinnamon | 自作波形を読み込んで弾き、曲を開き直して同じ音が出るか |
| 完了 3 | Biscuit | ドラム単体でも、ベースと組んでも使いたいキットになるか |
| 完了 4 | Ganache | 長い IR の末尾まで他の FX に干渉せず鳴り、差し替え時に大きなポップ音が出ないか |
| 完了 5 | Tiramisu | 多数のゾーンから弾いた層を見つけ、境界を編集できるか |
| 初版完了 5 続き | 素材管理 | 曲だけで復元でき、選んだ素材を他の曲でも使えるか |
| 5.5 | 共通 GUI | サブレのノブとチョコのボタンで、値・選択状態・文字を読み取れるか |
| 次 6 | Waffle | トラックの高さを縮めても名前、録音待機、Mute、Solo、FX が扱えるか |
| 独自性の検討 | 旧 Studio | 既存の楽器や REAPER 標準機能で手間のかかる演奏を一つ示せるか |
| 各段階と配布前 | プリセット・デモ・導入 | 新しい環境で開き、演奏・編集・保存まで再現できるか |

配布前の確認は既存の楽器を優先する。Bloom と Studio は削除済み。旧 Studio は企画の比較まで進め、再開は試奏結果で判断する。

## 1. Charlotte の音源と変調

[Phase Plant の公式資料との比較・3 製品のコード点検](Design/Hosts.md) ｜ [公式マニュアル](https://kilohearts.com/docs/phase_plant) ｜ [変調](https://kilohearts.com/docs/modulation)

- [x] **C1　音源を選べば鳴る。** 新規発振器は [GEN の Oscillator](Guide.md#発振器を選ぶ) に統合。16 行使用中は理由を表示する。
- [x] **C2　同じ音源を変調元にも使う。** [Pollen](https://github.com/edgwitr/petit-fours/blob/f6a902889fac7b0cdc084d57cfeef6dfe137808c/Examples/CharlottePollen.RPP) で Osc A から Phase と Ring へ分岐。Linear FM、Sync、Mod only、グループを越える接続に対応。接続は行 ID を追い、循環を拒否する。
- [x] **C3　発振処理を一本化する。** Pollen・Orchard・Parfait を GEN に移し、RACK の発振器、入力行、専用画面を撤去。[6 曲で PCM 一致を確認](GUI-CHECKS.md)。
- [x] **必要な変調器だけ追加する。** Init は空の RACK。固定 LFO A/B と MOD ADSR を撤去し、[追加 LFO と Env](Guide.md#lfo-の選び方) に統一。31 音色と 13 デモを v14 に更新。AMP と演奏情報、マクロ、FX と共有する Global は残す。
- [x] 最初の Flour の Tone と Sift の Mix に追加行と同じ変調を使う。White で Tone が隠れても接続を保持する。
- [x] **GEN の専用枠を減らす。** Osc A/B・Flour・Sift のグリッドと追加行で変調先の定義を共有する。移動、削除、Undo、[ホスト自動化](tests/charlotte_automation.py) を[実機で確認](GUI-CHECKS.md)。
- [x] **グループ末尾の出力を選ぶ。** v15 で To FX・Direct・Mod only を保存。[Duo](https://github.com/edgwitr/petit-fours/blob/f6a902889fac7b0cdc084d57cfeef6dfe137808c/Examples/CharlotteDuo.RPP) の陶器音を直通にし、Cinnamon だけを Mousse に送る。Assort と遅延補正・原音の合成を共有。[実機で確認](GUI-CHECKS.md)。
- [x] 8 声・16 グループで 48 kHz のオフラインレンダーを計測。実時間の 1.9 倍。連続的な送信量、任意位置の出力、Curve Out、Aux は具体的な音作りで必要になった時点で検討する。
- [x] **変調元同士の接続。** RACK の LFO / Draw に Rate と Restart を追加。接続と復元時に自己参照・間接循環を拒否。外部音声からのトリガーは用途が決まった時点で検討。

完了の目安は、音を作る場所、変調の範囲、最終出力が画面で追え、既存デモを開き直しても経路と音が保たれること。[Glaze](https://github.com/edgwitr/petit-fours/blob/f6a902889fac7b0cdc084d57cfeef6dfe137808c/Examples/CharlotteGlaze.RPP) では和音中の編集も試す。

### 3 製品の整理を各変更に組み込む

- [x] [固定枠と未使用関数の点検](Design/Hosts.md) を更新。Charlotte の予約は 35 件、素材参照まで 449,715 セル。
- [x] **Charlotte の変調改修**　専用ノブと追加行の割当操作を共有し、MATRIX と二重に値を持たない。発振処理の変更前後で 1 声・8 声の負荷を比較する。
- [x] **3 製品の重複整理**　Patisserie の未参照の判定関数 2 個と共通 FX の読み手のないフラグを削除。直列・並列の切替、IR 上限、同期時間、メーター、LFO の基本波形名とメニューを共通化。
- [x] **Patisserie**　未配線の 12 台と再接続を比較。時計・メーター・発振を保ち、各行のアドレス計算を簡略化。Gate・Velocity と表示順も検査。
- [x] **Assort と Charlotte**　空の変調枠と 24 FX を比較。使用中の変調器だけを処理し、空のラックのレーン処理を省略。末尾削除、直列・並列、外部キー、遅延補正を検査。

## 2. Cinnamon のユーザーウェーブテーブル

ファクトリーは今後もコードだけで生成する。内蔵 6 種の番号を維持し、自作データは別に扱う。[操作方法](Guide.md#自分の波形を作る) ｜ [実機確認](GUI-CHECKS.md)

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
- [x] MIDI と内蔵 Pattern の両方でゴーストノート、スウィング、フィル、停止・再開を検証。パッド別の指定を保存・復元し、過去の [Biscuit](Examples/Biscuit.RPP) と [CharlottePrism](https://github.com/edgwitr/petit-fours/blob/f6a902889fac7b0cdc084d57cfeef6dfe137808c/Examples/CharlottePrism.RPP) が同じ設定で鳴ることを確認する。
- [x] [KitFlight](Examples/KitFlight.RPP) は 1 小節ずつ 4 キットを比較。[Glasshouse](https://github.com/edgwitr/petit-fours/blob/f6a902889fac7b0cdc084d57cfeef6dfe137808c/Examples/Glasshouse.RPP) に旧 Molasses の混成キットと Cinnamon ベースを統合。

## 4. Ganache の長い IR とステレオ

[Glasshouse](https://github.com/edgwitr/petit-fours/blob/f6a902889fac7b0cdc084d57cfeef6dfe137808c/Examples/Glasshouse.RPP) で短い Cab を試せる。[実測値と再現手順](GUI-CHECKS.md) を参照。

- [x] G1 / G2　旧版、512 固定分割、2 段分割を 44.1 / 48 / 96 kHz で比較。上限を 32,768 から 393,216 フレームに拡張。末尾と分割境界を照合。
- [x] G3 / G4　単体、Assort、Charlotte で係数をホスト内共有し、履歴は独立。並列・バイパス・欠損・同名差し替え・再保存後の左右応答、Stereo と Mono sum を検査。
- [x] 内蔵 IR は最大 512 タップの Cab だけをコード生成する。単体、Assort、Charlotte の選択肢は Cab と File。合成残響は Mousse が担う。
- [x] 長い IR の再読込は同期処理で古い残響をリセットする。4 秒のステレオ IR で [再生中の Reload IR と 48 → 96 → 48 kHz の切替](GUI-CHECKS.md)を確認。大きなポップ音は検出せず。短い音切れは許容する。
- [x] [単体・Assort・Charlotte の IR ドロップ](Guide.md#ganache-で外部-ir-を使う)。絶対パスの復元、欠損時の原音、List での一覧復帰を確認。

## 5. Tiramisu と素材管理

- [x] [マップ](Design/Tiramisu.md)の拡大、スクロール、Follow を追加。和音と連打で発音中の鍵域・強弱層を追い、手動選択と編集中のゾーンを奪わないようにする。
- [x] 分割時にクロスフェード幅を各ゾーンの範囲に収める。境界の音量、ラウンドロビン、離鍵音は模擬入力で、Undo / Redo は [After Dinner](https://github.com/edgwitr/petit-fours/blob/f6a902889fac7b0cdc084d57cfeef6dfe137808c/Examples/AfterDinner.RPP) で確認する。
- [x] 長いステレオ素材の読込時間とメモリを測り、相対パスと移動先での再指定を試す。Slice・Granita との素材管理の共通部分も検査する。

### 素材をプロジェクトと一緒に持ち運ぶ

- [x] [JSFX 単体の範囲](Design/Media.md)を確認。最大長のステレオ IR を検査用 FX で埋め込み、元 WAV を外して移動・再保存まで照合。
- [x] [Save As の収集範囲](tests/media_collect.py)を実測。通常アイテムはコピー済みでも、同じ WAV を参照する Slice は移動後にリンク切れ。
- [x] [C++・Lua・標準機能の比較と試作計画](Design/Media.md)を整理。IR もサンプルも曲に取り込み、選んだ素材だけ独立したライブラリにも追加する方針。
- [x] [REAPER 7.86 の Project Bay で明示コピーと移動を実測](Design/Media.md)。同じ WAV を参照する RS5k は移動先で波形を復元、Linked の Slice は原本を参照したまま。
- [x] [直接保存と共有メモリを比較](tests/pantry/README.md)。別タブの参照が同じ ID で鳴る問題を確認し、直接保存を採用。C++ 拡張や Data の再構築は導入しない。
- [x] [Ganache・Assort・Charlotte](tests/embedded_ir.py) で正規化前の IR を保存。元ファイルを外した再起動、再保存、Mono sum、差し替え失敗、Charlotte の波形との同時保存を検査。
- [x] [Pantry](Actions/README.md) で別の曲から Ganache の IR と Cinnamon の編集点を新規トラックに取り込み、IR の WAV 出力と Undo / Redo を確認。
- [x] [最大構成の Tiramisu 1 台で Undo を測定](Design/Media.md)。パンだけでも独立した履歴 1 件につき約 41 MB 増加。
- [x] [履歴の増加範囲を確認](Design/Media.md)。通常スライダーと同じチェーンの別 FX でも増加。別トラックの FX 編集では初期状態 1 個分に収まった。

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

- [x] [配布物検査](tests/package.py)で単体 79 種、Init を除く 299 音色、共有ラック 11 種、47 プロジェクトと参照素材を照合。[導入手順](Guide.md#インストール)と音色一覧を更新。
- [x] [CafeCreme の試奏・Undo・保存・再読込](GUI-CHECKS.md)を確認。新規の REAPER 環境への導入と素材復旧は第 8 節の配布前検査に残す。
- [x] 操作ごとに単体版とホストを再比較。ドロップ、メニュー、数値のドラッグ、素材の保存方法を切り替える処理を共有。[確認範囲と残した違い](GUI-CHECKS.md)を記録。
- [x] Waffle はトラック画面から進める。ループ編集は別途検討する。

## 5.5 共通 GUI をお菓子の意匠で揃える

- [x] [共通パネル](Effects/panel.jsfx-inc) のタイトルにマカロンを添え、ノブにジャムサブレ、選択ボタンにチョコの形を使う。製品色、値の目盛り、操作範囲は維持する。
- [x] [Biscuit](Effects/macaron.jsfx) のフェーダー、パッド、ステップにも共通の丸みと縁を使う。
- [x] [Chocolat と Whipped Cream](Themes/README.md) のトラック、ミキサー、トランスポートにお菓子の操作部品を追加。標準の配置を維持。
- [x] Whipped Cream のラベル、スクロールバー、メーターの暗い背景を修正。配布先で連動を導入・更新・解除できる [Lua 設定](Actions/README.md#テーマ連動) を追加。
- [x] 上下のタブと中央の時刻表示に伸縮する角丸枠を追加。タブの選択と時刻表示のエラーを色で区別。
- [x] メインツールバー、Automation、ミキサーメニュー、ROUTE、MONO、選択範囲・拍子・BPM・再生速度を両テーマで統一。macOS の丸い欧文書体を利用。
- [x] 電源・位相・モニターの画像を追加。全 JSFX の個別テーマを廃止し、[Whipped Cream の自動判定](Actions/README.md#テーマ連動)に統一。
- [x] [Examples](Examples/README.md) を曲、音色比較、操作例に分類。Glasshouse を最初に聴く曲にする。
- [x] 両テーマのトラックとミキサーに伸縮する枠を追加。レイアウト A の名前欄、Pan、メーター、ミキサー幅を調整。
- [x] Molasses を Glasshouse に統合。Honey Twist と Praline Sundae にベースを追加し、フレーズの応答、フィルと締めを改稿して試聴。

## 6. Waffle で REAPER の GUI を改変する

- [x] [小さな部品の試作帳](Design/SmallActions.md) に方針と着想元を記録。Track Search と Track Sets をそれぞれ単体で実装。

- [x] [Waffle の Lua 試作](Actions/waffle/README.md)。7 パネルと共通トランスポート、キーごとの操作列、独自画面、標準 MIDI への書き出しを実装。既存テーマと並行して試す。
- [x] Waffle の選択式 TCP と 旧 Launcher の 4/4 MIDI 試作。Glasshouse で小節の組み替え、予約、曲末への追加、Undo を確認。
- [x] [Waffle レイアウト](Themes/README.md#waffle-レイアウト案)の幅 54 の Mixer と Device Rack を下部で切り替える。
- [x] [専用曲での独立 MIDI 再生](Design/Waffle.md#クリップ再生の実験)。曲末に追加せず 3 パートのうち 1 つを次の小節で変更。
- [x] [手動予約と休符](Design/Waffle.md#手動で試す) を専用曲で確認。Waffle の録音・編集操作とミキサー操作を分離。
- [x] Clip Lab の 12 小節反復、全休符からの復帰、シーク前のノートをまとめて鳴らさないことを送信側で確認。
- [x] [Clip Lab](Design/Waffle.md#実測と制約) の演奏トラックだけ先読みを止め、境界の約 100 ms 前の予約を確認。音源直前の MIDI モニターでシークと停止後に保持ノートが残らないことを確認。
- [x] 手動演奏から別タブに移ると元の曲を停止。共有メモリは一時番号が一致するプレイヤーのみ有効にする。
- [x] 同名の試験曲を 2 つ開いて起動時の分離を確認し、60 小節 × 3 パートを照合。境界 91 ms 前の予約も成功。
- [x] 専用曲の Clips を左ドックに配置。トラック行に合わせ、停止中も再開できるようにする。
- [x] Clips の行を実際のトラック位置に追従させ、3 パートのシーン切替、再スタート、全休符を追加。
- [x] 初期検証で通常曲の選択 MIDI 1〜3 本に一時的にプレイヤーを追加し、停止時に解除。Glasshouse のコピーで確認。
- [x] [空のアレンジ](Design/Waffle.md#空のアレンジで試す) のまま MIDI と WAV をファイルから直接演奏。
- [x] セルにノートと波形を表示。ファイルの割り当てと 1〜2,048 小節の周期をトラックに保存。
- [x] セルごとの固定ノート枠と行ごとの固定音声枠を撤去。複数トラックの SMF 形式 1 と整数・浮動小数点 32 bit WAV に対応。
- [x] 4 列ずつページを送り、同一行の MIDI と WAV を小節単位で切り替える。
- [x] WAV の範囲を別ファイルに切り出す。Clips 演奏中の編集を次の小節に反映し、演奏履歴に各版を残す。
- [x] ファイル容量の判定を共通化。同じ WAV を参照する保存済みセルの重複読み込みを解消。[16 小節の容量試験](#旧-waffle-の容量試験)。
- [x] [小節先読み試験](Design/Waffle.md#長い-wav-の小節先読み試験) で 8 MiB 超の WAV を 8 行で再生。1 行の直前変更も 8 回確認した。
- [x] [8 ファイルの連続再生](Design/Waffle.md#8-ファイルの連続再生) で小節境界の振幅と直前変更、締切後の要求を 1 小節繰り越す動作を確認。
- [x] 通常の Clips で長い WAV を小節ごとに先読み。44.1・48・96 kHz 混在、転送を途中で止めた後の復帰とシーン再開を実機確認。
- [x] 初期の左ドックで空セルへの打ち込みと MIDI セルの編集。ノートを別ファイルに保存して試聴。
- [x] 全トラックを選択に依存せず表示し、4 本以上の同時再生と REAPER 標準 MIDI エディターの連携を確認。
- [x] ファイルセルの複製・移動・交換。移動の Undo と表示同期を実機確認。
- [x] トラック出力を空セルに 1 小節録音し、WAV 保存・再生・キャンセルを実機確認。
- [x] 右ドック、選択アイテムからセルへのコピー、配置時の WAV 波形生成。
- [x] アレンジからの取り込みを選択アイテムの Copy に統一し、修飾キーの監視を撤去。
- [x] 停止中のセルからアレンジへ MIDI と WAV をドラッグして 1 ループをコピー。
- [x] 演奏した順に MIDI と WAV を曲末に追加。休符と途中切替を小節単位で反映。
- [x] Clip Lab でセルごとに 1〜4 小節の MIDI を独立再生。曲の折り返しをまたいで各セルの位置を表示。
- [x] [ベルとベースの聴き分け](Design/Waffle.md#ベルとベースの聴き分け) でステレオ WAV 2 本と MIDI ドラムを独立再生。

## 音源・FX の検討候補

- [x] Opera に 2〜4 声の個別移調を追加。単体版とラック版の出力、声数変更時の音量、[Macaron との負荷比較](#opera-の声数)を確認。自動音程検出とスケール追従は対象外。

- [x] [Truffle と Torte](Guide.md#truffle-と-torte) を独立した FM・加算音源として追加。8 音の MIDI と ADSR を Flour、Cinnamon と共有。デモ [Counterpoint](https://github.com/edgwitr/petit-fours/blob/f6a902889fac7b0cdc084d57cfeef6dfe137808c/Examples/Counterpoint.RPP) で両方を試奏。

### 発音部品と楽器

- [x] [素材と菓子の命名](Effects/Names.md#音源の命名)を音源に適用。FM、加算、粒状合成を [1 声の処理](Effects/README.md#発音部品の境界) と楽器に分ける。REAPER 7.86、48 kHz で Truffle、Torte、Granita、Tart を分離前と比較。初期設定で各 16,000 サンプル、最大差は小数 12 桁の表示で 0。
- [x] [Cacao・Almond・Ice](Guide.md#cacaoalmondice-を鳴らす) を Charlotte と Patisserie に追加。REAPER 7.86、48 kHz で両ホストの初期発音、保存 ID の復元、ステレオ入力の平均を確認。
- [x] [変調素材と計測器](Effects/Names.md#変調と計測の命名)を改名。単体名とホスト内の素材名を Recipe の保存 ID に対応付けて検査する。
- [x] [完成品と道具の命名](Effects/Names.md#完成品と道具の命名)を見直し、ステレオシンセと FX 3 種を改名。共通ラック全 50 種で単体名と保存 ID の対応を検査する。

## Pudding の試奏・補正記録

- [x] Strings の静止摩擦と滑りを区別し、弦と駒を双方向に結合。胴を固定した比較と、同じ運弓で胴だけを変える比較を実施。
- [x] [Arco](Examples/Arco.RPP) で低・中・高域を独立した Cello、Viola、Violin に分け、同じ旋律と三重奏で確認。摩擦と駒の計算は[擦弦の共通部](Effects/bowed.jsfx-inc)に置き、損失・接触・胴の設定は楽器ごとに持つ。

- [x] Strings の弓の擦れと、伸ばした途中から深さを変えられるビブラート。独奏と二重奏で比べる。
- [x] [Arco](Examples/Arco.RPP) で低・中・高域を独立した Cello、Viola、Violin に分け、同じ旋律と三重奏で確認。摩擦と駒の計算は[擦弦の共通部](Effects/bowed.jsfx-inc)に置き、損失・接触・胴の設定は楽器ごとに持つ。

- 2026-12-22 Cello の指替えで弦長の平滑化による短い音程の滑りを除去。指の接触による減衰を声ごとに加え、時定数 4 ms で戻す。通常のベンドと弓返しは維持。Prelude 第 1 小節後半の B3 → A3 → B3 を 48 kHz、残響なしで測定。指替えの約 4 ms 後を中心とする 1024 サンプルの Hann 窓で 3.2〜7.9 kHz のパワーはそれぞれ約 7.2、6.6 dB 減少（乱数を含む一例）。聴感上の異音すべてを特定したわけではない。48・96 kHz で音程の即時切り替えと 20 ms 後の減衰の解消を検査。
- 2026-12-22 Cello の A 線に Body 76 で約 1.57 kHz の幅広い駒の共鳴を追加。各弦の弓の落ち着きに応じて入力を配分。接点を固定比で動かす案は特定の倍音が抜け、接触幅だけの調整は変化が小さかった。
  - [Iowa MIS](https://theremin.music.uiowa.edu/MIScello.html) の arco sul A（C4・E4 は pp、mf、ff、間の半音は mf）を分析。発音後 180、430、740 ms から各 190 ms の Hann 窓で第 1〜16 倍音への投影パワーに占める第 5〜16 倍音の割合を求めた。録音は各窓で基音を推定。JSFX は 48 kHz、Prelude の設定、Velocity 90、残響なし、平均律。3 窓の平均は旧版 → 新版（録音 mf）で C4 約 23 → 56%（63%）、D4 約 8 → 38%（35%）、E4 約 21 → 58%（60%）。調整に使った音での一例。個々の倍音や時間変化はまだ異なる。録音は同梱しない。
  - 48・96 kHz で音程・消音・弓返し・重音に合格。8 音と再発音のピークは約 0.70・0.60。B3・C4・E4 の持続音を旧版と比較し、Prelude を通し試奏。
- 2026-12-22 Cello の弓返し。B3 連打、A3 と B3 のレガート、Prelude で比較。弦の振動を残してすぐ反転する試作は強く引っかかったため、弾き直しでは振幅包絡を半分に落とし、発音時の弓の接触をやり直す。弓の向きは音源単位で共有し、弓の動きが収まったら次の一音で初期方向に戻す。48・96 kHz で指替え時の方向維持、休符後の初期方向、4 ms 空けた同音の反転と遅延線の継続を検査。
- 2026-12-22 Cello の Body 76 で約 295 Hz の板の共鳴を広げて駒の動きに加え、A 線側には約 334 Hz の幅広い共鳴を追加。従来の低い 3 モードだけを A 線へ返す試作は聴感差が小さく見送った。48 kHz、Prelude の音色、velocity 92、発音から 180 ms の低域 RMS（370 Hz LPF 2 段）で D4 と E4 の差は 12.1 → 3.2 dB。Body 68・76・84 の各設定で A3〜E4 の最大差は約 4〜6 dB。E4 も基音比の検査対象に加え、48・96 kHz で合格。弓の返しの管楽器らしさは残る。
- 2026-12-22 チェロの A 線から胴へ伝わる低い共鳴を Body 76 で約 220・247・263 Hz に移し、Q を 21 から 26 に変更。A 線の入力は 0.70 倍。48 kHz、リバーブなし、velocity 92、200 ms の単音で、離鍵後 100〜200 ms の低域（370 Hz LPF 2 段）の RMS は A3 で −46.4 → −40.5 dBFS、B3 で −51.3 → −45.2 dBFS。弦と胴を含む出力の比較。Q 32 は消音試験に失敗し、Q 26 で 48・96 kHz とも通過。
- 2026-12-22 Prelude の 3〜5 音目（B3、A3、B3）の胴鳴り。A 線で 240 Hz を抑えていた補正を外し、Body 76 で約 216・243・266 Hz の共鳴を追加。470 Hz の減衰を弱め、A 線の入力を 0.8 倍に調整。低い 3 弦の経路と Mousse は維持。低域の増加が聴感上の奥行きにどれだけ効くかは試奏で判断する。
  - 48 kHz、Prelude 設定、残響なし、Velocity 92、200 ms の単音。B3 の 100〜200 ms で全帯域 RMS は −24.0 → −24.6 dBFS、370 Hz のローパス 2 段後は −39.0 → −31.8 dBFS。離鍵後 100〜200 ms の同じ低域は −58.6 → −51.6 dBFS。初期設定、Velocity 100、100〜500 ms の B3 基音の割合は 1.3 → 23.0%。乱数を含む一例で、低域には弦の基音も含まれる。48 / 96 kHz の音程・消音・重音を検査。Mousse ありで全編試奏。
- 2026-12-22 Cello の A 線を [Iowa MIS](https://theremin.music.uiowa.edu/MIScello.html) の arco mf（A3、B♭3、B3）に合わせて再調整。前回の接点移動で A3 の第 6 倍音が実録音より約 19 dB 弱くなったため、接触幅だけを残した。各弦の振動を合成する前に A 線の駒への伝わり方を 7 個の共鳴で補正する。係数は実録音との差から選んだ近似で、駒単体の実測値ではない。録音は同梱しない。
  - 48 kHz の JSFX 出力と収録音の発音後 180〜720 ms を 180 ms ずつ 3 分割。Hann 窓を掛け、収録音は区間ごとに推定した基音、JSFX は平均律を基準に第 1〜16 倍音のパワーを合計 100% に正規化。各倍音を 3 区間で平均し、0.1% を下限に dB 換算。第 1〜12 倍音の絶対差を 3 音で平均すると、前回版 → 今回版で初期値（Velocity 100）は 5.08 → 2.52 dB、Prelude の音色（Velocity 90 固定、残響なし）は 5.69 → 3.43 dB。調整に使った音での一例。曲全体や聴感の評価ではない。
  - REAPER 7.86 で 48 / 96 kHz の 6 音の音程・消音・重音に合格。Mousse 込みで冒頭 2 小節の新旧を比較し、全編を試奏。
- 2026-12-22 Cello の A 線。Prelude の第 1 小節を残響なしで従来版と 12 案で比較。駒からの距離を弦長に応じて補正し、補正倍率は 1.15 まで。弓が落ち着くと接点が少し駒側に寄る。接触幅は他の弦の 65%。開放と押弦で端の損失を変える試作は見送った。
  - 48 kHz、Velocity 100、初期値。180 ms ごとの Hann 窓で第 1〜16 倍音に占める第 5〜16 倍音のパワーを測定。B3 は従来 42 → 45 → 44%、採用案 45 → 47 → 45%。E4 は補正上限 1.35 の案で 59 → 42 → 37%、採用案で 40 → 48 → 53%。乱数を含む一例で、実楽器への近さを表す指標ではない。48 / 96 kHz で音程・消音・重音を確認し、Mousse を戻して通し試奏。
- 2026-12-22 Cello の弓毛の摩擦から遅い変動を取り出し、弓速・弓圧・接触幅に反映。弓速への加算は ±6.5% 以内。第 1 小節を残響なしで従来版、弓のみ、胴のみ、両方の順に試奏。胴を強く抑えた案では G2 の第 5〜16 倍音の割合が従来の約 24〜26% から 15〜18% に下がったため、中域の共鳴を一部戻した。
  - 採用版は REAPER 7.86 の [実機試験](tests/physical.py) で第 1〜8 倍音中の第 5〜8 倍音を測定。G2 の 100–300 ms → 700–900 ms は 48 kHz で 16.8 → 18.3%、96 kHz で 17.2 → 18.5%。揺れの向きは固定せず、倍音の範囲と弓速の変動幅を検査する。第 16 倍音までの採用版の波形保存は無音のため比較から除外。Mousse を戻し Prelude を通し試奏。
- 2026-12-23 第二期。Cello の A 線で、弓が落ち着いた後も広い共鳴へ渡す力を少し多く残した。1976 Hz の共鳴を強める案は E4 の第 6 倍音に効くが、C4・D4・G4 などの誤差が増えたため見送り。駒の共鳴を変えず、力の配分だけを変更した。
  - 下記と同じ Iowa MIS、Prelude 設定、3 窓で 5 条件を 2 回比較。最後の窓（740〜930 ms）の第 5〜16 倍音の割合は C4 で 46.7〜47.3% → 55.1〜55.6%（録音 57.9%）、E4 で 43.8〜45.0% → 52.2〜53.7%（録音 56.6%）。E4 の第 6 倍音の 3 窓平均は変更後も −17.2〜−15.7 dB（録音 −9.1 dB）。
  - 第 1〜12 倍音の平均絶対誤差は C4〜E4 で 4.01 → 3.90、3.95 → 3.91 dB。係数を決める対象から外した F4〜G4 では 4.51 → 4.36、4.34 → 4.50 dB。音域全体への改善は未確認。REAPER で Cello・Viola・Violin の発音、音程、離鍵、重音などを 48 / 96 kHz で検査した。
- 2026-12-22 Cello の A 線の持続音。駒の共鳴を追加・再調整し、弓が落ち着くと高域が少し弱まるようにした。弓の位置の一律補正は近隣の音の倍音が突出するため見送り。
  - Iowa MIS の arco mf sul A と Prelude の設定（48 kHz、Velocity 90、Mousse なし）を C4〜E4 の 5 音で比較。発音後 180・430・740 ms から各 190 ms の Hann 窓を使用。録音は窓ごとに基音を推定し、JSFX は平均律。第 1〜16 倍音のパワー合計を基準に各倍音の割合を求め、0.1% を下限に dB 換算。第 1〜12 倍音 × 3 窓 × 5 音の平均絶対誤差は旧版 → 新版で 4.30 → 3.93 dB、再測定で 4.29 → 3.91 dB。調整に使った録音での比較。D♯4 はほぼ横ばいで、C4・E4 の後半は第 5〜16 倍音の割合が実録音より低い。E4 の第 6 倍音にも差が残る。
  - 48・96 kHz で音程、弓返し、指替え、消音、重音の検査に合格。Prelude を通し試奏。
- 2026-12-22 Cello の同一弦レガートで発音中の 3 本の遅延線を使い続け、摩擦、ビブラート位相、弓速の変化を保持する。新しい鍵のベロシティには約 32 ms の時定数で追従。48 / 96 kHz で遅延線の連続、旧鍵の離鍵、和音の同時打鍵を確認。Prelude に Mousse を追加。
- 2026-12-21 Cello の持続とレガート。運弓が落ち着くにつれて速度と有効接触幅を下げる。指替えでは接触状態を受け渡し、次のアタックを最長 14 ms に短縮する。弦の波は再生成する。Prelude の音高と発音時刻は保ち、繰り返しで上声 3 音をつないだ。
  - REAPER 7.86 の [実機試験](tests/physical.py) で G2、Velocity 100 の発音後 100–300 ms と 700–900 ms に Hann 窓を掛け、第 1〜8 倍音のパワーに占める第 5〜8 倍音を比較。48 kHz で 17.6 → 19.3%、96 kHz で 18.4 → 19.8%。摩擦に乱数を使うため値は試行例。下記の第 16 倍音までの比較とは分母が異なる。低音を保った E3 → F3 と遅い離鍵、休符、音程、8 声も両方で合格。
- 2026-12-21 [Prelude](Examples/Prelude.RPP) 第 4 小節を [Jan Vogler 版](https://tonebase-cello-client.s3.amazonaws.com/enrichment/editions/bach_-_cello_suite_no._1_in_g_major_--_jan_vogler_-_tonebase_cello_edition.pdf#page=1) と照合。4・12 音目を A3、16 音目を F♯3 とし、第 5 小節頭の G2 を伸ばす。
  - [Iowa MIS](https://theremin.music.uiowa.edu/MIScello.html) の arco mf（G2 は G 弦、D3 は D 弦、A3・B3 は A 弦）を分析にのみ使用。発音後約 0.17 秒と 0.70 秒から各 250 ms、Hann 窓を掛けて第 1〜16 倍音への投影パワーのうち第 5〜16 倍音の割合を比較。実録音は音程を推定、JSFX は平均律の周波数。各 1 音の目安で、楽器一般の基準ではない。
  - 実録音 → 旧版 → 採用候補（%、2 区間の範囲）は G2 が 30–36 → 3–4 → 23–24、D3 が 23–29 → 20–21 → 34、A3 が 56–70 → 7 → 45–50、B3 が 60–67 → 26–29 → 46–47。D3 は実録音を上回る。48 kHz、初期値、Velocity 100。駒への帰還を保ち Cello の放射のみ 8 モード追加。REAPER 7.86、48 / 96 kHz の音程・消音・8 声・運弓試験に合格。
- 2026-12-21 Cello の移弦と持続音を [Prelude](Examples/Prelude.RPP) の同一 MIDI で再試奏。直前の発音から弓の動きを推定して初動を調整。押弦時はその弦の開放共鳴を減衰させ、弓が滑る間の摩擦に揺らぎを加えた。弦の分散は 48 kHz の MIDI 64 で基音の割合が 59% から 25%（弱）と 6%（強）に下がり不採用。駒の高域を強めた試作も 8 声でピーク 1.23 のため不採用。
  - REAPER 7.86、初期値の G2 基音比は 48 / 96 kHz とも約 70%。D3 は 27% 前後に低下。MIDI 36・48・60 で音程・消音、8 声と再打鍵を確認。G2 に E3 を重ねると D 弦の開放共鳴だけが減衰。打鍵時の弓の動きは連続時に 0.846、休符後に 0.000（内部値）。運指の実測値ではない。
- 2026-12-21 [Prelude](Examples/Prelude.RPP) で Cello の弓の初動を比較。横振動とねじれを結合する試作は弓圧と接点による低域のばらつきが大きく不採用。最初の 5 周期だけ付着・滑りを誘導し、その後は従来の摩擦に任せる。離鍵後は時定数 4 ms で弓を離す。開放弦 4 本を各 3 成分で近似し、駒から励振する。共鳴が長い版は消音試験で不合格のため減衰を早めた。
  - REAPER 7.86、初期値、Velocity 100、打鍵後 0.1〜0.5 秒の基音への投影エネルギー比。48 / 96 kHz で G2 は 71 / 72%、D3 は 34 / 34%。[音程試験](tests/physical.py) の MIDI 36・48・60 は最大絶対誤差 0.301 セント。両レートで 8 声、再打鍵、消音に合格。実物との一致を示す数値ではない。
  - 楽譜は [BWV 1007](https://ks15.imslp.org/files/imglnks/usimg/c/c2/IMSLP878393-PMLP164349-suite_III_ALL_ED.pdf#page=3) を照合。発音時刻・音価・強弱は試奏用に設定。4 小節の後に低いソを追加した。

- 2026-12-21 Cello は弓の接触幅による丸みを駒の力の平滑化で近似。Violin は弦の計算を 4 倍にし、Viola は従来の 2 倍のまま。48 / 96 kHz の初期音色で Cello（MIDI 36・48・60）、Violin（62・76・90）の音程と消音を確認。Viola は 48 kHz で確認。

- 2026-12-21 [Rosin](Examples/Rosin.RPP) で旧構成、胴のみ、摩擦のみ、両方を試聴。弓の滑り始めと再付着に別の閾値を設け、摩擦仕事の履歴で弦の捉え方を変えた。駒からの反射には 12 モードの胴の動きを戻す。摩擦と胴は[弓と弦の研究](https://euphonics.org/wp-content/uploads/2022/03/BowedStringReview.pdf)と[放射の研究](https://pubmed.ncbi.nlm.nih.gov/19206824/)を参考にした近似。実測データへの適合は未実施。Viola 初期設定で 48 / 96 kHz の音程・離鍵試験を通過。

- 2026-12-21 [Rosin](Examples/Rosin.RPP) の Viola と Cello で弓の摩擦の揺らぎと CC1 による弦長変化を試奏。最初の 2 小節は同じ音符でビブラートの有無を比較。48 kHz で音程と離鍵を確認。

- 2026-12-21 [Nocturne](Examples/Nocturne.RPP) で Piano のペダル共鳴と管楽器 3 種の弱奏を試奏。REAPER 7.86 の 48 / 96 kHz で CC64 のチャンネル判定・踏み直し・消音、管のベロシティ 20 / 52 / 100 での音量の増加を確認。共鳴は中音域の 24 音で近似し、Piano の弦から響板への伝達は一方向。

- 2026-12-21 Piano、Guitar、Strings の合成出力で[共通の共鳴処理](Effects/modes.jsfx-inc)を駆動。3 つの共振周波数と低域の減衰時間を楽器別に設定した。単音と和音を含む比較フレーズと Octet を試聴。Guitar は他の導波路音源と初期化・音程追従を共有。Piano、Mallet、Drum は打鍵、音程、減衰や材質の変更時に振動係数を更新する。
- REAPER 7.86 で初期設定の全 8 種を 48 kHz、変更した 5 種を 96 kHz でも検査。MIDI 40・64・88 の音程と離鍵、8 音発音中の再打鍵と全音停止を確認。響板と胴は単独のインパルスで 10 ms 以降に応答があり、350 ms 以降のピークは 0.000001 未満。結果の保存領域を弦の遅延バッファから分離した。
- 2026-12-21 Piano 強打試験 で 8 声、ベロシティ 127、毎秒 8 和音を測定。48 kHz のペダルありで Felt +4.77、Grand +3.24、Tack +4.23 dBFS。Crown を出力に適用後、48 / 96 kHz × 3 音色 × ペダル有無で最大 −1 dBFS。試験画面の時間は描画スレッドでの処理時間比。別途 REAPER 7.86 で製品版 Grand を実再生したときの FX CPU 表示は 48 kHz / 512 samples でペダルなし 2.6〜2.7%、あり 3.3〜3.4%。環境依存の参考値。

- 2026-12-21 物理モデリングの表示名を Pudding と楽器名に統一し、全 8 種で [Octet](Examples/Octet.RPP) を制作。旧プロジェクトの参照先と音色の値は維持。今後の追加時は合奏でも他の楽器との音量差や音の重なりを確認する。
- 2026-12-21 [Parade](Examples/Parade.RPP) で 6〜8 を試奏。金管は戻り波と同位相になる帯域通過フィルターで唇の振動を近似し、48 kHz の MIDI 40 の誤差を −5.04 から −0.82 セントに改善。打弦と膜は Pudding Mallet と[減衰振動の処理](Effects/modes.jsfx-inc)を共有。
- REAPER 7.86、48 / 96 kHz、初期音色、MIDI 40・64・88、Release 80 ms で 3 音源と Pudding Mallet の音程・離鍵試験に合格。最大絶対誤差は 0.958 セント。

- 2026-12-21 [Serenade](Examples/Serenade.RPP) で笛、リード、擦弦を試奏。[導波路](Effects/waveguide.jsfx-inc) の遅延、端数補正、損失を Pudding Guitar と共有。弓の摩擦と吹き口の処理は別々に保った。
- REAPER 7.86、48 / 96 kHz で MIDI 40・64・88、初期音色、Release 80 ms を検査。Pudding Strings の 48 kHz 高音は弓と弦の計算を 2 倍にして絶対誤差 3.26 → 0.17 セント。両レートでの最大絶対誤差は Pudding Flute 1.78、Pudding Strings 0.80、Pudding Clarinet 2.75 セント。Pudding Guitar は共通化後に 96 kHz で再確認。
- 試験は `python3 -B tests/physical.py 48000` で生成した RPP を開き、表示周波数と PASS を確認。96000 でも繰り返す。現在は各試験の RPP と同じ場所に検査用 Effects を生成するため、実行の間に掃除は不要。

- 2026-12-21 [Dulcet](Examples/Dulcet.RPP) で Wire と Bronze を同じ旋律で比較。MIDI と発音管理は既存部品を共有。弦の循環と打音の共鳴は処理が異なるので個別に保つ。
- [音程・離鍵試験](tests/physical.py) は REAPER 7.86、48 kHz、初期音色（離鍵試験は Release 80 ms）、MIDI 40・64・88 で両方合格。音程差の絶対値は最大 0.16 セント。
- 2026-12-21 計画。まず 1・2 の試奏用の曲を作る。単体音源の MIDI・ペダル・発音管理は既存部品を使う。

## 標準プリセットへの移行

- [x] [標準プリセットの実機検証と移行範囲](Design/Presets.md)。Crumb の試作、配布時の取り込みと更新、Undo、パターン・音声・配線の再保存を確認。
- [x] Crumb の全 4 音色、初期化、再生時のピーク、Undo / Redo、保存、両配色の通常・縮小表示を[実機で確認](GUI-CHECKS.md)。
- [x] 標準欄に 73 製品・221 音色を移行。出力は未指定とし、部分変更と共有ラックは維持。3 曲のパラメーターリンクを修正し、配布検査を追加。

## 2026-12-18 までの開発結果

### 1. Patisserie ｜ 初期配線と演奏中の動作を分ける（完了）

**実装**　すべてのパッチで Gate と Velocity をつないだ場所で音量を作る。[Madeleine](https://github.com/edgwitr/petit-fours/blob/f6a902889fac7b0cdc084d57cfeef6dfe137808c/Examples/Madeleine.RPP) で 2 本の経路を弾き比べられる。

**方針**　すぐ鳴らせる入口は残す。補助が必要なら部品の追加時や初期パッチの作成時に、見えて外せる配線または明示されたモードとして設定する。利用者が外した線は、並べ替えや再読込で復活させない。複数の CV は Ratio などで組み合わせる。Charlotte の 4 本式エディタは持ち込まない。

- [x] [初期配線と発音管理の設計](Design/Patisserie.md) に鍵盤追従、Gate、Velocity、声の解放の分担を記録。REAPER で Sugar → Bowl と Sugar → Sift → Salt → Bowl の離鍵を比較した。
- [x] [FirstKeys](https://github.com/edgwitr/petit-fours/blob/f6a902889fac7b0cdc084d57cfeef6dfe137808c/Examples/FirstKeys.RPP) で空の Init から Sugar 単体と Sugar ＋ Salt を選べる。Bowl で直結音と Release が合流したときの出力を検証した。
- [x] Yeast の Gate が Off の場合と Wafer から受ける場合を MIDI と Auto で検証。並べ替えたパッチの端子を保存・再読込して比較した。
- [x] 余韻の途中で Yeast を移動しても波形と声の解放時刻が一致。REAPER の [Undo と Redo](tests/patisserie_undo.py) で 2 枠追加、Salt Control の切断、Velocity への差し替えを往復し、各段階の保存内容を照合した。
- [x] v2 も配線どおりに鳴らし、v3 で保存する。旧曲の自動ゲートと強弱は維持しない。

### 2. Charlotte ｜ 同じ部品は同じ手順で編集する（共通項目は完了）

**実装**　[Prism](https://github.com/edgwitr/petit-fours/blob/f6a902889fac7b0cdc084d57cfeef6dfe137808c/Examples/CharlottePrism.RPP) の 2 台の Sift は、どちらも Cutoff・Reso のノブ下から変調を編集できる。専用枠では既存の変調表と MATRIX を直接編集し、追加枠では従来の最大 4 本を使う。保存形式とスライダー番号は維持する。

- [x] ノブから接続を追加・調整・解除し、複数の接続を一覧で確認する。マクロの接続先から該当する Sift に移動できる。
- [x] 移動では接続を保持し、削除後に置き直すと接続は空になる。[Undo](tests/charlotte_sift_undo.py) では接続も戻る。専用枠のパラメーターとオートメーションは枠に残す。
- [x] Duo の Cutoff で移動・削除・再追加の前後にオートメーションを再生。Sorbet・Ribbon・Glaze と合わせて[再保存を検査](tests/charlotte_automation.py)。
- [x] Osc A・B の Tune・Level・Pan と最初の Flour の Level に広げた。変調元の Voice・Global と AMP / GROUP・MOD ADSR / VOICE を区別する。追加行だけにある Flour の Tone と Sift の Mix の変調は従来どおり。

### 3. Assort と共通部品 ｜ 実演で確かめる（保存・復元を確認）

[Charlotte Glaze](https://github.com/edgwitr/petit-fours/blob/f6a902889fac7b0cdc084d57cfeef6dfe137808c/Examples/CharlotteGlaze.RPP) と Assort の Mille Stripe で、マクロから接続先へ移動し、深さを変えて[通常版で保存・復元を確認](tests/macro_restore.py)。両ホストで FX の 2 本目以降が消える読み込み処理を修正した。

新しい部品や増枠は、既存の組み合わせで作れない音や具体的な制約が見つかったときに検討する。

## REAPER との連携

単体版の配置や接続には REAPER 標準の FX チェーンとパラメータリンクを使う。[Touch & Assign と Flavours](Actions/README.md) はそれぞれ独立したアクションとして維持する。

統合パネルは配布対象から外した。将来必要になったら、標準機能で手間のかかる音作りを具体例にして、Petit Fours らしい操作を改めて設計する。ラックの保存を扱う場合は描画波形、ステップ、録音素材まで含めて音を再現できるか確認する。

## 実装記録

[Recipe](Effects/Recipe.md) を REAPER の EEL2 プリプロセッサに移行。全 80 種の[単体版](Effects/README.md#単体-jsfx-の生成)、共通ラック 50 種の登録と処理分岐、Patisserie の端子とパラメータ、Charlotte の行メニュー、状態領域、行別表示、変調先と発音処理を読み込み時に展開する。

### 共通化の棚卸し（2026-12-17）

調査で見つかった課題は次の実装に入る前にここへ追記する。製品の機能計画とは別に進捗を管理する。

| 段階 | 進捗 | 内容 |
| --- | --- | --- |
| 1. 保存・配置と素材定義 | 実装済み | ラックの配置・保存・復元時の ID 検査、内蔵テーブル名と範囲を共有 |
| 2. パラメータ操作 | 実装済み | Recipe で平滑化を展開。縦ドラッグ、微調整、操作終了を共通化 |
| 3. モジュレーション接続管理 | 実装済み | 接続の更新、解除、一覧を共有。3 製品でマクロから編集先へ移動 |
| 4. ホストの内部構造分割 | 初回分割済み | Charlotte の画面を 5 ファイルに分割。Patisserie は実行計画、発音、配線 UI、部品表示、マクロ・プリセットを分離 |
| 5. Recipe の実行・描画登録 | 実装済み | Patisserie 全 18 種の実行・描画、係数準備・平滑化・共有クロック、共通 FX のモード別表示を登録。Charlotte 全 8 種の表示・24 項目のノブ・初期化・係数準備・発音を[行定義](Effects/recipe-stack-rows.jsfx-inc)に集約 |
| 6. 素材管理・検証基盤 | 初回実装済み | Ganache と 2 ホストの IR 再読込、Slice と Granita の埋め込み・外部参照・欠損復旧を共通化。[素材検証](tests/media.py) と[一括検証](tests/hosts.py)を整備。実マウスの確認は [GUI-CHECKS](GUI-CHECKS.md) に記録 |

### [Tiramisu ／ Multisampler の設計案](Design/Tiramisu.md)

[設計時の操作見本](https://github.com/edgwitr/petit-fours/blob/9e384a2f2b590ca8512652bbe1331a10d72992f7/Design/Tiramisu.html) で打鍵の強さと発音する層の関係を確認した。単体版の試奏は [AfterDinner.RPP](https://github.com/edgwitr/petit-fours/blob/f6a902889fac7b0cdc084d57cfeef6dfe137808c/Examples/AfterDinner.RPP)。

- Slice は 1 素材をすぐ弾ける軽量機として維持する。Granita は粒状合成を担当する。
- A 実装済み。単体 Tiramisu の内蔵音、鍵域・強弱分割、レイヤー、ペダル、8打鍵と試奏。共用の zones、voice、Yeast を使用。
- B 初回実装済み。モノ素材の埋め込みとリンクの混在、欠損復旧、Sources、安定したゾーン ID、打鍵時の8マクロ、波形トリム。Undo と別レートでの復元を検証。実マウスでの確認は [GUI-CHECKS](GUI-CHECKS.md) に記録。ゾーン編集は右パネルに集約済み。マップは選択と試奏用。拡大と Follow が残る。
- C ステレオ、ループと継ぎ目のフェード、鍵別のラウンドロビン、ワンショット、鍵域・強弱クロスフェード、リリースサンプルを実装。分割時のフェード幅の自動調整は今後検討。
- D 実装済み。Slice を Patisserie と Charlotte の Recipe に登録。1 台 1 素材。Start と Scrub の Position を独立して変調できる。[両ホストの検証](tests/slice_hosts.py) を追加。
- 長いステレオ素材の読込負荷とメモリ使用量を測り、相対パスと移動時の復旧方法を検討する。

## Charlotte の設計と実装記録

以下の 1・2A・2B は従来の開発段階。2B の複数接続は追加行と FX まで実装済み。専用枠との操作統一は上記の「直近の開発結果」で扱う。

### 1. 共通 GUI の密度を Charlotte で試す

- 実装済み。[panel](Effects/panel.jsfx-inc) に外径約 37 の中型ノブ、サイズ別の操作範囲、変調幅と現在値、ADSR の概形表示を追加。標準ノブは外径約 55。Macro と Output は標準のまま。
- Charlotte の Slice、Cinnamon、LFO A/B、AMP・MOD の ADSR に適用。波形の高さは順に 24 → 68、44 → 84、60 → 88。実マウスでの微調整、Undo、見やすさの比較は [GUI-CHECKS](GUI-CHECKS.md) で追跡する。
- 結果を見て Assort、Patisserie、Tiramisu と単体 FX に必要な箇所だけ展開する。Sprout のように操作数が少ない画面は個別に判断する。

### 2A. Charlotte のグループと音量出力（初回実装済み）

2026-12-17。参考にした [Phase Plant の Generator Groups / Envelope Output](https://kilohearts.com/docs/phase_plant) ではグループ境界で自動加算が切れ、出力モジュールが受け取った音に音量カーブを掛けて送り出す。変調用の [Envelope](https://kilohearts.com/docs/modulation) とは別の役割。

**変更前**　[Charlotte](Effects/sweets.jsfx) は打鍵ごとに [全行](Effects/stack.jsfx-inc) をステレオ 1 組にまとめ、AMP、ベロシティ、音量変調を掛けてから全声を合算し、共通 FX に送る。和音の各音は独立。同じ鍵の各層は AMP と後続の処理を共有する。MOD や RACK の Env で一部の Level を変調しても、AMP が閉じた後の余韻は残せない。

| 案 | 操作と音の違い | 判断 |
| --- | --- | --- |
| 各音源に ADSR を内蔵 | 個別に鳴らせるが、2 台の合計を歪ませてからまとめて音量を絞る用途には別の段が要る | 見送り |
| 同じ縦リスト内にグループを置き、出力に ADSR を持たせる | 共有したい音は同じグループ、分離したい音だけ新規グループ。処理の順序も見える | 採用 |
| 任意の端子間を配線 | 分岐と再合流に強い。接続の手数が増える | Patisserie で扱う |

- [グループ出力](Effects/group-output.jsfx-inc) を導入。16 行をグループに分け、各グループ末尾に 1 出力を常設。Yeast を共用し、声ごと・グループごとに余韻を保持する。変調元 Amp A は A を参照する。
- AMP / MOD は中央に高さ 100 で並べる。時間軸は圧縮し、減衰と余韻は指数曲線で示す。
- [Charlotte Duo](https://github.com/edgwitr/petit-fours/blob/f6a902889fac7b0cdc084d57cfeef6dfe137808c/Examples/CharlotteDuo.RPP) と [検証](tests/charlotte_groups.py) で Slice と Sift、Cinnamon の分離を確認。実マウスの Undo、発音数上限での聴感、負荷比較は [確認リスト](GUI-CHECKS.md) に残す。
- 任意位置の複数出力、グループ単位の FX 送信先、Curve Out、グループ間の経路は保留。

### 2B. Charlotte のモジュレーターと LFO（進行中）

統合する対象は変調元の追加・編集、接続先の指定、深さの調整と解除。音量出力は 2A に置き、打鍵ごとの状態と全体の状態は別に保つ。先に変調先を「対象 ID と項目」で識別できるようにし、追加行の全声共通の計算と各声固有の計算を切り分ける。複数の変調を加算する機能はその後の段階。

[Phase Plant](https://kilohearts.com/docs/phase_plant) と[変調の仕様](https://kilohearts.com/docs/modulation)を参考に、追加、一覧、波形編集、割り当てを一続きにする。配線はリストと + Mod を活かす。

2026-12-18。右下の[変調元一覧](Effects/sweets-mod-panel.jsfx-inc)と Assign を実装。追加行の接続は行 ID と項目に紐づき、Macro はブロックごと、Global と LFO A/B はサンプルごと、打鍵に依存する変調元や RACK を含む行は声ごとに更新。FX に割り当てられるのは Macro と Global。グループ出力と変調用 ADSR は独立させ、Patisserie は端子を自由に接続する構成のまま。

1. **変調元を一か所に集める（初回実装済み）。** 固定 LFO A/B、音源 RACK、GLOBAL、MOD MATRIX に分かれた操作を下段の一覧と選択中の編集部に整理。Macro は演奏と外部制御の入口に残す。RACK の発振器は GENERATORS との役割を再検討する。
2. **追加 LFO（C〜H 実装済み）。** Hz / 拍同期、位相、連続 / 打鍵リセット、単極 / 双極、基本波形 / 自由描画を実装。[単体 Icing](Effects/pastry-brush.jsfx) と [共通処理](Effects/curve.jsfx-inc) を先に検証。[Charlotte Sorbet](https://github.com/edgwitr/petit-fours/blob/f6a902889fac7b0cdc084d57cfeef6dfe137808c/Examples/CharlotteSorbet.RPP) で Note と Free を比較できる。固定 A/B と FX 共有 Global の編集項目をどこまで揃えるかは別途検討。
3. **全体と各声の違いを明示する（初回実装済み）。** Global は音源と合算後の FX で共有、Voice は各打鍵で独立させる。Voice から合算後の FX を選べない理由を UI に表示する。プリセット交換時にどの割り当てが残るかも定義する。
4. **一つのノブに複数の変調を重ねる（追加行と FX で最大 4 本を初回実装）。** 変調元からも変調先からも接続を確認でき、符号付きの深さを個別に調整・解除できるようにする。基準値、変化幅、現在値を区別する。共有部分は Assort にも反映する。変調元同士の接続や外部トリガーは循環検査と負荷計測の後に検討する。

[Charlotte Glaze](https://github.com/edgwitr/petit-fours/blob/f6a902889fac7b0cdc084d57cfeef6dfe137808c/Examples/CharlotteGlaze.RPP) では 1 台の LFO で Slice の Scrub Position と FX の Sift Cutoff を同時に動かす。Position だけに打鍵ごとのエンベロープとベロシティを重ね、Macro 1 で両方を動かす。和音、並べ替え、削除、Undo、再読込で意図した接続と音が保たれるか確認する。

### 3. 演奏・共有と実機確認

[実機確認リスト](GUI-CHECKS.md) は各変更に関係する項目から消化する。Glaze はリズム付きで Macro 1 の動きを試せる。Patisserie の増枠や長い IR は実例と計測を基に別途判断する。

## これまでの開発と継続課題

1. **完了 ｜ Patisserie の登録・端子・パラメータ定義を共通化**
   [部品定義](Effects/recipe-pastry.jsfx-inc) から追加メニュー、入出力の信号種別、入力名、ノブと選択肢、初期値、保存値の検査を生成。REAPER で 159 項目と 11 部品のデモの再保存を確認した。
2. **完了 ｜ Patisserie の入出力を端子ごとに配線**
   [Marbling](https://github.com/edgwitr/petit-fours/blob/f6a902889fac7b0cdc084d57cfeef6dfe137808c/Examples/Marbling.RPP) で Fold の音声 A・B と Blend、鍵盤の Gate・Pitch・Velocity を使用。REAPER で 183 項目と新旧デモの再保存を確認した。枠数の変更は実例と負荷を見て決める。
   [Clockwork](https://github.com/edgwitr/petit-fours/blob/f6a902889fac7b0cdc084d57cfeef6dfe137808c/Examples/Clockwork.RPP) で MIDI に依存しない発音と CV Gate を追加。[PearlDrift](https://github.com/edgwitr/petit-fours/blob/f6a902889fac7b0cdc084d57cfeef6dfe137808c/Examples/TapiocaDrift.RPP) で絶対音程と Quantizer を追加。[SugarPulse](https://github.com/edgwitr/petit-fours/blob/f6a902889fac7b0cdc084d57cfeef6dfe137808c/Examples/SugarPulse.RPP) で Clock、Comparator、Sample & Hold を組み合わせた。
3. **Charlotte の追加行も演奏できるようにする**
   追加行の Macro 対応は完了。2 台目の Sift だけに Macro 5 を割り当て、移動・削除・再読込を確認。Cinnamon の複数配置と Position・Tune・Level のマクロ変調も実装済み。Flour の Soft / White / Air と Tone、ボイス別の Palmier を追加した。Slice と Granita は単体版の保存に対応。鍵域の共有部品を実装済み。Slice の行をまたぐ素材共有を実装。未使用素材の自動解放と波形表示を実装済み。RACK 側の発振器と GENERATORS の役割も整理する。
4. **完了 ｜ Assort と Charlotte の FX 変調を広げる**
   共通ラックに Wafer、Icing、Ratio を導入。Mille Stripe で Wafer × Macro 1 を Sift の Cutoff、Icing を Resonance に接続。両ホストで再保存し、配色以外のラックデータが一致することを確認した。
   [Charlotte Ribbon](https://github.com/edgwitr/petit-fours/blob/f6a902889fac7b0cdc084d57cfeef6dfe137808c/Examples/CharlotteRibbon.RPP) では GLOBAL の Ratio B で Cinnamon、ボイス別の Sift、合算後の Sift を同時に変調する。音源と FX を左右に並べ、同じ変調元を選べるようにした。
5. **作った音を演奏・共有する**
   Patisserie のマクロ 8 個、空の Init、Praline Keys、Marble Swirl、Cup Keys を実装。[PralineKeys](https://github.com/edgwitr/petit-fours/blob/f6a902889fac7b0cdc084d57cfeef6dfe137808c/Examples/PralineKeys.RPP) で音色と余韻を独立に操作できる。マクロごとの割り当て先一覧と対象への移動を実装。単体版と各ホストの接続をデモで検証する。

## 別枠の候補と保留事項

| 対象 | 現状と判断材料 |
| --- | --- |
| Cinnamon | 内蔵 6 種の共有、発振器ごとの選択と保存、立体表示は実装済み。次はユーザー波形の読み込みと保存方法を検討する |
| Biscuit | Crisp / Deep とパッド別指定は実装済み。追加音色やキットを検討。MIDI と Pattern の区別を維持する |
| Ganache | IR は変換後 32768 サンプル、ステレオ素材はモノ合成。長い IR とステレオ対応を別々に計測する |
| Waffle | [レイアウト案](Themes/README.md) まで。短ループの格子 UI は保留 |
| Sprout / Mint / Bloom | Sprout の軽さを維持。Bloom は Mint と異なる演奏・音作りの軸が決まるまで凍結 |
| 導入と検証 | [実機確認リスト](GUI-CHECKS.md) を消化する。作業用 RPP と配布デモを分け、現行の配線を再読込して比較する |

[FX 計画](Effects/FX.md) の第 1〜11 段階は基本機能を実装済み。音ごとの処理は発音部、長い残響などは発音後のラックを優先する。

## Patisserie で完了した部品

- [x] **Flour / Noise**　Soft、White、Air を切り替え、ボイスごとに独立したフィルターでノイズを生成する。
- [x] **Cinnamon / Wavetable**　テーブルを共有し、位相をボイスと部品ごとに分ける。Pitch と Position を個別に変調できる。
- [x] **Sift / Filter**　音声とカットオフ変調を受け、鍵盤の各音を独立して処理する。
- [x] **Whisk / Clock・Cutter / Comparator・Sprinkle / S&H**　拍や CV で値を取り込んで次の立ち上がりまで保つ。
- [x] **Pearl / Quantizer**　CV を 4 種の音階に合わせ、Sugar と Cinnamon の Absolute に送る。
- [x] **Fold / Crossfade**　2 音の混合比をボイスごとに変調する。
- [x] **Ratio / Math**　2 つの変調を符号付きで演算し、複数の変調先や別の Ratio に送る。
- [x] **Wafer / Step・Icing / Draw LFO**　単体版と Charlotte の共通エディタで 1〜16 ステップと 64 点を編集し、Note / Song を選択する。

Flour と Cinnamon の単体版は MIDI と ADSR を残し、Patisserie では共通の発音処理だけを使う。聴き比べは [GUI-CHECKS.md](GUI-CHECKS.md) にまとめた。

## Pudding Bow の接触試験

2026-12-23。既存の Cello は保存。MIDI、振動モードの回転、パネルを共有し、弓の接触と駒への出力を独立に構成した。24 モードの接点速度を合成し、弓との速度差から摩擦力を求めて各モードに戻す。周期ごとの滑りは指定しない。自由振動一周期を 96 分割し、初期設定での発振周期 96.52 ステップを調律に使う。高音ほど計算量が増える。

[実機検査](tests/physical.py)で位置 14%、各条件で静止から開始。自由振動 10 周期分を除き 40 周期分で滑り始めを数えた。48 kHz で弓速 50・弓圧 65 は 40 回、50・80 は 82 回、60・80 は 40 回。回数が戻っても同じ音色や音程を保証しない。初期値の MIDI 40・64・88 は 48 / 96 kHz とも +0.119、+0.358、+0.359 セント。8 声の再打鍵ピークは 0.6588 / 0.6602。

BowStudy は Prelude と同じ MIDI。胴と残響なしで通して聴くと発音が均質で、特に短音はまだリード系にも聴こえる。次は立ち上がりを調べる。

### Bow の擦過音

弓毛の細かな揺らぎを接触力に加え、同じ揺らぎを駒側でも鳴らす。弾き始めは弓圧と弓速、持続中は摩擦力と相対速度の積の大きさを 2 ms で平滑化して量を決める。初回試奏で短音の発振が不安定になったため、弦に戻す量を下げた。BowStudy で擦れは聞こえるが、短音の芯にはまだリードらしさが残る。旧音への切り替えは設けない。

REAPER で MIDI 40・64・88 の音程偏差は 48 kHz で +0.118、+0.358、+0.363 セント、96 kHz で +0.190、+0.367、+0.359 セント。8 声再打鍵のピークは 0.6865 / 0.6592。乱数を使うため一試行の値。滑り単体の試験は弓毛の揺らぎを入力せず、基準条件を維持する。

### Bow の胴と駒

BowStudy の MIDI と 6 つの操作を維持し、音色を変更。弦の力と擦過音を 8 声で合算して駒を駆動する。駒、表板、裏板、空洞、板の高次振動を 9 個の減衰振動系で近似。板の相対運動と空気の反作用を計算し、板と空洞の応答だけを出力する。駒と胴の運動から求めた戻りは次のサンプルから弦の各モードの変位に作用する。結合係数と共鳴周波数は試作値で、実測した楽器の物性値ではない。

[実機検査](tests/physical.py)で 48 / 96 kHz とも放射を止めた出力は 0。戻りを 4 倍にした 8 声で 0.8 秒後に全音を離し、さらに 0.4 秒後の戻りは 1e-8 未満。弓毛の乱数を切り D3 の最初の 200 ms を比較した。戻り有無の駒入力の差分 RMS を戻りなしの RMS で割ると両レートで 0.250%。通常の 8 声再打鍵ピークは 0.5854 / 0.6054。MIDI 40・64・88 の音程偏差は最大 0.361 セント。BowStudy の中域にはリードに似た響きが残る。

### Bow の指替えと放射

胴の放射に 5 モードを加え、既存の駒への帰還は維持。弾き始めの弓速に打鍵の強さを反映し、65 ms の時定数で落ち着くようにした。発音中は弓速に緩やかな揺れを加える。同一チャンネルで 6 周期以上鳴らした鍵を押している間に 1〜3 半音違う鍵を弾くと、直近の該当音の振動と弓の状態をコピーする。元の音の離鍵は独立して扱う。実際の弦や運指を判定する仕組みはない。6 ノブと MIDI は従来通りで、既存の曲でも音色と重ねた音の発音が変わる。

[検査](tests/physical.py)は初期値、Velocity 100、48 kHz。打鍵後 170 / 700 ms から各 250 ms の Hann 窓で第 1〜16 倍音のパワー中の第 5〜16 倍音の割合を測った。比較先は以前測った Iowa MIS arco mf。各 1 音を調整にも使用したため、未知の演奏への一致度を示す試験ではない。

| 音 | 実録音の範囲 | 変更前（早期 / 後期） | 変更後（早期 / 後期） |
| --- | --- | --- | --- |
| G2 | 30〜36% | 5.9 / 6.0% | 22.8 / 24.9% |
| D3 | 23〜29% | 24.8 / 25.0% | 25.5 / 25.7% |
| A3 | 56〜70% | 31.5 / 31.2% | 55.3 / 54.9% |
| B3 | 60〜67% | 23.6 / 24.2% | 56.8 / 58.6% |

48 / 96 kHz とも指替え、離鍵後の再発音、別チャンネル、放射停止、帰還と消音、8 声再打鍵に合格。MIDI 40・64・88 の音程偏差は最大 0.368 セント。BowStudy では前半の短音にまだ均質な響きが残る。

### 擦弦の保留と Piano の比較準備

14 モード版では倍音比が実録音に近づいた一方、試聴では 9 モードの胴の方がチェロらしく感じられた。Bow は 9 モードに戻し、打鍵による弓速変化と指替えを残す。48 / 96 kHz で指替え、音程、消音、帰還の検査に合格。Piano の現行版は [Compass](Examples/Compass.RPP) で A0〜C8 の弱打・強打を比較する。低音の輪郭と高音の単調さが課題。別途、広い跳躍や連打を含む「蠍火」を試奏候補とする。外部 MIDI は同梱していない。

### Piano の打撃と響板

打点での弦速度とハンマー速度の差からフェルトの圧縮を積分し、圧縮量の 2.5 乗に比例する力を双方へ返す。最初の離弦までの近似。強打時の接触短縮は [Askenfelt・Jansson](https://www.speech.kth.se/music/5_lectures/askenflt/stricont.html) を参考にした。物性値や時間を実機に合わせたものではない。MIDI 33・45 の弦数境界は仮設定。複弦は調律と減衰が少し異なる独立した弦。打撃とペダルの共鳴を含め、出力は 8 モードの響板のみ。Guitar は従来の直接音と放射の配分を維持。

REAPER で初期値の A0〜C8 を Velocity 48 / 112 で比較。48 / 96 kHz とも全 88 鍵で強打の接触が短く、最初の 12 ms の弦信号の絶対値合計が大きい。接触時間は 0.125〜1.625 / 0.135〜1.635 ms。MIDI 40・64・88 の音程誤差は最大 0.396 セント。ペダルと 8 声再打鍵、Guitar の検査に合格。3 音色でペダル有無を変えた 8 声強打の GUI 内計算時間は音声長の 19.47〜21.40 / 38.73〜42.39%。一部で −1 dBFS のピーク制御が働く。Compass と境界前後を試聴。低音はまだ撥弦に、高音はベルに近い。

### Piano のダンパーと複弦

[Weinreich の解説](https://www.speech.kth.se/music/5_lectures/weinreic/strings.html)を参考に複弦の第 8 モードまで同相成分に共通の損失を与える。中低音の高次成分を長く残し、最高音 C8 に向けて補正をゼロにする。ハンマー接触の式と既存の 6 ノブは維持。従来の曲でも音量と減衰は変わる。

MIDI 89 以下では鍵の上下に伴うダンパーの動きを、CC64 ではチャンネル単位の一斉動作を、短い帯域制限ノイズで近似。ペダル保持中の打鍵では個別音を重ねない。90 以上はダンパーなしと仮定。離鍵後の自然減衰は 8 声の範囲内。ペダルの余韻終了時は共鳴器の係数を保持して状態だけを消去。

48 / 96 kHz の [実機試験](tests/physical.py)でペダル単独、打鍵・離鍵、保持中の打鍵、89 / 90 の境界、踏み直しを確認。ペダル単独の出力ピークは 48 kHz の試行例で踏み込み 0.001757、戻り 0.002708。3 音色の 8 声強打の計算時間は音声長の最大 24.71 / 50.44%。Compass の低音にはまだ撥弦らしさがある。

### Piano の音域ごとの減衰

[Tone.js の Salamander](https://tonejs.github.io/audio/salamander/) の A0〜A7、C8 の MP3 を各 1 音、48 kHz モノに変換。録音はピークの 2% を初めて超えた時刻、[検査](tests/physical.py)は打鍵時刻を起点とした。初期値の Velocity 90、ペダルなしで保持。30 ms からの 200 ms に対し、780 ms からの 200 ms の RMS が何 dB 下がったかを示す。演奏強度、収録条件、機構音の割合が異なるため、音色の一致度や正解値とは扱わない。録音は同梱しない。

| 音 | A0 | A1 | A2 | A3 | A4 | A5 | A6 | A7 | C8 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 録音 | 3.1 | 4.0 | 5.9 | 7.7 | 26.9 | 20.3 | 25.2 | 23.3 | 24.3 |
| 変更前 | 10.6 | 22.1 | 22.1 | 26.1 | 32.7 | 40.3 | 46.3 | 55.5 | 59.4 |
| 変更後 | 3.5 | 3.3 | 5.2 | 9.1 | 26.0 | 22.8 | 20.6 | 19.2 | 19.0 |

低音ほど複弦の音程差と同相振動の損失を小さくし、音域ごとに弦の寿命を調整。フェルトの接触幅による高次成分の減少も近似した。ノブは維持し、既存曲でも響きと音量が変わる。Compass を通して聴くと低音の撥弦感と高音のベル感が残る。A4 の初期 200 ms は Hann 窓後の差分と信号の RMS 比に標本化周波数を掛けて 2π で割ると、録音 540 Hz に対し 913 Hz。C8 は 320 ms からの窓で録音が 16.2 dB 下がるのに対し 7.6 dB。初期の音色と減衰に差が残る。

REAPER の 48 / 96 kHz で 88 鍵の弱打・強打、3 鍵の音程、離鍵、ペダル、8 声再打鍵を確認。3 音色の強打の GUI 内計算時間は音声長の最大 24.81 / 49.69%。

### Piano の駒と低音の離鍵

旧版も出力は響板を通っていた。今回は駒を打点の反対側に置いたときの振動方向を弦の各モードに反映した。共有響板を 8 から 14 モードに増やし、その動きの一部を次のサンプルで各弦の先頭 8 モードまでに返す。放射音では響板のゆっくりした変位を抑える。フェルトの接触幅による減衰を緩め、低い弦ほど離鍵後の制動に時間をかける。簡易的な反作用で、伝播を遅延線で追うモデルは未実装。

REAPER 48 / 96 kHz の 88 鍵の打鍵、3 鍵の音程（最大誤差 0.380 セント）、離鍵、CC64、8 声の再打鍵に合格。3 音色のペダル有無を変えた強打で GUI 内計算時間は音声長の最大 24.92 / 49.87%。48 kHz の保持時に前節と同じ条件で測った A0〜A3 の低下は 4.3、3.9、5.7、11.5 dB。A3 は録音との差が広がった。

Compass を通して新旧を比較。低音の離鍵に余韻が残る。中音はまだ撥弦、高音はベルに近い。システム録音の片チャンネルで冒頭の発音から 2 秒ずつ区切った RMS は前回より約 1〜3 dB 高い。次の比較では音量差にも注意する。

### Piano の打鍵と音程のある芯の比較

ce79df3 時点の `python3 tests/piano_attack.py` が一時フォルダに Attack.RPP と専用 Effects を生成する。REAPER で開くと 4 秒ごとに同じ 5 音と和音を再生。元の製品は変更しない。比較の基準は 5625636。生成時の JSFX を使うため、発音部を変更したら差し込み位置と音量補正を再確認する。

- A は従来版。B はハンマーの反力に由来する短い励振と、5〜12 ms 遅れの底打ちの近似で 3 つの共振器を鳴らし、響板に送る。縦波の伝播時間や実測したフレーム応答は未実装。
- C は各弦の基音と第 2 成分を打撃量に応じて駒へ強く伝え、徐々に従来の伝達量へ戻す。D は B と C の併用。C と D はトラックで −2 dB 補正。E は追加した衝撃だけを +10 dB で聴く。
- 96 kHz の REAPER で再生し、24 kHz のシステム録音片側で A〜D のフレーズ RMS は −30.00、−29.63、−29.93、−29.64 dBFS。C4 の 0〜30 ms で B は A より 0.8 dB 強い。30〜150 ms では A / B が −27.8、C / D が −26.5 dBFS。5 音の同区間に Hann 窓を掛け MIDI 基音に投影すると、A に対して B は 0〜0.1 dB、C は 3.2〜6.4 dB 大きい。
- この測定は操作した成分の確認用。実楽器への近さを示す値ではない。短い打音は和音で目立ち、中音の撥弦感は残る。音程を伴う初期音が十分な厚みと広がりを持つか試聴する。

### Piano のハンマーと初期の倍音

試聴順位は D > C >>> B >>>>>> A。D の柔らかい響きと衝撃の両方を通常版に採用。比較時の −2 dB はピーク制御の前に移した。旧曲の 6 ノブは共通だが初期音と音量が変わる。強打時に −1 dBFS の制御が働く。48 / 96 kHz で 88 鍵の打撃、3 鍵の音程と離鍵、CC64、8 声再打鍵を確認。3 音色でペダル有無を変えた強打の GUI 内計算時間は音声長の最大 26.76 / 52.69%。

cabfc23 時点の `python3 tests/piano_attack.py` で Felt.RPP と専用 Effects を生成。前回と同じ 4 秒のフレーズを D（通常版）、E（Hammer を 42 から 74）、F（初期の伝達を第 6 成分まで拡張）、G（両方）の順に再生。F / G は −1.9 / −2 dB 補正。96 kHz 再生の 24 kHz システム録音片側で各区間 RMS は −29.65、−29.60、−29.66、−29.61 dBFS。

C4 の 30〜150 ms に Hann 窓を掛け、基音の整数倍に投影。第 2〜6 成分の合計パワーと基音の比は D〜G で +2.2、+2.8、+6.1、+6.6 dB。E は第 6 成分が基音比で D より 4.1 dB 増え、F は第 3 成分が 5.2 dB 増えた。D の第 2 成分はすでに基音より 1.7 dB 強い。実楽器との一致を示す検査ではない。F と G は試聴用に限定。

### Piano の高域減衰と響板の比較

試聴順位は E >> G > F >>> D。E の中央ドは約 60 点。音源初期値と Compass の Hammer を 74 に変更。保存済みのノブ値とプリセットは維持。48 / 96 kHz で全 88 鍵の強弱、3 鍵の音程、離鍵、ペダル、8 声再打鍵、3 音色の負荷検査に合格。

29918d6 時点の `python3 tests/piano_attack.py` で一時フォルダに Board.RPP と専用 Effects を生成。全条件で E の打撃設定を使用。4 秒ずつ E（基準）、H（響板出力の低域カットを 112 から 42 Hz）、I（フェルト接触幅による高次成分の減衰を緩和）、J（響板 14 モードの減衰時間を 1/1.65 に短縮して共鳴幅を拡大）、K（I と J を併用）。H は −0.63 dB、J と K は −2.74 dB 補正。H〜K は未採用。

REAPER 96 kHz 再生、24 kHz システム録音の片側で区間 RMS は −29.60〜−29.59 dBFS。打鍵後 30〜150 ms に Hann 窓を掛け整数倍周波数に投影。I で第 4〜6 成分の合計パワーと基音の比は E に対し A2、A3、C4、A4、E5 の順に +0.3、+0.7、+1.4、+2.4、+5.8 dB。H は A2 の基音が 1.9 dB、J は A4 の基音が 3.4 dB 上がる。こもりの原因を確定する測定ではない。

### Piano の音域別の打点と接触時間

Board の 3 音目 C4 は I、5 音目 E5 は J が好評。I は C4 より上でギターに聞こえ、1・2・4 音目は保留。通常版は E のまま。e48e567 時点の `python3 tests/piano_attack.py` で試聴専用の Range.RPP と Effects を一時フォルダに作る。

L は C4 以下を I、E5 以上を J に寄せ、中間はフェルトの幅と 2 系統の響板への配分を鍵ごとに滑らかに変える。ダンパーとペダル共鳴は引き続き元の響板を使う。M は打点を端に寄せ接触を長く、N は中央に寄せ短くする。両案の変更量は C4 と E5 でゼロ。打点と接触時間の効果は個別には分離していない。

前半は元の強弱、後半は単音のみ Velocity 104 で各 4 秒ずつ L・M・N。96 kHz の REAPER で全 24 秒を試聴。24 kHz システム録音片側の各組内の RMS 幅は 0.14 / 0.13 dB。前半の打鍵後 30〜150 ms で C4 と E5 の RMS はそれぞれ −26.55 / −30.47 dBFS、基音に対する第 4〜6 成分の合計パワー比は −4.7 / −21.6 dB。全案で前回の I / J の値と表示桁で一致。強さを揃えた場合の 5 音の同比の変化は最大 0.4 dB。音量や倍音比の一致だけでは音色の一致は保証できない。

### Piano の弦設計と二つの駒

Range では M が全域で好評。M の打点・接触時間の補正を残し、鍵ごとの弦とハンマーの質量比を打撃時の弦からの反力に反映。MIDI 21〜44 は低音駒、45〜108 は中高音駒とし、共通の 16 モードを異なる重みで駆動する。駒ごとの反作用も同じ重みで読み出す。ハンマーの衝撃、ダンパーとペダル共鳴は中高音駒側の入力にまとめた。弦数の変化による音量差は各境界から 6 半音かけて補正。通常版の 6 ノブは維持し、既存曲の音と音量は変わる。

弦長は A0 で 2 m、A2 で 1.45 m、以降は周波数の −0.92 乗に比例。張力は 930〜660 N と仮定し、目標音程と長さから線密度を求める。巻線は低音側の質量増加で近似した。ハンマーの実効質量を 12〜6 g、接触幅を 9〜4 mm と仮定。接触幅はヘッド全幅とは別の調整値。特定の実機の測定値ではない。[Hall の解説](https://www.speech.kth.se/music/5_lectures/hall/hall.html)を参考にした。弦長、張力から発音周波数を解くモデルではなく、音程は引き続き MIDI が指定する。

91974a0 の `python3 tests/piano_attack.py` は Scale.RPP と専用 Effects を一時フォルダに生成。前回の Range の Effects/PF-Range-1.jsfx を引数に渡すと M と交互に聴ける。96 kHz の REAPER で両版を通して試聴。システム録音片側の冒頭 4 秒 RMS は M が −29.46、新版が −29.38 dBFS。5 音の打鍵後 30〜150 ms の基音振幅差は最大 0.5 dB。Velocity 90、30〜330 ms の RMS 差は MIDI 32→33 で +2.58 から +1.06 dB、44→45 で +1.25 から +0.70 dB。43→44 はまだ +2.81 dB ある。

48 / 96 kHz で弦長の単調性、線密度と弦質量の正値、両駒間の伝達と減衰、88 鍵の強弱、3 鍵の音程、CC64、8 声再打鍵を確認。3 音色の強打の GUI 内計算時間は音声長の最大 27.05 / 53.85%。−1 dBFS のピーク制御が働く。

### Pudding Piano の通常打鍵とフェルト

圧縮が深いほど硬く、同じ深さでも戻るときは力が弱いフェルトを試作。係数は試聴用の仮値。弦への力は非負に制限し、出力を 1.35 dB 補正した。同音弦の打点係数を共有し、消えた打撃の計算を省く。既存の設定でも音色と出力が少し変わる。

5ef94c8 の `python3 tests/piano_attack.py` に 91974a0 の Effects/financier.jsfx を渡すと Hammer.RPP で従来のフレーズ、同じ音列の Velocity 90、弦数の境目を各 4 秒ずつ旧→新で比較できる。96 kHz 再生のシステム録音片側で V90 の RMS は −28.82 → −28.50 dBFS。5 単音の 30〜150 ms は基音の差が最大 0.2 dB、第 4〜6 倍音の合計は基音比で 0.6〜1.1 dB 増加。

48 / 96 kHz で全 88 鍵の Velocity 48・90・112 の発音と接触終了、音程、離鍵、ペダル、8 声再打鍵の検査を通過。`python3 tests/piano_load.py --velocity 90` の 8 声、3 音色 × CC64 有無の平均は 48 kHz で 25.96 → 27.05%、96 kHz で 52.19 → 53.09%。GUI 上で計った処理時間の音声長に対する割合。各条件 1 回で実再生の CPU 使用率や負荷差の再現性は未確認。

### Pudding Piano のハンマーと響板の比較

Hammer の初期値を 74 → 88、Grand を 79 → 92 に変更。同梱曲も更新。保存済みのノブ値の解釈は同じ。全音色に共通の響板は 454・637 Hz の応答を強め、3260 Hz を抑えて 2120・2680 Hz にも共鳴を配分。周波数と重みは試作用の設定。

832017d の `python3 tests/piano_attack.py` に 5ef94c8 の Effects/financier.jsfx を渡すと Voicing.RPP に A 旧版、B 旧響板で Hammer 88、C 新響板で Hammer 88 を各 4 秒ずつ配置。96 kHz の REAPER で冒頭 12 秒を比較。Velocity 90 のシステム録音片側 RMS は −28.51、−28.45、−28.06 dBFS。E5 の 30〜150 ms で第 4〜6 倍音の合計は基音比 −19.1、−16.4、−12.7 dB。C は A より E5 の同区間の RMS が 1.43 dB 大きい。

48 / 96 kHz で全鍵、響板減衰、両駒間の伝達、ペダル、再打鍵が通過。8 声 Velocity 90 の GUI 内計算時間は 3 音色 × ペダル有無の平均で音声長の 26.41 / 52.93%。

### Pudding Piano の芯線と同音弦

Voicing.RPP の C、17.3〜18.2 は MIDI 33・34・43・44。すべて 2 本巻線。巻きの質量と鋼の芯の曲げ剛性を分け、全鍵で弦長・張力・仮の芯径から非調和性を計算。短い弦では上昇を緩めた。芯径、同音弦の調律差、減衰は試作用の仮値。低音は接触を短くし、響板の 412 / 530 Hz を 402 / 519 Hz に調整。保存形式や発音数は変わらず、既存の音色でも響きは変わる。

69c17ab の `python3 tests/piano_attack.py` に 832017d の Effects/financier.jsfx を渡すと Strings.RPP に旧 C と新 D が 4 秒交替で並ぶ。96 kHz 再生のシステム録音片側、Velocity 90、30〜330 ms RMS で 43→44 の差は +2.51 → +1.42 dB。全域の代表 8 鍵で C と D の差は最大 0.30 dB。30〜230 ms に対する 700〜900 ms は 4 音順に C が −4.0 / −4.2 / −6.3 / −6.0、D が −6.7 / −7.1 / −10.6 / −10.3 dB。余韻の短さは要試聴。

48 / 96 kHz で全鍵の剛性・打弦、音程、ペダル、再打鍵が通過。最終版の 96 kHz、8 声 Velocity 90 の GUI 内計算時間は 6 条件平均で音声長の 53.63%。48 kHz の最終負荷検査は最後の条件で画面を閉じたため平均未確認。

### Pudding Piano E の高音打撃

D の調律感が強すぎたため、弦、駒と響板を 832017d の C に戻した。MIDI 76 以下を維持し、77〜94 で打撃を段階的に変える。ハンマーの接触力で 1370 / 2840 / 4350 Hz の短い共鳴を駆動。接触幅による高域の減衰を緩め、弦が揃って鳴る時間を短くした。共鳴の周波数と強さは試作用の仮値。ノブと保存形式は同じだが、D で保存した音色は全域で変わる。

6845614 の `python3 tests/piano_attack.py` に 832017d の Effects/financier.jsfx を渡すと Treble.RPP の冒頭が C → E の各 4 秒。96 kHz 再生のシステム録音片側、Velocity 90 で《木枯らし》の Allegro 冒頭に出る MIDI 96 / 100 の単音を比較。C に対して E は最初の 8 ms が +0.3 / 0.0 dB、35〜100 ms が −4.9 / −5.3 dB。48 / 96 kHz で全鍵、音程、ペダル、再打鍵が通過。8 声 Velocity 90、3 音色 × ペダル有無の平均計算時間は GUI 内で音声長の 26.74 / 53.81%。

### Pudding Piano F の打撃

E のアタック自体に音程を感じたため、高音用の 3 共鳴を撤去。MIDI 77 以上で既存のフレームへの衝撃を増し、接触ノイズを短く強くした。弦の調律と余韻、ノブ、保存形式は E と共通。Hammer 88、MIDI 94 以上の接触ノイズの時定数は約 8 ms から約 3.3 ms へ。

1f1fa43 の `python3 tests/piano_attack.py` に 6845614 の Effects/financier.jsfx を渡して E → F の順で比較できる。48 kHz で 88 鍵の打弦と離脱、音程、ペダル、8 声再打鍵を確認。Velocity 90、3 音色 × ペダル有無の GUI 内計算時間は音声長の 24.94〜26.89%。

### Pudding Piano G の高音

F の衝撃音と調律を保ち、MIDI 77 から打鍵直後の基音・第 2 倍音の追加分を弱めて短くし、弦全体の初期振幅を増やした。既存の高音の響きが変わる。ノブと保存形式は同じ。比較は REAPER 内の試奏を基本とし、音声ファイルの書き出しは希望時のみ。

48 kHz の全鍵・ペダル・再打鍵検査を通過。8 声 Velocity 90 の 6 条件で GUI 内計算時間は音声長の 25.03〜26.64%。《木枯らし》14.25 秒から 8 秒の RMS は F −23.88、G −24.06 dBFS。14.35〜22.25 秒の MIDI 90 以上 16 打鍵で、打鍵後 40〜60 ms の基音周波数の振幅中央値は −30.05 → −33.92 dBFS。伴奏込みの測定。d83b40b の単音比較は `python3 tests/piano_attack.py` に 1f1fa43 の Effects/financier.jsfx を渡す。

### Pudding Piano H の高音の余韻

G の調律と打撃を維持。高音弦の共通の減衰を少し増やし、弦の振動だけを時定数 55 ms で響板の高域（4400 / 5900 / 8100 Hz）にも送る。MIDI 77 以上で既存音色の響きが変わる。ノブと保存形式は共通。強い減衰だけの案は短くなりすぎ、全開放弦を同じ衝撃で励振する案は毎回同じ色がつくため見送り。

`python3 tests/piano_attack.py` に d83b40b の Effects/financier.jsfx を渡すと Sustain.RPP 先頭で MIDI 96 / 100 / 88 / 93 / 108 を各 G → H 順に 2 秒ずつ比較できる。48 kHz 再生のシステム録音片側で MIDI 100 の最初の 15 ms の RMS 差は 0.0 dB、350〜450 ms で −1.9 dB。110〜190 ms の第 3 倍音は基音比 −14.2 → −10.3 dB。ベル感はまだ残る。全鍵、離鍵、ペダル、再打鍵を検査。8 声 Velocity 90、6 条件の GUI 内平均処理時間は音声長の 26.76%。

### Pudding Piano H と実録の高音比較（2026-12-24）

[アイオワ大学の Steinway B](https://theremin.music.uiowa.edu/MISpiano.html) の mf と ff、H（56150dd、Hammer 88、ベロシティ 90、ペダルなし）を同じ鍵で REAPER 7.86 から再生。出力を 24 kHz ステレオで収録。各音のピークの 2.5% を初めて超えた位置から Hann 窓で測定。右チャンネルの数値を mf / H / ff 順に示す。高域は実測基音の 1.5 倍から 11 kHz までの電力を基音周辺（±125 Hz）に対する dB で表す。打撃の雑音も含む。

| 鍵 | 高域 0–20 ms | 高域 150–250 ms | 音量変化 0–20 → 20–40 ms（RMS、dB） |
| --- | --- | --- | --- |
| E6 | −35.8 / +4.3 / −33.2 | −34.6 / +6.7 / −20.9 | +3.2 / −5.2 / +2.6 |
| A6 | −33.6 / −3.1 / −29.4 | −46.2 / −2.6 / −44.7 | −1.1 / −5.4 / +1.8 |
| C7 | −33.4 / −3.8 / −22.0 | −45.2 / −2.4 / −43.8 | −1.1 / −6.7 / −0.7 |
| E7 | −44.2 / −6.2 / −42.1 | −40.3 / −4.6 / −43.3 | −5.2 / −7.7 / −6.6 |

左でも H の高域が強い。150–250 ms の C7 で第 2 部分音（ピーク周辺 ±35 Hz、基音も同幅）は −46.6 / −5.1 / −46.1 dB。E6 では −35.4 / +5.1 / −20.9 dB。C8 は実録の基音付近のピークが不安定で集計から除外。録音条件、調律、打鍵強度は一致しないため、この一台の値を直接補正量にしない。

H は打鍵時点で高域が強く、その後も基音に対して強く残る。次は打撃の雑音を保ち、弦の第 2・第 3 部分音の初期量と、基音の最初の 40 ms の持続を別々に変えて比較する。E7 は初期の音量変化が実録に近いため全鍵一律に延ばさない。

### Pudding Piano K の高音（2026-12-24）

I では MIDI 77 から弦の高次部分音の励振を抑え、高次ほど早く減衰させた。打撃音の経路は H と共通。J は基音を初めから強めたため、A6 の最初の 20 ms が H より約 7 dB 大きくなった。K は響板の高域に弦を送る既存の 55 ms の立ち上がりを使い、打撃後に基音を支える。追加の支えは MIDI 95 から弱め、100 でゼロ。ノブと保存形式は共通。

REAPER 7.86 で実録 mf / H / I / K を各 1.5 秒間隔で再生。上記と同じ分析条件。打鍵後 0–20 ms から 20–40 ms の RMS 変化と、150–250 ms の基音に対する高域の電力比（dB）。

| 鍵 | 初期の音量変化 mf / H / I / K | 余韻の高域 mf / H / I / K |
| --- | --- | --- |
| E6 | +3.2 / −5.2 / −6.8 / −3.6 | −34.6 / +6.7 / −27.3 / −31.3 |
| A6 | −1.1 / −5.7 / −6.1 / 0.0 | −46.2 / −2.6 / −42.8 / −43.4 |
| C7 | −1.1 / −7.0 / −7.2 / −1.6 | −45.2 / −2.4 / −44.6 / −44.4 |
| E7 | −5.2 / −8.0 / −7.9 / −7.9 | −40.2 / −4.6 / −44.0 / −42.8 |

C7 の 150–170 ms は最初の 20 ms に対し実録 −7.8 dB、K −16.5 dB。E7 は最初の 20 ms の高域が実録 −44.2 dB、K −21.9 dB。C8 は発音を確認したが実録の基音推定が不安定。高域の電力比だけで音色は判断できない。H と K は 56150dd の Effects/financier.jsfx を tests/piano_attack.py に渡して再比較できる。

### Pudding Piano M の左右の収音と大屋根（2026-12-24）

K の弦・打撃・駒への帰還を維持。L は共有響板の振動を長短の駒で異なる重みで読み、差分を左右に逆符号で配分。M はさらに大屋根を経由する一次反射を左右に一つずつ加える。余分な距離は左 94 cm、右 59 cm と仮定し、共通の 6.8 kHz ローパスと既存の pf_tap で読み出す。実録の大屋根の角度や反射距離は不明。部屋の残響は加えない。左右の大きいピークで両側を一緒に制限する。全音域がステレオになり、ノブと保存形式は共通。

REAPER 7.86 で C7、E7、A6、E6、C8 を各 1.5 秒間隔で実録 mf / K / L / M の順に再生。試聴トラックだけ鍵ごとに音量補正。再測定で発音前 10 ms から発音後 700 ms のステレオ RMS は同じ鍵の 4 例で最大差 0.45 dB。M の左右平均の RMS はステレオに対し −0.37 ～ −0.14 dB、左右相関は 0.85 ～ 0.98。実録より左右が似ており、反射の量と時間差は聴感で再評価する。3c4f154 の Effects/financier.jsfx を tests/piano_attack.py に渡すと K と M を再比較できる。

### Pudding Piano P の弦の初期減衰

L・M は試聴で差が小さかったため左右の収音と反射を撤去。K のモノ出力、弦の調律、部分音の励振比に戻した。N では基音の持続を延ばし、O では低めの高音域で基音の立ち上がりを遅らせた。P は O で目立った A6 付近の膨らみを抑え、打撃の雑音を減らした。新しいノブはない。

REAPER で実録 mf / K / O / P を同一の 5 鍵で再生。最初の 20 ms に対する各 20 ms の RMS 変化（dB）。

| 鍵・開始時刻 | 実録 | K | O | P |
| --- | --- | --- | --- | --- |
| C7 150 ms | −7.8 | −16.6 | −10.6 | −10.0 |
| A6 80 ms | −7.6 | −4.9 | −0.5 | −1.3 |
| A6 350 ms | −9.7 | −27.6 | −21.6 | −19.5 |
| E6 20 ms | +3.1 | −3.7 | −1.9 | −1.4 |
| E6 350 ms | −21.4 | −29.6 | −24.3 | −21.1 |
| E7 20 ms | −5.3 | −8.1 | −7.8 | −5.8 |

A6 の 80 ms は K より実録から離れた。次は同音の弦が重なって鳴る初期と、遅く減衰する成分の配分を調べる。tests/piano_attack.py に 3c4f154 の Effects/financier.jsfx を渡すと K / P を比較できる。

### Pudding Piano T の高音弦

試聴で好評だった P が基準。アイオワの C8 は mf と ff で基音付近のピークが約 4.04 kHz と 4.30 kHz に分かれるため調律の目標にはしない。原因は未確定。T は調律と打撃音を維持し、F6～C♯7 の範囲で A6 を中心に初期の同相成分を抑え、既存の響板への送りが育つにつれて弦の出力を補う。独立した弦の振動モードを追加したわけではない。送りは Hammer に依存するため柔らかい設定で再検証する。

REAPER 7.86、Hammer 88、ベロシティ 90。各音の最初の 20 ms を基準にした 20 ms 区間の RMS 変化（dB）。Q・R は初期の膨らみが残り、S と T は遅れて残る成分の強さを比較した。

| 鍵・開始時刻 | 実録 mf | P | S | T |
| --- | --- | --- | --- | --- |
| A6 80 ms | −7.6 | −1.3 | −4.9 | −5.4 |
| A6 150 ms | −9.0 | −6.0 | −6.6 | −5.8 |
| A6 350 ms | −9.7 | −19.5 | −13.3 | −11.5 |
| C7 150 ms | −7.8 | −9.8 | −9.4 | −9.1 |
| C7 350 ms | −20.2 | −23.9 | −19.3 | −18.1 |

F6～C♯7 の半音階で先頭 650 ms の T と P の RMS 差は −3.2～−0.1 dB。隣同士の補正差は最大約 1.1 dB。比較用の単音のみ音量を揃えた。tests/piano_attack.py に 4165273 の Effects/financier.jsfx を渡すと P と T の単音と半音階を比較できる。

### Pudding Piano W の音域別比較（2026-12-24）

[アイオワ大学の Steinway B](https://theremin.music.uiowa.edu/MISpiano.html) の mf と T・W を REAPER 7.86 で比較。C1～C6 の各 C と A、C7、E7 の 14 鍵。Hammer 88、ベロシティ 90。C8 は音程の参照から除外。各鍵で実録 → T → W を 1.22 秒間隔で再生し、左右の電力を合算。比較用トラックだけ冒頭 700 ms の RMS を合わせ、再測定で鍵ごとの最大差は 0.13 dB。実録と同一の打鍵強度は保証できない。音量を揃えた試験のため鍵盤全体の音量バランスは別に評価する。

U・V で中音の接触幅を模した高次部分音の抑制、弦の持続、巻線付近の打音を比較。V は余韻の高域が弱くなりすぎた。W では中音の弱い高次部分音の減衰を緩め、接触による抑制は MIDI 80 でゼロに戻す。巻線付近は既存の打撃雑音を増やした。響板、調律、ノブ、保存形式は共通。

実録との差の絶対値を 14 鍵で平均（dB）。減衰は先頭 100 ms に対する RMS 変化。高域比率は 24 kHz の出力で 100 ms の Hann 窓を使い、30 Hz 以上の電力に対する 2.4 kHz 以上の割合を dB に換算。これは音色の指標の一つで、E7 では基音も含む。

| 指標 | T | W |
| --- | ---: | ---: |
| 減衰 100–200 ms | 1.82 | 1.52 |
| 減衰 300–400 ms | 2.13 | 1.48 |
| 減衰 600–700 ms | 4.08 | 3.52 |
| 高域比率 0–100 ms | 12.05 | 4.90 |
| 高域比率 300–400 ms | 16.20 | 14.66 |

A4 の 300–400 ms の高域比率は実録 −32.1、T −30.6、W −49.0 dB。巻線付近も打音後の高域が足りず、モード数の上限と駒・響板の応答を切り分けたい。C6 の 600–700 ms は実録より約 15 dB 弱い。試験した鍵以外と強弱の検証は今後の課題。tests/piano_attack.py に 71b84df の Effects/financier.jsfx を渡すと T と W の単音を比較できる。

### Pudding Piano X の余韻試験

W の C6 で 600〜700 ms の減衰が実録より約 15 dB 大きかった。原因を切り分けるため、比較用プロジェクト の X だけ、基音と第 2 部分音を駒へ追加で送る時間を延ばす。既存の高音への移行量を b とし、時定数に 1 + 2b(1−b) を掛ける。MIDI 76 以下と 94 以上では等倍。弦そのものの減衰、調律、衝撃音、響板は W のまま。

C6 の時定数は計算上 169 → 252 ms。打鍵 650 ms 後の追加分の係数は約 +10.9 dB。混合後の音量差は未測定。実際の試聴と測定を経て採否を決める。

`python3 -B tests/piano_attack.py --tail` で Piano-WX.RPP を生成する。Hammer 88、ベロシティ 90。MIDI 84、81、86、88、90、93、76、94 の順に、各鍵を W → X で比較する。最後の 2 鍵は変更対象外。打鍵ごとに別のインスタンスを使うため、打撃雑音の乱数は一致を前提にしない。

### Pudding Piano Y・Z の高音試験

W・X の試聴で、高音に実物の「カキーン」という感じが足りないとの指摘。X の延長は保留。`python3 -B tests/piano_attack.py --strike` で Piano-WYZ.RPP を生成する。各鍵で通常版 W → 高次部分音の励振を抑えた Y → Y の接触雑音を既存の響板高域にも送った Z の順に 2 秒ずつ。追加の音源や共鳴は使わない。いずれも Hammer 88、ベロシティ 90。通常版の音は変更しない。

REAPER 7.86、48 kHz、マスター送信を切った測定用コピーで 15 件を確認。発音後 0〜50 ms における基音に対する第 2 部分音付近の電力比（dB）。平均律の基音とその 2 倍の周波数を中心に ±80 Hz を 10 Hz 刻みで集計。Hann 窓。実録は前回と同じ Steinway B の mf、右チャンネルのピークの 2.5% を最初に超えた位置から左右の電力を合算。録音条件と打鍵強度の差がある。

| 鍵 | 実録 | W | Y | Z |
|---|---:|---:|---:|---:|
| C6 | −28.7 | −26.5 | −35.4 | −36.0 |
| E6 | −34.8 | −29.5 | −38.4 | −38.8 |
| A6 | −37.8 | −35.7 | −45.2 | −44.7 |
| C7 | −41.4 | −38.0 | −46.9 | −47.4 |
| E7 | −51.4 | −38.5 | −47.5 | −47.6 |

Y は C6〜C7 では実録より抑えすぎる。E7 は実録に近づく。150〜200 ms の第 2 部分音比は Y と Z で差が 0.1 dB 以内。冒頭 10 ms の隣接サンプル差の二乗和は Z が Y より 0.8〜2.0 dB 大きい。雑音は乱数を含み、各条件 1 回のみ。打撃の鋭さの聴感は未確認。

### Pudding Piano AA の音量差

Piano-WYZ の全 15 打はベロシティ 90、トラック音量 0 dB。REAPER 7.86、48 kHz、Hammer 88、Level −12 dB。マスター送信を外し、各鍵を別インスタンスで 1.75 秒押した。最初の出力から 700 ms の RMS（dBFS、無補正）。同じ鍵で W・Y・Z の差は最大 0.1 dB。W の A6 と E7 はピークが −11.2 と −11.1 dBFS でも RMS は 8.8 dB 違う。

| 鍵 | C6 | E6 | A6 | C7 | E7 |
| --- | ---: | ---: | ---: | ---: | ---: |
| W | −31.2 | −31.7 | −26.7 | −29.7 | −35.5 |
| AA | −30.7 | −29.1 | −29.7 | −30.1 | −35.4 |

W の響板の周波数応答に深い谷がある。AA は 920 Hz 以上の 6 共鳴だけ減衰時間を 1/2.2、重みを 0.52 倍にして帯域を広げた。MIDI 76〜108 の隣接 32 組で RMS 差の絶対値は平均 3.05 → 1.09 dB、最大 7.3（86〜87）→ 4.7 dB（77〜78）。表示値は 0.1 dB 刻み。聴感の均一さは未確認。共有響板の変更は低音の倍音にも及ぶので通常版は W を維持。

`python3 -B tests/piano_attack.py --board` で Piano-Board.RPP を生成する。0 秒と 5 秒で上記 5 鍵、10 秒と 15 秒で MIDI 85〜92 を W → AA の順に比較。試聴では各音を短くしており、測定とは保持時間が異なる。

### Steinway B の参照音

AA の音量比較は好評。次の音色比較から、同じ鍵の実録を試作と並べる。[アイオワ大学の Steinway & Sons Model B](https://theremin.music.uiowa.edu/MISpiano.html) を使用。演奏 Evan Mazunik、録音 Michael Cash、2001 年 11 月。原音は 44.1 kHz、16 bit、ステレオ。参照用 AIFF は Git 管理外の Examples/Media/Steinway-B に置き、音源の発音処理や配布パッケージには含めない。

公式ページの AIFF リンク 260 件を保存し、全フレームを読み出して形式と重複を確認。ローカルの index.csv に MIDI 番号、音名、強さ、ファイル名、秒数、バイト数、SHA-256、元 URL を記録した。ファイル名は強さ＋音名＋拡張子（例 mfC6.aiff）。配布元の Bb は B♭、Gb は G♭。

| 強さ | 収録数 | 欠番 |
| --- | ---: | --- |
| pp | 87 | A0 |
| mf | 85 | A0、B♭0、G♭7 |
| ff | 88 | なし |

3 段階を同じ鍵で比較できるのは 85 鍵。mf の G♭7 は公式リンクが oops.html を指し、規則通りの URL から得たデータも ff の G♭7 と完全一致したため除外した。欠番の補間はしない。

- `python3 -B tests/piano_attack.py --reference` で Piano-Reference.RPP を生成する。C6・E6・A6・C7・E7 ごとに実録 mf → W → AA の順に 2 秒ずつ。W・AA は Hammer 88、ベロシティ 90。実録の mf と同じ打鍵強度とは限らない。
- 実録は右チャンネルのピークの 2.5% を最初に超える 10 ms 前から使う。発音から 700 ms の左右の平均電力を基準にトラック音量を −34 dBFS RMS 相当に調整。REAPER 7.86、48 kHz、無音測定用コピーで同じ鍵の最大差は 0.18 dB。聴感上の大きさとピークは揃えていない。
- `python3 -B tests/piano_attack.py --board` は従来の音量比較。トラック音量を補正せずに W と AA の鍵ごとの差を確認できる。

### Pudding Piano AB の高音の余韻

「カキーン」の目標は、打音に続いて広がる澄んだ響き。Steinway B の mf E7 は発音後 200〜600 ms の Hann 窓で左に約 2666、2678 Hz、右に約 2668、2677 Hz の山がある。近い周波数の成分と左右差が見えるが、弦、響板、筐体、部屋の寄与はこの録音から特定できない。

試作 AB は AA の響板を使い、中央の弦の調律を保つ。高音で外側の弦を最大でさらに ±3.2 セントずらす。基音の中央弦を強め、外側 2 弦の動きの差を左右に逆符号で足す。MIDI 94 以上は初期の打音が収まったあとの弦から駒への伝達量を増やす。左右共通のピーク制御を使用。部屋の反射や新しい共鳴は追加していない。通常版は変更なし。

REAPER 7.86、48 kHz、実録 mf / AA / AB。減衰量は発音後 0〜100 ms を基準にした 300〜400 ms の左右平均電力の変化。左右相関は 200〜600 ms の波形の正規化内積。比較用トラックの 700 ms RMS を揃え、無音測定用コピーで同一鍵の最大差は 0.16 dB。

| 鍵 | 減衰量（dB） | 左右相関 |
| --- | --- | --- |
| E7 | −19.2 / −23.0 / −17.7 | 0.41 / 1.00 / 0.38 |
| C7 | −10.2 / −15.4 / −11.8 | 0.64 / 1.00 / 0.49 |
| A6 | −12.2 / −8.9 / −13.9 | −0.81 / 1.00 / 0.52 |
| E6 | −19.9 / −18.2 / −20.9 | 0.33 / 1.00 / 0.33 |
| C6 | −16.2 / −17.3 / −18.5 | 0.54 / 1.00 / 0.95 |

`python3 -B tests/piano_attack.py --ring` で Piano-Ring.RPP を生成。表の順に各鍵 6 秒。E7 の余韻は実録よりやや強く、A6 の左右差は再現できていない。うなりが調律ずれに聞こえないか、モノ合成で音が痩せないかも確認する。

### Pudding Piano AC の持続音

AB の試聴は好評。ただし比較後半の E6・C6 で持続音が弱い。AB の外側の弦の調律と左右の配分は維持。MIDI 85 を中心に 78〜92 で複弦の共通損失を減らし、中央弦の基音の減衰を緩める。外側の弦と打ち消し合っても音の芯が残るように、中央弦の基音を時定数 320 ms で徐々に駒に強く伝える。A6 以上は AB と同じ。ダンパー、ペダル、通常版は変更なし。

比較試験 の `--hold` が作る Piano-Hold.RPP は表の順に実録 mf → AB → AC を各 2 秒。両試作は Hammer 88、ベロシティ 90、打鍵 1.75 秒。REAPER 7.86、48 kHz の無音測定用コピーで、打鍵直後 100 ms に対する左右平均電力の変化を測定。単位 dB。最終試聴用のトラック音量は最初の 700 ms の実測 RMS から補正した。

| 鍵 | 600〜700 ms（実録 / AB / AC） | 1000〜1100 ms（実録 / AB / AC） |
| --- | --- | --- |
| C6 | −16.1 / −35.8 / −15.3 | −20.1 / −51.0 / −19.3 |
| E6 | −21.9 / −50.0 / −21.5 | −26.1 / −40.4 / −23.7 |
| D6 | −16.5 / −39.4 / −17.4 | −23.8 / −52.4 / −20.6 |
| A5 | −24.6 / −29.5 / −18.0 | −14.2 / −46.8 / −24.2 |
| G6 | −19.3 / −21.2 / −18.6 | −21.6 / −35.7 / −30.6 |

A5 の実録は 0.6 秒から 1 秒にかけて音量が戻る。AC ではこの動きを再現できていない。G6 も 1 秒後には実録より約 9 dB 弱い。強弱、和音、離鍵時の挙動は未確認。

## Pudding Piano AD の打撃音

AC の伸びは好評。打鍵時に AC はフェルトの「ポスッ」が前に出る。Steinway B の「コン」に感じる硬い芯を探る。実録 mf の 5 鍵で冒頭に共通する 440〜480 Hz 付近の響きを手掛かりにした。録音だけでは発生源は特定できない。

AD は AC の弦と響板を維持し、既存のフレームの 96・172 Hz を弱め、307 Hz の響きを 465 Hz に移して 50 ms に設定。接触の雑音は振幅を 1/4 にした。試聴用のみ。標準版は変更していない。

比較試験 の `--knock` で Piano-Knock.RPP を生成。C6、E6、D6、A5、G6 の順に実録 mf → AC → AD を各 2 秒。両試作は Hammer 88、ベロシティ 90。REAPER 7.86、48 kHz の無音測定用コピーで最初の 700 ms の RMS を測り、試聴用の音量を補正した。

発音後 25 ms の左右合計電力に占める割合（Hann 窓、40〜7960 Hz を基準、各欄は実録 / AC / AD、単位 dB、測定例）。

| 鍵 | 80〜280 Hz | 320〜680 Hz | 3600〜7960 Hz |
| --- | --- | --- | --- |
| C6 | −21.2 / −9.7 / −22.0 | −12.4 / −11.7 / −12.4 | −55.2 / −34.4 / −45.5 |
| E6 | −26.1 / −8.2 / −20.2 | −14.1 / −10.2 / −10.6 | −50.1 / −36.1 / −45.4 |
| D6 | −26.1 / −8.7 / −20.8 | −14.8 / −10.6 / −11.0 | −54.8 / −34.5 / −47.2 |
| A5 | −21.2 / −11.9 / −24.3 | −13.1 / −14.2 / −14.4 | −44.8 / −35.7 / −46.1 |
| G6 | −23.0 / −7.3 / −19.1 | −9.5 / −9.4 / −9.5 | −47.0 / −36.2 / −46.3 |

低域と高域の割合は全 5 鍵で実録に近づいた。E6・D6 は低域がまだ 5〜6 dB 強い。硬い芯の聞こえ方と 465 Hz の響きが目立ちすぎないかは試聴待ち。

## Pudding Piano AD の左右の広がり

AD の打撃音は概ね好評。イヤホンでは音が中央に集まる。Piano-Knock.RPP の無音測定用コピーで Steinway B mf と AD を比較（REAPER 7.86、48 kHz）。各欄は実録 / AD。左右相関は左右の波形の正規化内積。差と和の比は 10 log10(Σ(L−R)² / Σ(L+R)²) で、左右の音量差も反映する。

| 鍵 | 左右相関 0〜100 ms | 左右相関 200〜600 ms | 左右相関 600〜950 ms | 差と和の比 200〜600 ms（dB） |
| --- | --- | --- | --- | --- |
| C6 | −0.219 / 0.999 | 0.539 / 0.989 | 0.166 / 0.994 | −5.1 / −21.7 |
| E6 | 0.672 / 0.978 | 0.333 / 0.761 | 0.628 / 0.989 | −2.7 / −8.3 |
| D6 | −0.574 / 0.993 | −0.885 / 0.933 | −0.836 / 0.992 | 5.3 / −14.6 |
| A5 | −0.034 / 1.000 | −0.539 / 0.999 | 0.295 / 0.997 | 3.2 / −31.8 |
| G6 | 0.085 / 0.934 | −0.431 / 0.223 | −0.196 / 0.866 | 2.4 / −1.9 |

AD は外側 2 弦の基音の差だけを左右に振り分けている。打撃と響板、AC で強めた中央弦の持続音は中央に残る。A5 はほぼモノだが G6 は途中で広がる。全体の左右差を一律に増幅すると鍵ごとの差が大きい。次は既存の響板の振動ごとに左右への届き方を変える案を比較する。実録の負の相関を目標値にするとモノ合成で音が痩せるおそれがある。

## Pudding Piano AE の響板

比較試験 の `--width` は Piano-Width.RPP を作る。下表の順に各鍵 6 秒、Steinway B mf → AD → AE を 2 秒ずつ。試作は Hammer 88、ベロシティ 90。標準版と従来の比較音は維持。

AD の響板で既に計算している 920、1230、1680 Hz の振動の 2 成分を読み、550 Hz のローパス出力を引いて低域の広がりを抑える。これを外側の弦の差の 1/4 と合わせ、左右に逆符号で加える。駒への帰還とモノの信号経路は維持。最終段のピーク制限は左右共通。REAPER のトラック幅では合算前の響板の各振動を個別に扱えないため、試聴用 JSFX の出力で処理する。響板の複製や追加の FX は不要。

REAPER 7.86、48 kHz の無音測定用コピーでの一例。左右相関は AD → AE。右と左の音量差は AE の 200〜600 ms、正なら右が強い。

| 鍵 | 0〜100 ms | 200〜600 ms | 600〜950 ms | 右 − 左（dB） |
| --- | --- | --- | --- | --- |
| C6 | 0.999 → 0.696 | 0.989 → 0.697 | 0.994 → 0.682 | +1.0 |
| E6 | 0.978 → 0.665 | 0.761 → 0.712 | 0.989 → 0.566 | −2.8 |
| D6 | 0.993 → 0.485 | 0.933 → 0.474 | 0.992 → 0.415 | +1.5 |
| A5 | 1.000 → 0.228 | 0.999 → 0.204 | 0.997 → 0.203 | +3.2 |
| G6 | 0.934 → 0.635 | 0.146 → 0.662 | 0.850 → 0.518 | −2.2 |

最初の 700 ms のモノ合成 RMS は同じトラック音量で AD と AE の差が 0.1 dB 未満。試聴用にはステレオ RMS を揃えたため、補正後の差はステレオで最大 0.05 dB、モノで最大 2.22 dB（A5）。G6 は途中の急な広がりが減った。実録の A5 と G6 とは左右の強弱が逆。打撃の芯、定位、和音、離鍵、別の強弱は試聴待ち。

## Pudding Piano AF の広がりと倍音

AE の試聴では広がりも高い響きも控えめ。AF は響板由来の左右差を振幅で 1.58 倍にし、外側の弦の左右差は据え置く。MIDI 77 以上では弦の合計から 3 本の基音を引き、残りを既存の高音用の立ち上がりに沿って主響板と高音用響板に送る。ハンマーの雑音、調律、減衰の設定は維持。高音用響板だけに加えた初回案は基音に対する第 2・第 3 倍音の割合が下がったため見送った。

比較試験 の `--shimmer` で Piano-Shimmer.RPP を生成。表の順に各鍵 6 秒、Steinway B mf → AE → AF を各 2 秒。両試作は Hammer 88、ベロシティ 90。REAPER 7.86、48 kHz の無音測定用コピーで最初の 700 ms のステレオ RMS を合わせた。AE と AF の差は最大 0.09 dB。

左右相関と倍音は AE → AF。倍音は発音後 50〜250 ms の Hann 窓で平均律の基音とその 2・3 倍の周波数に投影し、後者 2 つの左右合計電力を基音比で表示。最終列は AF の最初の 700 ms を左右平均したときのステレオ RMS からの変化。

| 鍵 | 左右相関 0〜100 ms | 左右相関 200〜600 ms | 倍音（dB） | モノ（dB） |
| --- | --- | --- | --- | --- |
| C6 | 0.696 → 0.373 | 0.697 → 0.366 | −32.9 → −23.5 | −1.7 |
| E6 | 0.665 → 0.305 | 0.712 → 0.321 | −44.5 → −33.9 | −1.9 |
| D6 | 0.485 → 0.053 | 0.474 → 0.022 | −39.6 → −29.8 | −2.8 |
| A5 | 0.229 → −0.251 | 0.204 → −0.275 | −24.3 → −19.0 | −4.2 |
| G6 | 0.630 → 0.249 | 0.631 → 0.243 | −51.2 → −38.9 | −2.0 |

A5 は特にモノで弱くなる。聴感と他の音域、強弱、和音、離鍵は未確認。標準版は据え置き。

## Pudding Piano AG の機構音

AF の弦の響きは理想に近い。実録と比べてハンマーが中央に集まり、機構の動きと打音の重みが足りない。AG は響板の出力後、左右共通のピーク制限の前で直接音を加える。ハンマーと鍵盤の底打ちが励起する既存のフレーム（96、172、465 Hz）の振動を中央と左右差に分け、ダンパー機構の動きと擦れも直接拾う。ペダルと離鍵にもこの経路が効く。G6 は単鍵でダンパーが動かない。弦、駒への帰還、響板、打鍵の時刻は AF と同じ。標準版は据え置き。

比較試験 の `--action` で Piano-Action.RPP を生成。表の順に Steinway B mf → AF → AG を各 2 秒。試作は Hammer 88、ベロシティ 90。REAPER 7.86、48 kHz の無音測定で最初の 700 ms の RMS 差は同じ鍵で最大約 0.1 dB。

発音後 25 ms の Hann 窓、各欄は実録 / AF / AG、単位 dB。左右差の割合は 80〜680 Hz の差成分 (L−R)/2 の電力を同帯域の左右平均電力で割った値。低域の割合は 40〜7960 Hz 基準。実録の帯域には他の音も含まれ、機構だけを分離した測定ではない。

| 鍵 | 左右差の割合 | 80〜280 Hz の割合 |
| --- | --- | --- |
| C6 | −2.65 / −6.11 / −2.68 | −21.15 / −23.54 / −21.43 |
| E6 | −2.45 / −6.15 / −2.72 | −26.14 / −21.93 / −20.06 |
| D6 | −2.64 / −6.14 / −2.71 | −26.10 / −23.31 / −21.29 |
| A5 | −2.80 / −6.05 / −2.63 | −21.17 / −28.41 / −26.32 |
| G6 | −2.33 / −6.19 / −2.74 | −23.05 / −21.07 / −19.22 |

左右差は実録に近づいた。低域は E6・D6・G6 で実録より強く、A5 で弱い。全鍵で一律に重みを増すことが自然に聞こえるかは試聴待ち。

## Pudding Piano AH と AI の比較

AG は試聴で AF との違いが分かりにくかった。今回は強めの設定で機構音と響板の効果を順に聴く。比較試験 の `--contrast` で Piano-Contrast.RPP を生成。表の順に各鍵 8 秒。Steinway B mf → AF → AH → AI を 2 秒ずつ。試作は Hammer 88、ベロシティ 90。標準版は変更していない。

AH は AF にハンマーと鍵盤の底打ちを伝えるフレーム、ダンパーの擦れの直接音を強く加えた。AI は同じ直接音の設定で、響板の左右差の係数を 1.58 から 2.75、弦の倍音を送る係数を 6 から 23 に変更。試聴時のトラック音量は個別に補正するため、直接音の再生レベルも変わる。

REAPER 7.86、48 kHz の無音測定。最初の 700 ms のステレオ RMS は同一鍵の試作間で最大 0.08 dB 差。打鍵低域は冒頭 35 ms に 1 次ローパス（係数 0.072）を 3 段通した RMS の差で、機構音以外も含む。左右相関は 200〜600 ms。倍音は AF と同じ 50〜250 ms の第 2・第 3 倍音の基音比。モノは AI の最初の 700 ms を左右平均した場合の音量変化。

| 鍵 | 打鍵低域 AH − AF（dB） | 左右相関 AH → AI | 倍音 AI − AH（dB） | AI モノ（dB） |
| --- | --- | --- | --- | --- |
| C6 | +6.3 | 0.37 → −0.19 | +9.2 | −3.7 |
| E6 | +7.0 | 0.32 → −0.30 | +8.7 | −4.0 |
| D6 | +6.8 | 0.02 → −0.51 | +8.7 | −5.5 |
| A5 | +3.6 | −0.28 → −0.69 | +7.0 | −7.5 |
| G6 | +6.6 | 0.21 → −0.35 | +8.2 | −4.1 |

AI は全 5 鍵で左右相関が負になる。特に A5 はモノで音量が落ちるため、広げ幅の上限を探る試聴用とする。和音、ペダル、離鍵、他の強弱は未確認。

## Pudding Piano AJ と原音の立ち上がり

AH・AI の強調した「コン」は不採用。AI の響きは打音に隠れて判断できなかった。Steinway B の単音を聴き直し、打音と弦の重なりに注目した。E6 は低い音が引く間に弦が前に出る。E7 は短い打音のあとにも低い響きが重なる。

比較試験 の `--bloom` で Piano-Bloom.RPP を生成。表の順に各鍵 6 秒、実録 mf → AF → AJ を各 2 秒。AJ は AF の打撃機構で AI の広がりと倍音だけを比較する。直接音の追加はなし。試作の最初の 700 ms の RMS を無音測定してトラック音量を補正。標準版は変更なし。

REAPER 7.86、48 kHz。発音後 0〜20 ms に対する 40〜60 ms の左右合計電力の変化（dB）。20 ms Hann 窓。低域は 100〜700 Hz を 50 Hz 刻みで合計し、基音付近は平均律の周波数とその上下 50 Hz を合計した。低域には楽器と録音環境の響きも含まれ、ハンマー単体とは断定できない。

| 鍵 | 低域 実録 / AF / AJ | 基音付近 実録 / AF / AJ |
| --- | --- | --- |
| C6 | −11.6 / −24.3 / −25.9 | −2.2 / +0.7 / +0.7 |
| E6 | −10.7 / −24.0 / −25.8 | +1.8 / +1.9 / +1.9 |
| D6 | −11.7 / −24.1 / −25.7 | −1.4 / +1.6 / +1.6 |
| A5 | −10.4 / −23.6 / −24.3 | −2.5 / −1.2 / −1.2 |
| G6 | −9.8 / −24.1 / −25.9 | −7.0 / −0.7 / −0.6 |
| E7 | −9.4 / −24.0 / −25.7 | −12.4 / −10.4 / −10.6 |

E7 の最初の 20 ms の低域と基音付近の比は実録 −8.1 dB、AF −3.6 dB、AJ −3.3 dB。試作では低域が冒頭に集中している。次の打撃の検討では頭を強めず、低い響きが弦と重なりながら消える時間を比較する。AJ ではこの減衰は未調整。A5 のモノ合成時の低下も約 7.7 dB 残る。

## Pudding Piano E7 のうなり

AJ は A5・C6・D6・E6・G6 が好評。E7 はホンキートンクのように聞こえた。比較試験 の `--unison` は Piano-Unison.RPP に E7、C7、A6 の順で実録 mf → AJ → AK → AL → AM を各 2 秒ずつ並べる。Hammer 88、ベロシティ 90。ハンマー、中央弦、響板の左右配分は共通。

AK は外側の各弦のずれを 2400 / 基音周波数（Hz）セント以内に制限。外側 2 弦の周波数差は標準調律で E7 が 10.03 → 2.77 Hz、C7 が 5.66 → 2.77 Hz、A6 が 3.55 → 2.77 Hz。G6 は 2.55 Hz のまま。AL は弦のずれを維持し、倍音を響板へ送る係数を G6 の 23 から E7 の 6 まで鍵番号に沿って下げる。AM は両方。いずれも好評の 5 鍵では AJ の設定を維持。

REAPER 7.86、48 kHz の無音測定。700 ms のステレオ RMS を同一鍵内で 0.06 dB 以内に補正。発音後 40〜360 ms を 20 ms ごとに区切り、前後 40 ms の両方より音量が低い区間の最大落ち込みを測った。単位 dB、比較対象は前後のうち弱い方。0 は該当区間なし。

| 鍵 | 実録 | AJ | AK | AL | AM |
| --- | --- | --- | --- | --- | --- |
| E7 | 4.5 | 5.7 | 0 | 9.5 | 0 |
| C7 | 7.1 | 2.1 | 0 | 2.6 | 0 |
| A6 | 5.8 | 1.9 | 0 | 1.3 | 0 |

実録にも音量変動があり、落ち込みが少ないほど自然とは限らない。まず AK で速いうなりが消え、澄んだ響きが残るか聴く。E7 の 200〜600 ms は全試作で左が右より約 13〜15 dB 強く、実録は右が約 4 dB 強い。定位は別途検討する。標準版の変更なし。

## Pudding Piano AN と AO の側板反射

AK と AM の聴感差は小さく、C7 は AM がやや好評。弦とハンマーの音は改善したが、側板に囲まれた大きな空間が鳴る感じが足りない。AM を仮基準に、響板を通った音が数 ms 遅れて左右から戻るとどう聴こえるかを試す。

比較試験 の `--rim` で Piano-Rim.RPP を生成。表の順に各鍵 8 秒、Steinway B mf → AM → AN → AO を各 2 秒。AM の弦・打撃・響板の処理を固定し、リミッターの直前でモノ成分を Mousse の既存の反射処理に送り、左右に戻す。弦には戻さない。8 経路を約 3.4〜7.6 ms、減衰設定 0.21 秒、高域減衰 5700 Hz とし、戻りの倍率だけを AN で 0.60、AO で 1.15 にした。側板の形や材質を再現したものではない。

REAPER 7.86、48 kHz で無音測定。試作間の最初の 700 ms のステレオ RMS 差は各鍵 0.13 dB 以内。低域は AJ と同じ方法で 0〜20 ms に対する 40〜60 ms の 100〜700 Hz の電力変化を測定。左右差は 200〜600 ms、正なら右が強い。単位 dB。

| 鍵 | 低域 実録 / AM / AN / AO | 右 − 左 AM / AN / AO |
| --- | --- | --- |
| C7 | −9.4 / −25.6 / −18.4 / −15.6 | −12.5 / −8.1 / −5.1 |
| E7 | −9.4 / −25.8 / −18.3 / −15.5 | −12.7 / −4.9 / −1.4 |
| C6 | −11.6 / −25.9 / −18.6 / −15.8 | +1.3 / +2.2 / +2.7 |
| E6 | −10.7 / −25.8 / −18.4 / −15.5 | −3.0 / −2.9 / −0.7 |
| A5 | −10.4 / −24.3 / −18.8 / −16.0 | +2.0 / +3.7 / +5.4 |

低域は長く残るようになった。録音には部屋の反射も含まれるため、側板に包まれる感じは試聴で判断する。AO は A5 が右に寄り、C7 のモノ合成時の RMS は AM より約 1.1 dB 下がる。標準版は変更なし。

チェロも胴の共鳴はあるが、現状は左右同じ信号を出す。ピアノの試聴を踏まえ、胴を通った音が左右に届く時間差をチェロの寸法に合わせて別途検討する。

## Pudding Piano AP と AQ の高音弦

AO が一番好評だったが差は小さく、特に高音で楽器全体の広がりが足りない。F♯6 以上は既に離鍵で止まらない。一方、ペダル用の共鳴は C4〜B5 に限られ、ペダルを踏まずに周囲の高音弦が鳴る経路がない。

比較試験 の `--open` で Piano-Open.RPP を生成。C7、E7、C6、E6、A5 の順に各 8 秒。Steinway B mf → AO → AP → AQ を各 2 秒。試作はベロシティ 90、ペダルなし。AO の弦・打撃・響板・反射設定を固定。標準版の変更なし。

- AP は F♯6〜C8 の 19 音を既存の pf_body_mode で共鳴させる。弦の合計から各鍵自身の寄与を引いてその鍵の共鳴に送る。各鍵の振動の位相をずらした成分を左右に異なる比率で混ぜる。共鳴は楽器全体で共有し、発音枠を消費しない。
- AQ は AP に弦の両端の短い区間を想定した共鳴を加える。各鍵の 2.003 倍と 3.014 倍、減衰設定は 0.31 秒と 0.19 秒。比率は試聴用の仮定で、実機の寸法は未測定。両案とも共鳴は側板反射に送り、弦には戻さない。

REAPER 7.86、48 kHz の無音測定で最初の 700 ms のステレオ RMS を補正。鍵ごとの試作間の差は最大 0.15 dB。200〜600 ms の左右差は C7 で左が AO 4.82、AP 4.24、AQ 2.84 dB 強い。A5 は全案で右が約 5 dB 強い。定位の変化と包まれる感じは分けて聴く。E7 でうなりが戻らないかも確認する。

## Pudding Piano AR と AS の基音と倍音

Steinway B mf と AO・AP・AQ を再比較。C7 の余韻では、基音に対する第 2 倍音付近の電力が実録 −44 dB、AO −21 dB、AP −7 dB、AQ −4 dB。追加共鳴の前から差があり、共鳴でさらに広がった。A5 では AP と AQ の第 2 倍音付近が基音を上回る。

比較試験 の `--balance` で Piano-Balance.RPP を生成。表の順に各鍵 8 秒、実録 → AQ → AR → AS 各 2 秒。AR は AQ の追加共鳴の振幅を左右とも 5% に縮小。AS はそこから弦の倍音の強調を抑え、C6〜E6 付近は立ち上がりに続いて少し強調を戻す。C7 を中心に中央の弦の基音を長く残す。ハンマーと側板の設定は固定。標準版は変更なし。

REAPER 7.86、48 kHz で無音測定。700 ms ステレオ RMS の同一鍵内の差は最大 0.23 dB。2048 サンプルの Hann 窓、重複なし。平均律の基音の 0.94〜1.06 倍に対する 1.90〜2.13 倍の帯域の左右合計電力比（dB）。発音後約 213〜427 ms の 5 窓を合算。

| 鍵 | 実録 | AQ | AR | AS |
| --- | --- | --- | --- | --- |
| C7 | −44.3 | −3.4 | −19.9 | −45.8 |
| E7 | −40.4 | −6.5 | −21.9 | −39.8 |
| C6 | −17.9 | −0.5 | −13.9 | −25.2 |
| E6 | −27.2 | −2.0 | −22.9 | −32.5 |
| A5 | −23.8 | +0.9 | −12.1 | −24.5 |

AS は C7・E7・A5 で近いが、C6・E6 では AR の方が近い。基音の 2.13 倍から 12 kHz までの余韻や高音鍵での基音より低い響きは AS で弱く、音の厚みを失っていないか試聴する。今回の最低音は A5。

## Pudding Piano AS の強弱

AS は mf で好評。音源を変更せず 比較試験 の `--dynamics` で 2 つのプロジェクトを生成。表の鍵順に各 12 秒、pp → mf → ff の各組で Steinway B 実録 → AS を各 2 秒。AS のベロシティは比較用に 40、90、127 と仮定。録音時の打鍵速度は不明。

- Piano-Dynamics.RPP は音色用。全音で最初の 700 ms のステレオ RMS を −34 dBFS に合わせる。REAPER 7.86、48 kHz の無音測定で各ペアの差は最大 0.23 dB。
- Piano-Range.RPP は強弱用。鍵と音源ごとに ff を −34 dBFS に合わせ、同じ補正を pp・mf に適用。鍵間の音量差は評価しない。

補正前の 700 ms RMS の変化。単位 dB。録音の差はこの 15 テイクについての値で、楽器の限界を表すものではない。

| 鍵 | pp → mf 実録 / AS | mf → ff 実録 / AS | pp → ff 実録 / AS |
| --- | --- | --- | --- |
| C7 | 11.9 / 8.0 | 19.0 / 3.0 | 31.0 / 11.0 |
| E7 | 11.6 / 7.3 | 13.0 / 3.2 | 24.6 / 10.5 |
| C6 | 14.1 / 8.5 | 14.5 / 3.7 | 28.5 / 12.2 |
| E6 | 14.5 / 8.9 | 15.9 / 3.7 | 30.4 / 12.6 |
| A5 | 9.5 / 8.5 | 11.9 / 3.6 | 21.4 / 12.1 |

前節と同じ余韻の第 2 倍音付近の基音比（dB）。数値が大きいほど第 2 倍音付近が強い。

| 鍵 | pp 実録 / AS | mf 実録 / AS | ff 実録 / AS |
| --- | --- | --- | --- |
| C7 | −31.3 / −46.2 | −44.3 / −45.9 | −41.1 / −45.7 |
| E7 | −31.3 / −40.9 | −40.6 / −40.2 | −44.4 / −40.0 |
| C6 | −14.8 / −24.6 | −17.9 / −25.2 | −8.4 / −25.5 |
| E6 | −26.2 / −31.5 | −27.2 / −32.5 | −19.1 / −33.0 |
| A5 | −30.7 / −24.1 | −23.8 / −24.5 | −9.4 / −24.6 |

C7・E7 の pp は 213〜427 ms の広帯域 RMS が発音前 60〜10 ms より約 1 dB 高いだけで背景音の影響に注意。A5・C6・E6 は実録で mf から ff に第 2 倍音が前に出るが、AS はほぼ一定。C7・E7 は同じ傾向を示さない。音量と倍音の変化を分け、まず mf を基準に強打時の応答を検討する。

## Pudding Piano AT の強弱

AS は mf が好評だが、pp から ff の変化が乏しい。比較試験 の `--touch` で AT を生成。共有の発音管理には手を加えず、ピアノで打鍵時に音量と倍音の係数を決める。ベロシティ 90 の両係数は等倍。40 で −4.5 dB、127 で +11.53 dB を元の強弱に加える。強打用の余裕を取るため、試聴用の出力設定を −12 から −24 dB に下げた。

A5〜E6 を中心に、強打で基音より上の成分が強まる。打鍵直後から強調すると C6・E6 の立ち上がりが強すぎたため、既存の高域の立ち上がりに合わせて増やす。弱打では A5 付近の倍音を抑える。C7 以上にはこの倍音補正をかけない。

- Piano-Touch.RPP は各鍵で ff を合わせ、pp・mf の音量差を残す。Piano-Touch-Tone.RPP は全音の音量を合わせて音色を比較。どちらも前節と同じ 5 鍵、各 12 秒、pp・mf・ff それぞれ実録 → AT。ベロシティ 40・90・127 は比較用の仮定。
- REAPER 7.86、48 kHz で無音測定。音量差は最初の 700 ms のステレオ RMS、倍音は約 213〜427 ms の第 2 倍音付近の基音比。単位 dB。

| 鍵 | pp → ff 実録 / AS / AT | ff の第 2 倍音 実録 / AS / AT |
| --- | --- | --- |
| C7 | 31.0 / 11.0 / 26.9 | −41.1 / −45.7 / −45.2 |
| E7 | 24.6 / 10.5 / 26.5 | −44.4 / −40.0 / −39.8 |
| C6 | 28.5 / 12.2 / 28.3 | −8.4 / −25.5 / −10.1 |
| E6 | 30.4 / 12.6 / 28.4 | −19.1 / −33.0 / −17.4 |
| A5 | 21.4 / 12.1 / 28.1 | −9.4 / −24.6 / −8.8 |

短い間隔で強打の次に弱音を測ると前の音が残ったため、測定用コピーのみ各トラックの出力をその音の測定区間に限定した。ベロシティ 20・40・65・90・110・127 の順に全 5 鍵で RMS が増加。実録に対して A5 は強弱幅が約 7 dB 広く、C7 は約 4 dB 狭い。標準版は変更なし。

## Pudding Piano AT の全鍵比較

A5〜E6 は強弱を通じて好評、C7 以上はまだ物足りないとの評価。AT と標準版の音源は変更せず、A0〜C8 の 88 鍵を比較した。[測定表](Design/Piano-AT.csv) は 1 鍵 3 行。pp・mf・ff に仮のベロシティ 40・90・127 を割り当てた。録音時の打鍵速度は不明。

1. `python3 -B tests/piano_attack.py --survey` で AT-Measure.RPP を作る。REAPER で設定どおり全体をオフラインレンダーする。48 kHz、24 bit ステレオ。3 秒ごとに単音を発音し、1.875 秒で離鍵、2.25 秒で CC120 を送る。
2. `python3 -B tests/piano_survey.py /path/to/AT-Measure.wav` で 集計と試聴プロジェクト作成 を行う。ローカルの Steinway-B/index.csv と AIFF が必要。先頭 6 秒のピークの 20% を最初に超える位置を実録の発音位置とした。AIFF と AT の WAV は Git 管理外。
3. Piano-Overview.RPP は 13 鍵の抜粋（2 分 32 秒）、Piano-All88.RPP は全鍵（17 分 28 秒）。鍵と音源ごとに ff を −34 dBFS に揃え、強弱の差を残す。Piano-Tone88.RPP は全音の音量を揃える。いずれも同じ鍵で pp → mf → ff、各組は実録 → AT を各 2 秒。AT の試聴には測定時の出力を使う。

実録 260 件。A0 の pp と mf、B♭0 と G♭7 の mf は欠番のため AT のみ。B♭0 と B0 の ff、B0 と C1 の pp は発音位置から 2 秒の波形がそれぞれ同一。A0 の ff も強い部分音が 86.5、115.5、144.5、173.5 Hz 付近にあり、間隔は B♭0 に近い。該当 5 件には check source と表示し、元のラベルを維持して集計から除いた。

REAPER 7.86。強弱幅は冒頭 700 ms の RMS の pp から ff への変化、持続は発音後 0〜300 ms に対する 900〜1400 ms の RMS の変化。単位 dB、各欄は実録 / AT の中央値。比較可能な 84 鍵で強弱幅を集計。持続は各強さで有効な組を使用。

| 鍵域 | pp → ff | 持続 pp | 持続 mf | 持続 ff |
| --- | --- | --- | --- | --- |
| A0〜G♯2 | 21.6 / 25.2 | −8.8 / −5.6 | −8.4 / −6.7 | −8.9 / −10.4 |
| A2〜B3 | 21.3 / 25.9 | −11.2 / −14.1 | −13.3 / −14.9 | −13.6 / −17.3 |
| C4〜G♯5 | 24.3 / 27.3 | −17.3 / −28.2 | −19.6 / −29.5 | −19.8 / −31.3 |
| A5〜B6 | 30.4 / 28.1 | −9.2 / −18.8 | −21.5 / −20.6 | −25.8 / −22.2 |
| C7〜C8 | 21.8 / 26.6 | −7.3 / −34.7 | −20.6 / −32.8 | −30.2 / −35.5 |

AT は全鍵で pp、mf、ff の順に音量が上がった。低音は弱打で長め、強打で短めの傾向。C5 の mf は実録 −15.5、AT −32.1。C7 の mf は −18.6 / −20.5、C8 は −18.9 / −38.5 と、同じ高音でも差が異なる。高音の pp は録音の背景音が残るため、差をそのまま弦の減衰設定に反映しない。持続の数値だけで音色の近さは判断できない。

## Pudding Piano C6 の持続

全鍵試聴で C6 付近が約 90 点、その他が約 60 点、低音は約 40 点。まず C6 付近が好評だった理由を調べる。AT 本体の音は固定し、比較試験 だけで処理を外した。

`python3 -B tests/piano_attack.py --focus` で C6-Measure.RPP を作り、前節と同じ設定で全体をレンダー。`python3 -B tests/piano_survey.py /path/to/C6-Measure.wav` で [測定表](Design/Piano-C6.csv) と Piano-C6-Focus.RPP を作る。B5・C6・D6 各 3 強弱で、中央弦の取り出し・減衰時間・弦同士の共通の損失の 8 通り、追加倍音・立ち上がり・左右差をそれぞれ外した 3 通り、AT 再測定の計 108 件。前節の AT と今回の AT、再測定の差は各指標で 0.01 dB 以内。

C6 の mf。冒頭 300 ms の左右 RMS に対する 900〜1400 ms の変化。試聴版は上から各 2 秒、冒頭 700 ms の RMS を揃えた。C6 → B5 → D6 の順に各 30 秒、強さは mf → pp → ff。

| 試聴順 | 変更点 | 持続 (dB) |
| --- | --- | ---: |
| Steinway | 実録 | −18.22 |
| AT | 基準 | −17.31 |
| No pickup | 0.32 秒の時定数で中央弦の基音を徐々に足す処理を外す | −35.09 |
| No extension | 中央弦の基音の減衰時間を元に戻す | −26.85 |
| No rise | 打鍵後の弦の立ち上がりを強調する係数をゼロにする | −13.88 |

中央弦の基音を取り出す処理は、冒頭 80 ms を基準にすると 80〜160 ms で約 0.6 dB、480〜640 ms で約 10 dB の差を生む。後者で実録 −14.4、AT −14.5、No pickup −24.5 dB。取り出しと減衰時間延長を両方外すと上表の持続は −48.75 dB。C6 では MIDI 85 を中心とする補正が最大値の約 97% で、中央の基音の減衰時間は約 1.97 倍になる。外側の弦と打鍵直後の響きが引く間に、別の速さで減衰する中央弦の基音が残る。

一致しない部分もある。C6 mf の 160〜320 ms は冒頭 80 ms に対して実録 −13.6、AT −7.0 dB。持続だけで好評の理由を断定せず、まずこの区間の聴感を確認する。低音の音作りは保留。

## Pudding Piano C6 の打鍵直後

前節の No pickup・No extension・No rise は試聴でいずれも AT と区別しづらかった。中央弦の処理が持続を変えることは測れたが、C6 付近の評価を説明する根拠は得られなかった。AT は変更せず、全鍵比較の録音を再解析した。

mf（AT は Velocity 90）。発音から 0・20・40 ms の各位置で 2048 サンプルの Hann 窓を使い、左右と 3 区間の周波数別パワーを合算。90 Hz〜12 kHz のうち平均律の基音（A4 = 440 Hz）の ±6% に入る割合を示す。下側・上側はそれぞれこの範囲を外れた成分のパワーを基音付近に対して示した。打音や反響も含む。各欄は Steinway B / AT。

| 鍵 | 基音付近 (%) | 下側 (dB) | 上側 (dB) |
| --- | ---: | ---: | ---: |
| C5 | 98.4 / 71.3 | −26.4 / −14.0 | −18.4 / −4.4 |
| C6 | 95.7 / 94.8 | −13.9 / −13.2 | −23.4 / −21.9 |
| C7 | 50.9 / 94.5 | −0.2 / −12.4 | −28.4 / −36.1 |

鍵ごとの割合の差の絶対値の中央値は A4〜D♯5 で 25.0、A5〜E6 で 1.5、C7〜E7 で 30.7 ポイント。冒頭 80 ms の単一窓で範囲を ±4・6・8% に変えても、C5・C6・C7 の傾向は同じ。ただし C6 の pp は 80.5 / 92.7%、ff は 96.2 / 93.6%。mf でも 80・120・160・200 ms 開始の 4 窓では下側が −22.2 / −34.5 dB と離れる。

次の試聴では C6 の mf で冒頭約 80 ms の上側と下側を別々に変え、冒頭の音量とその後の余韻を揃える。差を聴き取れても AT の良さが損なわれなければ、この配分を他の鍵の調整根拠にしない。

## Pudding Piano C6 の試聴 AU〜AX

`python3 -B tests/piano_onset.py /path/to/AT-Measure.wav` で Piano-C6-Onset.RPP を生成。Steinway B → AT → AU → AV → AT → AW → AX の順で各 2 秒。C6 mf の同じ AT の録音を使い、実装は変更しない。

冒頭 80 ms だけを加工し、位相のずれと後続区間への影響を避けるため試験用に左右対称の FIR を使った。AU・AV は 1250 Hz より上を +14・−18 dB、AW・AX は 840 Hz より下を +12・−18 dB。冒頭 1 ms と末尾 20 ms で滑らかに切り替え、左右共通のゲインで冒頭の RMS を揃えた。

前節と同じ測定で、基音付近に対する上側は AT −21.9、AU −8.8、AV −29.6 dB、下側は AT −13.2、AW −1.5、AX −27.7 dB。反対側の比の変化は各 0.02 dB 未満。WAV の冒頭 RMS 差は 0.001 dB 未満、80 ms 以降は AT と全サンプル一致。

試聴では AU が最も悪く、アタックが大きすぎた。次に AW がこもりすぎた。AV と AX は大差なし。増やしすぎると評価が落ちることは分かったが、AT の配分が好評の理由とはまだ言えない。C5 の上側の過剰は AU と同じ方向。C7 の下側の不足に対しては、鍵も帯域も異なるため AW から増減の是非を決められない。

mf で冒頭 80 ms の RMS に対する最初の 10 ms の RMS を再測定。Steinway B / AT の順で C5 は −4.5 / +2.5 dB、C6 は +0.7 / +0.8 dB、C7 は +3.4 / +0.8 dB。実録と同じく AT も各音のピークの 20% を初めて超えた位置から測り直した。開始が順に 20・8・6 サンプル遅くなったが、上記の小数第 1 位までの値は変わらなかった。
