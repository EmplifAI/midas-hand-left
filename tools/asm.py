from step import *; import time
t0=time.time(); a=cq.Assembly(name='MIDAS_LEFT_A1'); S={}
def shp(n,k):
    if (n,k) not in S: S[n,k]=cq.Shape.importBrep(str(W/f'L_{n}.brep' if k=='L' else A/'qa/cache'/(n+'.brep')))
    return S[n,k]
for i,r in enumerate(inv):
    if i in BLIND: continue
    M,k=place(r); n=r['name']; M=F@T(r)@F if k=='L' else M
    c=(.95,.55,.2) if k=='L' else (.25,.27,.3) if n=='XM335_DUMMY' else (.45,.62,.82) if n in pm else (.7,.7,.72)
    a.add(shp(n,k),name=f'{i:03d}_{n}',loc=loc(M),color=cq.Color(*c))
a.save(str(OUT/'cad/Left_Hand_Assembly_A1.step')); print('step',len(a.children),round(time.time()-t0),'s')
