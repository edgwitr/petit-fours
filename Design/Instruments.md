# 生楽器の一覧

後から作った楽器で得た知見を、先に作った楽器へ戻すための一覧。古い順に、1 台ずつ録音と並べて聴き、見劣りするものだけ作り直す。

- **決まった日**は、音の作りが今の形に決まった日。負荷・画面・共通化だけの変更は数えない。
- 音の作りを変えて試聴に合格したら、その回に日付と状態を書き換え、古い順に並べ直す。聴き直してそのままでよいと決まった楽器は、日付を変えずに状態へ「録音と比較済み」と日付を書く。
- 評価は当時のもの。詳しい経緯は[実装履歴](../DEVELOPMENT-HISTORY.md)、2 周目の楽器の調整と手本は[別の表](Tuning.md)にある。

2027-01-01 更新。

| 順 | 楽器 | 決まった日 | 状態と見直すところ |
| --- | --- | --- | --- |
| 1 | Piano | 12-27 | 見直し中。VCSL の Steinway B と 42 鍵で比べると、MIDI 64 より上の打鍵音が 3〜10 dB 小さく（最高音は 17 dB まで）、68〜82 は 1 秒後に 2〜21 dB 余計に減る。低音の 2〜4 kHz は 12〜20 dB 少ない。作った時の手本は別のピアノ（Yamaha C5）なので、直すかは試聴で決める |
| 2 | Harpsichord | 12-27 | 文句なしの評価 |
| 3 | Guitar | 12-27 | Nylon と Steel の指弾き |
| 4 | Electric・Bass | 12-27 | 言うことなしの評価 |
| 5 | Hat・Cymbal | 12-28 | 気になる点が出たら |
| 6 | Harp・Flute・EPiano | 12-29 | 気になる点が出たら |
| 7 | Brass | 12-30 | 気になる点が出たら |
| 8 | Strings | 12-30 | 作り直して録音と比較済み。独奏と合奏は合格。合奏の高域は、また気になったら見直す。少人数では以前より負荷が高い |
| 9 | Mallet | 12-30 | 4 種とも作り直して録音と比較済み。合格。基準のばちは Hardness 50% |
| 10 | Drum（Kick・Snare・Tom・Timpani、手で叩く太鼓、Cajon） | 12-31 | 1 台に統合し、録音と比較済み。合格。Djembe だけは録音がなく、公表されている音域が目安 |
| 11 | Recorder・Ocarina・Shakuhachi・Pan Flute（Flute）、Conch・Didgeridoo（Brass） | 12-31 | 録音と比較済み（Conch を除く）。合格 |
| 12 | Reed（Clarinet、Oboe、English Horn、Bassoon、Alto・Tenor・Baritone Sax） | 01-01 | 1 台に統合し、録音と比較済み。「楽器としては完璧」。吹き方に人間味が足りないのは全楽器の課題として[ロードマップ](../ROADMAP.md#奏者の人間味)に置く |

## 音の出し方でまとめる案

Drum の統合で、違いを数値の表 1 枚にすれば、計算を増やさずに楽器を足せると分かった。ほかも「何が音を出しているか」で分ける。着手前に、つまみが共通の意味で通るかと、合格した音が保てるかを確かめる。

| まとまり | 今ある楽器 | 足せそうな楽器 |
| --- | --- | --- |
| 笛（息が縁に当たる） | Flute（Flute、Recorder、Ocarina、尺八、Pan Flute） | 篠笛、ケーナ。Piccolo は Flute の高い音域で足りる |
| リード（葦が開閉する。[調整の表](Reed.md)） | Reed（Clarinet、Oboe、English Horn、Bassoon、Saxophone 3 種） | 篳篥、Soprano Sax、Bass Clarinet |
| 唇（バジング） | Brass（Trumpet、Trombone、Tuba、Horn、法螺貝、Didgeridoo） | Alphorn |
| 弾く弦 | Guitar、Electric、Bass、Harp、Harpsichord | Ukulele、箏、三味線、Banjo |
| 叩く金属の板 | Hat、Cymbal | Gong、Splash、China |
| 叩く棒 | Mallet | Celesta、Kalimba、Tubular Bells |

弓で擦る Strings、叩く弦の Piano、ピックアップの EPiano は、今は 1 台ずつのまま。

2026-12-31、笛と唇に 6 種を足して試聴に合格。法螺貝だけは比べる録音がなく、試聴での指摘を頼りに作った。Pan Flute の高音も、手元の音源より耳の判断を優先した。
