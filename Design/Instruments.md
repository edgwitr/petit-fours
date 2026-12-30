# 生楽器の一覧

後から作った楽器で得た知見を、先に作った楽器へ戻すための一覧。古い順に、1 台ずつ録音と並べて聴き、見劣りするものだけ作り直す。

- **決まった日**は、音の作りが今の形に決まった日。負荷・画面・共通化だけの変更は数えない。
- 音の作りを変えて試聴に合格したら、その回に日付と状態を書き換え、古い順に並べ直す。聴き直してそのままでよいと決まった楽器は、日付を変えずに状態へ「録音と比較済み」と日付を書く。
- 評価は当時のもの。詳しい経緯は[実装履歴](../DEVELOPMENT-HISTORY.md)にある。

2026-12-31 更新。

| 順 | 楽器 | 決まった日 | 状態と見直すところ |
| --- | --- | --- | --- |
| 1 | Drum（Kick・Snare・Tom・Timpani、手で叩く太鼓、Cajon） | 12-31 | 録音と比較済み（Djembe は録音なし、公表されている音域が目安）。Cajon だけ試聴待ち |
| 2 | Piano | 12-27 | 最高音の強打は、録音より打鍵音が小さい |
| 3 | Harpsichord | 12-27 | 文句なしの評価 |
| 4 | Guitar | 12-27 | Nylon と Steel の指弾き |
| 5 | Electric・Bass | 12-27 | 言うことなしの評価 |
| 6 | Hat・Cymbal | 12-28 | 気になる点が出たら |
| 7 | Saxophone | 12-28 | Tenor と Baritone の合奏の胴は 12-29 |
| 8 | Harp・Oboe・Flute・EPiano | 12-29 | 気になる点が出たら |
| 9 | Clarinet・Brass | 12-30 | 気になる点が出たら |
| 10 | Strings | 12-30 | 作り直して録音と比較済み。独奏と合奏は合格。合奏の高域は、また気になったら見直す。少人数では以前より負荷が高い |
| 11 | Mallet | 12-30 | 4 種とも作り直して録音と比較済み。合格。基準のばちは Hardness 50% |

## 音の出し方でまとめる案

Drum の統合で、違いを数値の表 1 枚にすれば、計算を増やさずに楽器を足せると分かった。ほかも「何が音を出しているか」で分ける。着手前に、つまみが共通の意味で通るかと、合格した音が保てるかを確かめる。

| まとまり | 今ある楽器 | 足せそうな楽器 |
| --- | --- | --- |
| 笛（息が縁に当たる） | Flute | Piccolo、Recorder、尺八、Pan Flute、Ocarina |
| リード（葦が開閉する） | Clarinet、Oboe、Saxophone | Bassoon、English Horn、篳篥 |
| 唇（バジング） | Brass（Trumpet、Trombone、Tuba、Horn） | 法螺貝、Alphorn、Didgeridoo |
| 弾く弦 | Guitar、Electric、Bass、Harp、Harpsichord | Ukulele、箏、三味線、Banjo |
| 叩く金属の板 | Hat、Cymbal | Gong、Splash、China |
| 叩く棒 | Mallet | Celesta、Kalimba、Tubular Bells |

弓で擦る Strings、叩く弦の Piano、ピックアップの EPiano は、今は 1 台ずつのまま。
