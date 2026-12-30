import mujoco,numpy as np
from scipy.optimize import minimize
np.set_printoptions(precision=2,suppress=True)
from pathlib import Path
R=mujoco.MjModel.from_xml_path('../mj/assets/midas_description/midas_whole_hand.xml');L=mujoco.MjModel.from_xml_path('REPO/model/midas_whole_hand_left.xml')
dr,dl=mujoco.MjData(R),mujoco.MjData(L); S=np.array([-1,1,1])
print('mass R/L',R.body_mass.sum(),L.body_mass.sum(),'nq',R.nq,L.nq)
jn=[mujoco.mj_id2name(R,3,i) for i in range(R.njnt)]; assert jn==[mujoco.mj_id2name(L,3,i) for i in range(L.njnt)] or print('joint order differs')
def setq(m,d,q): 
    for n,v in q.items(): d.qpos[m.joint(n).qposadr[0]]=v
    mujoco.mj_kinematics(m,d)
rng=np.random.default_rng(0);dev={}
for k in range(300):
    q={n:rng.uniform(*R.joint(n).range) if 'dip' not in n or 'thumb' in n else 0 for n in jn}
    setq(R,dr,q);setq(L,dl,q)
    for j in jn:
        a=np.abs(dl.xaxis[L.joint(j).id]+S*dr.xaxis[R.joint(j).id]).max(); dev.setdefault(j,[]).append(a)
    for b in('index_fingertip_contact','middle_fingertip_contact','ring_fingertip_contact','thumb_dip_contact'):
        dev.setdefault(b,[]).append(np.linalg.norm(dl.geom(b).xpos-S*dr.geom(b).xpos)*1000)
print('max axis mirror error',max(max(v) for k,v in dev.items() if 'joint' in k)); print({k:(round(min(v),2),round(max(v),2)) for k,v in dev.items() if 'contact' in k},'mm tip offset from exact mirror')
# opposition: thumb tip to each finger tip, gap between capsule geoms, dip coupled through API lookup
import sys;sys.path.insert(0,'../api')
lk=np.genfromtxt('../api/midas_hand_api/assets/pip_dip_linkage_lookup.csv',delimiter=',',names=True); print(lk.dtype.names)
qp,qd=lk['q_pip'],lk['q_dip']
o=np.argsort(qp);qp,qd=qp[o],qd[o]; print('lookup',qp[[0,-1]],qd[[0,-1]])
def opp(m,d,f):
    act=['thumb_cmc_roll_joint','thumb_cmc_side_joint','thumb_mcp_joint','thumb_dip_joint',f+'_mcp_abad_joint',f+'_mcp_pitch_joint',f+'_pip_joint']
    rg=np.array([m.joint(n).range for n in act]); best=9
    g1=m.geom('thumb_dip_contact').id;g2=m.geom(f+'_fingertip_contact').id
    def cost(x):
        x=np.clip(x,rg[:,0],rg[:,1]);q=dict(zip(act,x));q[f+'_dip_joint']=np.interp(-x[-1],qp,qd)*DS
        setq(m,d,q);return np.linalg.norm(d.geom_xpos[g1]-d.geom_xpos[g2])*1000+.3*np.sum(x[:5]**2)*0.1
    r2=np.random.default_rng(1)
    c=[minimize(cost,r2.uniform(rg[:,0]*.6,rg[:,1]*.6),method='Nelder-Mead',options=dict(maxiter=700)).fun for _ in range(4)]
    return min(c)
# DIP sign from closed loop
for DS in(1,-1):
    setq(R,dr,{'index_pip_joint':-1.0,'index_dip_joint':np.interp(1.0,qp,qd)*DS}); mujoco.mj_forward(R,dr); print('dip z',DS,dr.geom('index_fingertip_contact').xpos*1000)
DS=1
for f in('index','middle','ring'): print('opposition centre distance (12+9mm radii => contact <21)',f,'R',round(opp(R,dr,f),1),'L',round(opp(L,dl,f),1))
# dynamics
for n,m in(('R',R),('L',L)):
    d=mujoco.MjData(m);err=0
    for i in range(4000):
        c=.5-.5*np.cos(i*.001*2*np.pi/2)
        for a in range(m.nu):
            lo,hi=m.actuator_ctrlrange[a];nm=m.actuator(a).name
            d.ctrl[a]=(c*lo*.6 if hi==0 else (c*1.0 if 'roll' in nm else 0))
        mujoco.mj_step(m,d)
        if i>200: err=max(err,max(np.linalg.norm(d.site(f+'_dip_pin').xpos-d.site(f+'_linkage_pin').xpos) for f in('index','middle','ring'))*1000)
    print(n,'finite',np.isfinite(d.qpos).all(),'warnings',int(sum(w.number for w in d.warning)),'loop err mm',round(err,3),'ncon',d.ncon)
