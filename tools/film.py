import mujoco,numpy as np,json,sys,os,subprocess,pickle
from PIL import Image,ImageDraw,ImageFont
from concurrent.futures import ProcessPoolExecutor
from scene import world,COL,SPEC
from grasp import qx,cfg,sm
W_,H_,FPS=1920,1080,30
EN=os.environ.get('VL')=='en'
TR={'左手を設計しました':'A left hand for MIDAS Hand','CAD：323部品（モーター13個）':'CAD: 323 parts, 13 motors','物理シミュレーションで動作':'Running in physics simulation','13モーター・16関節（MuJoCoで計算）':'13 motors, 16 joints (MuJoCo)','親指が3本の指に届く':'Thumb reaches all three fingers','人差し指・中指・薬指の順':'Index, middle, ring','右手と左手で同じ動き':'Right and left, same motion','右手（元の設計）と左手（今回の設計）に同じ角度を指令':'Same joint angles sent to the original right hand and the new left hand','球を握って、手を裏返す':'Grasp a ball and turn over','直径53 mm・60 g。接触と摩擦も計算しています':'53 mm, 60 g. Contact and friction are simulated.','右手と同じ印刷部品 45点':'45 printed parts shared with the right hand','左手専用の印刷部品 7点':'7 left-only printed parts','MIDAS Hand（midas-hand.com, CERN-OHL-P-2.0）の右手を元にした左手の設計':'Left-hand design based on the MIDAS Hand right hand (midas-hand.com, CERN-OHL-P-2.0). Unofficial.'}
L=lambda s:TR[s] if EN else s
X='en_' if EN else ''
F=lambda s,w=6:ImageFont.truetype(f'/System/Library/Fonts/ヒラギノ角ゴシック W{w}.ttc',s)
SRC='MIDAS Hand（midas-hand.com, CERN-OHL-P-2.0）の右手を元にした左手の設計'
def deco(im,title,sub,leg=False,a=1.):
    o=Image.new('RGBA',im.size,(0,0,0,0));d=ImageDraw.Draw(o)
    d.text((90,70),L(title),font=F(64),fill=(22,28,38,int(255*a)))
    d.text((92,158),L(sub),font=F(34,3),fill=(60,70,84,int(255*a)))
    if leg:
        for i,(c,t) in enumerate((('shared','右手と同じ印刷部品 45点'),('left','左手専用の印刷部品 7点'))):
            y=900-56*(1-i); d.rounded_rectangle((92,y,126,y+34),8,fill=(*[int(255*v) for v in COL[c]],255)); d.text((142,y-3),L(t),font=F(32,5),fill=(40,48,60,255))
    d.text((92,1010),L(SRC),font=F(24,3),fill=(90,100,114,255))
    return Image.alpha_composite(im.convert('RGBA'),o).convert('RGB')
class Out:
    def __init__(s,n,stills): s.n=n;s.k=0;s.st=stills;s.p=None if stills else subprocess.Popen(['ffmpeg','-y','-loglevel','error','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W_}x{H_}','-r',str(FPS),'-i','-','-c:v','libx264','-crf','14','-preset','fast','-pix_fmt','yuv420p',f'film/{X}{n}.mp4'],stdin=subprocess.PIPE)
    def want(s): return s.st is None or s.k in s.st
    def add(s,im):
        if s.st: im.resize((960,540)).save(f'film/{X}{s.n}{os.environ.get("TAG","")}_{s.k:04d}.png')
        else: s.p.stdin.write(np.asarray(im).tobytes())
    def close(s):
        if s.p: s.p.stdin.close(); assert s.p.wait()==0
def cam(look,dist,az,el):
    c=mujoco.MjvCamera();c.lookat[:]=look;c.distance=dist;c.azimuth=az;c.elevation=el;return c
UP=qx(np.pi/2); PAR=lambda n:n
def play(name,m,T,ctrl,camf,title,sub,stills,mocap=None,hold=None,leg=False,warm=.3):
    d=mujoco.MjData(m);r=mujoco.Renderer(m,H_,W_);o=Out(name,stills);n=round(1/FPS/m.opt.timestep*1)
    opt=mujoco.MjvOption();opt.geomgroup[:]=[1,1,1,0,0,0]
    lo,hi=m.actuator_ctrlrange.T
    if mocap: d.mocap_quat[:]=mocap(0)
    d.ctrl[:]=np.clip(ctrl(0),lo,hi)
    mujoco.mj_forward(m,d)
    for _ in range(int(warm/m.opt.timestep)):
        if hold: hold(d,0)
        mujoco.mj_step(m,d)
    t0=d.time
    for k in range(int(T*FPS)):
        while d.time-t0<k/FPS:
            t=d.time-t0; d.ctrl[:]=np.clip(ctrl(t),lo,hi)
            if mocap: d.mocap_quat[:]=mocap(t)
            if hold: hold(d,t)
            mujoco.mj_step(m,d)
        o.k=k
        if stills is None or k in stills:
            if name=='C': print(k,{tuple(sorted((m.geom(c.geom1).name,m.geom(c.geom2).name))) for c in d.contact if c.dist<0})
            r.update_scene(d,camf(k/FPS),opt); o.add(deco(Image.fromarray(r.render()),title,sub,leg))
    if name=='E': R=d.xmat[m.body('palm_base').id].reshape(3,3); print('ball in palm frame',(R.T@(d.body('ball').xpos-d.body('palm_base').xpos)).round(3))
    o.close(); return name,[int(w.number) for w in d.warning if w.number]
def lerpseq(m,keys):
    ts=[k[0] for k in keys];cs=[cfg(m,k[1]) for k in keys]
    def f(t):
        for i in range(len(ts)-1,-1,-1):
            if t>=ts[i]:
                a=cs[i-1] if i else cs[0]; return a+(cs[i]-a)*sm((t-ts[i])/keys[i][2])
        return cs[0]
    return f
CURL={'mcp_pitch':-1.25,'pip_joint':-1.3}
TH={'cmc_roll':1.45,'cmc_side':.1,'thumb_mcp':-.75,'thumb_dip':-.6}
def segB(st):
    m=world([('L',[0,0,0],UP,'')]).compile(); ab=lambda s:{'index_mcp_abad':s,'ring_mcp_abad':-s}
    def ctrl(t):
        c=np.zeros(m.nu)
        for j,f in enumerate(('index','middle','ring')):   # wave
            s=sm((t-.3-.28*j)/.55)*(1-sm((t-1.35-.28*j)/.55)); c+=cfg(m,{f+'_mcp_pitch':-1.15*s,f+'_pip':-1.2*s})
        s=sm((t-1.6)/.6)*(1-sm((t-2.5)/.5)); c+=s*cfg(m,{'cmc_roll':1.5,'thumb_mcp':-.6,'thumb_dip':-.6})
        a=np.sin((t-3.0)*2*np.pi/1.0)*(3.0<t<4.0); c+=cfg(m,{'mcp_abad':.28*a})
        s=sm((t-4.1)/.6)*(1-sm((t-5.1)/.6)); c+=s*cfg(m,CURL)+sm((t-4.35)/.6)*(1-sm((t-4.95)/.5))*cfg(m,TH)
        return c
    return play('B',m,6.0,ctrl,lambda t:cam([.078,0,.082],.5,285-4*t,-9),'物理シミュレーションで動作','13モーター・16関節（MuJoCoで計算）',st,leg=True)
def segC(st):
    m=world([('L',[0,0,0],UP,'')]).compile();O=json.load(open('opp.json'));z={}
    def ctrl(t):
        c=np.zeros(m.nu)
        for j,f in enumerate(('index','middle','ring')):
            q=cfg(m,{k:v for k,v in O[f].items()}); s=sm((t-.15-1.45*j)/.6)*(1-sm((t-1.05-1.45*j)/.5)); c+=s*q
        return c
    return play('C',m,4.6,ctrl,lambda t:cam([.07,0,.088],.47,264+5*t,-8),'親指が3本の指に届く','人差し指・中指・薬指の順',st)
def segD(st):
    m=world([('R',[-.135,0,0],UP,'R_'),('L',[.135,0,0],UP,'L_')]).compile()
    def ctrl(t):
        c=np.zeros(m.nu)
        for j,f in enumerate(('index','middle','ring')):
            s=sm((t-.2-.2*j)/.5)*(1-sm((t-1.1-.2*j)/.5)); c+=cfg(m,{f+'_mcp_pitch':-1.15*s,f+'_pip':-1.2*s})
        s=sm((t-2.3)/.6)*(1-sm((t-3.4)/.6)); c+=s*cfg(m,CURL)+sm((t-2.55)/.6)*(1-sm((t-3.25)/.5))*cfg(m,TH)
        return c
    return play('D',m,4.4,ctrl,lambda t:cam([0,0,.103],.55,270+3*np.sin(t),-7),'右手と左手で同じ動き','右手（元の設計）と左手（今回の設計）に同じ角度を指令',st)
G=json.load(open('gr.json'))[int(os.environ.get('GI','1'))]
EA,EE=float(os.environ.get('EA',160)),float(os.environ.get('EE',-10))
def segE(st):
    x,y,r,mcp,pip,roll,side,tm,td=G
    m=world([('L',[0,0,0],qx(np.pi),'')],ball=([x,-y,r+.021],r,.06)).compile();j=m.jnt_qposadr[m.body('ball').jntadr[0]];v=m.jnt_dofadr[m.body('ball').jntadr[0]]
    c=cfg(m,{'mcp_pitch':mcp,'pip_joint':pip,'cmc_roll':roll,'cmc_side':side,'thumb_mcp':tm,'thumb_dip':td});c0=cfg(m,{'cmc_roll':roll})
    def hold(d,t):
        if t<1.2: d.qpos[j:j+7]=[x,-y,r+.021,1,0,0,0]; d.qvel[v:v+6]=0
    return play('E',m,6.0,lambda t:c0+(c-c0)*sm((t-.6)/1.4),lambda t:cam([.0,-.07-.03*sm((t-2.6)/1.8)*0,.035-.05*sm((t-2.6)/1.8)],.46,EA+4*t,EE),'球を握って、手を裏返す','直径%d mm・60 g。接触と摩擦も計算しています'%round(2000*r),st,mocap=lambda t:[qx(np.pi*(1-sm((t-2.6)/1.8)))],hold=hold,warm=0,leg=False)
def segA(st):
    P=pickle.load(open('cadv/p.pkl','rb')); w=world([]); 
    for c,rgb in COL.items(): q=w.add_material(name='m_'+c,rgba=[*rgb,1]);q.specular,q.shininess=SPEC.get(c,(.35,.4))
    for k,(i,c,f,ctr,off,ts) in enumerate(P):
        w.add_mesh(name=f'p{i}',file=os.path.abspath(f)); b=w.worldbody.add_body(name=f'b{i}',mocap=True); b.add_geom(type=mujoco.mjtGeom.mjGEOM_MESH,meshname=f'p{i}',material='m_'+c,contype=0,conaffinity=0,group=1)
    m=w.compile();d=mujoco.MjData(m);r=mujoco.Renderer(m,H_,W_,max_geom=2000);o=Out('A',st)
    R=np.array([[1,0,0],[0,0,-1],[0,1,0.]]); off=np.array([p[4] for p in P])@R.T; ts=np.array([p[5] for p in P]); q=np.array(UP)
    T=5.8
    for k in range(int(T*FPS)):
        t=k/FPS;o.k=k
        if st is not None and k not in st: continue
        s=1-sm((t-.7-ts*2.9)/1.0)
        for n,p in enumerate(P):
            i=m.body(f'b{p[0]}').mocapid[0]; d.mocap_quat[i]=q; d.mocap_pos[i]=off[n]*s[n]
        mujoco.mj_forward(m,d); e=sm((t-1)/3.6); r.update_scene(d,cam([.07*(1-e)+.078*e,-.02*(1-e),.095*(1-e)+.082*e],.86*(1-e)+.5*e,318-33*e,-14+5*e))
        o.add(deco(Image.fromarray(r.render()),'左手を設計しました','CAD：323部品（モーター13個）',True))
    o.close();return 'A',[]
S=dict(A=segA,B=segB,C=segC,D=segD,E=segE)
def go(a): return S[a[0]](a[1])
if __name__=='__main__':
    st=None if sys.argv[1]=='full' else dict(A=[0,60,100,170],B=[25,75,105,140],C=[24,30,68,73,111,115],D=[30,90],E=[0,60,100,120,178])
    seg=sys.argv[2] if len(sys.argv)>2 else 'ABCDE'
    with ProcessPoolExecutor(5) as ex: print(list(ex.map(go,[(s,None if st is None else st[s]) for s in seg])))
