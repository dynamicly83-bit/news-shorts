"""1화 각성 장면: python3 ep1.py frames 초… | low 간격 폴더 [시작 끝] | chunk k n 폴더 | dry"""
import sys,os; HERE=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,HERE)
import bpy,math,random,numpy as np
from mathutils import Vector,Matrix,noise as mn
bpy.ops.wm.read_factory_settings(use_empty=True)
import hero,town; from hero import N,mk; from people2 import *; from faces import ex,mixf
FPS=30; sc=bpy.context.scene; sc.render.engine='CYCLES'; C=sc.cycles; C.samples=14; C.use_denoising=True; C.max_bounces=5; C.diffuse_bounces=2; C.glossy_bounces=2; C.transparent_max_bounces=16; C.caustics_reflective=C.caustics_refractive=False; C.sample_clamp_indirect=4; C.use_adaptive_sampling=False
sc.render.resolution_x,sc.render.resolution_y=1920,1080; sc.render.use_persistent_data=True; sc.view_settings.view_transform='Standard'; sc.render.image_settings.file_format='JPEG'; sc.render.image_settings.quality=95
# 하늘과 빛 (노을 하늘 ↔ 금빛 공간)
w=bpy.data.worlds.new('w'); sc.world=w; w.use_nodes=True; n=N(w); bg=w.node_tree.nodes['Background']; e=n.new('TexEnvironment'); e.image=mk('sky',town.sky(),'sRGB'); tc=n.new('TexCoord'); xy=n.new('SeparateXYZ'); n.L(tc.outputs['Generated'],xy.inputs[0]); WV=[]; k=n.val(WV); g=n.mix(n.ss(xy.outputs[2],-.9,.9),lin('#ffcf6e'),lin('#fffbe6')); n.L(n.mix(k,e.outputs[0],g),bg.inputs[0]); WS=[]; WL_=[]; lp=n.new('LightPath'); a_=n.val(WS); n.L(n.m('MULTIPLY',a_,n.m('ADD',n.val(WL_),n.m('MULTIPLY',lp.outputs[0],n.m('SUBTRACT',1,n.val(WL_))))),bg.inputs[1])
def light(kind,loc,rot,e,size=1,col=(1,1,1),ang=.05):
    L=bpy.data.lights.new(kind,kind); L.energy=e; L.color=col
    if kind=='SUN': L.angle=ang
    if kind=='AREA': L.size=size
    if kind=='POINT': L.shadow_soft_size=size
    o=bpy.data.objects.new(kind,L); o.location=loc; o.rotation_euler=[math.radians(a) for a in rot]; sc.collection.objects.link(o); o.visible_camera=False; o.visible_glossy=False; return o
SUN=light('SUN',(0,0,0),(56,0,-46),3.0,ang=.03,col=(1,.88,.70)); FILL=light('SUN',(0,0,0),(60,0,40),.7,ang=.6,col=(.80,.88,1)); PUR=light('POINT',(0,0,0),(0,0,0),0,3,(.58,.22,1)); GLD=light('POINT',(0,0,0),(0,0,0),0,1.2,(1,.72,.25)); RIM=light('AREA',(0,0,0),(0,0,0),0,8,(1,.93,.78))
CAM=bpy.data.cameras.new('c'); CO=bpy.data.objects.new('c',CAM); sc.collection.objects.link(CO); sc.camera=CO; CAM.clip_end=6000
def cam(pos,tgt,lens=35,roll=0,sh=0,t=0,f=None,fst=.12):
    pos,tgt=Vector(pos),Vector(tgt); tgt+=Vector((math.sin(t*67)*sh,0,math.cos(t*53)*sh)); CO.location=pos; CO.rotation_euler=(tgt-pos).to_track_quat('-Z','Y').to_euler(); CO.rotation_euler.rotate_axis('Z',math.radians(roll)); CAM.lens=lens; CAM.dof.use_dof=f is not None
    if f is not None: CAM.dof.focus_distance=(Vector(f)-pos).length; CAM.dof.aperture_fstop=fst
P=hero.make(HERE+'/../paint'); POP=[P.root]+list(P.root.children_recursive); G=P.gold; town.build()
for o in bpy.context.scene.objects: o.select_set(False)
ALL_=[o for o in town.OB if o.type=='MESH']; KEEP=[o for o in ALL_ if o.name.split('.')[0] in('roof','sea','Plane') and len(o.data.polygons)<=5]; _t=[o for o in ALL_ if o not in KEEP]; [o.select_set(True) for o in _t]; bpy.context.view_layer.objects.active=_t[0]; bpy.ops.object.convert(target='MESH')
for o in _t:   # 옷감 좌표 이름을 하나로
    uv=o.data.uv_layers
    if uv: uv[0].name='UVMap'
bpy.ops.object.join(); TOWN=[bpy.context.view_layer.objects.active]; TOWN[0].select_set(False); TOWN+=KEEP; bpy.context.view_layer.update()
for o in KEEP: q=o.matrix_world.copy(); o.parent=None; o.matrix_world=q
[bpy.data.objects.remove(o) for o in list(bpy.context.scene.objects) if o.type=='EMPTY' and o.name.startswith('house')]
def glow(c0,s): m=bpy.data.materials.new('gl'); m.use_nodes=True; q=m.node_tree; q.nodes.clear(); o=q.nodes.new('ShaderNodeOutputMaterial'); e=q.nodes.new('ShaderNodeEmission'); e.inputs[0].default_value=lin(c0); e.inputs[1].default_value=s; q.links.new(e.outputs[0],o.inputs[0]); return m
GY,GW,GO,PU,PL,BK=glow('#ffd23c',3.2),glow('#fff3c0',4),glow('#ff8a1c',3),glow('#a04bff',4),glow('#e3c4ff',5),mat('#1a0d2c',.6,.3)
# ───────── 보라 구체: 소용돌이, 밝은 테두리, 부딪힌 곳에서 번지는 금
R0=12
def orb():
    bpy.ops.mesh.primitive_uv_sphere_add(radius=1,segments=128,ring_count=64); o=bpy.context.object; bpy.ops.object.shade_smooth(); m=bpy.data.materials.new('orb'); m.use_nodes=True; t=m.node_tree; t.nodes.clear(); n=N(m); out=n.new('OutputMaterial'); em=n.new('Emission'); n.L(em.outputs[0],out.inputs[0]); tc=n.new('TexCoord'); TV=[]; tv=n.val(TV); CP=n.new('CombineXYZ'); cb=n.new('CombineXYZ'); n.L(n.m('MULTIPLY',tv,.12),cb.inputs[2]); ad=n.new('VectorMath'); n.L(tc.outputs['Object'],ad.inputs[0]); n.L(cb.outputs[0],ad.inputs[1])
    nz=n.new('TexNoise'); nz.inputs['Scale'].default_value=2.1; nz.inputs['Detail'].default_value=6; nz.inputs['Distortion'].default_value=1.7; n.L(ad.outputs[0],nz.inputs['Vector']); lw=n.new('LayerWeight'); lw.inputs[0].default_value=.35; fr=lw.outputs[1]; a=n.ss(nz.outputs[0],.34,.66); vein=n.ss(n.m('ABSOLUTE',n.m('SUBTRACT',nz.outputs[0],.5)),.0,.022,1,0)
    c=n.mix(a,lin('#1b0838'),lin('#6a25d0')); c=n.mix(vein,c,lin('#d9a8ff')); c=n.mix(n.ss(fr,.45,.95),c,lin('#c98cff')); di=n.new('VectorMath'); di.operation='DISTANCE'; n.L(tc.outputs['Object'],di.inputs[0]); n.L(CP.outputs[0],di.inputs[1]); GV=[]; gv=n.val(GV); vo=n.new('TexVoronoi'); vo.feature='DISTANCE_TO_EDGE'; vo.inputs['Scale'].default_value=2.6; n.L(tc.outputs['Object'],vo.inputs['Vector']); wv=n.ss(n.m('ADD',di.outputs['Value'],n.m('MULTIPLY',nz.outputs[0],.25)),n.m('SUBTRACT',gv,.25),gv,1,0); ck=n.m('MULTIPLY',n.ss(vo.outputs['Distance'],.006,.030,1,0),wv); ha=n.m('MULTIPLY',n.ss(vo.outputs['Distance'],0,.22,1,0),wv); near=n.m('MULTIPLY',n.ss(di.outputs['Value'],0,n.m('MAXIMUM',n.m('MULTIPLY',gv,.07),.02),1,0),n.ss(gv,.05,.2))
    c=n.mix(n.m('MULTIPLY',ha,.75),c,lin('#ff9a2a')); c=n.mix(n.m('MAXIMUM',ck,near),c,lin('#fff0b0')); n.L(c,em.inputs[0]); n.L(n.m('ADD',n.m('ADD',.95,n.m('MULTIPLY',vein,1.2)),n.m('ADD',n.m('MULTIPLY',ck,4),n.m('ADD',n.m('MULTIPLY',near,3),n.m('MULTIPLY',n.ss(fr,.5,1),.9)))),em.inputs[1]); o.data.materials.append(m); o.visible_shadow=False; return o,TV,GV,CP
ORB,OT,OG,OC=orb(); RNG=[]
for i in range(3):
    bpy.ops.mesh.primitive_torus_add(major_radius=1.22+.13*i,minor_radius=.010-.002*i,major_segments=128,minor_segments=8); o=bpy.context.object; o.data.materials.append((PU,PL,PU)[i]); RNG.append(o)
def orbset(c,t,g=0,cp=(0,0,-1),s=1,vis=True):
    ORB.hide_render=not vis; ORB.location=c; ORB.scale=(R0*s,)*3; OT[0].outputs[0].default_value=t; OG[0].outputs[0].default_value=g
    for i in range(3): OC.inputs[i].default_value=cp[i]
    for i,o in enumerate(RNG): o.hide_render=not vis; o.location=c; o.scale=(R0*s,)*3; o.rotation_euler=(DIR+Vector((.16*math.sin(t*.6+i*2),.10*math.cos(t*.5+i),0))).to_track_quat('Z','Y').to_euler()
    PUR.location=Vector(c)-Vector((0,-3,R0*s+3)); PUR.data.energy=13000 if vis else 0
# ───────── 조각과 먼지
FX=[]
def clearfx():
    for o in FX: d=o.data; bpy.data.objects.remove(o); (bpy.data.meshes.remove(d) if d.users==0 else None)
    FX.clear()
OCT=np.array([(1,0,0),(-1,0,0),(0,1,0),(0,-1,0),(0,0,1),(0,0,-1)],float); OF=[(0,2,4),(2,1,4),(1,3,4),(3,0,4),(2,0,5),(1,2,5),(3,1,5),(0,3,5)]
def shards(L,m):
    """L=[(위치, 굵기, 방향, 길이)] 를 한 덩어리로"""
    if not L: return
    v=[];f=[]
    for p,s,d,l in L:
        d=Vector(d); q=(d.to_track_quat('Z','Y') if d.length>1e-5 else Vector((0,0,1)).to_track_quat('Z','Y')).to_matrix(); b=len(v); M=np.array(q); v+=list((OCT*(s,s,max(s,l)))@M.T+np.array(p)); f+=[tuple(b+i for i in t) for t in OF]
    me=bpy.data.meshes.new('sh'); me.from_pydata([tuple(q) for q in v],[],f); me.materials.append(m); o=bpy.data.objects.new('sh',me); sc.collection.objects.link(o); FX.append(o)
def raw(v,f,m,smooth=True,shadow=True):
    me=bpy.data.meshes.new('fx'); me.vertices.add(len(v)); me.vertices.foreach_set('co',np.asarray(v,np.float32).ravel()); k=f.shape[1]; me.loops.add(f.size); me.loops.foreach_set('vertex_index',f.astype(np.int32).ravel()); me.polygons.add(len(f)); me.polygons.foreach_set('loop_start',np.arange(0,f.size,k,dtype=np.int32)); me.update(calc_edges=True)
    if smooth: me.polygons.foreach_set('use_smooth',np.ones(len(f),bool))
    me.materials.append(m); o=bpy.data.objects.new('fx',me); o.visible_shadow=shadow; sc.collection.objects.link(o); FX.append(o); return o
def _tor(n=96,k=8): a=np.arange(n)*2*np.pi/n; b=np.arange(k)*2*np.pi/k; A,B=np.meshgrid(a,b,indexing='ij'); q=np.arange(n*k).reshape(n,k); F=np.stack([q,np.roll(q,-1,0),np.roll(np.roll(q,-1,0),-1,1),np.roll(q,-1,1)],2).reshape(-1,4); return A.ravel(),B.ravel(),F
TA,TB,TF=_tor()
def torus(c,R,th,m,nrm=(0,0,1)):
    if R<=0 or th<=.002: return
    v=np.stack([(R+th*np.cos(TB))*np.cos(TA),(R+th*np.cos(TB))*np.sin(TA),th*np.sin(TB)],1); M=np.array(Vector(nrm).to_track_quat('Z','Y').to_matrix()); raw(v@M.T+np.array(c),TF,m,shadow=False)
bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=3,radius=1); _o=bpy.context.object; IV=np.array([tuple(q.co) for q in _o.data.vertices]); IF=np.array([tuple(q.vertices) for q in _o.data.polygons]); bpy.data.objects.remove(_o)
DM=mat('#f3e6cf',.95,.05); PF=DM.copy(); _n=N(PF); _b=PF.node_tree.nodes['Principled BSDF']; _l=_n.new('LayerWeight'); _l.inputs[0].default_value=.5; _n.L(_n.m('MULTIPLY',_n.ss(_l.outputs[1],.05,.85,1,0),.42),_b.inputs['Alpha']); _b.inputs['Emission Color'].default_value=lin('#ffe9c4'); _b.inputs['Emission Strength'].default_value=.25
def puffs(L):
    L=[q for q in L if q[1]>.03]
    if L: raw(np.concatenate([IV*q+np.array(p) for p,q in L]),np.concatenate([IF+i*len(IV) for i in range(len(L))]),PF,shadow=False)
# 공중에 멈춘 기와와 종이
DB=[]; rd=random.Random(21); TM=[mat(c,.6,.3) for c in('#d9694a','#3f9aa8','#e08a4c')]; PM=mat('#fdf8ec',.8,.1)
for i in range(64):
    if i%3: o=tbox('deb',(1,.7),(.9,.6),0,.14,TM[i%3],None,(0,0,0),bev=.03,line=.03)
    else: me=bpy.data.meshes.new('pp'); me.from_pydata([(-.5,-.35,0),(0,-.35,.09),(.5,-.35,0),(.5,.35,0),(0,.35,.09),(-.5,.35,0)],[],[(0,1,4,5),(1,2,3,4)]); me.materials.append(PM); o=bpy.data.objects.new('pp',me); sc.collection.objects.link(o)
    a=rd.uniform(0,6.28); q=rd.uniform(3.6,17); DB.append((o,Vector((math.cos(a)*q,math.sin(a)*q,rd.uniform(-9,9))),Vector((rd.uniform(-2,2),rd.uniform(-2,2),rd.uniform(-2,2))),rd.uniform(.35,.95)))
def debris(c,t,vis=True):
    for o,p,r,s in DB:
        o.hide_render=not vis or (Vector(c)+p+Vector((0,0,t*.55))-CO.location).length<5.5
        if vis: o.location=Vector(c)+p+Vector((0,0,t*.55)); o.rotation_euler=r*(1+t*.12); o.scale=(s,)*3
def show(tw,pop=True):
    for o in TOWN: o.hide_render=not tw
    for o in POP: o.hide_render=not pop
# ───────── 자세
def mix(a,b,k):
    o={}
    for n in set(a)|set(b):
        u,v=a.get(n),b.get(n)
        if n in('x','y','z'): o[n]=(u or 0)+((v or 0)-(u or 0))*k
        else: o[n]=tuple(p+(q-p)*k for p,q in zip(u or (0,0,0),v or (0,0,0)))
    return o
cl=lambda x:min(1,max(0,x)); eio=lambda x:cl(x)**2*(3-2*cl(x)); eo=lambda x:1-(1-cl(x))**3; ei=lambda x:cl(x)**3
def lerp(a,b,k): return tuple(p+(q-p)*k for p,q in zip(a,b))
def keys(t,K):
    p=K[0][1]
    for T,q,d,e in K[1:]:
        if t>T: p=mix(p,q,e((t-T)/d))
    return p
CR={'body':(22,0,0),'chest':(14,0,10),'head':(-52,0,-6),'RA':(52,10,0),'RE':(-70,0,0),'LA':(-30,-14,0),'LE':(-60,0,0),'RL':(-66,8,0),'RK':(84,0,0),'LL':(-84,-8,0),'LK':(92,0,0),'RF':(-34,0,0),'LF':(-26,0,0)}
CD=mix(CR,{'body':(44,0,0),'chest':(26,0,16),'head':(-70,0,-8),'RA':(74,14,0),'RE':(-86,0,0),'LA':(-52,-20,0),'LE':(-60,0,0),'RL':(-92,8,0),'RK':(118,0,0),'LL':(-108,-8,0),'LK':(122,0,0),'RF':(-52,0,0),'LF':(-44,0,0)},.75)
JP={'body':(-6,0,8),'chest':(-14,0,26),'head':(-24,0,-22),'RA':(46,24,0),'RE':(-104,0,0),'LA':(-140,-12,0),'LE':(-18,0,0),'RL':(34,6,0),'RK':(30,0,0),'LL':(-34,-6,0),'LK':(72,0,0),'RF':(38,0,0),'LF':(30,0,0)}
HT={'body':(-4,0,-10),'chest':(-10,0,-22),'head':(-14,0,24),'RA':(-160,4,0),'RE':(-2,0,0),'LA':(44,-26,0),'LE':(-78,0,0),'RL':(-26,8,0),'RK':(76,0,0),'LL':(30,-6,0),'LK':(34,0,0),'RF':(30,0,0),'LF':(38,0,0)}
FL={'body':(0,0,0),'chest':(-12,0,0),'head':(-20,0,0),'RA':(-6,30,0),'RE':(-26,0,0),'LA':(8,-30,0),'LE':(-24,0,0),'RL':(8,8,0),'RK':(22,0,0),'LL':(-8,-6,0),'LK':(30,0,0),'RF':(30,0,0),'LF':(34,0,0)}
FI=mix(FL,{'body':(0,0,0),'chest':(4,0,0),'head':(6,0,0),'RA':(-4,16,0),'RE':(-34,0,0),'LA':(-2,-16,0),'LE':(-34,0,0),'RL':(4,7,0),'RK':(10,0,0),'LL':(-4,-7,0),'LK':(12,0,0),'RF':(20,0,0),'LF':(20,0,0)},1)
LD={'body':(10,0,0),'chest':(10,0,0),'head':(8,0,0),'RA':(16,26,0),'RE':(-30,0,0),'LA':(16,-26,0),'LE':(-30,0,0),'RL':(-46,10,0),'RK':(74,0,0),'LL':(-26,-10,0),'LK':(56,0,0),'RF':(-38,0,0),'LF':(-40,0,0)}
ST={'body':(0,0,-6),'chest':(-3,0,-4),'head':(6,0,8),'RA':(-2,15,0),'RE':(-16,0,0),'LA':(4,-15,0),'LE':(-16,0,0),'RL':(-3,8,0),'RK':(4,0,0),'LL':(3,-8,0),'LK':(3,0,0),'RF':(-1,-8,0),'LF':(-6,8,0)}
def ground(po,flr=0):
    P.pose(po,(0,0,0),0); bpy.context.view_layer.update(); z=min(P.J[a+'F'].matrix_world.translation.z for a in 'RL')/P.root.scale[0]; po=dict(po); po['z']=po.get('z',0)+.40-z; return po
def put(po,loc,rz=0,hair=(0,0,0),coat=(0,0),tail=(0,0)):
    P.pose(po,loc,rz); P.swing(*hair); P.drape(po,coat); P.tail.rotation_euler=(math.radians(tail[0]),math.radians(tail[1]),0); bpy.context.view_layer.update()
fist=lambda:P.J['RH'].matrix_world@Vector((0,0,-.38)); headp=lambda:P.head.matrix_world@Vector((0,-.55,.62))
SH=[('jump',3.4),('hit',5.6),('white',.35),('hand',1.75),('coat',2.1),('hair',1.8),('eye',1.7),('burst',1.7),('land',4.6)]; TS=[];q_=0
for a,b in SH: TS.append((a,q_,b)); q_+=b
TOTAL=q_; NF=round(TOTAL*FPS); T0={a:b for a,b,_ in TS}
AP=Vector((10,20,58)); TX,TY,TZ=town.TW
DIR=Vector((0,-.22,.975)).normalized()
def path(s): a=Vector((TX,TY-3.6,TZ)); k=cl(s); return a.lerp(AP,k)+Vector((0,0,5.0*math.sin(k*math.pi/2)*(1-k)))
def gold(t,n,c,r=(1,3),up=6,sd=1,m=GY,s=.030,clear=1.5):
    q=random.Random(sd); L=[]
    for i in range(n):
        a=q.uniform(0,6.28); d=q.uniform(*r); v=up*q.uniform(.6,1.4); H=q.uniform(5,9); z=(q.random()*H+t*v)%H; f=math.sin(z/H*math.pi); pp=Vector(c)+Vector((math.cos(a+.3*z)*d,math.sin(a+.3*z)*d,z-H*.45)); s1,s2=s*q.uniform(.4,1.5)*f,s*q.uniform(5,16)*f*(up/6); near=0 if clear and pp.y<c[1]-.2 and abs(pp.x-c[0])<clear else cl(((pp-CO.location).length-2.6)/2.2); L.append((pp,s1*near,(0,0,1),s2*near)) if near>.05 else None
    shards(L,m)
def warm(k,s=1,l=1):
    WV[0].outputs[0].default_value=k; WS[0].outputs[0].default_value=s
    for q in WL_: q.outputs[0].default_value=l
def setup(f):
    T=f/FPS; n,t0,d=[x for x in TS if x[1]<=T+1e-6][-1]; t=T-t0; p=t/d; clearfx(); P.fwho='pop'; warm(0,1.05); SUN.data.energy=3.0; FILL.data.energy=.7; GLD.data.energy=0; RIM.data.energy=0; debris((0,0,0),0,False); G.set(0,0,0,.66,1)
    fl=math.sin(T*19)*.5+math.sin(T*31)*.5
    if n=='jump':
        show(True); po=keys(t,[(0,CR,1,eo),(1.15,CD,.34,eio),(1.52,JP,.30,eo),(2.75,HT,.55,eio)])
        if t<1.55: g=ground(po); loc=Vector((TX,TY-3.6,TZ)); put(g,loc,0,(.05*fl,.10,.02),(.05*fl,.05),(20+8*fl,0))
        else:
            u=(t-1.55)/1.85; s=1-(1-cl(u))**2.2; loc=path(s*.985); w=1-.6*u; put(po,loc,0,(.05*fl,.10,-.34*w),(.06*fl,.10*w),(-40,10*fl))
        C0=setup.C+Vector((-4,-46,3))*(1-eio(t/3.0)); orbset(C0,T*2,0); q=mixf(ex('angry'),ex('shout'),eo((t-1.5)/.15)); P.setexp(q)
        a=(TX-7.5,TY+12.5,TZ+9.5); b=(TX-5.5,TY+9.5,TZ+7.5); l=Vector(loc); k=eio((t-1.3)/1.6); c0=lerp(a,b,eio(t/1.4)); c1=tuple(l+Vector((-5.2,9.5,-3.6))); tg0=(TX+1.5,TY-12,TZ+6.6); tg1=tuple(l+Vector((.8,-4,9.5)))
        cam(lerp(c0,c1,k),lerp(tg0,tg1,k),lerp((19,),(23,),k)[0],roll=-4*k,sh=.10+(.35*math.exp(-(t-1.55)*7) if t>1.55 else 0),t=T)
        if t>1.55:
            u=t-1.55; q=random.Random(4); shards([(Vector((TX,TY-3.6,TZ))+Vector((q.gauss(0,3),q.gauss(0,3),q.uniform(1,5)*2.2*u-6*u*u+.2)),.10*q.uniform(.5,1.6),(q.random(),q.random(),1),.12) for _ in range(46)],DM); torus((TX,TY-3.6,TZ+.2),1+9*eo(u/.5),.16*(1-cl(u/.5)),DM)
    elif n=='hit':
        show(True); hk=1-math.exp(-t*1.2); po=mix(HT,{**HT,'body':(-6,0,2),'chest':(-6,0,-4),'head':(-14,0,8),'RE':(-14,0,0)},eio((t-1.2)/3)); sh=.05*math.exp(-t*2); loc=AP+Vector((math.sin(T*70)*sh,0,math.cos(T*61)*sh)); put(po,loc,0,(.06*math.sin(t*1.4),.16+.05*math.sin(t*1.1),-.16),(.10*math.sin(t*1.2),.16),(60+10*math.sin(t*1.5),12))
        F=fist(); c0=F+DIR*(R0-.18); orbset(c0,T*2-t*1.8,.15+1.15*eio(t/5.2),tuple(-DIR)); GLD.location=F-DIR*.8; GLD.data.energy=(700+300*math.sin(t*9))*(1-.75*eio((t-2)/2.5))+2600*math.exp(-t*3); PUR.data.energy=10000; G.set(0,0,.50*eio((t-1.6)/3.4),.66+.34*eio((t-.6)/2.2),1+.3*math.sin(t*8))
        for i in range(3): torus(F-DIR*(.2+i*.7),(1.0+i*1.1)+5.5*(1-math.exp(-t*(1.5-.3*i))),.10*math.exp(-t*1.0),(GW,GY,PL)[i],DIR)
        q=random.Random(9); shards([(F+(v:=Vector((q.gauss(0,1),q.gauss(0,1),q.gauss(0,1))).normalized()-DIR*.4)*q.uniform(1,9)*(1-math.exp(-t*1.1))+Vector((0,0,-.1*t)),.04*q.uniform(.4,1.7),v,.16+.7*math.exp(-t*2)) for _ in range(190)],GY)
        e=mixf(ex('shout'),ex('grit'),eio((t-1.0)/.8)); e=mixf(e,ex('smirk',o=.95,l=.25),eio((t-3.3)/.7)); P.setexp(e); h=headp(); kk=eio(t/5.0); az=math.radians(172-167*kk); el=math.radians(-15+3*kk); r=lerp((16.5,),(5.6,),eio((t-1.5)/3.4))[0]; cc=c0; m=lerp(tuple(AP+Vector((0,-.6,7.0))),tuple(h+Vector((-.1,0,.35))),eio((t-1.2)/3.4)); c=Vector(m)+Vector((math.sin(az)*math.cos(el),-math.cos(az)*math.cos(el),math.sin(el)))*r; setup.dbg=((c-cc).length,(c-Vector(h)).length); cam(c,m,lerp((23,),(34,),eio((t-1.4)/3.4))[0],roll=9-6*kk,sh=.25*math.exp(-t*4),t=T); RIM.location=c+Vector((2,0,3)); RIM.rotation_euler=(Vector(h)-RIM.location).to_track_quat('-Z','Y').to_euler(); RIM.data.energy=70; debris(AP+Vector((0,0,3)),t)
    elif n in('white','hand','coat','hair','eye'):
        show(False); orbset((0,0,900),0,vis=False); warm(1,1.12,.34 if n=='hand' else .62); SUN.data.energy=.9 if n=='hand' else 1.9; FILL.data.energy=.35; u=T-T0['white']; bob=.12*math.sin(u*1.7); up=.10+.05*math.sin(u*9)
        po=mix(FL,FI,eio((T-T0['hair'])/1.6)); put(po,(0,0,bob),0,(.05*fl,.05,.24+.05*fl),(.10*fl,.10+.05*fl),(140+14*fl,12*fl)); F=fist(); h=headp(); A=[T-T0[k] for k in('hand','coat','hair','eye')]; c_=eio(A[0]/1.5)*.42+.75*eio((A[1]+.1)/1.3); g_=1.02*eio((A[1]-.25)/1.75); h_=1.04*eio((A[2]-.15)/1.45); G.set(g_,h_,c_,1,(2.6 if n=='hand' else 1.15)+.3*math.sin(u*11)); GLD.location=(-1.5,-2.5,5+bob); GLD.data.energy=(110 if n=='hand' else 260)+110*math.sin(u*10)
        if n=='white': warm(1,2.5); show(False,False); cam((0,-12,5),(0,0,5),35)
        elif n=='hand': P.setexp('grit'); m=P.J['RE'].matrix_world@Vector((0,0,-.55)); k=eio(p); c=m+Vector((-3.6+1.1*k,-5.0+.7*k,-1.6+2.0*k)); cam(c,m+Vector((.25*k,0,.4*k)),42,roll=-14+8*k,t=T,sh=.02); gold(u,260,m-Vector((0,0,.5)),(.8,4.4),5,3)
        elif n=='coat': P.setexp('grit'); m=Vector(lerp((-1.35,-.3,5.6),(.35,-.3,4.6),eio(p)))+Vector((0,0,bob)); c=m+Vector((-3.4+4.6*eio(p),-6.6,.9-1.6*eio(p))); cam(c,m,38,roll=8-10*p,t=T,sh=.025); gold(u,300,(0,.2,4.4),(1.8,5.6),7,5)
        elif n=='hair': e=ex('calm'); e['o']=0; e['k']=0; e['ba']=-.5; P.setexp(e); m=P.head.matrix_world@Vector((0,-.1,1.0)); k=eio(p); az=math.radians(-46+40*k); r=6.6-1.3*k; c=m+Vector((math.sin(az)*r,-math.cos(az)*r,2.4-1.7*k)); cam(c,m,44,roll=-6+4*k,t=T,sh=.02); gold(u,280,m,(1.7,5.0),8,7)
        else:
            P.fwho='gold'; e=ex('angry',ba=-.8); k=eo((t-.62)/.22); e['o']=.95*k; e['l']=.42-.20*k; e['i']=1.0; P.setexp(e); m=P.head.matrix_world@Vector((0,-.58,.50)); r=3.5-.85*eio(p); cam(m+Vector((.35-.35*p,-r,.10)),m,58,roll=2-2*p,t=T,sh=.012+(.05*math.exp(-(t-.62)*9) if t>.62 else 0)); gold(u,240,m+Vector((0,1,0)),(1.6,4.4),10,9)
            if .62<t<1.15: s=(t-.62)/.53; torus(m+Vector((0,.9,0)),1.2+3.2*eo(s),.05*(1-s),GW,(0,1,0))
    elif n=='burst':
        show(True,False); c=setup.C; k=t-.42; SUN.data.energy=3.0; cam(lerp((-46,-84,40),(-50,-92,41),eo(t/1.6)),(6,14,50),25,roll=-3,sh=.5*math.exp(-max(0,k)*4) if k>0 else .03,t=T); orbset(c,T*2,1.6+t*3.5,tuple(-DIR),1+.05*math.sin(t*60)*cl(t/.4)-.10*cl(t/.42),vis=k<0)
        if k>=0:
            PUR.data.energy=0; GLD.location=c; GLD.data.energy=240000*math.exp(-k*2.4); q=random.Random(7); L=[[],[],[],[]]; D=lambda v,s:v*s*(1-math.exp(-k*2.6))/2.6
            for i in range(900):
                v=Vector((q.gauss(0,1),q.gauss(0,1),q.gauss(0,1))).normalized(); s=q.uniform(14,95); s0=R0*q.uniform(.3,1); L[i%4].append((c+v*s0+D(v,s)+Vector((0,0,-3.5*k*k)),q.uniform(.12,.62)*(1-cl(k/1.7))**.5,v if i%4<3 else Vector((q.random(),q.random(),q.random())),q.uniform(.5,3.4)*math.exp(-k*1.6)+.3))
            for l,m in zip(L,(GY,GW,PU,PL)): shards(l,m)
            for i,(R,d_,th) in enumerate(((78,0,.55),(120,.06,.38),(50,.12,.4))): s=cl((k-d_)/1.3); torus(c,R0+R*eo(s),th*(1-s),(GY,GW,PL)[i],(0,.25 if i<2 else -.5,1))
            if k<.35: bpy.ops.mesh.primitive_uv_sphere_add(radius=R0*(1.05+1.0*eo(k/.35)),location=c,segments=64,ring_count=32); o=bpy.context.object; o.data.materials.append(setup.fm); setup.fa.inputs[0].default_value=.95*(1-k/.35); FX.append(o)
    else:
        show(True); orbset((0,0,900),0,vis=False); P.fwho='gold'; G.set(1.05,1.05,1.2,1,1.0+.15*math.sin(T*9)); td=.62; z=34*(1-t/td)**1.35 if t<td else 0; po=keys(t,[(0,mix(FL,LD,.25),1,eo),(td-.10,LD,.13,eo),(td+.62,ST,.95,eio)]); g=ground(po) if t>td-.05 else po; k=t-td; w=math.exp(-max(0,k)*1.6); br=math.sin(T*2.4); put(g,(0,0,z),16*eio((k-.4)/1.2),(.035*fl,.02,(.34 if t<td else .30*w)+.07+.02*fl),(.05*fl,.06+.10*w),(40+90*w+10*fl,8*fl)); e=ex('angry',ba=-.75); e['o']*=1-.95*max(0,1-abs(((k+1.4)%3.1)-.08)/.08); P.setexp(e)
        a=eio((k-.55)/2.0); c=lerp((1.9,-7.2,.75),(4.2,-17.2,1.9),a); m=lerp((0,0,1.0),(1.0,0,4.45),a); c=Vector(c)+Vector((-1.0*eio((k-2.0)/2.2),.9*eio((k-2.0)/2.2),0)); cam(c,m,lerp((25,),(33,),a)[0],roll=-5+5*a,sh=.55*math.exp(-k*6) if k>0 else .04,t=T); GLD.location=(0,-2.6,3.4); GLD.data.energy=260+80*math.sin(T*10)+3500*math.exp(-max(0,k)*5)*(k>0)
        if k>0:
            q=random.Random(6); torus((0,0,.15),1+24*eo(k/.8),.20*(1-cl(k/.8)),GY); torus((0,0,.3),1+34*eo((k-.06)/1.0),.12*(1-cl((k-.06)/1.0)),GW); L=[]
            for i in range(210):
                an=q.uniform(0,6.28); s=q.uniform(3,19)*(1-math.exp(-k*1.9)); y_=math.sin(an)*(1.4+s); pp=(math.cos(an)*(1.4+s),y_,.15+q.uniform(.0,1.3)*(1-math.exp(-k*2))); 
                if y_>-3.2: L.append((pp,q.uniform(.45,1.15)*min(1,k*6)*(1-cl(k/2.6))**.7*(.7+.5*k)))
            puffs(L); shards([((q.gauss(0,1)*(1+7*k),q.gauss(0,1)*(1+7*k),q.uniform(3,10)*k-6*k*k+.2),.10*q.uniform(.5,1.6),(q.random(),q.random(),1),.12) for _ in range(60)],DM)
        gold(T,190 if k>0 else 60,(0,.4,4+z),(1.9,5.2),7,11,clear=2.6); gold(T,60,(0,.4,4+z),(1.8,3.6),10,12,GW,.034,2.6)
    return n
put(HT,AP); setup.C=fist()+DIR*(R0-.18)
fm=bpy.data.materials.new('fl'); fm.use_nodes=True; q=fm.node_tree; q.nodes.clear(); o=q.nodes.new('ShaderNodeOutputMaterial'); e_=q.nodes.new('ShaderNodeEmission'); e_.inputs[0].default_value=lin('#fff2c0'); e_.inputs[1].default_value=3; tr=q.nodes.new('ShaderNodeBsdfTransparent'); mx=q.nodes.new('ShaderNodeMixShader'); q.links.new(tr.outputs[0],mx.inputs[1]); q.links.new(e_.outputs[0],mx.inputs[2]); q.links.new(mx.outputs[0],o.inputs[0]); setup.fm,setup.fa=fm,mx
if __name__=='__main__':
    A=sys.argv
    if A[1]=='dry':
        for f in range(0,NF,3): setup(f)
        print('DRY OK',NF,TS)
    elif A[1]=='low':
        sc.render.resolution_x,sc.render.resolution_y=480,270; C.samples=4; os.makedirs(A[3],exist_ok=True); a0,a1=(float(A[4])*FPS,float(A[5])*FPS) if len(A)>5 else (0,NF)
        for f in range(int(a0),int(a1),int(A[2])): setup(f); sc.render.filepath=f'{A[3]}/{f:05d}.jpg'; bpy.ops.render.render(write_still=True)
    elif A[1] in('frames','mid'):
        if A[1]=='mid': sc.render.resolution_x,sc.render.resolution_y=960,540; C.samples=8
        for q in A[2:]: setup(round(float(q)*FPS)); sc.render.filepath=f'/home/claude/w/y_{float(q):05.2f}.jpg'; bpy.ops.render.render(write_still=True)
    elif A[1]=='chunk':
        k,m,d=int(A[2]),int(A[3]),A[4]; os.makedirs(d,exist_ok=True)
        for f in range(k,NF,m): setup(f); sc.render.filepath=f'{d}/{f:05d}.jpg'; bpy.ops.render.render(write_still=True); print('OK',f,flush=True)
