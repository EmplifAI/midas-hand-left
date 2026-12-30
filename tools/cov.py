from step import *
m=left_parts()['Palm_Cover'].simplify(.03); print('tris',m.num_tri(),flush=True)
s=poly(tri(m)); print('valid',s.isValid(),s.Volume(),left_parts()['Palm_Cover'].volume()); 
cq.exporters.export(cq.Workplane(obj=s),str(OUT/'cad/left_only_step/LH_Palm_Cover_faceted.step')); s.exportBrep(str(W/'L_Palm_Cover.brep'))
