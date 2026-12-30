from chk import *; import cadquery as cq,csv,shutil,collections
O=pathlib.Path('REPO'); C=O/'cad'; pj=json.load(open(A/'qa/print_mesh_inventory.json')); lp=left_parts()
def st(n):
    s=cq.Shape.importBrep(str(A/'qa/cache'/(n+'.brep'))); f=C/'shared_right_step'/(n+'.step'); s.exportStep(str(f)); q=cq.importers.importStep(str(f)).val(); return n,q.isValid(),abs(q.Volume()/mesh(n).volume-1)
def main():
    for d in('shared_right_step','jig_and_optional_tips_stl','print_3mf'): (C/d).mkdir(exist_ok=True)
    with ProcessPoolExecutor(5) as ex: r=list(ex.map(st,[n for n in PR if n not in SPECIAL]))
    print('shared STEP',len(r),'valid',all(x[1] for x in r),'max volume diff',max(x[2] for x in r))
    for p in pj:
        n=p['name'].split(' - ')[-1]
        if 'Jig' in p['name'] or p['plate']=='TPU_Tip': shutil.copy(A/p['mesh_path'],C/'jig_and_optional_tips_stl'/(n+'.stl'))
    for f in('Finger_Parts','TPU_Tip'): shutil.copy(f'b3mf/{f}.3mf',C/'print_3mf'/f'{f}_official_unchanged.3mf')
    tot=collections.Counter()
    for pl in('Thumb_Parts','Palm_Parts_1','Palm_Parts_2','Palm_TPU'):
        s=trimesh.Scene();x=y=h=0
        for k,p in enumerate([p for p in pj if p['plate']==pl]):
            n=p['name'].split(' - ')[-1]; n=AL.get(n,n); R=np.array(p['build'])[:3,:3]
            if n in SPECIAL:
                m=tri(lp[n]); m.merge_vertices(); R=np.array([[1.,0,0],[0,0,-1],[0,1,0]]) if n=='Palm_Cover' else F[:3,:3]@R@F[:3,:3]
            else: m=trimesh.load(A/p['mesh_path'])
            M=np.eye(4);M[:3,:3]=R;m.apply_transform(M);m.apply_translation(-m.bounds[0]); e=m.extents
            if x+e[0]>240: x=0;y+=h+6;h=0
            m.apply_translation([x,y,0]);nm=('LH_' if n in SPECIAL else '')+n;s.add_geometry(m,node_name=f'{nm}_{k}',geom_name=f'{nm}_{k}');x+=e[0]+6;h=max(h,e[1]);tot[n]+=1
        f=C/'print_3mf'/f'LH_{pl}_unsliced.3mf'; s.export(f); g=trimesh.load(f); print(f.name,len(g.geometry),g.extents.round(0),all(t.is_watertight for t in g.geometry.values()))
    fin=collections.Counter(AL.get(p['name'].split(' - ')[-1],p['name'].split(' - ')[-1]) for p in pj if p['plate']=='Finger_Parts')
    for k,v in fin.items(): tot[k]+=3*v
    need=collections.Counter(r['name'] for r in inv if r['name'] in PR); print('plates cover all 52:',all(tot[n]==need[n] for n in need),{n:(tot[n],need[n]) for n in need if tot[n]!=need[n]})
    shutil.make_archive(str(C/'Left_Hand_Assembly_A1.step'),'zip',C,'Left_Hand_Assembly_A1.step')
if __name__=='__main__': main()
