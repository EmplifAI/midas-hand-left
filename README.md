# MIDAS Hand Left (A1)

[日本語](README_JA.md)

![Left hand in simulation](media/preview.gif)

A left-hand version of [MIDAS Hand](https://midas-hand.com), the open-source tactile robot hand from RoMeLa, UCLA. 45 of the 52 printed parts and all purchased part types are shared with the right hand.

**Status: checked in CAD and simulation only. No physical left hand has been built yet.** This is an unofficial derivative.

[Video](media/midas_left_hand_en.mp4) | [3D assembly guide](https://emplifai.github.io/midas-hand-left/guide/assembly_en.html) (or download `guide/assembly_en.html` and open it; it is one self-contained file)

## Assembled hands

EmplifAI sells assembled MIDAS Hands and also takes quote requests for left hands and right-left pairs. Left hands are built to order: [emplif.ai/en/service/midas-hand](https://emplif.ai/en/service/midas-hand)

## Contents

| What | Where |
|---|---|
| Full assembly, STEP and GLB | `cad/Left_Hand_Assembly_A1.step.zip`, `cad/Left_Hand_Assembly_A1.glb` |
| Print plates (3MF) | `cad/print_3mf/` |
| Individual parts, STL and STEP | `cad/left_only_*`, `cad/shared_right_*` |
| Assembly jig and optional TPU fingertips | `cad/jig_and_optional_tips_stl/` |
| Bill of materials, printed part list | `docs/bom.csv`, `docs/printed_parts.csv` |
| URDF, MuJoCo model, simulation script | `model/` (same layout as `midas_hand_mujoco`) |
| Motor signs and homing, retargeter config | `software/` |
| 3D assembly guides (English, Japanese) and source | `guide/` |
| Videos (English, Japanese) | `media/` |

The API, retargeter, teleop and communication board designs are used unchanged from [midas-hand-org](https://github.com/midas-hand-org).

## Printing

`LH_*_unsliced.3mf` contain part placement only, without slicer settings. Use the settings from the official right-hand plates. `Finger_Parts_official_unchanged.3mf` is the original plate: print it three times. Print `Palm_Cover` with the wrist side down.

Left-only parts: `Palm_Bottom`, `Palm_Top`, `Palm_Cover`, `Palm_TPU_Palm`, `Thumb_CMC_Joint_Servo_Horn`, `Thumb_CMC_Joint_Bearing_Holder`, `Thumb_CMC_Fixture`.

## Simulation

```bash
pip install mujoco numpy
python model/assets/simulate_whole_hand.py      # on macOS use mjpython instead of python
python model/assets/simulate_whole_hand.py --no-viewer --steps 1000
```

The official retargeter and teleop work with the left hand when given this model:

```bash
export MIDAS_HAND_MUJOCO_DIR=/path/to/midas-hand-left/model
python -m midas_hand_teleop.webcam_demo --hand-type Left --backend mujoco --mujoco-viewer
```

With its default landmark post-processing, the retargeter gave the same joint angles for mirrored synthetic hand poses on the left and right models. Webcam input has not been tested.

## Hardware

```bash
python software/left_hand.py --port /dev/ttyUSB0      # homing; needs midas_hand_api
```

- IDs follow the finger name: thumb 0-3, index 4-6, middle 7-9, ring 10-12.
- The same joint angles give mirror-image poses. Motor direction is reversed for IDs 2, 3, 6, 9 and 12.
- Calibration is saved to `~/.midas_hand/left_config.yaml`. For teleop, always pass `--hardware-config ~/.midas_hand/left_config.yaml`; otherwise the right-hand calibration is used.
- None of this has run on a real left hand. Lower the current limit and check one joint at a time first.

## Differences from the right hand

- The three finger modules and the thumb from MCP to tip are the right-hand modules, not mirrored. The left index finger sits where the right hand has its ring finger.
- The thumb base motor (ID3) is held by 6 screws instead of 8, because one side of the motor has only two usable holes.
- The wrist mount hole pattern is mirrored, so the arm adapter must be a left version. It is not included.
- The thumb tip is up to 4.9 mm away from an exact mirror of the right hand. The other fingertips are within 0.05 mm.

## Checks done

| Check | Right | Left |
|---|---|---|
| Part overlap at rest, including screw threads | 478.7 mm³ | 474.5 mm³ |
| Thumb poses out of 240 that hit the palm by more than 5 mm³ (tip side / MCP side) | 33 / 50 | 29 / 50 |
| Thumb reaches index, middle and ring fingertips | yes | yes |

The guide installs every part in the CAD exactly once. All 120 part moves and 191 screwdriver paths were checked for collisions.

## Check before building

- Side holes of a real XM335: the CAD shows four on one face and two on the other.
- Cable lengths and routes. Cables are not in the CAD.
- Fitting `Thumb_CMC_Joint_Bearing_Holder`: a straight path hits the motor by about 24 mm³. The guide says to loosen the screws and tilt it in; this has not been tried on real parts.
- Six screws inside the palm cannot be reached with a straight driver. Use a short L-shaped hex key.
- The `Palm_Cover` STEP is faceted. The other six left-only STEP files have true curved surfaces.

## License

Inherited from MIDAS Hand: hardware under CERN-OHL-P-2.0 (`LICENSE`), software under MIT, text and media under CC BY 4.0. See `LICENSES/README.md` and `NOTICE.md`.

Please cite the original project:

```bibtex
@misc{midas_hand_2026,
  title  = {MIDAS Hand: An Open-Source Tactile Dexterous Robotic Hand Platform},
  author = {Zhu, Alvin and Zhu, Mingzhang and Kim, Beom Jun and Wang, Quanyou and Ramos, Jose Victor S. H. and Hong, Dennis},
  year   = {2026},
  url    = {https://midas-hand.com}
}
```
