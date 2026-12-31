# 2 周目の楽器の調整と手本

録音と比べて作り直した楽器について、どの調整をどの段に入れたかと、何を手本にしたかを書く。リードは[別の表](Reed.md)。経緯は[実装履歴](../DEVELOPMENT-HISTORY.md)にある。

調整や手本を変えたら、同じ回にこの表も直す。新しい調整は、入れる前に段を決める。

- 録音は測定と試聴の比較だけに使い、同梱しない。
- **手本の確かさ**: A は、その楽器の録音を高さごとに持っている。B は、録音が一部しかない。C は、録音を移調・加工した MIDI 音源か、録音なし。

## 手本

| 製品 | 楽器 | 手本 | 確かさ |
| --- | --- | --- | --- |
| Strings | Violin | VSCO 2 CE の独奏 | A |
| | Viola、Cello | VSCO 2 CE の合奏。独奏の録音はない | B |
| | Contrabass | VSCO 2 CE の独奏。伸ばした弓の音はなく、トレモロとピチカートだけ | B |
| Mallet | Xylophone、Marimba、Vibraphone、Glockenspiel | VCSL。木の減り方だけは耳を優先して速くした | A |
| Drum | Kick、Snare | Virtuosity Drums、MuldjordKit、Big Rusty Drums | A |
| | Tom | VCSL の高低 2 台 | A |
| | Timpani | VCSL。比べたのは統合より前だけ | B |
| | Conga、Bongos、Darbuka、Frame Drum、Cajon | VCSL | A |
| | Djembe | 録音なし。公表されている音域と試聴 | C |
| Flute | Flute | VSCO 2 CE の 1 人、SSO の 2 人 | A |
| | Recorder、Ocarina | VCSL | A |
| | Shakuhachi | FluidR3、Musyng Kite、FatBoy の中央値 | **C** |
| | Pan Flute | 同上。高音は Musyng Kite と FatBoy だけを使い、最後は耳を優先 | **C** |
| Brass | Trumpet、Trombone、Horn、Tuba | VSCO 2 CE の 1 人、SSO の合奏。伸ばした音は f まで。ff は短い音の録音 | A（ff は B） |
| | Didgeridoo | VCSL、口の共鳴の論文 | A |
| | Conch | 録音なし。試聴での指摘 | C |

入手先と利用条件:

| 名前 | 利用条件 |
| --- | --- |
| [VCSL](https://github.com/sgossner/VCSL)、[VSCO 2 CE](https://github.com/sgossner/VSCO-2-CE) | CC0 |
| [Virtuosity Drums](https://github.com/sfzinstruments/virtuosity_drums)、[Big Rusty Drums](https://github.com/sfzinstruments/karoryfer.big-rusty-drums) | CC0 |
| [MuldjordKit](https://github.com/sfzinstruments/drumgizmo.muldjordkit) | CC BY 4.0 |
| [SSO](https://github.com/peastman/sso)（Sonatina Symphonic Orchestra） | 使った写しに記載がない。要確認 |
| FluidR3 | CC BY 3.0 |
| Musyng Kite、FatBoy | CC BY-SA 3.0 |

## 調整の段

### Strings

| 調整 | 段 |
| --- | --- |
| 角が 1 周期に 1 回まわる弦の動き、弓の雑音、指の滑り、離した後の減り方 | 全楽器共通 |
| 胴の 460 個の共鳴の並べ方と散らし方、音量のばらつき | 全楽器共通 |
| 胴の高さ（余韻、指の丸さ、強い打鍵の硬さもここから決まる） | 楽器の大きさ。1 つの値 |
| 最低弦、弦の間隔 | 楽器 |
| 胴の曲線（半オクターブごとに 18 点） | 楽器 |
| 胴を叩く音の高さ | 楽器 |

### Mallet

| 調整 | 段 |
| --- | --- |
| ばちの重さと硬さの式、棒の重さ、共鳴管、部屋、枠 | 全楽器共通 |
| 減り方 | 素材（木、金属） |
| 高い倍音が縮み始める高さ | 木の 2 種だけ。楽器ごと |
| 倍音の比、接触時間、音量、ねじれの強さ | 楽器 |

### Drum

| 調整 | 段 |
| --- | --- |
| ばちと膜の接触、膜の振動の形、部屋 | 全楽器共通 |
| 叩き方（低い音、開いた音、鋭い音、止めた音） | 手で叩く太鼓で 1 組 |
| 線 | Snare と Cajon だけ |
| 釜の空気 | Timpani だけ |
| 板の振動の表 | Cajon だけ |
| 膜・空気の高さと長さ、ばちの速さと接触、雑音、胴の 6 帯域 | 楽器 |

### Flute

| 調整 | 段 |
| --- | --- |
| 息の流れと管の往復、奏者の揺れ、部屋 | 全楽器共通 |
| 短い管ほど速い息、3 倍音への移りやすさ | 値を持つのは Pan Flute だけ |
| 流れの鋭さと寄り、息の雑音の量と高さ、舌の音、管の響き | 楽器 |
| 胴の曲線（1 オクターブごとに 9 点） | 楽器 |

### Brass

| 調整 | 段 |
| --- | --- |
| 唇が作る明るい波、息が弱いほど上の倍音から閉じる仕組み、尖りを抑える飽和 | 全楽器共通 |
| ベルの広さ（輝く高さを決める） | 楽器の大きさ。1 つの値 |
| ベルの中の手、後ろの壁からの輝き | Horn（手の値は Conch も使う） |
| 口の中の響き | Didgeridoo だけ |
| 唇の緩み、音程の引きずり、唇のばらつき | Conch（唇のばらつきは Didgeridoo も少し使う） |
| 唇の速さ、閉じ始める高さ、輝きの量、胴の曲線（9 点） | 楽器 |

## サックスと同じ失敗がないかの点検（2026-12-31）

1. **よその族の処理を当てていないか** — 見つからない。族だけの処理は、上の表のとおり使う楽器にだけ値がある。
2. **胴の曲線が指定どおりに出ているか** — Flute と Brass で、指定と 5〜14 dB ずれる所がある。大きいのは Trombone の 2 kHz（+13 dB）と、演奏できる音より低い所。サックスと同じく、裾の広い共鳴の足し算では急な傾きを作れない。
3. **出てきた音が録音と合っているか** — 同じ高さの録音と、半オクターブごとに比べた。Flute、Recorder、Ocarina、Violin、Viola、Cello は、音のある帯域で多くが 6 dB 以内。大きいのは Cello の 85 Hz（11 dB 少ない）と Ocarina の 960 Hz（8 dB 多い）。Trombone、Horn、Tuba は強く弾くと録音より明るいが、録音が f までのためで、弱めに弾けば並ぶ。2 のずれは、ほぼ音を測りながら吸収されている。
4. **手本が加工された音源ではないか** — Shakuhachi と Pan Flute がそうだった。直す前の Alto、Baritone Sax と同じ弱さがある。

試聴では合格しているが、次に見直すときの候補:

- **Brass の 4 種**: 伸ばした音の倍音の揺れが録音の 1/2 以下、小さい所では 1/7、2 kHz より上の雑音が 20〜30 dB 少ない。録音より整いすぎている。
- **Horn**: 低い音の 170 Hz より下が録音より 10 dB 以上多い。
- **Shakuhachi、Pan Flute**: 高さごとに録られた録音が手に入ったら合わせ直す。
- **Timpani**: 統合した今の形で、録音と比べ直す。
- 点検していないもの: Contrabass の弓、Didgeridoo、Mallet、Drum。どれも当時の比較の記録だけがある。
