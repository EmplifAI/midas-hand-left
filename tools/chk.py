from left import *
from concurrent.futures import ProcessPoolExecutor
import itertools,sys,pickle
LP=None
def solid(n):
    m=mesh(n)
    try:return man(m)
    except Exception: return mf.Manifold.hull_points(np.asarray(m.vertices))
def build(side):
    S={n:solid(n) for n in names}; out=[]
    lp=left_parts() if side=='L' else {}
    for i,r in enumerate(inv):
        if side=='L' and i in BLIND: continue
        n=r['name']
        if side=='R': s=xf(S[n],T(r)); k='R'
        else:
            M,k=place(r); assert abs(np.linalg.det(M[:3,:3])-1)<1e-6,n
            if k=='L':
                Mw=T(r); s=xf(lp[n],F@Mw@F)
            else: s=xf(S[n],M)
        out.append((i,n,k,s))
    return out
def pairs(side):
    P=build(side); bb=[np.array(p[3].bounding_box()) for p in P]; res=[]
    for a,b in itertools.combinations(range(len(P)),2):
        if (bb[a][:3]<bb[b][3:]-.01).all() and (bb[b][:3]<bb[a][3:]-.01).all():
            v=(P[a][3]^P[b][3]).volume()
            if v>.05: res.append((P[a][0],P[a][1],P[b][0],P[b][1],v))
    return side,res
if __name__=='__main__':
    for n,s in left_parts().items(): 
        t=tri(s); print(n,s.status(),round(s.volume(),1),'R',round(mesh(n).volume,1),'comps',[round(c.volume,2) for c in t.split(only_watertight=False)],s.genus())
    with ProcessPoolExecutor(2) as ex: R=dict(ex.map(pairs,'RL'))
    r={(a,c):v for a,_,c,_,v in R['R']}; l={(a,c):(n,m,v) for a,n,c,m,v in R['L']}
    print('R total',sum(r.values()),len(r),'L',sum(x[2] for x in l.values()),len(l))
    fast=lambda n:n[0]=='M' and n[1].isdigit()
    print('worse in left:')
    for k,(n,m,v) in sorted(l.items(),key=lambda x:-(x[1][2]-r.get(x[0],0))):
        if v-r.get(k,0)>.5: print('  ',k,n,m,'L',round(v,2),'R',round(r.get(k,0),2))
    print('non-fastener baseline R:');[print('  ',(a,c),n,m,round(v,1)) for a,n,c,m,v in sorted(R['R'],key=lambda x:-x[4]) if not fast(n) and not fast(m) and v>5][:0]
