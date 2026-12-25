# Recipe Lab ｜ REAPER 内での展開実験

Cream Puff、Chiffon Cake、Cream Puff → Chiffon Cake の固定ラックを同じ定義から作る。配布版の製品と独立した試作。REAPER 7.35、48 kHz で確認済み。

## 再現手順

リポジトリの Effects が REAPER の Effects/petit-fours として参照されている環境で実行する。

1. リポジトリ直下から `sh tests/native/lab.sh` を実行する。シェルはファイルの配置と拡張子の変更だけを行う。コード生成は JSFX のロード時に完結する。
2. 表示された RecipeLab.RPP を新規タブで開く。テスト信号はマスターに送らない。再生停止中でも FX 処理が有効なら判定が進む。
3. FX チェーンで A / Cream Puff、B / Chiffon Cake、C / Rack 0・1・2（Low・Band・High）を順に選ぶ。各画面が PASS になり、左右の誤差が 1e-9 未満であることを確認する。
4. 比較器の動作確認には Rack 2 の Gain を 42.5 から 0 に変える。C / Rack 2 が CHECK に変わり、C / Rack 1 は PASS のまま。誤差は累積するため再試験時はプロジェクトを保存せず開き直す。
5. 検証タブを閉じてから `sh tests/native/lab.sh --clean` で試験用 FX を取り除く。作業用 RPP は一時ディレクトリに残る。ソースを編集する場合は先に撤去する。

## 仕組み

各エントリーは製品名と host 番号を指定する。host.jsfx-inc が lab-recipe.jsfx-inc を宣言、初期化、ブロック処理、サンプル処理の順に展開する。各段階で同じ登録順からスライダー番号とメモリ位置を決める。host が 0 のときは両製品を選ぶ。例えば Cutoff は単体で slider1、ラックで slider2 になる。演算には配布版と同じ math と filter を使う。

検証トラックは 1/2ch で処理し、3/4ch に元信号、5/6ch に配布版の出力を保持する。各比較器は左右の最大絶対誤差を記録し、次の組のために元信号を復元する。無音の参照信号では合格しない。

Slots.RPP は配布版のラックで Chiffon Cake → Cream Puff → Chiffon Cake を試す。別タブで開き、状態の分離、移動、削除、枠の再利用が 10 of 10 になることを確認してから閉じる。
