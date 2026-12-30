import json,numpy as np,trimesh,manifold3d as mf,pathlib
A=pathlib.Path('WORK/a0/MIDAS_Left_Hand_A0'); W=pathlib.Path('WORK/w')
AL={'Thumb_CMC_Joint_Horn':'Thumb_CMC_Joint_Servo_Horn','Thumb_CMC_Joint_Bearing':'Thumb_CMC_Joint_Bearing_Holder','Hand_Case_Horn':'Servo_Horn','Hand_Case_Bearing':'Servo_Bearing_Holder'}
inv=json.load(open(A/'qa/source_inventory.json'))
pm={}
for p in json.load(open(A/'qa/print_mesh_inventory.json')):
    n=p['name'].split(' - ')[-1]; n=AL.get(n,n); pm.setdefault(n,p['mesh_path'])
names=sorted({r['name'] for r in inv}); PR=[n for n in names if n in pm]
def mesh(n): return trimesh.load(A/pm[n] if n in pm else W/'m'/f'{n}.ply',force='mesh',process=True)
def man(m):
    x=mf.Manifold(mf.Mesh(np.asarray(m.vertices,np.float32),np.asarray(m.faces,np.uint32)))
    if x.status()!=mf.Error.NoError: raise ValueError(x.status())
    return x
def tri(x):
    q=x.to_mesh(); return trimesh.Trimesh(q.vert_properties[:,:3],q.tri_verts,process=False)
N=np.eye(4);N[:3]=next(r for r in inv if r['name']=='Palm_Bottom')['matrix'];N=np.linalg.inv(N)
def T(r): t=np.eye(4);t[:3]=r['matrix'];return N@t
F=np.diag([-1.,1,1,1])
def xf(x,M): return x.transform(np.asarray(M)[:3])
