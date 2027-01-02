# Petit Fours の検査

リポジトリのルートで、REAPER を終了してから実行する。Python と Lua 5.4 は開発用で、製品の再生には不要。

```sh
python3 -B tests/all.py           # 全部。3 分ほど
python3 -B tests/all.py --quick   # REAPER を使わない分だけ。数秒
```

画面を見て合否を読む検査は置かない。人が見るのは画面の見た目、人が聴くのは音だけにする。

| 検査 | 確かめること |
| --- | --- |
| [lint.py](lint.py) | 全 JSFX を部品ごと読む。ない関数、引数の数、二重定義、設定されない変数、ほかの部品に上書きされる表、括弧の数、1 サンプルに 2 回読まれる MIDI、画面にない楽器のパラメーターなど |
| [play.py](play.py) | 全製品を 1 回の REAPER でまとめて鳴らす。楽器は全奏法・全機種で、鳴る、音程が合う、強く弾くと大きい、消える。すべての製品をつまみの両端に振り、暴走しない |
| [reopen.py](reopen.py) | 全製品のつまみを動かして保存し、開き直して値と保存データを比べる |
| [package.py](package.py) | 配布内容、リンク、プリセット、依存ファイル。[products.py](products.py)、[recipes.py](recipes.py)、[halfband.py](halfband.py)、lint もここから実行する |
| [inventory.py](inventory.py) | 各製品のホスト対応、保存、デモでの使用箇所の集計 |
| Lua（patch、rhythm、set_fx、pantry、clip_ など） | Actions の処理を、REAPER の代わりをする小さな模型で動かす |

製品を絞るには `python3 -B tests/play.py strings flute` のように名前を付ける。

## play.py の最後の行

main の製品も同じ譜面で鳴らし、音が変わったものだけを `Listen to:` に並べる。数字は 0.5 秒ごとの音量差の最大。乱数の列を固定しているので、音を変えていない変更は標本まで一致する。ここに並んだ製品を試聴する。**音の良し悪しは検査しない。**

## 検査を増やす前に

1. 間違えられない構造にできないか。計算を共有する、音程の基準を 1 か所で決める、など。
2. コードを読めば分かる間違いか。分かるなら lint に規則を足す。
3. すべての製品に当てはまることか。当てはまるなら play.py か reopen.py に足す。つまみと奏法は定義から読むので、製品ごとの一覧は増えない。
4. どれでもないなら、その楽器だけの検査は作らない。直したときに録音などと比べた数字は [実装履歴](../DEVELOPMENT-HISTORY.md) に残す。

足した検査は、直す前のコードで落ちることを確かめる。

## 確かめていないこと

- 画面のクリックやドラッグ、Undo の操作順、実時間の再生での処理落ち。
- 空の状態から組む Patisserie、Confiserie、Glacerie の中身。play.py が鳴らすのは初期状態だけ。
- 保存データのうち、初期値のままの部分の読み込み。初期値と同じ値に戻るので、読み損ねても区別できない。

## 試聴の一巡

新旧を伏せて聴き比べるときは [listen.py](listen.py) を使う。

```sh
python3 -B tests/listen.py make bonbon-piano --label "低音の倍音を 40 本に" \
  --notes 24,36,48 --velocities 40,90 --reference Examples/Media/Steinway-B
```

1. コミット済みと作業中の両方を書き出し、Blind.RPP と Scores.csv を作る。
2. Blind.RPP を聴く。試行ごとに Ref（実録）、A、B の順。鍵の順序と A・B の割り当ては毎回混ぜ、音量は揃えてある。
3. Scores.csv に 0〜100 点と感想を書く。迷った試行は A・B とも空欄でよい。
4. `python3 -B tests/listen.py log フォルダ` で正体と点差を表示し、Design/Listening.csv に足す。

つまみだけを比べるなら `--old-settings` と `--settings`、以前の版と比べるなら `--old コミット`。`--reference` には index.csv に MIDI、Dynamic（pp / mf / ff か強さの数値）、File を書いた実録のフォルダを渡す。
