# Generation scripts / 生成スクリプト

These are the scripts that produced the CAD, model, checks, video and guide data, kept as a record of how each result was made. They are not a turnkey build: `REPO` stands for this repository and `WORK` for a work folder holding the official right-hand STEP and 3MF files extracted to meshes. Packages: numpy, scipy, trimesh, manifold3d, cadquery, mujoco, vtk.

CAD・モデル・検査・動画・手順書データを作ったスクリプトの記録です。そのままでは動きません。`REPO` はこのリポジトリ、`WORK` は公式の右手 STEP・3MF を展開した作業場所です。

The guide alone can be rebuilt from this repository: see `guide/src/build.py`.
