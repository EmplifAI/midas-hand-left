from chk import *; import shutil,csv,collections
OUT=pathlib.Path('REPO')
lp=left_parts(); q=collections.Counter(r['name'] for r in inv)
rows=[]; pj={}
for p in json.load(open(A/'qa/print_mesh_inventory.json')):
    n=p['name'].split(' - ')[-1]; pj.setdefault(AL.get(n,n),p)
for n in PR:
    if n in SPECIAL:
        m=tri(lp[n]); m.merge_vertices(); f=OUT/f'cad/left_only_stl/LH_{n}.stl'; k='左専用'
    else: m=mesh(n); f=OUT/f'cad/shared_right_stl/{n}.stl'; k='右手と共通'
    m.export(f); t=trimesh.load(f); assert t.is_watertight and t.volume>0,n
    rows.append((n,q[n],k,'TPU 95A' if 'TPU' in n else 'PLA',str(f.relative_to(OUT))))
rows.sort(key=lambda r:(r[2]!='左専用',r[0]))
csv.writer(open(OUT/'docs/printed_parts.csv','w',encoding='utf-8-sig',newline='')).writerows([('部品','個数/手','区分','材料','ファイル')]+rows)
c=collections.Counter(); [c.update({r[2]:r[1]}) for r in rows]; print(c,collections.Counter(r[2] for r in rows))
# plates: official print orientation, mirrored
def ori(n):
    m=tri(lp[n]) ; B=np.array(pj[n]['build'])[:3,:3]; R=F[:3,:3]@B@F[:3,:3]; R=np.array([[1.,0,0],[0,0,-1],[0,1,0]]) if n=='Palm_Cover' else R; M=np.eye(4);M[:3,:3]=R; m.apply_transform(M); m.apply_translation(-m.bounds[0]); return m
def plate(ns,f,W=250):
    s=trimesh.Scene();x=y=h=0
    for n in ns:
        m=ori(n);e=m.extents
        if x+e[0]>W: x=0;y+=h+6;h=0
        m.apply_translation([x,y,0]);s.add_geometry(m,node_name='LH_'+n,geom_name='LH_'+n);x+=e[0]+6;h=max(h,e[1])
        base=m.triangles_center[:,2]<.05; dn=(m.face_normals[:,2]<-.75)&~base; print('  ',n,e.round(1),'bed area',round(m.area_faces[base].sum()),'steep overhang area',round(m.area_faces[dn].sum()))
    print(f,s.extents.round(1)); s.export(OUT/'cad'/f)
plate([n for n in SPECIAL if 'TPU' not in n],'LH_left_only_PLA_unsliced.3mf'); plate(['Palm_TPU_Palm'],'LH_left_only_TPU_unsliced.3mf')
m=mesh('Palm_Cover');M=np.eye(4);M[:3,:3]=np.array(pj['Palm_Cover']['build'])[:3,:3];m.apply_transform(M);m.apply_translation(-m.bounds[0]);print('R cover overhang',round(m.area_faces[(m.face_normals[:,2]<-.75)&~(m.triangles_center[:,2]<.05)].sum()))
# assembly GLB + renders
from ren import render
P=build('L');Q=build('R'); 
def col(n,k): return (.95,.55,.2) if k=='L' else ((.25,.27,.3) if n=='XM335_DUMMY' else (.2,.6,.35) if n in('CUI_PJ-102A-95_1','Communication_Board','Tactile_Board') else (.75,.75,.78) if n not in pm else (.45,.62,.82))
sc=trimesh.Scene(); L=[]
for i,n,k,s in P:
    t=tri(s.simplify(.02)); c=col(n,k); L.append((t,c)); g=trimesh.Trimesh(t.vertices/1000,t.faces,process=False); g.visual=trimesh.visual.TextureVisuals(material=trimesh.visual.material.PBRMaterial(baseColorFactor=[int(x*255) for x in c]+[255],roughnessFactor=.7,metallicFactor=.1)); sc.add_geometry(g,node_name=f'{i:03d}_{n}',geom_name=f'{i:03d}_{n}')
sc.export(OUT/'cad/Left_Hand_Assembly_A1.glb')
Rr=[(tri(s.simplify(.02)).apply_translation([175,0,0]),col(n,'R')) for i,n,k,s in Q]; Ls=[(t.copy().apply_translation([-175,0,0]),c) for t,c in L]
render([(Rr+Ls,(0,0,1),(0,1,0)),(Rr+Ls,(0,0,-1),(0,1,0))],str(OUT/'docs/left_right_compare.png'),(2400,700))
render([(L,(0.3,-.2,1),(0,1,0)),(L,(-.3,-.25,-1),(0,1,0)),(L,(-1,.2,.1),(0,1,0)),(L,(-.2,1,-.35),(0,0,1))],str(OUT/'docs/left_views.png'),(1800,1500))
