# all part meshes + instances in palm frame (mm); shapes as brep
import sys,json,numpy as np,cadquery as cq,trimesh,pathlib
from concurrent.futures import ProcessPoolExecutor
A=pathlib.Path('../a0/MIDAS_Left_Hand_A0')
src=(A/'tools/build_left.py').read_text().split("if __name__")[0]
g={'__file__':str((A/'tools/build_left.py').resolve()),'__name__':'x'}
exec(compile(src,'b','exec'),g)
(A/'qa/source_inventory.json').rename(A/'qa/source_inventory_a0.json') if not (A/'qa/cache').exists() else None
g['load_source_cache']()
inv=json.loads((A/'qa/source_inventory.json').read_text())
pathlib.Path('m').mkdir(exist_ok=True)
for n in sorted({r['name'] for r in inv}):
    s=cq.Shape.importBrep(str(A/'qa/cache'/(n+'.brep')))
    v,f=s.tessellate(0.03,0.15)
    m=trimesh.Trimesh([p.toTuple() for p in v],f); m.merge_vertices(digits_vertex=5); m.update_faces(m.nondegenerate_faces()); m.remove_unreferenced_vertices()
    m.export(f'm/{n}.ply'); print(n,s.isValid(),m.is_watertight,round(m.volume,2),round(s.Volume(),2),np.round(m.bounds,2).tolist())
