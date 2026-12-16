# Patisserie の部品

- [x] **Flour / Noise**　Soft、White、Air を切り替え、ボイスごとに独立したフィルターでノイズを生成する。
- [x] **Cinnamon / Wavetable**　テーブルを共有し、位相をボイスと部品ごとに分ける。Pitch と Position を個別に変調できる。
- [x] **Sift / Filter**　音声とカットオフ変調を受け、鍵盤の各音を独立して処理する。
- [x] **Ratio / Math**　2 つの変調を符号付きで演算し、複数の変調先や別の Ratio に送る。
- [x] **Wafer / Step・Icing / Draw LFO**　単体版と Charlotte の共通エディタで 1〜16 ステップと 64 点を編集し、Note / Song を選択する。

Flour と Cinnamon の単体版は MIDI と ADSR を残し、Patisserie では共通の発音処理だけを使う。聴き比べは [GUI-CHECKS.md](GUI-CHECKS.md) にまとめた。
