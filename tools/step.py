# B-rep (STEP) versions of the 7 left-only parts, same booleans as left.py
import sys; from left import *; import cadquery as cq, time
OUT=pathlib.Path('REPO')
def br(n): 
    s=cq.Shape.importBrep(str(A/'qa/cache'/(n+'.brep'))); return s if s.isValid() else s.fix()
def bx(a,b): return cq.Solid.makeBox(*[b[i]-a[i] for i in range(3)],pnt=cq.Vector(*a))
def poly(m):
    fs=[cq.Face.makeFromWires(cq.Wire.makePolygon([cq.Vector(*p) for p in t],close=True)) for t in m.triangles]
    return cq.Solid.makeSolid(cq.Shell.makeShell(fs))
def loc(M):
    from OCP.gp import gp_Trsf; from OCP.TopLoc import TopLoc_Location
    t=gp_Trsf(); t.SetValues(*np.asarray(M)[:3].ravel().tolist()); return cq.Location(TopLoc_Location(t))
def do(n):
    r=br(n); m=r.mirror('YZ')
    if n in('Palm_Bottom','Palm_TPU_Palm'):
        Z=bx((-60,YF,-20),(60,60,60)); m=m.cut(Z).fuse(r.intersect(Z))
    if n=='Palm_Bottom':
        for i in BLIND:
            t=F@T(inv[i])@refl(0,0); m=m.fuse(cq.Solid.makeCylinder(1.4,3.5,cq.Vector(0,0,-1.85)).moved(loc(t)))
    if n=='Palm_Top':
        for a,b in TOP_PATCH: B=bx(a,b); m=m.cut(B).fuse(r.intersect(B))
    if n=='Palm_Cover':
        big=lambda a,b: bx((-60,-60,a),(60,60,b))
        up=r.intersect(big(ZC,60)); low=m.intersect(big(0,ZC)); G=bx(*GR)
        low=low.cut(G).fuse(r.intersect(G)).cut(bx(*CAV))
        ro=man(mesh(n)); mo=xf(ro,F); b2=lambda a,b: box((-60,-60,a),(60,60,b)); cb=box((14,-60,0),(60,-18,60))
        t=xf(man(mesh('Palm_Top')),F)
        for p,q_ in TOP_PATCH: Q=box(p,q_); t=(t-Q)+(man(mesh('Palm_Top'))^Q)
        t=t^b2(27,31.9)
        h=mf.Manifold.batch_hull([ro^cb^b2(ZC,ZC+1.2),mo^cb^b2(24,26)])-box((-26.04,-45.75,0),(30.04,15.25,60))
        h=h^b2(26,ZC+1.2)
        h=h-mf.Manifold.batch_boolean([t.translate([x,y,z]) for x in(-.4,.4) for y in(-.4,.4) for z in(-.4,.4)],mf.OpType.Add)
        h=h-mf.Manifold.batch_boolean([mf.Manifold.cylinder(5,2.4,2.4,48).translate([x,y,30]) for x,y in((13.63,-35.73),(35.36,-24.16),(33.94,-29.47),(22.8,-20.79),(21.38,-26.11))],mf.OpType.Add)
        h=h.simplify(.02); print('blister tris',h.num_tri(),'comps',[round(c.volume(),2) for c in h.decompose()],flush=True)
        bl=[poly(tri(c)) for c in h.decompose() if c.volume()>1]
        J=bx((-18.5,-56,36.4),(-6.5,-45.0,38.05)); low=low.cut(J.cut(r))
        print('low/up ok',low.isValid(),up.isValid(),[x.isValid() for x in bl],flush=True)
        m=low.fuse(bx(*SLAB)).fuse(up).fuse(*bl)
    try: m=m.clean()
    except Exception as e: print('clean',e)
    ss=[s for s in m.Solids()]; ref=left_parts()[n].volume()
    cq.exporters.export(cq.Workplane(obj=m),str(OUT/f'cad/left_only_step/LH_{n}.step')); m.exportBrep(str(W/f'L_{n}.brep'))
    print(n,'valid',m.isValid(),'solids',len(ss),'STEP vol',round(m.Volume(),1),'STL vol',round(ref,1),f'diff {100*(m.Volume()/ref-1):.3f}%',flush=True)
if __name__=='__main__': do(sys.argv[1])
