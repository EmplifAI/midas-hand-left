"""Left-hand configuration and homing for MIDAS Hand Left A1, on top of midas_hand_api (MIT).

Only the sign and homing tables are replaced. Equal joint angles give mirror-image poses of the right hand.
Calibration goes to ~/.midas_hand/left_config.yaml; the right-hand config.yaml is not touched.
Not tested on hardware. Lower the current limit and check one joint at a time first.

MIDAS 左手 A1 用の設定とホーミング。公式 midas_hand_api (MIT) をそのまま使い、表だけ差し替える。

右手の指モジュールを無反転で使うため、回転の向きは「指の位置」で決まる:
  左手の人差し指 = 右手の薬指の位置 / 左手の薬指 = 右手の人差し指の位置
関節角の意味は右手の鏡像 (同じ値 = 左右対称の姿勢) にそろえてある。

校正は ~/.midas_hand/left_config.yaml に保存し、右手の config.yaml には触れない。
実機では未検証。初回は電流上限を下げ、1 関節ずつ確かめること。
"""
from __future__ import annotations

import argparse
import pathlib

from midas_hand_api import HandConfig, MidasHand
from midas_hand_api import homing

LEFT_CONFIG_PATH = pathlib.Path.home() / ".midas_hand" / "left_config.yaml"

#             ID: 0  1   2   3  4  5   6  7  8   9 10 11  12
JOINT_SIGNS = (1, 1, -1, -1, 1, 1, -1, 1, 1, -1, 1, 1, -1)

# (motor_id, 名前, 止まり位置から零点までの生角度, 止まりへ向かう生の回転方向)
THUMB = [
    (0, "Thumb IP", 1.61221381, -1),
    (1, "Thumb MCP", 1.4450099, -1),
    (2, "Thumb CMC side", 0.88510692, -1),
    (3, "Thumb CMC roll", 0.0, +1),
]
INDEX = [(4, "Index PIP", -0.03, +1), (5, "Index MCP flex", -0.05, +1), (6, "Index MCP abduct", -0.81, +1)]
MIDDLE_PRE = [(7, "Middle PIP", -0.03, +1), (8, "Middle MCP flex", -0.05, +1)]
MIDDLE_ABD = [(9, "Middle MCP abduct", 0.8, -1)]
RING = [(10, "Ring PIP", -0.03, +1), (11, "Ring MCP flex", -0.05, +1), (12, "Ring MCP abduct", 0.81, -1)]


def patch_homing() -> None:
    """公式ホーミングの表を左手用にする。順番は右手と同じ位置順 (左手では薬指→中指→人差し指)。"""
    homing.THUMB_HOMING_TABLE = THUMB
    homing.INDEX_FINGER_HOMING_TABLE = RING
    homing.MIDDLE_FINGER_PRE_ABDUCT_HOMING_TABLE = MIDDLE_PRE
    homing.MIDDLE_FINGER_ABDUCT_HOMING_TABLE = MIDDLE_ABD
    homing.RING_FINGER_HOMING_TABLE = INDEX


def left_config(port: str | None = None) -> HandConfig:
    if LEFT_CONFIG_PATH.exists():
        cfg = HandConfig.load(LEFT_CONFIG_PATH)
        if tuple(cfg.joint_signs) != tuple(float(s) for s in JOINT_SIGNS):
            raise ValueError(f"{LEFT_CONFIG_PATH} の joint_signs が左手用ではありません")
    else:
        cfg = HandConfig(joint_signs=tuple(float(s) for s in JOINT_SIGNS))
    if port:
        import dataclasses
        cfg = dataclasses.replace(cfg, port=port)
    return cfg


def main() -> None:
    ap = argparse.ArgumentParser(description="MIDAS 左手 A1 のホーミング")
    ap.add_argument("--port", required=True, help="左手の U2D2 (例 /dev/cu.usbserial-XXXX)")
    ap.add_argument("--thumb-only", action="store_true")
    args = ap.parse_args()
    patch_homing()
    with MidasHand(left_config(args.port)) as hand:
        # save=False: 公式の保存先は右手と共通なので使わない
        cfg = (homing.home_thumb if args.thumb_only else homing.home_hand)(hand, save=False)
        LEFT_CONFIG_PATH.parent.mkdir(exist_ok=True)
        cfg.save(LEFT_CONFIG_PATH)
        print("保存:", LEFT_CONFIG_PATH)


if __name__ == "__main__":
    main()
