from chk import *
from scipy.spatial.transform import Rotation as Ro
import time
O=np.array([2.5,-66.85,12.5])
J={'roll':([-27.51,29.16,-10.5],[.258823,-.965924,0]),'side':([-49.37,35.42,-20],[0,0,1]),'mcp':([-78.13,69.12,-2.47],None),'dip':([-97.44,98.91,-2.47],None)}
def rot(p,a,q): M=np.eye(4);R=Ro.from_rotvec(np.array(a)*q).as_matrix();M[:3,:3]=R;M[:3,3]=p-R@p;return M
def axes(side):
    o={}
    for k,(p,a) in J.items():
        p=np.array(p)+O; a=MCP[:3,2].copy() if a is None else np.array(a)
        if side=='L': p=F[:3,:3]@p; a=-(F[:3,:3]@a)
        o[k]=(p,a)
    return o
FB={'Finger_MCP_Roll_Horn':1,'Finger_MCP_Roll_Bearing_Holder':1,'Servo_Horn':2,'Servo_Bearing_Holder':2,'Finger_DIP_Linkage_Base':2,'Finger_Side_Phlange_Horn':3,'Finger_Side_Phlange_Bearing_Holder':3,'Finger_DIP_Linkage':5,'Finger_DIP':4,'Finger_Wire_Fixture':4,'20-15-1000_27_1_1_1':4}
import functools
@functools.lru_cache(None)
def assign():
    prt=[(i,r) for i,r in enumerate(inv) if r['name'] in pm]; out={}
    ms={i:mesh(r['name']).copy().apply_transform(T(r)) for i,r in prt}
    import trimesh.proximity as px
    for i,r in enumerate(inv):
        g=grp(r); n=r['name']
        if g.startswith('Finger'):
            if n in FB: out[i]=g+str(FB[n]); continue
            if n=='XM335_DUMMY': y=T(r)[1,3]; out[i]='palm' if y<30 else g+('1' if y<60 else '2'); continue
        else:
            b=body(r)
            if b!='fast_thumb': out[i]=b; continue
        c=(T(r)@np.r_[mesh(n).bounds.mean(0),1])[:3]; best=min(((px.closest_point(ms[k],[c])[1][0],k) for k,q in prt if grp(q)==g and (ms[k].bounds[0]-6<c).all() and (ms[k].bounds[1]+6>c).all()),default=None)
        if best is None: out[i]='skip';continue
        out[i]=out.get(best[1]) or (g+str(FB[inv[best[1]]['name']]) if g.startswith('F') else body(inv[best[1]]))
    return out
def bodies(side):
    a=assign(); d={}
    for i,n,k,s in build(side): d.setdefault(a[i],[]).append(s)
    return {k:mf.Manifold.batch_boolean(v,mf.OpType.Add) for k,v in d.items()}
CH=['cmc_base','cmc_side','mcp','dip']
def thumbM(ax,q):
    M=np.eye(4);o={}
    for b,k,x in zip(CH,('roll','side','mcp','dip'),q): M=M@rot(*ax[k],x); o[b]=M
    return o
def job(a):
    kind,side,qs=a; B=bodies(side); ax=axes(side); out=[]
    if kind=='thumb':
        for q in qs:
            M=thumbM(ax,q); W={b:xf(B[b],M[b]) for b in CH}
            v={}
            for x,y in(('palm','cmc_base'),('palm','cmc_side'),('palm','mcp'),('palm','dip'),('cmc_base','cmc_side'),('cmc_base','mcp'),('cmc_side','mcp'),('cmc_side','dip'),('mcp','dip')):
                v[x+'|'+y]=((B['palm'] if x=='palm' else W[x])^W[y]).volume()
            out.append((q,v))
    else:
        for f,q1,q2 in qs:
            # fingers at identical world position on both hands; f = finger centre x
            g={round(T(r)[0,3],1):grp(r) for r in inv if r['name']=='XM335_DUMMY' and grp(r).startswith('F') and T(r)[1,3]<30}[f]
            y=[T(r)[1,3] for r in inv if r['name']=='XM335_DUMMY' and grp(r)==g]; y1=sorted(y)
            A1=rot(np.array([f,y1[0],0]),[0,0,-1],q1); A2=A1@rot(np.array([0,y1[1],3.0]),[1,0,0],q2)
            out.append(((f,q1,q2),{'palm|1':(B['palm']^xf(B[g+'1'],A1)).volume(),'palm|2':(B['palm']^xf(B[g+'2'],A2)).volume()}))
    return kind,side,out
if __name__=='__main__':
    t0=time.time(); a=assign(); import collections; print(collections.Counter(a.values()))
    G=[(r,s,m,d) for r in np.linspace(0,2.15,8) for s in np.linspace(-.79,.9,6) for m,d in((0,0),(-1.57,0),(1.57,0),(-1.2,-1.5),(0,1.57))]
    H=[(f,q1,q2) for f in(-30.6,0.0,30.6) for q1 in np.linspace(-.79,.79,7) for q2 in(-1.8,-1.2,-.6,0)]
    js=[('thumb',s,G[i::4]) for s in 'RL' for i in range(4)]+[('finger',s,H) for s in 'RL']
    with ProcessPoolExecutor(7) as ex: R=list(ex.map(job,js))
    for kind in('thumb','finger'):
        D={s:{q:v for k,ss,o in R if k==kind and ss==s for q,v in o} for s in 'RL'}
        keys=list(next(iter(D['R'].values())))
        print(kind,'poses',len(D['L']))
        for k in keys:
            r=np.array([D['R'][q][k] for q in D['L']]);l=np.array([D['L'][q][k] for q in D['L']]);w=np.argmax(l-r)
            print(f'  {k:20s} max R {r.max():8.1f} L {l.max():8.1f} | poses>5mm3 R {(r>5).sum():3d} L {(l>5).sum():3d} | worst excess {(l-r).max():7.1f} at {np.round(list(D["L"])[w],2)}')
    print(round(time.time()-t0),'s')
