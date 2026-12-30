from gdata import *
import heapq
yh=head[69]; zh=np.array([0,0,1.]); c3=MAT[99][0][:3,3]; b0,b1=Tm['b_cb']; G={}
def R3(th):
    a=np.radians(th);K=np.array([[0,-yh[2],yh[1]],[yh[2],0,-yh[0]],[-yh[1],yh[0],0]]);R=np.eye(3)+np.sin(a)*K+(1-np.cos(a))*K@K; M=np.eye(4);M[:3,:3]=R;M[:3,3]=c3-R@c3;return M
def ov(q):
    a,b,th=q
    if th not in G: G[th]=(group([122,b0,b1]),group([117,113,128]),group([99,70]).transform(R3(th)[:3]))
    h,o,s=G[th]; m=h.translate((yh*a+zh*b).tolist()); return ((m^o).volume(),(m^s).volume())
A=np.r_[np.arange(0,4.1,.4),6,9,14,25,40]; TH=[-120,-90,-60,-30,30,60,90,120]
if __name__=='__main__':
    n=len(A); I=[(i,j,t) for t in TH for i in range(n) for j in range(n)]
    with ProcessPoolExecutor(7) as ex: V=dict(zip(I,ex.map(ov,[(A[i],A[j],t) for i,j,t in I],chunksize=32)))
    for t in TH:
        h=[(0,(0,0),[(0,0)])];seen=set()
        while h:
            c,p,pa=heapq.heappop(h)
            if p in seen: continue
            seen.add(p)
            if max(p)==n-1: print('ID3 angle',t,'seated',[round(x,1) for x in V[(0,0,t)]],'peak',round(c,1),[(round(float(A[i]),1),round(float(A[j]),1),[round(x) for x in V[(i,j,t)]]) for i,j in pa][:9]);break
            for d in((1,0),(-1,0),(0,1),(0,-1),(1,1)):
                q=(p[0]+d[0],p[1]+d[1])
                if q+(t,) in V and q not in seen: heapq.heappush(h,(max(c,sum(V[q+(t,)])),q,pa+[q]))
