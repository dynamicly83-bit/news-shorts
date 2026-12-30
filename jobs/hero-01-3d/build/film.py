"""능력 검사 장면 3D 판. python3 film.py frames 장면:초 … | chunk k n 폴더 | [작게=1 환경변수 SMALL]"""
import sys,os; HERE=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,HERE)
import bpy,math,random,time,numpy as np
from mathutils import Vector
from PIL import Image,ImageDraw,ImageFont
bpy.ops.wm.read_factory_settings(use_empty=True)
from people import *
from timing import S,T0,TOTAL,NF,env,V,SR,FPS,st
SMALL=os.environ.get('SMALL'); sc=bpy.context.scene; sc.render.engine='CYCLES'; C=sc.cycles; C.samples=int(os.environ.get('SPP','8' if SMALL else '12')); C.use_denoising=True; C.max_bounces=5; C.diffuse_bounces=2; C.glossy_bounces=2; C.transparent_max_bounces=12; C.caustics_reflective=C.caustics_refractive=False; C.sample_clamp_indirect=4; C.use_adaptive_sampling=False
sc.render.resolution_x,sc.render.resolution_y=(640,360) if SMALL else (1920,1080); sc.render.use_persistent_data=True; sc.view_settings.view_transform='Standard'; sc.view_settings.look='None'; sc.render.image_settings.file_format='JPEG'; sc.render.image_settings.quality=95
w=bpy.data.worlds.new('w'); sc.world=w; w.use_nodes=True; w.node_tree.nodes['Background'].inputs[0].default_value=(.80,.87,1,1); w.node_tree.nodes['Background'].inputs[1].default_value=1.15
sc.view_settings.exposure=.02
FB,FD=(os.path.join(HERE,'..','fonts',f) for f in('BlackHanSans-Regular.ttf','DoHyeon-Regular.ttf'))
def light(kind,loc,rot,e,size=1,col=(1,1,1),ang=.05):
    L=bpy.data.lights.new(kind,kind); L.energy=e; L.color=col
    if kind=='SUN': L.angle=ang
    if kind=='AREA': L.size=size
    o=bpy.data.objects.new(kind,L); o.location=loc; o.rotation_euler=[math.radians(a) for a in rot]; sc.collection.objects.link(o); o.visible_camera=False; o.visible_glossy=False; return o
def box(x0,x1,y0,y1,z0,z1,m,bev=.0,line=0,parent=None): return tbox('box',(x1-x0,y1-y0),(x1-x0,y1-y0),z0,z1,m,parent,((x0+x1)/2,(y0+y1)/2,0),bev=bev,line=line)
def imgmat(img,emit=1):
    m=bpy.data.materials.new('img'); m.use_nodes=True; n=m.node_tree; n.nodes.clear(); o=n.nodes.new('ShaderNodeOutputMaterial'); e=n.nodes.new('ShaderNodeEmission'); t=n.nodes.new('ShaderNodeTexImage'); t.image=img; e.inputs[1].default_value=emit; n.links.new(t.outputs[0],e.inputs[0]); n.links.new(e.outputs[0],o.inputs[0]); return m,t,e
def quad(p,m):
    me=bpy.data.meshes.new('q'); me.from_pydata(p,[],[(0,1,2,3)]); uv=me.uv_layers.new(); 
    for i,c in enumerate(((0,0),(1,0),(1,1),(0,1))): uv.data[i].uv=c
    o=bpy.data.objects.new('q',me); me.materials.append(m); sc.collection.objects.link(o); return o
def glowmat(col,k=5):
    m=bpy.data.materials.new('glow'); m.use_nodes=True; n=m.node_tree; n.nodes.clear(); o=n.nodes.new('ShaderNodeOutputMaterial'); e=n.nodes.new('ShaderNodeEmission'); e.inputs[0].default_value=lin(col); e.inputs[1].default_value=k; n.links.new(e.outputs[0],o.inputs[0]); return m,e
# ───────── 검사실
ROOM=[]
def room():
    n0=set(sc.collection.objects); white=mat('#eef1f5',.55,.3); wall=mat('#e6ebf2',.6,.25); blue=mat('#7db4ee',.5,.3); dark=mat('#39455c',.5,.3); gap=mat('#aab6c6',.7,.2)
    fl=mat('#e3e8ef',.24,.4); box(-22,22,-26,13,-.3,0,fl); lm=mat('#b4bfce',.5,.2)
    for x in range(-20,22,4): box(x-.025,x+.025,-26,12,0,.004,lm)
    for y in range(-24,13,4): box(-19,19,y-.025,y+.025,0,.0045,lm)
    box(-19,19,12,12.6,0,17,wall); box(19,19.6,-26,12.6,0,17,wall); box(-22,22,-26,13,17,17.4,mat('#f0f3f7',.7,.2))
    box(-19,19,11.8,12,0,1.0,blue,.04); box(-19,19,11.72,12,1.0,1.14,white,.03)
    for x in(-15.5,-11.6,11.8,15.4): box(x-.05,x+.05,11.93,12.02,1.1,17,gap)
    for z in(5.2,): 
        for a,b in((-19,-10.2),(11,19)): box(a,b,11.93,12.02,z-.04,z+.04,gap)
    box(18.8,19,-26,12,0,1.0,blue,.04); 
    for y in(-20,-12,-4,4): box(18.9,19.02,y-.05,y+.05,1,17,gap); box(17.9,19,y+3.6,y+4.4,0,17,white,.12)
    for y in(-20,-12,-4,4): box(18.7,18.95,y+.6,y+3,6,12.5,mat('#c3d3e8',.4,.4),.1)
    # 화면 틀
    box(-9.7,10.7,11.55,12,4.7,15.6,white,.12,.02); box(-9.3,10.3,11.40,11.6,5.1,15.2,dark,.06)
    # 창
    box(-19.6,-19,-26,12.6,0,1.3,white,.05); box(-19.6,-19,-26,12.6,15.6,17,white,.05); box(-19.9,-18.4,-26,12.6,1.2,1.45,blue,.05)
    for y in range(-24,14,6): box(-19.7,-18.9,y-.28,y+.28,1.2,15.8,white,.06)
    for y in range(-21,12,6): box(-19.45,-19.25,y-.07,y+.07,1.2,15.8,gap,.02)
    # 천장 조명
    lp,_=glowmat('#ffffff',2.2)
    for x in(-9,0,9): box(x-.5,x+.5,-24,10,16.86,17.02,lp)
    # 의자와 화분
    for x in(12.6,15.4): box(x-1.2,x+1.2,9.2,11.2,1.3,1.75,blue,.12,.02); box(x-1.2,x+1.2,10.8,11.3,1.6,3.9,blue,.12,.02); box(x-1,x+1,9.6,11,0,1.35,dark,.05,.02)
    g=mat('#4d9a58',.6,.3); box(-17.4,-15.4,9.0,11,0,1.9,white,.15,.02); r=random.Random(2); H=Hair()
    for i in range(26): a=i*2.4; u=.5+r.random()*.9; H.lock([(-16.4,10,1.8),(-16.4+math.cos(a)*.5,10+math.sin(a)*.5,3.4+r.random()),(-16.4+math.cos(a)*u,10+math.sin(a)*u,4.4+r.random()*1.6),(-16.4+math.cos(a)*u*1.9,10+math.sin(a)*u*1.5,3.6+r.random()*2.2)],.42,.05,(-16.4,10,0),n=8)
    obj('plant',H.v,H.f,g,None,line=.018)
    im=bpy.data.images.load(os.path.join(HERE,'..','view.jpg')); vm,_,_=imgmat(im,1.15); q=quad([(-75,-75,-24),(-75,95,-24),(-75,95,71),(-75,-75,71)],vm); q.visible_shadow=False; q.visible_diffuse=False
    ROOM.extend(o for o in sc.collection.objects if o not in n0)
room()
light('SUN',(0,0,0),(52,0,-68),2.5,ang=.03,col=(1,.95,.86)); KEY=light('AREA',(5,-21,14),(62,0,12),2300,16,(1,.98,.96)); light('AREA',(16,-13,11),(66,0,52),1500,12,(1,.97,.93)); light('AREA',(-10,-16,9),(75,0,-30),420,9,(.86,.93,1))
# 화면
SCR=bpy.data.images.new('scr',1200,618); SM,ST,SE=imgmat(SCR,1.25); quad([(-9.1,11.36,5.28),(10.1,11.36,5.28),(10.1,11.36,15.02),(-9.1,11.36,15.02)],SM); LASTS=[None]
def screen(label,num='',col='#6ee1ff',bar=None,size=330,big=1):
    k=(label,num,col,bar and round(bar,2),size,round(big,2))
    if k==LASTS[0]: return
    LASTS[0]=k; im=Image.new('RGB',(1200,618),'#153f7a'); d=ImageDraw.Draw(im); d.rounded_rectangle([26,26,1174,592],18,outline=col,width=5); f=ImageFont.truetype(FD,84); d.text((600,100),label,font=f,fill=col,anchor='mm')
    if num:
        from PIL import ImageFilter
        f=ImageFont.truetype(FB,max(12,int(size*big))); g=Image.new('RGB',im.size,0); ImageDraw.Draw(g).text((600,325),num,font=f,fill=col,anchor='mm'); g=g.filter(ImageFilter.GaussianBlur(16)); im=Image.fromarray(np.clip(np.asarray(im).astype(int)+np.asarray(g),0,255).astype(np.uint8)); ImageDraw.Draw(im).text((600,325),num,font=f,fill='#ffffff',anchor='mm')
    if bar is not None: d=ImageDraw.Draw(im); d.rounded_rectangle([150,515,1050,545],15,fill='#2c5c9c'); d.rounded_rectangle([150,515,150+max(30,900*min(1,bar)),545],15,fill=col)
    a=np.asarray(im.convert('RGBA')).astype(np.float32)[::-1]/255; I=bpy.data.images.new('scr',1200,618); I.pixels.foreach_set(a.ravel()); I.update(); I.pack(); old=ST.image; ST.image=I; bpy.data.images.remove(old)
# 측정기
PED=empty('ped'); bpy.ops.mesh.primitive_cylinder_add(radius=1.0,depth=3.9,vertices=64,location=(0,0,1.95)); o=bpy.context.object; o.parent=PED; o.data.materials.append(mat('#e8ecf2',.35,.4)); bpy.ops.object.shade_auto_smooth()
for z,r_,h,c in((.16,1.08,.32,'#7fa9d6'),(3.55,1.04,.16,'#7fa9d6'),(3.98,1.14,.26,'#e8ecf2')): bpy.ops.mesh.primitive_cylinder_add(radius=r_,depth=h,vertices=64,location=(0,0,z)); o=bpy.context.object; o.parent=PED; o.data.materials.append(mat(c,.35,.4)); bpy.ops.object.shade_auto_smooth()
PM,PE=glowmat('#39d6ff',2); bpy.ops.mesh.primitive_cylinder_add(radius=.98,depth=.06,vertices=64,location=(0,0,4.12)); o=bpy.context.object; o.parent=PED; o.data.materials.append(PM); PL=light('POINT',(0,0,5),(0,0,0),0,col=(.35,.85,1)); PL.parent=PED; PL.data.shadow_soft_size=.6
# 인물
P={w_:Person(w_,k) for w_,k in(('girl',.95),('boy',.97),('curl',.93),('tae',1.05),('pop',1),('ins',1.02))}
KIDS={w_:[p.root]+list(p.root.children_recursive) for w_,p in P.items()}
def show(names,ped=False,rm=True):
    for w_,l in KIDS.items():
        for o in l: o.hide_render=w_ not in names
    for o in [PED]+list(PED.children): o.hide_render=not ped
    for o in ROOM: o.hide_render=not rm
# 금
def tube(pts,r,m,parent=None):
    cu=bpy.data.curves.new('tube','CURVE'); cu.dimensions='3D'; cu.bevel_depth=r; cu.bevel_resolution=2; sp=cu.splines.new('POLY'); sp.points.add(len(pts)-1)
    for a,b in zip(sp.points,pts): a.co=(*b[:3],1); a.radius=b[3] if len(b)>3 else 1
    cu.materials.append(m); o=bpy.data.objects.new('tube',cu); o.parent=parent; sc.collection.objects.link(o); return o
CM,CE=glowmat('#ff4a08',0); CMi,CEi=glowmat('#ffb347',0); x=.505; CR=[]
main=[(.10,-x,-.06,.2),(-.10,-x,.02,.8),(-.24,-x,-.05,1.2),(-.38,-x,.05,1.3),(-x,-x,.0,1.5),(-x,-.30,.09,1.4),(-x,-.14,.0,1.4),(-x,.04,.10,1.2),(-x,.20,.02,.9),(-x,.36,.10,.3)]
for pts in(main,[(-.24,-x,-.05,1),(-.18,-x,-.18,.6),(-.22,-x,-.28,.1)],[(-x,-.14,.0,1),(-x,-.20,-.14,.7),(-x,-.12,-.25,.1)],[(-x,.04,.10,1),(-x,.0,.24,.6),(-x,.08,.34,.1)]): CR+=[tube(pts,.034,CM,P['pop'].crack),tube([(a*1.05,b*1.05,c,d*.5) for a,b,c,d in pts],.021,CMi,P['pop'].crack)]
CL=light('POINT',(-.95,-.75,0),(0,0,0),0,col=(1,.35,.08)); CL.parent=P['pop'].crack
def crack(g):
    CE.inputs[1].default_value=2.0*g; CEi.inputs[1].default_value=2.2*g; CL.data.energy=95*g
    for o in CR: o.hide_render=g<=.01
# 번개, 고리, 조각
FXO=[]
def clearfx():
    for o in FXO:
        d=o.data; bpy.data.objects.remove(o)
        if d and d.users==0: (bpy.data.curves if isinstance(d,bpy.types.Curve) else bpy.data.meshes).remove(d)
    FXO.clear()
BM,BE=glowmat('#5ab4ff',9); BM2,_=glowmat('#e8f6ff',14); RM,RE_=glowmat('#58c8ff',4); GM,_=glowmat('#5bff8d',4); GY,_=glowmat('#ffd84a',3)
def bolts(c,t,n,R,up=.6,th=.05):
    r=random.Random(int(t*20)); c=Vector(c)
    for _ in range(n):
        d=Vector((r.gauss(0,1),r.gauss(0,1),abs(r.gauss(0,1))*up)).normalized(); p=[(*c,1.2)]; q=c.copy()
        for i in range(1,13): q=c+d*R*i/12*(.8+.3*r.random())+Vector((r.gauss(0,1),r.gauss(0,1),r.gauss(0,1)))*.055*R; p.append((*q,1.25-i*.1))
        FXO.append(tube(p,th,BM)); FXO.append(tube(p,th*.45,BM2))
def ring(c,p,R,m,th=.16):
    if not 0<p<1: return
    r=R*(1-(1-p)**3); bpy.ops.mesh.primitive_torus_add(major_radius=r,minor_radius=max(.004,th*(1-p)),major_segments=72,minor_segments=8,location=c); o=bpy.context.object; o.data.materials.append(m); FXO.append(o)
COL=[mat(c,.6) for c in('#ff5a50','#46beff','#ffffff','#5adc78','#ffd23c')]
def bits(c,t,n,seed=1,spread=9,g=5):
    r=random.Random(seed)
    for i in range(n):
        x,y,z=c[0]+r.uniform(-spread,spread),c[1]+r.uniform(-5,5),c[2]+r.uniform(2,13)-t*(2.2+r.random()*2.5); a=[r.uniform(0,6)+t*r.uniform(3,9) for _ in range(3)]
        me=bpy.data.meshes.new('b'); me.from_pydata([(-.16,-.08,0),(.16,-.08,0),(.16,.08,0),(-.16,.08,0)],[],[(0,1,2,3)]); me.materials.append(COL[i%5]); o=bpy.data.objects.new('b',me); o.location=(x+math.sin(t*3+i)*.3,y,z); o.rotation_euler=a; sc.collection.objects.link(o); FXO.append(o)
def embers(c,t,n):
    r=random.Random(4)
    for i in range(n):
        a=(t*(.4+r.random()*.5)+r.random())%1; bpy.ops.mesh.primitive_uv_sphere_add(radius=.018*(1-a)+.006,segments=8,ring_count=6,location=(c[0]+r.uniform(-.55,.45)+.1*math.sin(t*5+i),c[1]+r.uniform(-.75,-.5),c[2]+a*1.7)); o=bpy.context.object; o.data.materials.append(CMi); FXO.append(o)
# ───────── 자세
def mix(a,b,k):
    o={}
    for n in set(a)|set(b):
        u,v=a.get(n),b.get(n)
        if n in('x','y','z'): u=u or 0; v=v or 0; o[n]=u+(v-u)*k
        else: u=u or (0,0,0); v=v or (0,0,0); o[n]=tuple(p+(q-p)*k for p,q in zip(u,v))
    return o
def add(a,b): return {n:(a.get(n,0)+b.get(n,0) if n in('x','y','z') else tuple(p+q for p,q in zip(a.get(n,(0,0,0)),b.get(n,(0,0,0))))) for n in set(a)|set(b)}
def eio(x): x=min(1,max(0,x)); return x*x*(3-2*x)
def eo(x): x=min(1,max(0,x)); return 1-(1-x)**3
def pop(x): x=min(1,max(0,x)); return 1+2.7*(x-1)**3+1.7*(x-1)**2
def keys(t,k):
    """[(시각, 자세, 걸리는 시간, 움직임)]"""
    p=k[0][1]
    for T,q,d,e in k[1:]:
        if t>T: p=mix(p,q,e((t-T)/d))
    return p
IDLE={'RA':(0,5,0),'LA':(0,-5,0),'RE':(-8,0,0),'LE':(-8,0,0)}
def breath(t,k=1,ph=0): s=math.sin(t*3+ph); return {'chest':(1.0*s*k,0,0),'head':(-1.2*s*k,0,0),'RA':(0,1.2*s*k,0),'LA':(0,-1.2*s*k,0)}
HOPE={'chest':(4,0,0),'RA':(-26,-8,0),'LA':(-26,8,0),'RE':(-112,0,44),'LE':(-112,0,-44),'head':(-6,0,0)}
def TOUCH(lean=0): return {'chest':(8+lean,0,10),'head':(-6-lean*.5,0,-34),'RA':(-84-lean,-6,0),'RE':(0,0,0),'RH':(12,0,0),'LA':(16,-10,0),'LE':(-24,0,0),'RL':(-12,0,0),'RK':(10,0,0),'LL':(14,0,0),'LK':(8,0,0)}
WIND={'chest':(-6,0,-16),'RA':(-120,10,0),'RE':(-40,0,0),'LA':(-10,-10,0),'head':(4,0,8)}
CROSS={'chest':(-5,0,0),'head':(-6,0,0),'RA':(-50,0,15),'LA':(-50,0,-15),'RE':(-88,0,66),'LE':(-88,0,-66),'RL':(0,6,0),'LL':(0,-6,0)}
FIST={'chest':(-6,0,-8),'head':(-4,0,6),'RA':(-60,-4,0),'RE':(-96,0,0),'LA':(8,-14,0),'LE':(-40,0,0),'RL':(0,7,0),'LL':(0,-7,0)}
JOY={'chest':(-10,0,0),'head':(-10,0,0),'RA':(-168,-20,0),'LA':(-168,20,0),'RL':(-38,8,0),'RK':(62,0,0),'LL':(12,-10,0),'LK':(44,0,0)}
JOY2={'chest':(-6,0,0),'head':(-8,0,0),'RA':(-150,-38,0),'LA':(-150,38,0),'RL':(14,10,0),'RK':(40,0,0),'LL':(-40,-8,0),'LK':(66,0,0)}
CROUCH={'chest':(18,0,0),'head':(-12,0,0),'RA':(34,12,0),'LA':(34,-12,0),'RL':(-52,4,0),'RK':(92,0,0),'RF':(-40,0,0),'LL':(-52,-4,0),'LK':(92,0,0),'LF':(-40,0,0),'z':-.62}
TAB={'RA':(0,4,0),'LA':(-30,2,0),'LE':(-84,0,-44),'head':(0,0,0)}
LAUGH={'chest':(-16,0,6),'head':(-16,0,0),'RA':(-46,0,-10),'RE':(-6,0,0),'LA':(-40,4,0),'LE':(-92,0,-80),'RL':(0,7,0),'LL':(0,-7,0)}
BLAST={'chest':(10,0,20),'head':(-6,0,-18),'RA':(-94,-2,0),'RE':(0,0,0),'RH':(-80,0,0),'LA':(46,-16,0),'LE':(-96,0,0),'RL':(-34,8,0),'RK':(34,0,0),'LL':(30,-12,0),'LK':(12,0,0),'z':-.32}
SLAPW={'chest':(0,0,-28),'head':(0,0,22),'RA':(-92,46,0),'RE':(-40,0,0),'LA':(0,-6,0)}
SLAPH={'chest':(8,0,26),'head':(0,0,-20),'RA':(-86,-6,0),'RE':(-4,0,0),'LA':(14,-8,0),'LL':(10,0,0),'RL':(-10,0,0)}
HURT={'chest':(26,0,-6),'head':(-20,0,4),'RA':(-52,6,0),'RE':(-46,0,14),'LA':(38,-22,0),'LE':(-30,0,0),'RL':(-26,0,0),'RK':(30,0,0),'LL':(22,0,0),'LK':(6,0,0),'z':-.12}
def walk(t,sp=7): s=math.sin(t*sp); return {'RL':(-24*s,0,0),'RK':(26*max(0,-s)+6,0,0),'LL':(24*s,0,0),'LK':(26*max(0,s)+6,0,0),'RA':(22*s,6,0),'LA':(-22*s,-6,0),'RE':(-16,0,0),'LE':(-16,0,0),'chest':(-3,0,4*s),'z':-.05+.06*abs(math.cos(t*sp))}
def at(p,ped,rz,reach=2.86,k=1):   # 오른손이 측정판에 닿게 설 자리
    a=math.radians(rz); lx,ly=-1.45*k,-reach*k; return (ped[0]-(lx*math.cos(a)-ly*math.sin(a)),ped[1]-(lx*math.sin(a)+ly*math.cos(a)),0)
FR=[(0,0),0]
def W2(p):
    (ox,oy),th=FR; a=math.radians(th); return (ox+p[0]*math.cos(a)-p[1]*math.sin(a),oy+p[0]*math.sin(a)+p[1]*math.cos(a),p[2])
def IW(p):
    (ox,oy),th=FR; a=math.radians(-th); x,y=p[0]-ox,p[1]-oy; return (x*math.cos(a)-y*math.sin(a),x*math.sin(a)+y*math.cos(a),p[2])
CAM=bpy.data.cameras.new('c'); CO=bpy.data.objects.new('c',CAM); sc.collection.objects.link(CO); sc.camera=CO; CAM.sensor_width=36; CAM.clip_end=400
def cam(pos,tgt,lens=35,f=None,fst=4,roll=0,sh=0,t=0):
    pos=Vector(W2(pos)); tgt=Vector(W2(tgt)); f=f if f is None or isinstance(f,Vector) else W2(f); n=.02; pos+=Vector((math.sin(t*1.7)*n*3,0,math.sin(t*2.3+1)*n*2)); tgt+=Vector((math.sin(t*67)*sh,0,math.cos(t*53)*sh)); q=(tgt-pos).to_track_quat('-Z','Y').to_euler(); CO.location=pos; CO.rotation_euler=q; CO.rotation_euler.rotate_axis('Z',math.radians(roll)); CAM.lens=lens; CAM.dof.use_dof=f is not None
    if f is not None: CAM.dof.focus_distance=(Vector(f)-pos).length; CAM.dof.aperture_fstop=fst*.05
def lerp(a,b,k): return tuple(p+(q-p)*k for p,q in zip(a,b))
def mouth(e,base): return base if e<.18 else ('o1' if e<.45 else ('o2' if e<.8 else 'big'))
def blink(t,eye,ph=0): return 'closed' if (t+ph)%2.7<.10 and eye in('normal','sparkle') else eye
# 제목 글자
TT=[]
def title():
    f=bpy.data.fonts.load(FB)
    def tx(s,size,ext,z,m1,m2,bev):
        c=bpy.data.curves.new('t','FONT'); c.body=s; c.font=f; c.size=size; c.extrude=ext; c.bevel_depth=bev; c.bevel_resolution=2; c.align_x='CENTER'; c.align_y='CENTER'; o=bpy.data.objects.new('t',c); o.rotation_euler=(math.pi/2,0,0); o.location=(0,0,z); sc.collection.objects.link(o); c.materials.append(m1); return o
    e=empty('title'); a=tx('팝콘 히어로',4.6,.35,1.0,mat('#ffffff',.35,.5),None,.05); a.location.y=-.62; b=tx('팝콘 히어로',4.6,.50,1.0,mat('#3a1512',.5,.4),None,.26); b.location.y=.34; c=tx('출력 0의 시작',1.35,.14,-2.7,mat('#d42a22',.4,.4),None,.04)
    bpy.ops.mesh.primitive_plane_add(size=120,location=(0,14,0),rotation=(math.pi/2,0,0)); bp=bpy.context.object; m,_=glowmat('#ffc21f',.95); bp.data.materials.append(m)
    ray,_=glowmat('#ffd95a',1.0); v=[];fc=[]
    for i in range(16): u=i/16*2*math.pi; d=math.pi/32; k=len(v); v+=[(0,13.6,0),(math.cos(u-d)*60,13.6,math.sin(u-d)*60),(math.cos(u+d)*60,13.6,math.sin(u+d)*60)]; fc.append((k,k+1,k+2))
    me=bpy.data.meshes.new('ray'); me.from_pydata(v,[],fc); me.materials.append(ray); ro=bpy.data.objects.new('ray',me); sc.collection.objects.link(ro)
    c.location.y=-.5; g=tx('출력 0의 시작',1.35,.12,-2.7,mat('#fff6e0',.4,.4),None,.12); g.location.y=.0
    for o in(a,b,c,g): o.parent=e
    e.location=(0,-200,0); bp.location.y=-186; ro.location.y=-200; TT.extend([e,a,b,c,bp,ro,g])
title()
# ───────── 장면
def setup(f):
    T=f/FPS; s=[q for q in S if q['t0']<=T+1e-6][-1]; t=T-s['t0']; d=s['d']; p=t/d; e=env[f]; n=s['n']; v=t-s['a']; vd=len(V[s['l']])/SR if s['l'] else 0; clearfx(); crack(0); KEY.data.energy=2300; FR[:]=[(-3,-2),54] if n in('hook','smug1','smug2','hope','joy','exam','blank','laugh','pose','slap','arm','arm2') else [(0,0),0]; PL.data.energy=0; PE.inputs[1].default_value=1.6; SE.inputs[1].default_value=1.25
    nod={'head':(-5*e*abs(math.sin(t*13)),0,2.5*math.sin(t*5)*min(1,e*2))}
    for o in TT: o.hide_render=n!='title'
    X=lambda w_,po,loc,rz,**fc: (P[w_].pose(po,W2(loc),rz+FR[1]),P[w_].setface(**fc))
    if n=='hook':
        show(['pop']); u=(t%.92)/.92; j=max(0,math.sin((u-.16)/.68*math.pi)) if .16<u<.84 else 0; po=mix(CROUCH,mix(JOY,JOY2,.5+.5*math.sin(t*9)),eo(j*2.2)); po['z']=po.get('z',0)+2.0*j if j>0 else po.get('z',0)
        X('pop',po,(0,0,0),lerp((-16,),(16,),p)[0],eye='wide' if t<.1 else 'happy' if v>1.2 else 'sparkle',brow=.5,mouth=mouth(e,'big' if v<vd else 'o2')); a=math.radians(-22+34*eio(p)); cam((math.sin(a)*11.5,-math.cos(a)*11.5,3.6),(0,0,5.0+.9*j),27,t=t,roll=-3+5*p); screen('초능력 검사')
    elif n=='line':
        show(list(P)); screen('초능력 검사'); names=['girl','boy','curl','tae','pop']; po=[IDLE,add(IDLE,{'head':(8,0,0)}),IDLE,CROSS,HOPE]; fa=[dict(eye='normal',brow=-.3,mouth='flat'),dict(eye='normal',brow=.8,mouth='flat',look=-.5),dict(eye='normal',brow=.4,mouth='o1'),dict(eye='fierce',brow=-1,mouth='smirk'),dict(eye='sparkle',brow=.8,mouth=mouth(e,'smile'))]
        for i,w_ in enumerate(names):
            hop=max(0,math.sin((t-.10*i)/.36*math.pi)) if 0<t-.10*i<.36 else 0; q=add(po[i],breath(t,1,i)); q['z']=q.get('z',0)+.55*hop
            if w_=='pop': q=add(q,nod)
            X(w_,q,(-8.0+i*3.95,1.2-.25*abs(i-2),0),[14,8,0,-8,-14][i],**{**fa[i],'eye':blink(t,fa[i]['eye'],i*.6)})
        X('ins',TAB,(14.4,5,0),-30,eye='normal',brow=0,mouth='smile'); k=eio(p); cam(lerp((-11.5,-9.0,3.4),(1.6,-18.0,5.6),k),lerp((-6.2,1,5.4),(.6,1,4.9),k),29,t=t)
    elif n in('girl','boy','taeo'):
        big=n=='taeo'; tr={'girl':.3,'boy':.28,'taeo':.42}[n]; val={'girl':320,'boy':510,'taeo':2400}[n]; cnt={'girl':.35,'boy':.32,'taeo':.55}[n]; u=(t-tr)/cnt; hit=t-tr; ped=(1.0,-1.5); PED.location=(*ped,0); w_={'girl':'girl','boy':'boy','taeo':'tae'}[n]
        if big and t>s['a']+.02:
            show(['ins']); q=add(add(TAB,{'chest':(-9*eo(v/.15),0,0),'head':(2,0,0),'RA':(-60*eo(v/.2),4,0),'RE':(-90*eo(v/.2),0,-20)}),nod); X('ins',q,(4,3,0),8,eye='wide',brow=1,mouth='gasp' if e<.35 else mouth(e,'gasp')); screen('출력 측정','2,400',bar=.92,size=300); fl=.5+.5*math.sin(t*40); PL.data.energy=0
            cam(lerp((5.4,-6.8,6.3),(5.0,-5.6,6.4),eo(v/.25)*.7+.3*p),(4,3,6.2),40,(4,2,6.5),3.2,roll=-4,t=t,sh=.05*max(0,1-v*2)); bolts((-1.5,-1,4.4),t,2,3,th=.03) if v<1.4 and fl>.4 else None
            return n
        show([w_,'ins'] if not big else [w_,'ins','girl','boy'],True); rz={'girl':80,'boy':80,'taeo':80}[n]; kk=P[w_].root.scale[0]; loc=at(w_,ped,rz,2.9,kk); a=keys(t,[(0,WIND if big else mix(IDLE,WIND,.6),1,eo),(tr-.13,TOUCH(8 if big else 0),.13,lambda x:x*x if x<1 else 1),(tr,TOUCH(3 if big else 0),.25,pop)]); a=add(a,breath(t,.6)); hy=hit>0
        X(w_,a,loc,rz,**({'girl':dict(eye='normal',brow=-.4,mouth='flat' if hit<.4 else 'smile'),'boy':dict(eye='shut' if hit<.4 else 'normal',brow=.8,mouth='clench' if hit<.4 else 'smile'),'taeo':dict(eye='fierce',brow=-1,mouth='grin')}[n]))
        kick=eo(hit/.25)*max(0,1-hit*.8) if big and hy else 0; X('ins',add(add(TAB,{'chest':(-14*kick,0,0)}),{'head':(-5*e*abs(math.sin(t*13)),0,0)}),(8.0,2.5,0),-32,eye='wide' if big and hy else blink(t,'normal'),brow=0,mouth=mouth(e if not big else 0,'smile' if not kick else 'gasp'))
        if big:
            for z_,(x_,y_) in(('girl',(-8.2,4)),('boy',(-5.4,6.2))): X(z_,add(IDLE,{'chest':(-18*kick,0,0),'RA':(-70*kick,10,0),'LA':(-70*kick,-10,0)}),(x_,y_+kick*.8,0),30,eye='wide' if hy else 'normal',brow=.8,mouth='gasp' if hy else 'flat')
        num=int(val*eo(u)) if u>0 else 0; screen('출력 측정',f'{num:,}',bar=(val/2600)*eo(u) if u>0 else 0,size=300 if big else 340,big=1+.10*max(0,1-abs(u-1)*4)*(u>0)); PE.inputs[1].default_value=1.6+(9 if big else 4)*max(0,1-hit/.6)*hy; PL.data.energy=(1800 if big else 260)*max(0,1-hit/.7)*hy
        c=(ped[0],ped[1],4.2); ring(c,hit/.5,3.6 if big else 3.2,RM,.07)
        if big and hy: ring((c[0],c[1],.15),(hit-.05)/.6,16,RM,.14); bolts(c,t,8,5.5,th=.06)
        if n=='girl': cam(lerp((5.5,-14.2,4.6),(2.8,-14.8,5.2),eio(p)),(1.5,1,5.9),29,t=t,sh=.05*max(0,1-hit/.25)*hy)
        elif n=='boy': cam(lerp((3.0,-15.0,6.6),(4.6,-13.0,5.8),eio(p)),(1.2,1,5.6),30,t=t,sh=.05*max(0,1-hit/.25)*hy)
        else: cam(lerp((3.6,-11.5,2.6),(1.2,-14.4,3.2),eo(p*1.6)),(1.7,0,6.0),26,roll=4,t=t,sh=.45*max(0,1-hit/.45)*hy)
    elif n=='smug1':
        show(['tae','girl','boy']); q=mix(walk(t,8.5),CROSS,eio((t-1.05)/.35)); q=add(q,nod); y=lerp((2.2,),(-1.2,),min(1,t/1.2))[0]; X('tae',q,(0,y,0),6,eye='fierce',brow=-1,mouth=mouth(e,'smirk')); screen('출력 측정','510')
        X('girl',IDLE,(-6.5,4.5,0),30,eye='normal',brow=0,mouth='flat'); X('boy',IDLE,(6.4,5,0),-28,eye='normal',brow=.6,mouth='flat'); cam(lerp((-2.6,-10.8,4.6),(-1.5,-9.0,5.6),eio(p)),(0,-1,6.0),34,(0,y-.8,6.4),4,roll=2,t=t)
    elif n=='smug2':
        show(['tae','ins']); q=add(mix(TOUCH(),FIST,pop(t/.35)),add(nod,breath(t,.6))); X('tae',q,(0,0,0),-6,eye='fierce',brow=-1,mouth=mouth(e,'grin')); X('ins',TAB,(7,5,0),-30,eye='wide',brow=1,mouth='o1'); screen('출력 측정','2,400',bar=.92,size=300)
        h=P['tae'].J['RH']; bpy.context.view_layer.update(); c=h.matrix_world.translation; bolts(c,t,3,1.1,1,th=.022); PL.parent=None; PL.location=c+Vector((.8,-.6,.4)); PL.data.energy=170+60*math.sin(t*50); cam(lerp((-3.4,-8.6,3.0),(-2.4,-7.6,3.6),eio(p)),(.1,0,6.0),31,(0,-.8,6.4),4,roll=-4,t=t)
    elif n=='hope':
        show(['pop','curl']); q=add(HOPE,{'chest':(0,0,2.5*math.sin(t*9)),'z':-.03+.03*math.sin(t*14)}); X('pop',q,(0,0,0),8,eye=blink(t+1.6,'sparkle'),brow=1,mouth='flat'); X('curl',IDLE,(5,4.4,0),-26,eye='normal',brow=.3,mouth='smile'); screen('출력 측정'); cam(lerp((2.4,-9.8,5.6),(1.0,-7.0,6.2),eio(p)),(0,-.3,6.1),36,(0,-.8,6.6),3.6,t=t)
    elif n in('touch','ok'):
        ok=n=='ok'; ped=(1.0,-1.5); PED.location=(*ped,0); rz=80; show(['pop','ins','tae'],True); q=TOUCH(6); tr={'chest':(.8*math.sin(t*60),0,.8*math.sin(t*47)),'RA':(.6*math.sin(t*55),0,0)}
        if ok: q=add(TOUCH(2),{'head':(-12*eo(t/.2),0,-34*eo(t/.25))})
        else: q=add(keys(t,[(0,mix(IDLE,WIND,.5),1,eo),(.04,TOUCH(6),.16,eo)]),tr)
        X('pop',q,at('pop',ped,rz,3.0),rz,eye='shut' if not ok or t<.25 else 'wide',brow=1 if ok else -.4,mouth='clench' if not ok or t<.25 else 'o1'); X('ins',add(TAB,nod if ok else {}),(8.0,2.5,0),-32,eye=blink(t,'normal'),brow=.5 if ok else 0,mouth=mouth(e if ok else 0,'smile')); X('tae',CROSS,(-8.4,4.4,0),30,eye='fierce',brow=-1,mouth='smirk')
        PE.inputs[1].default_value=2.4+1.4*math.sin(t*12); PL.data.energy=130+60*math.sin(t*12)
        if ok:
            screen('능력 반응','있음!','#78ff96',big=pop(t/.22),size=300); ring((ped[0],ped[1],4.2),t/.6,7,GM,.1); PL.data.color=(.4,1,.55); cam(lerp((-6.0,-11.5,8.4),(-4.4,-10.6,7.8),eio(p)),(1.4,6,7.4),27,t=t,sh=.10*max(0,1-t/.3))
        elif t<1.25: screen('측정 중','.'*(1+int(t*5)%3),bar=min(.95,p*1.05)); cam(lerp((5.0,-14.6,4.4),(2.8,-14.2,4.8),eio(t/1.25)),(.6,0,5.6),30,t=t)
        else: screen('측정 중','.'*(1+int(t*5)%3),bar=min(.95,p*1.05)); u=(t-1.25)/(d-1.25); cam(lerp((2.4,-8.0,5.2),(1.9,-7.0,5.6),u),(-1.2,0,6.1),34,(-1.5,-.4,6.5),4,roll=3,t=t)
    elif n=='joy':
        show(['pop','curl','ins']); u=(t%.66)/.66; j=max(0,math.sin(u*math.pi)); k=int(t/.66); q=mix(CROUCH,JOY if k%2 else JOY2,eo(j*2.4)); q['z']=(q.get('z',0) if j<.05 else 0)+1.7*j; q=add(q,nod); X('pop',q,(0,-2,0),(eio(t/.66)*360 if t<.66 else 0)+math.sin(t*5)*8,eye='happy' if k%2 else 'sparkle',brow=.6,mouth='big'); X('curl',mix(IDLE,{'RA':(-70,-10,0),'LA':(-70,10,0),'RE':(-60,0,30),'LE':(-60,0,-30)},1),(-6,3.4,0),24,eye='happy',brow=.5,mouth='o2'); X('ins',TAB,(7.6,3.4,0),-26,eye='normal',brow=.4,mouth='smile'); screen('능력 반응','있음!','#78ff96',size=300); bits(W2((0,-1,3)),t,110)
        a=math.radians(26-44*eio(p)); cam((math.sin(a)*12.5,-2-math.cos(a)*12.5,3.2),(0,-1,5.9+.35*j),27,roll=3-5*p,t=t)
    elif n=='exam':
        show(['ins']); q=add(TAB,{'head':(14*eio(t/.25),0,-4)}); X('ins',add(q,nod),(0,0,0),-4,eye=blink(t+.9,'normal'),brow=.6,mouth=mouth(e,'flat'),look=0); screen('출력 측정','...'); cam(lerp((-1.2,-9.0,6.0),(-.8,-7.8,6.2),p),(0,0,6.1),38,(0,-.8,6.5),3.4,t=t)
    elif n=='zero':
        show(['pop'],True); PED.location=(1,-1.5,0); X('pop',add(IDLE,{'head':(-14,0,0)}),(-5.0,-2.5,0),160,eye='wide'); land=.95; k=t-land
        if k<0: screen('출력',f'{random.Random(f).randint(0,9999):04d}',size=370)
        else: screen('출력','0','#ff786e',big=1+.4*max(0,1-k/.16),size=420)
        cam(lerp((-4.6,-9.5,6.4),(-1.0,-3.2,8.6),eio(t/1.0)) if k<0 else lerp((-1.0,-3.2,8.6),(.2,-1.6,9.6),eo(k/1.6)),(.5,11.5,9.9) if k>=0 else lerp((0,11.5,9.2),(.5,11.5,9.9),eio(t)),27,t=t,sh=.16*max(0,1-k/.3) if k>=0 else 0)
    elif n=='blank':
        show(['pop','ins']); X('pop',add(IDLE,{'head':(0,0,0)}),(0,0,0),0,eye='dot',brow=.7,mouth='o1' if e>.2 else 'flat'); X('ins',TAB,(5.4,4.5,0),-30,eye='normal',brow=1,mouth='flat'); screen('출력','0','#ff786e',size=420); k=eo(t/.16); cam(lerp((0,-13,6.2),(0,-6.6,6.6),k*.9+.1*p),(0,0,6.45),40,(0,-.8,6.6),4,t=t)
    elif n=='laugh':
        show(['tae','pop','girl']); b=math.sin(t*17)*(.35+.65*e); q=add(LAUGH,{'chest':(-4*b,0,0),'head':(-5*b,0,0),'LA':(0,3*b,0),'z':.05*abs(b)}); q=add(q,{'head':(0,0,-26)}); X('tae',q,(-.6,0,0),54,eye='happy',brow=.3,mouth='big' if e>.25 or v>vd else 'o2'); X('pop',add(IDLE,{'head':(14,0,0),'chest':(8,0,0)}),(5.6,.6,0),-46,eye='dot',brow=1,mouth='flat'); X('girl',IDLE,(-6,4.6,0),36,eye='normal',brow=.6,mouth='flat'); screen('출력','0','#ff786e',size=420); cam(lerp((3.4,-10.6,3.2),(1.6,-10.2,3.8),eio(p)),(1.1,0,5.9),29,roll=-5+3*p,t=t)
    elif n=='pose':
        q_=v-vd; scr=screen('출력','0','#ff786e',size=420); show(['pop','tae','ins']); X('tae',CROSS,(-7.5,4,0),30,eye='fierce',brow=-.4,mouth='smirk'); X('ins',TAB,(7.8,4,0),-30,eye='normal',brow=1,mouth='flat')
        k0=v-.55; q=keys(t,[(0,add(IDLE,{'RA':(-60,0,0),'LA':(-60,0,0),'RE':(-30,0,0),'LE':(-30,0,0)}),1,eo),(.35,add(WIND,{'RL':(-10,0,0)}),.22,eio),(.62,BLAST,.14,pop)]); tr=.9*(0<k0 and q_<0); q=add(q,{'chest':(tr*math.sin(t*60),0,0),'RA':(tr*math.sin(t*50),0,0)})
        if q_>.62: q=mix(BLAST,add(IDLE,{'head':(6,0,0)}),eio((q_-.72)/.3)); 
        X('pop',q,(0,-1,0),0 if q_<=0 else -34,eye='fierce' if q_<.25 else 'dot',brow=-1 if q_<.25 else .8,mouth=('big' if k0>0 else mouth(e,'o2')) if q_<0.02 else 'flat')
        if q_<=0: cam(lerp((-2.4,-8.6,5.0),(-2.0,-7.4,4.9),eo(k0/.3)),(-.6,-1,5.5),21,roll=4,t=t,sh=.10*(0<k0))
        else: cam(lerp((0,-20,5.6),(0,-19.4,5.6),q_/1.3),(0,0,5.6),31,t=t)
    elif n=='slap':
        ht=s['a']+.12; k=t-ht; show(['tae','pop']); screen('출력','0','#ff786e',size=420); q=keys(t,[(0,SLAPW,1,eo),(ht-.10,SLAPH,.12,lambda x:min(1,x)**2),(ht+.35,add(SLAPH,{'RA':(30,0,0)}),.4,eio)]); X('tae',add(q,nod),(-3.2,.9,0),66,eye='fierce',brow=-.6,mouth=mouth(e,'grin')); h=mix(add(IDLE,{'head':(12,0,0)}),HURT,pop(k/.16)) if k>0 else add(IDLE,{'head':(12,0,0)}); X('pop',h,(.75+.8*eo(k/.2) if k>0 else .75,-.5,0),52,eye='wink' if k>0 else 'dot',brow=.6,mouth='clench' if k>0 else 'flat')
        crack(.0 if k<.12 else .55*max(0,1-(k-.12)/.5)); cam(lerp((-.4,-13.2,5.0),(1.2,-11.0,5.0),eo(max(0,k)/.6)),(-.3+eo(max(0,k)/.5)*.8,0,5.3),31,roll=2,t=t,sh=.22*max(0,1-k/.25) if k>0 else 0)
    elif n in('arm','arm2'):
        base=T0['arm']; w1=T-base; tot=st('arm')['d']+st('arm2')['d']; ig=st('arm2')['t0']-base-.55; g=0 if w1<ig else min(1,(w1-ig)/.12)*(.75+.25*math.sin((w1-ig)*9)); show(['pop','tae','ins','girl']); screen('출력','0','#ff786e',size=420); u=w1/tot
        q=add(add(IDLE,{'chest':(6,0,0),'head':(12,0,0)}),breath(w1,.8)); 
        if w1>ig: q=add(q,{'head':(10*eio((w1-ig)/.5),0,18*eio((w1-ig)/.5)),'RA':(-9*eio((w1-ig)/.5),0,0)})
        X('pop',q,(0,0,0),12,eye='dot' if w1<ig else 'wide',brow=1,mouth='flat' if w1<ig else 'o1'); X('tae',walk(w1,6),(4.4+w1*.35,5.5+w1*.5,0),160,eye='happy'); X('ins',TAB,(8.8,7,0),-30,eye='normal'); X('girl',walk(w1+1,6),(1.9+w1*.3,7+w1*.4,0),165,eye='normal'); bpy.context.view_layer.update(); c=P['pop'].crack.matrix_world.translation; crack(g*1.0)
        if g>0: embers(c,w1-ig,26)
        KEY.data.energy=1200; ci=IW(c); A,B=(-5.0,-9.8,5.0),(ci[0]-1.9,ci[1]-3.5,ci[2]+.55); k=eio(min(1,u*1.15)); cam(lerp(A,B,k),lerp((-.7,0,5.0),(ci[0]+.10,ci[1],ci[2]+.10),eio(min(1,u*1.5))),36,c,lerp((4,),(2.6,),k)[0],t=w1)
    elif n=='title':
        show([],rm=False); a=math.radians(lerp((-26,),(5,),eo(t/.55))[0]+t*2); z=1+.9*(1-eo(t/.3)); cam((math.sin(a)*22*z,-200-math.cos(a)*22*z,-1.5),(0,-200,-.1),33,roll=-3); TT[3].hide_render=TT[6].hide_render=t<.35; TT[6].scale=(pop((t-.35)/.2),)*3 if t>.35 else (0,0,0); TT[3].scale=(pop((t-.35)/.2),)*3 if t>.35 else (0,0,0); TT[5].rotation_euler=(0,t*.25,0)
    if n!='ok': PL.data.color=(.35,.85,1)
    if n!='smug2' and PL.parent is None: PL.parent=PED; PL.location=(0,0,5)
    return n
if __name__=='__main__':
    if sys.argv[1]=='dry':
        for f in range(0,NF,2): setup(f)
        print('DRY OK'); sys.exit()
    if sys.argv[1]=='frames':
        for a in sys.argv[2:]:
            n,q=a.split(':'); f=round((st(n)['t0']+float(q))*FPS); t0=time.time(); setup(f); sc.render.filepath=f'/home/claude/w/r_{n}_{q}.jpg'; bpy.ops.render.render(write_still=True); print('OK',a,round(time.time()-t0,1),flush=True)
    else:
        k,m,d=int(sys.argv[2]),int(sys.argv[3]),sys.argv[4]; os.makedirs(d,exist_ok=True)
        for f in range(k,NF,m):   # 고르게 나눠 가진다
            t0=time.time(); setup(f); sc.render.filepath=f'{d}/{f:05d}.jpg'; bpy.ops.render.render(write_still=True); print('OK',f,round(time.time()-t0,1),flush=True)
