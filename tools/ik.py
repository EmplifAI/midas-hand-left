import mujoco,numpy as np,json
from scipy.optimize import minimize
from concurrent.futures import ProcessPoolExecutor
MP='REPO/model/midas_whole_hand_left.xml'
def dipmap():
    m=mujoco.MjModel.from_xml_path(MP);o=[]
    for q in np.linspace(0,-1.45,12):
        d=mujoco.MjData(m)
        d.ctrl[m.actuator('index_pip_joint_xm335_t323_t').id]=q
        for _ in range(1200): mujoco.mj_step(m,d)
        o.append((float(d.joint('index_pip_joint').qpos[0]),float(d.joint('index_dip_joint').qpos[0]),float(d.joint('index_dip_linkage_joint').qpos[0])))
    return o
def solve(a):
    f,mp,sd=a; m=mujoco.MjModel.from_xml_path(MP);d=mujoco.MjData(m); mp=np.array(mp)[::-1]
    act=['thumb_cmc_roll_joint','thumb_cmc_side_joint','thumb_mcp_joint','thumb_dip_joint',f+'_mcp_abad_joint',f+'_mcp_pitch_joint',f+'_pip_joint']
    rg=np.array([m.joint(n).range for n in act]); g1,g2=m.geom('thumb_dip_contact').id,m.geom(f+'_fingertip_contact').id
    ft=np.zeros(6)
    def setx(x):
        d.qpos[:]=0
        for n,v in zip(act,x): d.joint(n).qpos[0]=v
        d.joint(f+'_dip_joint').qpos[0]=np.interp(x[6],mp[:,0],mp[:,1]); mujoco.mj_kinematics(m,d); mujoco.mj_comPos(m,d)
    # pad normals: finger pad = away from DIP nail side
    def cost(x):
        x=np.clip(x,rg[:,0],rg[:,1]); setx(x); g=mujoco.mj_geomDistance(m,d,g1,g2,.3,ft)*1000
        pf=d.geom_xpos[g2]-0; nt=np.linalg.norm(ft[:3]-ft[3:])
        # want contact on pad side: finger pad normal is DIP body -z? measured below
        nF=d.body(f+'_dip_link').xmat.reshape(3,3)@NF; nT=d.body('thumb_dip').xmat.reshape(3,3)@NT
        bad=sum(max(0,3-mujoco.mj_geomDistance(m,d,p,q,.05,None)*1000) for p,q in PAIRS)
        return abs(g+2.5)+.6*bad+4*(1+nF@nT)+1.0*np.sum((x/np.array([2,.9,1.5,1.5,.8,1.8,1.4]))**2)+3*max(0,-x[6]-1.15)+3*max(0,.25+x[6])+20*max(0,abs(x[4])-.25)+10*max(0,x[5]+.6)
    N=[m.geom(i).name for i in range(m.ngeom)]; TT=['thumb_dip_contact','thumb_mcp_contact']; other=[n for n in N if n.endswith('_contact') and not n.startswith('thumb') ]
    PAIRS=[(m.geom(t).id,m.geom(o).id) for t in TT for o in other if not(t=='thumb_dip_contact' and o==f+'_fingertip_contact')]
    # zero pose: finger pads face -z(world); thumb pad normal from sensor frame
    setx(np.zeros(7)); NF=d.body(f+'_dip_link').xmat.reshape(3,3).T@np.array([0,0,-1.])
    NT=d.body('thumb_dip').xmat.reshape(3,3).T@TH
    best=None
    for s in range(4):
        r=np.random.default_rng(s+10*sd);x0=np.array([1.4,.2,-.5,-.5,0,-1.0,-.7])+r.normal(0,.35,7)
        q=minimize(cost,x0,method='Nelder-Mead',options=dict(maxiter=1200,xatol=1e-3,fatol=1e-3))
        if best is None or q.fun<best.fun: best=q
    x=np.clip(best.x,rg[:,0],rg[:,1]);setx(x); return f,best.fun,dict(zip(act,map(float,x))),mujoco.mj_geomDistance(m,d,g1,g2,.3,ft)*1000
import pickle
from left import *   # placements, for thumb pad normal
r=next(r for r in inv if r['name']=='PRT0001'); M,_=place(r)
b=mesh('PRT0001'); # pad bulges toward local +z or -z : dome side has larger |z| extent from the mounting plane
z=b.bounds[:,2]; TH=M[:3,2]*(1 if abs(z[1])>abs(z[0]) else -1); TH=TH/np.linalg.norm(TH)
if __name__=='__main__':
    print('pad normal',TH); mp=dipmap(); print(mp)
    with ProcessPoolExecutor(7) as ex: R=list(ex.map(solve,[(f,mp,sd) for f in('ring',) for sd in range(7)]))
    for x in R: print(x)
    b=min(R,key=lambda x:x[1]);O=json.load(open('opp.json'));O['ring']=b[2];json.dump(O,open('opp.json','w'))
