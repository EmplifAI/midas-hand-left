import mujoco,numpy as np,json,itertools
from scene import world
from concurrent.futures import ProcessPoolExecutor
def qx(a): return [np.cos(a/2),np.sin(a/2),0,0]
sm=lambda t:np.clip(t,0,1)**2*(3-2*np.clip(t,0,1))
def cfg(m,p): # ctrl vector
    c=np.zeros(m.nu)
    for i in range(m.nu):
        n=m.actuator(i).name
        for k,v in p.items():
            if k in n: c[i]=v
    return c
def run(a,rec=False):
    x,y,r,mcp,pip,roll,side,tm,td=a
    m=world([('L',[0,0,0],qx(np.pi),'L_')],ball=([x,-y,r+.021],r,.06)).compile();d=mujoco.MjData(m)
    # palm up = rotate pi about x: (x,-y,-z)
    c=cfg(m,{'index_mcp_pitch':mcp,'middle_mcp_pitch':mcp,'ring_mcp_pitch':mcp,'pip_joint':pip,'cmc_roll':roll,'cmc_side':side,'thumb_mcp':tm,'thumb_dip':td})
    c0=cfg(m,{'cmc_roll':roll,'cmc_side':side*0}); T=6.; out=[]
    b=m.body('ball').id
    for k in range(int(T/m.opt.timestep)):
        t=k*m.opt.timestep; d.ctrl[:]=np.clip(c0+(c-c0)*sm((t-.6)/1.4),m.actuator_ctrlrange[:,0],m.actuator_ctrlrange[:,1])
        if t<1.2: # hold the ball in place while the fingers close (stated as a held start)
            d.joint(m.body('ball').jntadr[0]).qpos[:]=[x,-y,r+.021,1,0,0,0]; d.joint(m.body('ball').jntadr[0]).qvel[:]=0
        d.mocap_quat[0]=qx(np.pi*(1-sm((t-2.6)/1.8)))
        mujoco.mj_step(m,d)
        if k==2500: R=d.body('L_palm_base').xmat.reshape(3,3); pre=float(np.linalg.norm(R.T@(d.body('ball').xpos-d.body('L_palm_base').xpos))); nc=len({(m.geom(c.geom1).name,m.geom(c.geom2).name) for c in d.contact if 'ball' in (m.geom(c.geom1).name,m.geom(c.geom2).name)})
        if rec and k%33==0: out.append(d.qpos.copy())
    R=d.body('L_palm_base').xmat.reshape(3,3); p=R.T@(d.body('ball').xpos-d.body('L_palm_base').xpos)
    return (float(np.linalg.norm(p)),float(np.abs(d.qvel[-6:]).max()),p.round(3).tolist(),pre,nc)
if __name__=='__main__':
    m=world([('L',[0,0,0],qx(np.pi),'L_')]).compile()
    for i in range(m.nu): print(m.actuator(i).name,m.actuator_ctrlrange[i],m.actuator_forcerange[i])
    d=mujoco.MjData(m);mujoco.mj_forward(m,d)
    for g in range(m.ngeom):
        if m.geom_contype[g] or m.geom_conaffinity[g]: print(m.geom(g).name,m.geom_type[g],m.geom_size[g].round(4),d.geom_xpos[g].round(3))
    C=[(x,y,r,mcp,pip,roll,side,tm,td) for x in(.0,.02) for y in(.045,.07) for r in(.028,.035) for mcp,pip in((-1.1,-1.1),(-1.4,-.8)) for roll,side in((1.3,.2),(1.9,0)) for tm,td in((-.8,-.8),)]
    with ProcessPoolExecutor(7) as ex: R=list(ex.map(run,C))
    for c,r in sorted(zip(C,R),key=lambda z:z[1][0])[:12]: print(c,r)
