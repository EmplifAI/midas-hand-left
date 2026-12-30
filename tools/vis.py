# per body x colour visual meshes (body frame, m) for both hands; plus per-part placement for the CAD shot
from sweep import *; import mujoco,pickle
COL={'left':(.96,.50,.13),'shared':(.36,.58,.86),'servo':(.13,.14,.16),'pcb':(.10,.45,.26),'pad':(.90,.90,.92),'metal':(.70,.71,.74)}
def ck(n,k): return 'left' if k=='L' else 'servo' if n=='XM335_DUMMY' else 'pcb' if n in('CUI_PJ-102A-95_1','Communication_Board','Tactile_Board') else 'pad' if n in('PRT0001','20-15-1000_27_1_1_1') else 'shared' if n in pm else 'metal'
def job2(side):
    a=dict(assign()); 
    for i,r in enumerate(inv):
        if a[i]=='fast_thumb':
            c=(T(r)@np.r_[mesh(r['name']).bounds.mean(0),1])[:3]; a[i]='cmc_side' if np.linalg.norm(c-(MCP@[0,-13,-5.5,1])[:3])<np.linalg.norm(c-(DIP@[0,-13,-5.5,1])[:3]) else 'mcp'
        if a[i]=='skip':
            y=T(r)[1,3]; g=grp(r); print('skip',r['name'],T(r)[:3,3].round(1)) if side=='R' and g.endswith('1') else 0; a[i]=None
    OR=np.eye(4);OR[:3,3]=[2.5,-66.85,12.5];OL=np.eye(4);OL[:3,3]=[-2.5,-66.85,12.5];O_=OL if side=='L' else OR
    m=mujoco.MjModel.from_xml_path('REPO/model/midas_whole_hand_left.xml' if side=='L' else '../mj/assets/midas_description/midas_whole_hand.xml');d=mujoco.MjData(m);mujoco.mj_kinematics(m,d)
    fx={-1:None}; order={-30.6:'ring',0.0:'middle',30.6:'index'} if side=='L' else {-30.6:'index',0.0:'middle',30.6:'ring'}
    gx={grp(r):round(T(r)[0,3],1) for r in inv if r['name']=='XM335_DUMMY' and grp(r).startswith('F') and T(r)[1,3]<30}
    sfx={'1':'_mcp_abad_link','2':'_mcp_pitch_link','3':'_pip_link','4':'_dip_link','5':'_dip_linkage'}
    nm={'palm':'palm_base','cmc_base':'thumb_cmc_base','cmc_side':'thumb_cmc_side','mcp':'thumb_mcp','dip':'thumb_dip'}
    G={}
    for i,n,k,s in build(side):
        b=a[i]
        if b is None: continue
        b=nm.get(b) or order[gx[b[:-1]]]+sfx[b[-1]]
        G.setdefault((b,ck(n,k)),[]).append(tri(s.simplify(.015)))
    out=[]
    for (b,c),ms in G.items():
        X=np.eye(4);X[:3,:3]=d.body(b).xmat.reshape(3,3);X[:3,3]=d.body(b).xpos
        t=trimesh.util.concatenate(ms).apply_transform(np.linalg.inv(O_)).apply_scale(.001).apply_transform(np.linalg.inv(X))
        f=f'vis/{side}_{b}_{c}.stl'; t.export(f); out.append((b,c,f,len(t.faces)))
    return side,out
if __name__=='__main__':
    with ProcessPoolExecutor(2) as ex: R=dict(ex.map(job2,'RL'))
    pickle.dump(R,open('vis/vis.pkl','wb')); print({k:(len(v),sum(x[3] for x in v),max(x[3] for x in v)) for k,v in R.items()})
