import sys; sys.path.insert(0,'REPO/guide/src')
from chk import *; import pickle, collections, steps
FA=pickle.load(open('fast.pkl','rb')); head={r[0]:r[4]/np.linalg.norm(r[4]) for r in FA}; cen={r[0]:np.array(r[3]) for r in FA}
P=build('L'); N={p[0]:p[1] for p in P}; M3={p[0]:p[3] for p in P}
bc=lambda i:(lambda b:(b[:3]+b[3:])/2)(np.array(M3[i].bounding_box()))
MAT={}
# 公式のモーターCADには出力軸の反対側にMR117が一体で入っている。手順ではベアリングを別に動かすので、その分だけ切り分ける
CUT=mf.Manifold.cylinder(3.1,6.2,6.2,96).translate([0,0,-15.7])-mf.Manifold.cylinder(6,3.5,3.5,96).translate([0,0,-17])
for i in N:
    if N[i]=='XM335_DUMMY': M3[i]=M3[i]-CUT.transform(place(inv[i])[0][:3])
for i in N:
    r=inv[i]; m,k=place(r); MAT[i]=(F@T(r)@F if k=='L' else m, k)
f2=dict(sA=35,hA=8,cA=[268,278,288,314],sB=6,hB=37,sC=34,hC=43,rh=19,s_rh_B=[12,17],s_rh_A=[16,24,50,58],rb=10,s_rb_B=[0,42,56],s_rb_rh=[28,54],sh=14,s_sh_C=[2,60],s_sh_B=[21,38,41,47],sbh=46,s_sbh_C=[11,59],lb=44,b_lb=[31,29],ln=53,p_lb=40,dip=15,b_dip=[9,25,52,22],p_dip=[7,51],ph=39,p_ph=32,pb=55,p_pb=1,s_lb=[3,26,30,57],s_ph=[4,18,33,48],s_side=[49],sen=45,s_sen=[5,13,20,36],wf=27,s_wf=[23])
def near(i,d):
    c=bc(i)+d; e,j=min((np.linalg.norm(bc(j)-c),j) for j in N if N[j]==N[i]); assert e<.3,(i,N[i],e); return j
RING={}
def ring(M,k,z0,h=3.,ax=2,c=(0,0)):
    s=mf.Manifold.cylinder(h,5.5,5.5,72)-mf.Manifold.cylinder(h+2,3.5,3.5,72).translate([0,0,-1])
    L=np.eye(4)
    if ax==2: L[:3,3]=[c[0],c[1],z0]
    else: L[:3,:3]=np.array([[1,0,0],[0,0,1],[0,-1,0.]]); L[:3,3]=[c[0],z0,c[1]]   # local z -> +y
    Q=M@L; i=1000+len(RING); RING[i]=Q; N[i]='MR117'; M3[i]=s.transform(Q[:3]); MAT[i]=(Q,'B'); return i
def fam(d):
    q={k:([near(i,d) for i in v] if isinstance(v,list) else near(v,d)) for k,v in f2.items()}
    a=MAT[q['rb']][0]; q['b_rb']=ring(a,0,-.6); q['db_rb']=-a[:3,2]
    a=MAT[q['sbh']][0]; q['b_sbh']=ring(a,0,-.6); q['db_sbh']=-a[:3,2]
    a=MAT[q['pb']][0]; q['b_pb']=ring(a,0,-15.8); q['db_pb']=a[:3,2]
    q['db_in']=[np.array([1.,0,0]),np.array([-1.,0,0])]; q['x']=d[0]; q['dA']=np.array([0,0,1.])
    for k in('sbh','pb'): v=q['db_'+k]; q['az_'+k]=float(np.degrees(np.arctan2(v[1]-.6,v[0])))
    q['pA']=(bc(q['sA'])+[0,0,14]).tolist(); q['pB']=(bc(q['sB'])+[0,0,15]).tolist()
    s=np.array([1.,0,0]); q['tac']=[(bc(q['sen'])+[0,-6,4]).tolist(),(bc(q['wf'])+[0,-2,3]).tolist(),(bc(q['ph'])+[2,2,9]).tolist(),(bc(q['lb'])+[6,-8,7]).tolist(),(bc(q['rb'])+[6,0,5]).tolist(),(bc(q['sA'])+[3,-14,14]).tolist()]
    return q
tz=np.array
FAM={'index':fam(tz([30.6,-5,0])),'middle':fam(tz([0,0,0])),'ring':fam(tz([-30.6,-5,0]))}
Tm=dict(s0=98,h0=123,s1=66,h1=72,s2=113,h2=104,s3=99,h3=70,horns=[123,72,104,70],d1=75,s_d1=[92,96,110,126],d2=61,s_d2=[105,106],sh=125,s_sh0=[71,89],s_sh1=[63,77,103,127],sbh=74,s_sbh=[76,116],fx=128,s_fx1b=[81,85,107,109],s_fx1=[78,111,79],s_fx2b=[73,90,97,124],s_fx2=[88,102],ch=117,s_ch3=[68,86,114,119],s_ch2=[83,108,118,121],cb=122,s_cb=[62,120,69,82],sen=80,s_sen=[64,87,95],w1=101,s_w1=[112],w2=[91,94],s_w2=[67,84,93,129],w3=100,s_w3=[65,115])
a=MAT[74][0]; Tm['b_sbh']=ring(a,0,-.6); Tm['db_sbh']=-a[:3,2]
a=MAT[61][0]; Tm['b_d2']=ring(a,0,-23.); Tm['db_d2']=a[:3,2]
a=MAT[122][0]; Tm['b_cb']=[ring(a,0,-13.8,c=(19.69,-14.7)),ring(a,0,-26.3,ax=1)]; Tm['db_cb']=[a[:3,2],a[:3,1]]
U=head[92];W=head[112];V_=np.cross(W,U); V_=V_*np.sign(V_@(bc(98)-bc(66)))
Tm['w01']=[(bc(66)+W*15).tolist(),(bc(98)+W*15).tolist()]
Tm['tac']=[(bc(80)+W*3).tolist(),(bc(101)+W*6).tolist(),(bc(91)+W*5).tolist(),(bc(94)+W*5).tolist(),(bc(128)+W*14).tolist(),(bc(100)+[0,0,4]).tolist(),(bc(254)+[-2,0,8]).tolist()]
Pm=dict(bot=255,s_index=[264,283,284,321],s_ring=[263,280,287,290],s_middle=[259,274,308,311],s_th=[282,293],w4=254,s_w4=[276,313],cb=301,pcbf=289,tb=257,s_pcb=[265,270,279,306],top=275,s_top=[256,316,281,285,309,299,319,320,296],pwf=294,s_pwf=[260,286],cov=266,s_cov=[291,304,323,273,298],lock=[269,302,315],hub=305,s_hub=[271,272,292],cap=261,tpu=258,s_tpu=[252,277,295,307,322,324])
CAND=[U,-U,V_,-V_,W,-W]+[s*np.eye(3)[k] for k in range(3) for s in(1,-1)]+[s*MAT[j][0][:3,k] for j in(99,113) for k in range(3) for s in(1,-1)]
_y=head[69]
CAND+=[(lambda v:v/np.linalg.norm(v))(_y*a+np.array([0,0,1.])*b) for a,b in((1,1),(1,.6),(.6,1),(1,.3),(.3,1))]
CAND+=[(lambda v:v/np.linalg.norm(v))(a*V_+b*W+c*U) for a in(-1,0,1) for b in(-1,0,1) for c in(-1,0,1) if (a,b,c)!=(0,0,0)]
def group(ids): return mf.Manifold.batch_boolean([M3[i] for i in ids],mf.OpType.Add)
def path(move,vis,d,n=22,off=None):
    vb=[(j,np.array(M3[j].bounding_box())) for j in vis]; w=0;who=None
    d=np.array(d,float); o0=np.zeros(3) if off is None else np.array(off,float)
    for i in move:
        b=np.array(M3[i].bounding_box()); e=np.r_[np.minimum(b[:3],b[:3]+d)+np.minimum(o0,0),np.maximum(b[3:],b[3:]+d)+np.maximum(o0,0)]
        O=[j for j,q in vb if (q[:3]<e[3:]).all() and (e[:3]<q[3:]).all()]
        if not O: continue
        for j in O:
            base=(M3[i]^M3[j]).volume()
            for t in np.linspace(.03,1,n):
                v=(M3[i].translate((o0+d*t).tolist())^M3[j]).volume()-base
                if v>w: w=v;who=(i,N[i],j,N[j],round(float(t),2))
    return w,who
def view(v): v=np.array(v,float);v/=np.linalg.norm(v); return float(np.degrees(np.arctan2(v[1],v[0]))),float(np.degrees(np.arcsin(v[2])))
s3,s2,s1=99,113,66; fin1=[98,75,61,125,74,66]
Q=dict(dfx=([128],[66,125,74]),d2s=([113,104],[128,66]),dch=([117],[99,70]),dtip=([113,104,128,66],[117,99,70]),dsen=([80],[75]),dcb=([122]+Tm['b_cb'],[117,113,99,128]))
def pick(a):
    k,(m,v)=a; r=[(path(m,v,c*(55 if k=='dtip' else 45),14)[0],n) for n,c in enumerate(CAND)]; b=min(r); return k,b,sorted(r)[:4]
def getC(html):
    B=pickle.load(open('dirs.pkl','rb')); T_=dict(Tm); 
    for k,n in B.items(): T_[k]=CAND[n]
    fa={f:[i for k,v in q.items() if k not in('db_rb','db_sbh','db_pb','db_in','x','dA','pA','pB','tac') and not k.startswith('az_') for i in(v if isinstance(v,list) else [v])] for f,q in FAM.items()}
    return dict(name=N,head=head,fam=FAM,T=T_,P=Pm,th=(U,V_,W),view=view,all=sorted(N),servos=[i for i in N if N[i]=='XM335_DUMMY'],cases=[i for q in FAM.values() for i in q['cA']],finger_all=fa,F_base={f:[q['sA'],q['sB']] for f,q in FAM.items()},**html)
def chkact(a):
    k,s,vis,mv,d,o=a; return k,s,path(mv,vis,d,12,o)
def drv(a):
    k,s,i,vis,d=a; h=head[i]; c=bc(i); b=np.array(M3[i].bounding_box()); 
    top=max((np.asarray(tri(M3[i]).vertices)@h)); z=np.array([0,0,1.]);v=np.cross(z,h);
    R=np.eye(3) if np.allclose(h,z) else np.diag([1,-1,-1.]) if np.allclose(h,-z) else np.eye(3)+(K:=np.array([[0,-v[2],v[1]],[v[2],0,-v[0]],[-v[1],v[0],0]]))+K@K/(1+h[2])
    m=np.eye(4);m[:3,:3]=R;m[:3,3]=c+h*(top-c@h+.1); y=mf.Manifold.cylinder(60,1.25,1.25,20).transform(m[:3]); yb=np.array(y.bounding_box()); w=[]
    for j in vis:
        q=np.array(M3[j].bounding_box())
        if (q[:3]<yb[3:]).all() and (yb[:3]<q[3:]).all():
            o=(y^M3[j]).volume()
            if o>.5: w.append((j,N[j],round(o,1)))
    return k,s,i,w
if __name__=='__main__':
    with ProcessPoolExecutor(7) as ex:
        r=list(ex.map(pick,sorted(Q.items(),key=lambda x:-len(x[1][0])*len(x[1][1]))))
        for x in r: print('dir',x)
        pickle.dump({k:b[1] for k,b,_ in r},open('dirs.pkl','wb'))
        C=getC(dict(html_parts='',html_screws='',html_ids='',html_boards='',html_first=''))
        ch,sc,hand=steps.make(C)
        miss=set(N)-set(hand); dup=[i for i,n in collections.Counter(hand).items() if n>1]; print('installed',len(set(hand)),'of',len(N),'missing',[(i,N[i]) for i in miss],'dup',dup)
        J=[];K=[]
        for k,s in enumerate(sc):
            if 'vis' not in s: continue
            vis=list(s['vis'])
            for a in s['act']:
                if a.get('screw'):
                    if k>6: K+=[(k,s['t'],i,vis,None) for i in a['p']]
                else:
                    J.append((k,s['t'],vis+[],a['p'],a['d'],None))
                    if a.get('v'): J.append((k,s['t'],vis+[],a['p'],a['v'],a['d']))
                vis+=a['p']
        for k,s,(w,who) in ex.map(chkact,J):
            if w>1.5: print('PATH',k,s,round(w,1),who)
        for k,s,i,w in ex.map(drv,K,chunksize=6):
            if w: print('DRIVER',k,s,i,w)
        print('checked',len(J),'moves',len(K),'screws; screens',len(sc))
