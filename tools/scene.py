import mujoco,numpy as np,pickle,xml.etree.ElementTree as ET
V=pickle.load(open('vis/vis.pkl','rb')); W='WORK/w/'
COL={'left':(.96,.50,.13),'shared':(.33,.55,.86),'servo':(.13,.14,.16),'pcb':(.10,.45,.26),'pad':(.92,.92,.94),'metal':(.70,.71,.74)}
SPEC={'servo':(.5,.5),'metal':(.9,.8),'pad':(.3,.3)}
def hand(side):
    p='REPO/model/midas_whole_hand_left.xml' if side=='L' else W+'../mj/assets/midas_description/midas_whole_hand.xml'
    s=mujoco.MjSpec.from_file(p)
    for g in list(s.geoms):
        if g.meshname: s.delete(g)
        else: g.rgba=[0,0,0,0];g.group=4; g.friction=[1.2,.01,.001]
    for m in list(s.meshes): s.delete(m)
    for l in list(s.lights): s.delete(l)
    for c,rgb in COL.items():
        m=s.add_material(name='m_'+c,rgba=[*rgb,1]); m.specular,m.shininess=SPEC.get(c,(.35,.4))
    for b,c,f,n in V[side]:
        s.add_mesh(name=f'v_{b}_{c}',file=W+f); s.body(b).add_geom(type=mujoco.mjtGeom.mjGEOM_MESH,meshname=f'v_{b}_{c}',material='m_'+c,contype=0,conaffinity=0,group=1,mass=0)
    return s
def world(hands,ball=None,floor=-.25):
    """hands: [(side,pos,quat,prefix)] on mocap carriers"""
    w=mujoco.MjSpec(); w.option.timestep=.001; w.option.integrator=mujoco.mjtIntegrator.mjINT_IMPLICITFAST; w.option.cone=mujoco.mjtCone.mjCONE_ELLIPTIC; w.option.impratio=10
    w.visual.global_.offwidth=1920;w.visual.global_.offheight=1920;w.visual.quality.shadowsize=8192;w.visual.quality.offsamples=8;w.visual.map.znear=.01;w.visual.map.zfar=30
    w.visual.headlight.ambient=[.34]*3;w.visual.headlight.diffuse=[.42]*3;w.visual.headlight.specular=[.1]*3
    w.add_texture(name='sky',type=mujoco.mjtTexture.mjTEXTURE_SKYBOX,builtin=mujoco.mjtBuiltin.mjBUILTIN_GRADIENT,rgb1=[.93,.945,.965],rgb2=[.80,.83,.88],width=512,height=512)
    w.worldbody.add_light(pos=[.35,-.3,1.0],dir=[-.3,.35,-1],type=mujoco.mjtLightType.mjLIGHT_DIRECTIONAL,castshadow=True,diffuse=[.62]*3,specular=[.35]*3)
    w.worldbody.add_light(pos=[-.6,.4,.5],dir=[.6,-.4,-.4],type=mujoco.mjtLightType.mjLIGHT_DIRECTIONAL,castshadow=False,diffuse=[.22,.24,.28],specular=[.1]*3)
    if floor is not None: w.worldbody.add_geom(type=mujoco.mjtGeom.mjGEOM_PLANE,size=[6,6,.1],pos=[0,0,floor],rgba=[.86,.885,.92,1],contype=0,conaffinity=0)
    for side,pos,q,pre in hands:
        b=w.worldbody.add_body(name=pre+'carrier',mocap=True,pos=pos,quat=q); fr=b.add_frame(); fr.attach_body(hand(side).body('palm_base'),pre,'')
    if ball:
        b=w.worldbody.add_body(name='ball',pos=ball[0]);b.add_freejoint();b.add_geom(type=mujoco.mjtGeom.mjGEOM_SPHERE,size=[ball[1],0,0],rgba=[.93,.27,.30,1],mass=ball[2],friction=[1.2,.01,.001],condim=4,contype=1,conaffinity=1,name='ball')
    return w
if __name__=='__main__':
    m=world([('L',[0,0,0],[1,0,0,0],'L_'),('R',[.35,0,0],[1,0,0,0],'R_')]).compile(); print(m.nq,m.nu,m.neq,m.nmocap,m.body_mass.sum())
    d=mujoco.MjData(m);mujoco.mj_forward(m,d)
    r=mujoco.Renderer(m,900,1500);cam=mujoco.MjvCamera();cam.lookat=[.17,.08,0];cam.distance=.75;cam.azimuth=80;cam.elevation=35
    r.update_scene(d,cam);im=r.render()
    from PIL import Image; Image.fromarray(im).save('t1.png')
