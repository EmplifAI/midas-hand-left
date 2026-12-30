# MIDAS Hand 左手 A1

[English](README.md)

![動画](media/preview.gif)

[動画（日本語）](media/midas_left_hand_ja.mp4) ／ [3D組み立て手順書](https://emplifai.github.io/midas-hand-left/guide/assembly_ja.html)（`guide/assembly_ja.html` を保存して開くこともできます）

2026-12-31。[MIDAS Hand](https://midas-hand.com)（RoMeLa, UCLA）の右手から作った、非公式の派生です。**CAD・シミュレーション上の確認まで。実物は未製作。**

## 組立済みの購入
EmplifAI では組立済みの MIDAS Hand を販売しています。左手・両手もお見積もりします（左手は受注製作）: [emplif.ai/service/midas-hand](https://emplif.ai/service/midas-hand)

## 入っている物
| 内容 | 場所 |
|---|---|
| 全体の STEP・GLB | `cad/Left_Hand_Assembly_A1.step.zip`、`cad/Left_Hand_Assembly_A1.glb` |
| 印刷用 3MF、部品ごとの STL・STEP、組立治具、TPU 指先 | `cad/` |
| 購入品と印刷部品の一覧 | `docs/bom.csv`、`docs/printed_parts.csv` |
| URDF、MuJoCo モデル、シミュレーション | `model/`（公式 `midas_hand_mujoco` と同じ配置） |
| モーターの符号・ホーミング、retargeter 設定 | `software/` |
| 3D 組み立て手順書（日本語・英語）と元データ | `guide/` |
| 動画（日本語・英語） | `media/` |

## シミュレーション
```bash
pip install mujoco numpy
python model/assets/simulate_whole_hand.py      # macOS は python の代わりに mjpython
```
公式の retargeter と teleop は、モデルの場所と手の種類を渡せば左手で動きます。
```bash
export MIDAS_HAND_MUJOCO_DIR=/path/to/midas-hand-left/model
python -m midas_hand_teleop.webcam_demo --hand-type Left --backend mujoco --mujoco-viewer
```
retargeter は合成した手の姿勢で、右手と同じ関節角になることを確認しました（標準の後処理あり）。ウェブカメラと実機は試していません。実機では `--hardware-config ~/.midas_hand/left_config.yaml` を必ず付けます。付けないと右手の校正が使われます。

## 考え方
- 指3本は右手のモジュールを反転せず、同じ位置にそのまま付ける。左手の人差し指=右手の薬指の位置、左手の薬指=右手の人差し指の位置。
- 親指の MCP〜指先も右手の部品。サーボの胴体と取付穴が z=-5.5mm の面で対称なので、裏返して付く。
- 購入品は型番・基板とも右手と同じ。M2x6 ねじだけ2本減る。

## 印刷部品(1手 27種52点)
- 右手と共通: 20種45点(`cad/shared_right_stl/`、公式3MFの形状そのまま)
- 左専用: 7種7点(`cad/left_only_stl/`)

| 左専用 | 反転以外の変更 |
|---|---|
| Palm_Bottom | 指側(y>4.2)は右手の形状。親指根元サーボ用の使えないねじ穴2つを塞いだ |
| Palm_Top | 指サーボ部の逃げ3か所は右手の形状 |
| Palm_Cover | 電源ハブの枠・フタ受け・触覚ケーブル溝は右手の形状。親指側の角を約4mm張り出し |
| Palm_TPU_Palm | 指側は右手の形状 |
| Thumb_CMC_Joint_Servo_Horn / Bearing_Holder / Fixture | 反転のみ |

一覧は `docs/printed_parts.csv`。`cad/print_3mf/` の `LH_*_unsliced.3mf` は配置だけで、スライス設定は入っていない。`Finger_Parts_official_unchanged.3mf` は公式のまま使い、3回印刷する。
Palm_Cover は手首側を下にする(公式の向きを反転すると接地がほぼ無い)。材料と充填は右手の公式設定に合わせる。

## 組み立てで右手と違う所
1. 親指根元(ID3)のサーボは、掌の壁に当たる面のねじ穴が2つしかない。壁側は M2x6 を2本、Palm_Top 側の4本と合わせて6本で止める(右手は8本)。
2. モーターIDは指の名前で振る: 親指0〜3、人差し指4〜6、中指7〜9、薬指10〜12。
3. 触覚基板は右手と同じ重ね方のまま、鏡の位置に置く。コネクターの並びは右手の鏡像にはならない。
4. 手首の角筒の穴も左右反転している。アーム側アダプターは左用が要る。

## 制御
`software/left_hand.py`: 符号とホーミング表。校正は `~/.midas_hand/left_config.yaml` に保存し、右手の `config.yaml` は上書きしない。
関節角は右手と同じ値で左右対称の姿勢になる。ID 2, 3, 6, 9, 12 はモーターの回転が逆(sign -1)。
macOS で一括書き込み（GroupSyncWrite）が通らない時は、モーター1個ずつの書き込みに分ける対策が要る。このファイルには入っていない。
`model/`: 左手の MuJoCo(MJCF)と URDF。

## CAD・シミュレーションでの確認結果
| 項目 | 右手 | 左手 |
|---|---|---|
| 静止時の部品どうしの重なり(ねじの噛み合い込み) | 478.7 mm³ | 474.5 mm³ |
| 親指240姿勢: 掌に5mm³超当たる姿勢(指先側 / MCP側) | 33 / 50 | 29 / 50 |
| 指の開閉の止まり位置 | 基準 | 一致(差0.3mm³以下) |
| 指先の位置(右手の完全な鏡像との差) | - | 指0.05mm、親指4.9mm |
| 親指と3本の指の対向 | 全て届く | 全て届く |

## 製作前・初回通電で確かめること
- **XM335 の側面ねじ穴が片面4・反対面2か**を実物で見る(公式組立CADの形状による。メーカー図面は未確認)。
- ケーブル: 親指 MCP サーボが裏返るので、X3P と触覚ケーブルの長さ・通り道は実物合わせ。CADにケーブルは無い。
- Palm_Cover を先に刷り、フタと電源ハブの収まりを見る。
- 初回は電流上限を下げ、1関節ずつ回転方向を確かめてからホーミングする。
- STEP のうち Palm_Cover だけは多面体(曲面を三角形で近似)。他6点は通常の曲面データ。
- 親指の根元の軸受け（Thumb_CMC_Joint_Bearing_Holder）は、まっすぐ入れるとモーターに約24mm³当たる。ねじを緩めて傾けて入れる想定で、実物では未確認。
- 掌の内側のねじ6本は、まっすぐのドライバーが壁に当たる。短い L 形の六角レンチを使う。

## ライセンス
元の MIDAS Hand を引き継ぎます。設計は CERN-OHL-P-2.0（`LICENSE`）、ソフトは MIT、文章と動画は CC BY 4.0。内訳は `LICENSES/README.md`、変更点は `NOTICE.md`。
