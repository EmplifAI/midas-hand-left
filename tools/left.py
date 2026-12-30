from lib import *
import functools
box=lambda a,b: mf.Manifold.cube([b[i]-a[i] for i in range(3)]).translate(list(a))
def refl(ax,c): M=np.eye(4);M[ax,ax]=-1;M[ax,3]=2*c;return M
SPECIAL=['Palm_Bottom','Palm_Top','Palm_Cover','Palm_TPU_Palm','Thumb_CMC_Joint_Servo_Horn','Thumb_CMC_Joint_Bearing_Holder','Thumb_CMC_Fixture']
TOP_PATCH=[((c-6.6,-9.1,27.3),(c+6.6,4.0,28.8)) for c in(-30.6,0,30.6)]
GR=((-60,-2.4,29.0),(60,60,38.0))          # finger tactile-cable groove zone: keep right-hand geometry
CAV=((-26.04,-45.75,31.0),(30.04,15.25,38.0)) # electronics bay as on the right hand
SLAB=((-31.0,-46.0,33.6),(-26.04,16.0,38.1))  # closes the 4 mm gap under the collar
ZC=38.0
YF=4.2
BLIND=[253,310]  # source STEP instance numbers of the two omitted M2x6 screws
def left_parts():
    o={}
    for n in SPECIAL: o[n]=xf(man(mesh(n)),F)
    for n in('Palm_Bottom','Palm_TPU_Palm'):   # finger half: exact right-hand geometry
        Z=box((-60,YF,-20),(60,60,60)); o[n]=(o[n]-Z)+(man(mesh(n))^Z)
    r=man(mesh('Palm_Top')); m=o['Palm_Top']
    for a,b in TOP_PATCH: B=box(a,b); m=(m-B)+(r^B)
    o['Palm_Top']=m
    # XM335 has only two threaded holes on the face that now meets the palm wall: close the two unusable ones
    hb=o['Palm_Bottom']
    for i in BLIND:
        t=F@T(inv[i])@refl(0,0); 
        hb=hb+mf.Manifold.cylinder(3.5,1.4,1.4,48).translate([0,0,-1.85]).transform(t[:3])
    o['Palm_Bottom']=hb
    r=man(mesh('Palm_Cover')); m=o['Palm_Cover']; big=lambda z0,z1:box((-60,-60,z0),(60,60,z1))
    up=r^big(ZC,60); low=m^big(0,ZC)
    G=box(*GR); low=(low-G)+(r^G); low=low-box(*CAV)
    slab=box(*SLAB)
    cb=box((14,-60,0),(60,-18,60))
    c1=r^cb^big(ZC,ZC+1.2); c2=m^cb^big(24,26)
    bl=mf.Manifold.batch_hull([c1,c2])-box((-26.04,-45.75,0),(30.04,15.25,60))
    bl=bl^big(26,ZC+1.2)
    # relief: whatever the mirrored cover leaves free around Palm_Top's tail and its screws must stay free
    tail=o['Palm_Top']^big(27,31.9)
    keep=mf.Manifold.batch_boolean([tail.translate([dx,dy,dz]) for dx in(-.4,.4) for dy in(-.4,.4) for dz in(-.4,.4)],mf.OpType.Add)
    scr=mf.Manifold.batch_boolean([mf.Manifold.cylinder(5,2.4,2.4,48).translate([x,y,30]) for x,y in((13.63,-35.73),(35.36,-24.16),(33.94,-29.47),(22.8,-20.79),(21.38,-26.11))],mf.OpType.Add)
    bl=bl-keep-scr
    # DC-jack window of the right-hand cover (power hub is not mirrored)
    J=box((-18.5,-56,36.4),(-6.5,-45.0,38.05)); low=low-(J-r)
    o['Palm_Cover']=low+slab+up+bl
    return o
tm=[T(r) for r in inv if r['name']=='XM335_DUMMY' and 'Thumb' in r['path']]
MCP=min(tm,key=lambda t:np.linalg.norm(t[:3,3]-[-81.08,-1.27,6.14])); DIP=min(tm,key=lambda t:np.linalg.norm(t[:3,3]-[-100.39,28.52,6.14]))
ROLL=min(tm,key=lambda t:np.linalg.norm(t[:3,3]-[-26.95,-30.45,2])); SIDE=min(tm,key=lambda t:np.linalg.norm(t[:3,3]-[-46.87,-31.43,0]))
E=F@MCP@refl(2,-5.5)@np.linalg.inv(MCP)   # proper rotation: right distal thumb module -> left
STACK=('PCB_Fixture','Communication_Board','Tactile_Board')
def grp(r): return r['path'].split('/')[-2][11:].split('_Assembly')[0]+('' if 'Finger' not in r['path'].split('/')[-2] else r['path'].split('<')[-1][0])
@functools.lru_cache(None)
def cx(n): return float(mesh(n).bounds.mean(0)[0])
def body(r):
    """right-hand kinematic body"""
    g=grp(r);t=T(r);n=r['name']
    if g=='Palm': return 'palm'
    if g.startswith('Finger'): return g
    if np.allclose(t,ROLL): return 'palm'
    if n in('Thumb_CMC_Joint_Servo_Horn','Thumb_CMC_Joint_Bearing_Holder','Thumb_Wire_Fixture_3'): return 'cmc_base'
    if n=='Thumb_CMC_Fixture' or np.allclose(t,SIDE) or np.allclose(t,MCP): return 'cmc_side'
    if n in('Servo_Horn','Servo_Bearing_Holder') or np.allclose(t,DIP): return 'mcp'
    if n in('Thumb_DIP_1','Thumb_DIP_2','PRT0001','Thumb_Wire_Fixture_1'): return 'dip'
    p=t[:3,3]; q=(np.linalg.inv(MCP)@np.r_[p,1])[:3]; d=(np.linalg.inv(DIP)@np.r_[p,1])[:3]; s=(np.linalg.inv(SIDE)@np.r_[p,1])[:3]
    return 'fast_thumb'
def place(r):
    n=r['name'];t=T(r);g=grp(r)
    if g.startswith('Finger'): return t,'R'
    if n in SPECIAL: return np.eye(4)@F@t@F,'L'
    if g=='Palm':
        if n in('CUI_PJ-102A-95_1','Palm_Cover_Cap'): return t,'R'
        if n in STACK: return F@t@refl(0,16.0),'R'
        return F@t@refl(0,cx(n) if n[0]!='M' else 0),'R'
    q=(np.linalg.inv(MCP)@np.r_[t[:3,3],1])[:3]
    if np.allclose(t,ROLL) or np.allclose(t,SIDE): return F@t@refl(0,0),'R'
    if q[1]>-19.5 and n not in('Thumb_Wire_Fixture_3',) and abs(q[0])<25 and q[1]<75 and abs(q[2]+5.5)<25: return E@t,'R'
    return F@t@refl(0,cx(n) if n[0]!='M' else 0),'R'
