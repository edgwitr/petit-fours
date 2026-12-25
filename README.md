# Petit Fours

Petit Fours は、REAPER で音色や制作の手順を自分で組み立てるための、小さな道具の集まりです。

たとえば、シンセにフィルターを一つ足す。気に入った組み合わせをラックにまとめて、一つのつまみで動かす。よく使う操作は短い Lua で一つのキーにまとめる。音を作るときも、制作の手順を決めるときも、必要な部品から始められます。

## まず音を出す

1. REAPER の **Options → Show REAPER resource path in explorer/finder** でリソースフォルダを開きます。
2. その中に `Effects/petit-fours` を作り、配布元の [Effects](Effects/README.md) の中身をすべてコピーします。JSFX の使用にビルドや Python は不要です。
3. FX ブラウザを更新して `Petit Fours` を検索します。表示例は `Petit Fours Compressor - Fudge` です。[製品名とファイルの対応表](Effects/Recipe.md) も参照してください。曲で試すなら [Examples](Examples/README.md) をフォルダごと手元に置き、[Biscuit.RPP](Examples/Biscuit.RPP) を開きます。

テーマとアクションは任意で追加できます。[導入手順](Guide.md#インストール)もご覧ください。

## Petit Fours の設計理念

使う人が短い設定で制作の手順そのものを定義できる環境を目指す。

**REAPERそのものを、Petit Foursの最大の共通モジュールとして扱う。** まず本体の機能や同梱の道具で試し、音作りや操作に足りないところだけを小さな部品で補う。

- **mini.nvim** からは、有力な拡張が解決した問題を選び、コードを借りずに[単独で動く小さな部品](Design/SmallActions.md)へ作り直す考え方を取り入れる。必要な部品だけを短い Lua で組み合わせる。
- **Kilohearts** からは、同じ部品を単体でもラックの中でも共通の操作感で使えるようにする発想を取り入れる。
- **モジュラー** のように、どの部品をどこにつなぎ、どの順に動かすかを使う人に委ねる。

[Waffle](Design/Waffle.md) は REAPER の右ドックに置くクリップランチャーです。MIDI と WAV を演奏し、結果をアレンジに戻せます。[Lua 設定](Actions/README.md#lua-で操作を組み合わせる) で必要な操作を組み合わせられます。

## 目的別の案内

- [デモ曲と操作例](Examples/README.md)から、聴きたい音や試したい使い方を探す
- [操作ガイド](Guide.md)で各製品の使い方や[プリセット一覧](Guide.md#factory-プリセット)を見る
- [部品と端子の対応表](Effects/Recipe.md)でラックに組み込める機能を調べる
- [テーマ](Themes/README.md)と[アクション](Actions/README.md)で制作画面や操作を変える
- [ロードマップ](ROADMAP.md)で次の作業を、[製品監査](Design/ProductAudit.md)で統廃合の判断と検証範囲を確認する
