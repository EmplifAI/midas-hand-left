# left MJCF + URDF from the right ones and the A1 placements
import copy,xml.etree.ElementTree as ET,shutil
from sweep import *
from scipy.spatial.transform import Rotation as Ro
OUT=pathlib.Path('REPO/model'); SRC=pathlib.Path('../mj/assets')
OR=np.eye(4);OR[:3,3]=[2.5,-66.85,12.5]            # model(right) mm -> STEP frame
OL=np.eye(4);OL[:3,3]=[-2.5,-66.85,12.5]           # model(left)  mm -> STEP frame (wrist datum mirrored)
Em=np.linalg.inv(OL)@E@OR; Em[:3,3]/=1000          # right distal thumb -> left, metres, model frames
f6=lambda v:' '.join(f'{x:.9g}' for x in v)
def P(p,q=None,rpy=None):
    M=np.eye(4);M[:3,3]=p
    if q is not None: M[:3,:3]=Ro.from_quat([q[1],q[2],q[3],q[0]]).as_matrix()
    if rpy is not None: M[:3,:3]=Ro.from_euler('xyz',rpy).as_matrix()
    return M
fl=lambda s:np.array([float(x) for x in s.split()])
def quat(M): q=Ro.from_matrix(M[:3,:3]).as_quat(); return [q[3],q[0],q[1],q[2]]
MIR={'palm_base','thumb_cmc_base','thumb_cmc_side'}; DIST={'thumb_mcp','thumb_dip'}; SW={'index':'ring','ring':'index','middle':'middle'}
t=ET.parse(SRC/'midas_description/midas_whole_hand.xml');root=t.getroot();root.set('model','midas_whole_hand_left')
classes={}
for d in root.iter('default'):
    g=d.find('geom')
    if d.get('class') and g is not None: classes[d.get('class')]=dict(g.attrib)
palm=next(b for b in root.iter('body') if b.get('name')=='palm_base')
W_R={}
def walk(b,M):
    M=M@P(fl(b.get('pos','0 0 0')),fl(b.get('quat','1 0 0 0')));W_R[b.get('name')]=M
    for c in b.findall('body'):walk(c,M)
walk(palm,np.eye(4)); W_L={n:F@M@F for n,M in W_R.items() if n in MIR|DIST}
def inert(b,K,mirror):
    i=b.find('inertial');p=fl(i.get('pos'));a=fl(i.get('fullinertia'));I=np.array([[a[0],a[3],a[4]],[a[3],a[1],a[5]],[a[4],a[5],a[2]]])
    R=K[:3,:3];p=(K@np.r_[p,1])[:3];I=R@I@R.T;i.set('pos',f6(p));i.set('fullinertia',f6([I[0,0],I[1,1],I[2,2],I[0,1],I[0,2],I[1,2]]))
def fix(b):
    n=b.get('name'); par=None
    if n in MIR|DIST:
        K=F if n in MIR else np.linalg.inv(W_L[n])@Em@W_R[n]
        inert(b,K,n in MIR)
        for j in b.findall('joint'): j.set('axis',f6(-(F[:3,:3]@fl(j.get('axis')))))
        for g in list(b.findall('geom')):
            if g.get('mesh'): b.remove(g); continue
            c=classes[g.get('class')]; q=fl(c.get('quat','1 0 0 0')); X=K@P(fl(c['pos']),q); X=X@F if n in MIR else X
            g.set('pos',f6(X[:3,3]));g.set('quat',f6(quat(X)))
        g=ET.Element('geom',{'name':n+'_visual','mesh':'LH_'+n,'material':'mat_0_262745_0_282353_0_301961'});b.insert(2 if b.find('joint') is not None else 1,g)
    for c in b.findall('body'):
        if c.get('name') in W_L:
            X=np.linalg.inv(W_L[n])@W_L[c.get('name')];c.set('pos',f6(X[:3,3]));c.set('quat',f6(quat(X)))
        fix(c)
fix(palm)
posx={f:fl(next(b for b in palm.findall('body') if b.get('name')==f+'_mcp_abad_link').get('pos')) for f in SW}
for f in SW:
    b=next(b for b in palm.findall('body') if b.get('name')==f+'_mcp_abad_link'); p=posx[f].copy();p[0]*=-1;b.set('pos',f6(p)); b.find('joint').set('axis','0 0 1')
as_=root.find('asset')
for m in list(as_.findall('mesh')):
    if m.get('name').startswith(('Palm','Thumb')): as_.remove(m)
    else: m.set('file','meshes/'+pathlib.Path(m.get('file')).name); shutil.copy(SRC/'meshes'/pathlib.Path(m.get('file')).name,OUT/'meshes')
B=bodies('L')
for n,k in(('palm_base','palm'),('thumb_cmc_base','cmc_base'),('thumb_cmc_side','cmc_side'),('thumb_mcp','mcp'),('thumb_dip','dip')):
    m=tri(B[k].simplify(.03)); m.apply_transform(np.linalg.inv(OL));m.apply_scale(.001);m.apply_transform(np.linalg.inv(W_L[n])); m.export(OUT/f'meshes/LH_{n}.stl'); print(n,len(m.faces))
    ET.SubElement(as_,'mesh',{'name':'LH_'+n,'file':f'meshes/LH_{n}.stl'})
ET.indent(t);t.write(OUT/'midas_whole_hand_left.xml')
# URDF
u=ET.parse(SRC/'midas_description/midas_hand_urdf.urdf');r=u.getroot();r.set('name','midas_hand_left_urdf')
J={j.find('child').get('link'):j for j in r.findall('joint')}
def org(e): return P(fl(e.get('xyz')),rpy=fl(e.get('rpy')))
def seto(e,X): e.set('xyz',f6(X[:3,3]));e.set('rpy',f6(Ro.from_matrix(X[:3,:3]).as_euler('xyz')))
def uw(l): return np.eye(4) if l not in J else uw(J[l].find('parent').get('link'))@org(J[l].find('origin'))
UR={l.get('name'):uw(l.get('name')) for l in r.findall('link')};UL={n:F@M@F for n,M in UR.items()}
for c,j in J.items():
    p=j.find('parent').get('link')
    if c in MIR|DIST: seto(j.find('origin'),np.linalg.inv(UL[p])@UL[c])
    if c.startswith('thumb'): a=j.find('axis');a.set('xyz',f6(-(F[:3,:3]@fl(a.get('xyz')))))
    if c.endswith('abad_link'):
        o=j.find('origin');x=fl(o.get('xyz'));x[0]*=-1;o.set('xyz',f6(x));j.find('axis').set('xyz','0 0 1')
for l in r.findall('link'):
    n=l.get('name')
    if n in MIR|DIST:
        K=F if n in MIR else np.linalg.inv(UL[n])@Em@UR[n]; i=l.find('inertial');X=org(i.find('origin'));q=i.find('inertia').attrib;g=lambda k:float(q[k])
        I=np.array([[g('ixx'),g('ixy'),g('ixz')],[g('ixy'),g('iyy'),g('iyz')],[g('ixz'),g('iyz'),g('izz')]]);R=K[:3,:3]@X[:3,:3];I=R@I@R.T
        i.find('origin').set('xyz',f6((K@X)[:3,3]));i.find('origin').set('rpy','0 0 0')
        for k,(a,b) in {'ixx':(0,0),'ixy':(0,1),'ixz':(0,2),'iyy':(1,1),'iyz':(1,2),'izz':(2,2)}.items(): i.find('inertia').set(k,f'{I[a,b]:.9g}')
        v=l.find('visual'); D=np.linalg.inv(UL[n])@W_L[n]; seto(v.find('origin'),D); v.find('geometry/mesh').set('filename',f'package://midas_hand_urdf/meshes/LH_{n}.stl')
ET.indent(u);u.write(OUT/'midas_hand_left_urdf.urdf')
