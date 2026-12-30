# Notice

Original design: MIDAS Hand by Alvin Zhu, Mingzhang Zhu, Beom Jun Kim, Quanyou Wang, Jose Victor S. H. Ramos and Dennis Hong (RoMeLa, UCLA), https://midas-hand.com. Hardware is licensed under CERN-OHL-P-2.0, software under MIT, and website text under CC BY 4.0.

This repository is an unofficial left-hand derivative. It is not released or endorsed by the original authors. No warranty.

Changes made on 2026-12-31 (revision A1):

- 7 printed parts mirrored, 4 of them also locally edited. The other 20 part types are the original right-hand geometry.
- Assembly, URDF and MJCF rebuilt for the left hand. `model/assets/simulate_whole_hand.py` changes only the docstring.
- Motor sign and homing tables, and the retargeter config path, set for the left hand.
- Assembly procedure rewritten for the left hand, based on https://midas-hand.com/assembly.html.
- `cad/shared_right_stl`, `cad/shared_right_step`, `cad/jig_and_optional_tips_stl` and the `*_official_unchanged.3mf` files are original right-hand geometry, included so that this package is complete.
