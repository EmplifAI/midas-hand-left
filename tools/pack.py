from gdata import *
import base64,json
from vis import ck
KIND={'left':'left','shared':'shared','servo':'servo','pcb':'pcb','pad':'pad','metal':'metal'}
def enc(m):
    v=np.asarray(m.vertices);f=np.asarray(m.faces); o=v.min(0);s=(v.max(0)-o)/65535; s[s==0]=1e-9
    q=np.round((v-o)/s).astype(np.uint16); w=2 if len(v)<65536 else 4
    return dict(v=base64.b64encode(q.tobytes()).decode(),i=base64.b64encode(f.astype(np.uint16 if w==2 else np.uint32).tobytes()).decode(),o=o.tolist(),s=s.tolist(),w=w)
ms={};inst={};lp=left_parts();err=0
for i in N:
    M,k=MAT[i]; n=N[i]; key=('LH_' if k=='L' else '')+n
    if key not in ms:
        s=lp[n] if k=='L' else (mf.Manifold.cylinder(3.,5.5,5.5,96)-mf.Manifold.cylinder(5.,3.5,3.5,96).translate([0,0,-1])) if n=='MR117' else solid(n)-CUT if n=='XM335_DUMMY' else solid(n)
        ms[key]=(enc(tri(s.simplify(.004))),s)
    err=max(err,float(np.abs(np.array(ms[key][1].transform(M[:3]).bounding_box())-np.array(M3[i].bounding_box())).max()))
    inst[i]=dict(m=key,c='bearing' if n in('MR117','Finger_Bearing_ID1.5_OD4_Th2') else ck(n,k),t=np.round(M[:3],6).ravel().tolist())
print('placement error mm',err,'faces',sum(len(base64.b64decode(m['i']))//(3*m['w']) for m,_ in ms.values()))
C=getC({}); C.pop('view')
def J(o):
    if isinstance(o,np.ndarray): return o.tolist()
    if isinstance(o,(np.floating,np.integer)): return o.item()
    raise TypeError(type(o))
cnt=dict(collections.Counter(N.values()))
json.dump(dict(mesh={k:v[0] for k,v in ms.items()},inst=inst,C=C,count=cnt),open('REPO/guide/src/model.json','w'),default=J,separators=(',',':'))
print(cnt)
