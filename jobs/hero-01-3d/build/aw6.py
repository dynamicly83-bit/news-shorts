"""각성 4초 (6판). 효과를 덧그리지 않고 장면 안의 3D 물체로 만든다.
사용: python3 aw6.py mid 장… | chunk k m 폴더 | range a b 폴더"""
import sys; A_=sys.argv[:]; sys.argv=[A_[0]]
import ep1, bmesh
from ep1 import bpy,math,random,np,Vector,sc,C,CAM,CO,P,G,hero,SUN,FILL,GLD,light,ex,mixf,mix,cl,eio,eo,FPS,ground
ep1.setup(672)
for o in [ep1.ORB]+list(ep1.RNG)+list(ep1.FX)+[q[0] for q in ep1.DB]: o.hide_render=True
NFR=120; BURST=42; HT,RM=11.6,3.3
def camset(pos,tgt,lens,roll=0):
    pos,tgt=Vector(pos),Vector(tgt); CO.location=pos; CO.rotation_euler=(tgt-pos).to_track_quat('-Z','Y').to_euler(); CO.rotation_euler.rotate_axis('Z',math.radians(roll)); CAM.lens=lens; CAM.dof.use_dof=False
# ───────── 재질
def M(t,op,a,b=None,c=None,clamp=False):
    n=t.nodes.new('ShaderNodeMath'); n.operation=op; n.use_clamp=clamp
    for i,v in enumerate((a,b,c)):
        if v is None: continue
        if isinstance(v,bpy.types.NodeSocket): t.links.new(v,n.inputs[i])
        else: n.inputs[i].default_value=v
    return n.outputs[0]
def SS(t,a,b,x): return M(t,'DIVIDE',M(t,'SUBTRACT',x,a),b-a,clamp=True)
def val(t,L): n=t.nodes.new('ShaderNodeValue'); L.append(n); return n.outputs[0]
def emat(name):
    m=bpy.data.materials.new(name); m.use_nodes=True; t=m.node_tree; t.nodes.clear(); o=t.nodes.new('ShaderNodeOutputMaterial'); mx=t.nodes.new('ShaderNodeMixShader'); tr=t.nodes.new('ShaderNodeBsdfTransparent'); em=t.nodes.new('ShaderNodeEmission'); t.links.new(tr.outputs[0],mx.inputs[1]); t.links.new(em.outputs[0],mx.inputs[2]); t.links.new(mx.outputs[0],o.inputs[0]); return m,t,mx,em
def rgb(t,f,a,b): q=t.nodes.new('ShaderNodeMix'); q.data_type='RGBA'; t.links.new(f,q.inputs[0]); q.inputs[6].default_value=(*a,1); q.inputs[7].default_value=(*b,1); return q.outputs[2]
def attr(t,n): q=t.nodes.new('ShaderNodeAttribute'); q.attribute_name=n; return q.outputs['Fac']
TV=[];TA=[];TE=[]
def veilmat():
    """기운의 옅은 막: 위로 빠르게 흐르는 결"""
    m,t,mx,em=emat('veil'); tc=t.nodes.new('ShaderNodeTexCoord'); mp=t.nodes.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value=(1.5,1.5,.20); cb=t.nodes.new('ShaderNodeCombineXYZ'); t.links.new(val(t,TV),cb.inputs[2]); t.links.new(cb.outputs[0],mp.inputs['Location']); t.links.new(tc.outputs['Object'],mp.inputs['Vector'])
    nz=t.nodes.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value=1.0; nz.inputs['Detail'].default_value=3; nz.inputs['Roughness'].default_value=.6; t.links.new(mp.outputs[0],nz.inputs['Vector'])
    uv=t.nodes.new('ShaderNodeSeparateXYZ'); t.links.new(tc.outputs['UV'],uv.inputs[0]); s=uv.outputs[1]
    g=M(t,'ADD',M(t,'MULTIPLY',M(t,'POWER',M(t,'SUBTRACT',1,s,clamp=True),.5),.55),.22); k=M(t,'ADD',g,M(t,'MULTIPLY',M(t,'SUBTRACT',nz.outputs[0],.5),1.5))
    body=SS(t,.42,.58,k); core=SS(t,.78,.90,k); a=M(t,'ADD',M(t,'MULTIPLY',body,.13),M(t,'MULTIPLY',core,.34))
    geo=t.nodes.new('ShaderNodeNewGeometry'); a=M(t,'MULTIPLY',a,M(t,'ADD',.22,M(t,'MULTIPLY',geo.outputs['Backfacing'],.78))); a=M(t,'MULTIPLY',a,val(t,TA),clamp=True)
    t.links.new(a,mx.inputs[0]); t.links.new(rgb(t,core,(1,.70,.13),(1,.90,.40)),em.inputs[0]); t.links.new(val(t,TE),em.inputs[1]); return m
def blademat():
    m,t,mx,em=emat('blade'); t.links.new(attr(t,'a'),mx.inputs[0]); t.links.new(rgb(t,attr(t,'h'),(1,.68,.12),(1,.92,.45)),em.inputs[0]); t.links.new(val(t,TE),em.inputs[1]); return m
def flatmat(name,col,e): m,t,mx,em=emat(name); t.links.new(attr(t,'a'),mx.inputs[0]); em.inputs[0].default_value=(*col,1); em.inputs[1].default_value=e; return m
def obj(name,mat):
    me=bpy.data.meshes.new(name); o=bpy.data.objects.new(name,me); sc.collection.objects.link(o); me.materials.append(mat); o.visible_shadow=False; o.visible_diffuse=False; o.visible_glossy=False; return o
def fill(o,V,F,**at):
    me=o.data; me.clear_geometry()
    if len(V)==0: return
    me.from_pydata([tuple(v) for v in V],[],[tuple(f) for f in F])
    for k,a in at.items(): me.attributes.new(k,'FLOAT','POINT').data.foreach_set('value',np.asarray(a,np.float32))
    me.update()
# ───────── 물방울 모양
def prof(s):
    s=np.asarray(s,float); s0=.26; lo=.74+.26*np.sin(np.pi/2*np.clip(s/s0,0,1)); hi=np.clip(1-(s-s0)/(1-s0),0,1)**.78; return RM*np.where(s<s0,lo,hi)
def surf(th,s,k=1.0): r=prof(s)*k; return np.stack([r*np.cos(th),r*np.sin(th),np.asarray(s)*HT],-1)
VEIL=[]
for i,(k,spd) in enumerate(((1.0,1.0),(.78,1.5))):
    o=obj('veil%d'%i,veilmat()); nt,ns=72,48; th,s=np.meshgrid(np.arange(nt)/nt*2*np.pi,np.linspace(0,1,ns),indexing='ij'); V=surf(th,s,k).reshape(-1,3); q=np.arange(nt*ns).reshape(nt,ns); F=np.stack([q[:,:-1],np.roll(q,-1,0)[:,:-1],np.roll(q,-1,0)[:,1:],q[:,1:]],-1).reshape(-1,4)
    o.data.from_pydata([tuple(v) for v in V],[],[tuple(f) for f in F]); uvl=o.data.uv_layers.new(name='UVMap'); sv=s.reshape(-1); uvl.data.foreach_set('uv',np.stack([np.zeros(len(o.data.loops)),sv[[l.vertex_index for l in o.data.loops]]],1).reshape(-1)); [setattr(p,'use_smooth',True) for p in o.data.polygons]; VEIL.append((o,spd))
BL=obj('blades',blademat()); BT=obj('bolts',flatmat('bolt',(1,.98,.80),6)); RG=obj('ring',flatmat('ring',(1,.90,.50),2.2)); DU=obj('dust',None) if 0 else None
def ribbon(V,F,A,Hh,P_,W_,n1,n2,a,h):
    """가운데 선 P_ 를 따라 서로 수직인 띠 두 장"""
    for nn in (n1,n2):
        b=len(V)
        for p,w_,d in zip(P_,W_,nn): V.append(p+d*w_); V.append(p-d*w_); A+= [a,a]; Hh+=[h,h]
        for j in range(len(P_)-1): F.append((b+2*j,b+2*j+1,b+2*j+3,b+2*j+2))
def blades(tt,S,amount,campos,speed=1.0):
    V=[];F=[];A=[];Hh=[]; N=int(170*amount); u=np.linspace(0,1,9)
    for i in range(N):
        r0=random.Random(i*7+11); T=tt*r0.uniform(2.6,4.6)*speed+r0.random(); c=int(T); ph=T-c; r=random.Random(i*131+c*17); th=r.uniform(0,6.283); big=r.random()<.45; k=r.choice((.62,.80,1.0,1.0,1.08)); sa=r.uniform(-.02,.80)**1.0+ph*.16; ln=(r.uniform(.28,.46) if big else r.uniform(.12,.24)); s=np.clip(sa+ln*u,0,1)
        tw=r.uniform(-.25,.25); p=surf(th+tw*u,s,k)*S; nrm=np.stack([np.cos(th+tw*u),np.sin(th+tw*u),np.full(9,.35)],-1); peel=(r.uniform(.5,1.6) if k>=1 else .2)*S; p=p+nrm*(peel*u[:,None]**2.2)
        if sa+ln>1.02: continue
        tang=np.stack([-np.sin(th+tw*u),np.cos(th+tw*u),np.zeros(9)],-1); w_=(r.uniform(.38,.70) if big else r.uniform(.15,.30))*S*np.sin(np.pi*u**.8)**.9
        env=math.sin(math.pi*ph)**.5; mid=p[4]; n0=np.array([math.cos(th),math.sin(th),0]); v=np.array(campos)-mid; near=max(0,float(n0@v)/(np.linalg.norm(v)+1e-6)); a=env*(1-.93*min(1,near*3.2))*(.50 if big else .58)
        if a<.03: continue
        ribbon(V,F,A,Hh,p,w_,tang,nrm,a,r.uniform(.2,1) if not big else r.uniform(.55,1))
    fill(BL,V,F,a=A,h=Hh)
def boltpath(a,b,rd,lev=3,amp=.30):
    Pp=[np.array(a,float),np.array(b,float)]
    for l in range(lev):
        Q=[Pp[0]]
        for p,q in zip(Pp,Pp[1:]): d=np.linalg.norm(q-p); Q+=[(p+q)/2+np.array([rd.gauss(0,1) for _ in range(3)])*d*amp,q]
        Pp=Q
    return Pp
EV=[(4,1,0),(13,2,0),(21,3,0),(27,4,0),(32,5,0),(35,6,0),(42,7,1),(42,8,1),(43,9,1),(48,10,1),(60,11,1),(61,12,1),(78,13,1),(96,14,1),(97,15,1),(112,16,1)]
def bolts(f,S,center):
    V=[];F=[];A=[];Hh=[]; hit=0
    for f0,sd,big in EV:
        g=f-f0
        if not 0<=g<3: continue
        rd=random.Random(sd*977+g*3); r0=random.Random(sd*31); th=r0.uniform(0,6.283); s=r0.uniform(.15,.75)
        if big: a=surf(th,s,1.05)*S; d=np.array([math.cos(th+r0.uniform(-1.2,1.2)),math.sin(th+r0.uniform(-1.2,1.2)),r0.uniform(-.5,.9)]); L=r0.uniform(2.6,4.4); wd=.17
        else: a=np.array(center)+np.array([r0.uniform(-1,1),r0.uniform(-1,.2),r0.uniform(-.8,1.2)]); d=np.array([r0.uniform(-1,1),r0.uniform(-1,.3),r0.uniform(-.6,1)]); L=r0.uniform(1.1,1.9); wd=.06
        d/=np.linalg.norm(d); main=boltpath(a,a+d*L,rd); paths=[(main,wd)]
        j=r0.randrange(2,6); d2=d+np.array([r0.uniform(-1,1) for _ in range(3)])*.9; paths.append((boltpath(main[j],main[j]+d2/np.linalg.norm(d2)*L*.45,rd,2),wd*.6))
        for Pp,w0 in paths:
            Pp=np.array(Pp); n=len(Pp); t_=np.gradient(Pp,axis=0); t_/=np.linalg.norm(t_,axis=1)[:,None]+1e-6; up=np.array([.3,.2,.93]); n1=np.cross(t_,up); n1/=np.linalg.norm(n1,axis=1)[:,None]+1e-6; n2=np.cross(t_,n1); w_=w0*(1,.7,.4)[g]*np.linspace(1,.25,n); ribbon(V,F,A,Hh,Pp,w_,n1,n2,1,1)
        hit=max(hit,(1,.6,.3)[g]*(1 if big else .5))
    fill(BT,V,F,a=A,h=Hh); return hit
def ring(R,w_,a):
    if a<=.01: fill(RG,[],[]); return
    n=96; th=np.arange(n)/n*2*np.pi; V=np.concatenate([np.stack([np.cos(th)*r,np.sin(th)*r,np.full(n,.30)],-1) for r in (max(.01,R-w_),R)]); q=np.arange(n); F=np.stack([q,np.roll(q,-1),np.roll(q,-1)+n,q+n],-1); fill(RG,V,F,a=np.concatenate([np.zeros(n),np.full(n,a)]))
# ───────── 떠오르는 돌
sm=bpy.data.materials.new('stone'); sm.use_nodes=True; sm.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value=(.52,.47,.42,1); sm.node_tree.nodes['Principled BSDF'].inputs['Roughness'].default_value=.9
ROCK=[]
for i in range(54):
    r=random.Random(i*5+2); bm=bmesh.new(); bmesh.ops.create_icosphere(bm,subdivisions=1,radius=1)
    for v in bm.verts: v.co*=r.uniform(.6,1.25)
    me=bpy.data.meshes.new('rk'); bm.to_mesh(me); bm.free(); me.materials.append(sm); o=bpy.data.objects.new('rk',me); sc.collection.objects.link(o); th=r.uniform(0,6.283); rad=r.uniform(1.6,7.5); ROCK.append((o,th,rad,r.uniform(.07,.22)*(1.5 if i%9==0 else 1),r.uniform(.5,1.6),r.uniform(0,6.28),r.random()))
def rocks(f):
    t=f/FPS; g=(f-BURST)/FPS
    for i,(o,th,rad,sz,sp,ph,u) in enumerate(ROCK):
        if g<0:
            on=u<.35 and rad<5; z=.2+max(0,t-u*1.6)*sp*.9; x,y=rad*math.cos(th),rad*math.sin(th); o.hide_render=not on or t<u*1.6; jit=.03*math.sin(t*70+ph)
            o.location=(x+jit,y,z); k=min(1,max(0,(t-u*1.6)*6)) if on else 0; o.scale=(sz*k,)*3
        else:
            k=1-math.exp(-g*7); rr=rad+ (2.5+4.5*u)*k; z=.3+(1.2+5.5*u)*k*sp*.55+g*sp*.55; o.hide_render=False; o.location=(rr*math.cos(th),rr*math.sin(th),z); o.scale=(sz,)*3
        o.rotation_euler=(t*sp*3+ph,t*sp*2,ph)
# ───────── 빛
RIMS=[light('AREA',p,(0,0,0),0,3.5,(1,.90,.55)) for p in ((-5.5,6.5,8.5),(5.5,6.0,7.5),(0,5,1.2))]
for o in RIMS: o.rotation_euler=(Vector((0,0,5))-o.location).to_track_quat('-Z','Y').to_euler()
# ───────── 자세
SQ={'body':(16,0,0),'chest':(20,0,0),'head':(16,0,0),'RA':(26,24,0),'RE':(-116,0,0),'LA':(26,-24,0),'LE':(-116,0,0),'RL':(-36,26,0),'RK':(66,0,0),'LL':(-36,-26,0),'LK':(66,0,0),'RF':(-30,0,0),'LF':(-30,0,0)}
RO={'body':(2,0,0),'chest':(-10,0,0),'head':(7,0,0),'RA':(16,40,0),'RE':(-92,0,0),'LA':(16,-40,0),'LE':(-92,0,0),'RL':(-18,21,0),'RK':(34,0,0),'LL':(-18,-21,0),'LK':(34,0,0),'RF':(-16,0,0),'LF':(-16,0,0)}
ST={'body':(2,0,0),'chest':(-4,0,0),'head':(11,0,0),'RA':(8,26,0),'RE':(-54,0,0),'LA':(8,-26,0),'LE':(-54,0,0),'RL':(-8,15,0),'RK':(14,0,0),'LL':(-8,-15,0),'LK':(14,0,0),'RF':(-6,0,0),'LF':(-6,0,0)}
def frame(f):
    t=f/FPS; g=f-BURST; tt=(f//2)*2/FPS; fl=math.sin(t*61)*.5+math.sin(t*97)*.5; rj=random.Random(f)
    if g<0:   # 웅크려 모으기
        k=t/1.4; dip=eio((f-34)/6); po=mix(SQ,{'body':(26,0,0),'chest':(30,0,0),'head':(26,0,0),'RK':(84,0,0),'LK':(84,0,0),'RL':(-46,26,0),'LL':(-46,-26,0),'RF':(-38,0,0),'LF':(-38,0,0),'RA':(26,24,0),'RE':(-116,0,0),'LA':(26,-24,0),'LE':(-116,0,0)},dip*.8); tr=.012+.05*k**2
        po=ground(po); P.pose(po,(rj.uniform(-tr,tr),rj.uniform(-tr,tr)*.5,0),0); P.swing(.07*fl,.04,.10+.22*k+.07*fl); P.drape(po,(.08*fl,.10+.2*k)); P.tail.rotation_euler=(math.radians(30+40*k),math.radians(12*fl),0); hero.hairup(P,0); G.set(0,0,0,1,2.2+1.2*k+fl*.6); P.fwho='pop'; P.setexp(ex('grit'))
        on=1 if (f//3)%4!=3 or k>.7 else .35; S=(.50+.26*k+.06*fl)*on*(1-eio((f-36)/5)); amount=.75+.45*k; al=1.0; em=1.0+.3*k; spd=1.3
        a=eio(k); camset((-4.8+.9*a,-10.6+1.8*a,1.3+.3*a),(-.2,-1.0,3.5),40,roll=-10+3*a); gl=380+900*k
    else:
        q=g/FPS; snap=1-math.exp(-g/1.6)*math.cos(g*.9) if g<14 else 1; po=mix(mix(SQ,RO,snap),ST,eio((g-40)/24)); tr=.05*math.exp(-q*1.2)+.008
        po=ground(po); P.pose(po,(rj.uniform(-tr,tr),rj.uniform(-tr,tr)*.5,0),0); hu=1+.30*math.exp(-g/5)*math.cos(g*.8)+.03*fl; P.swing(.07*fl,.05,.22+.06*fl); P.drape(po,(.12*fl,.55+.1*fl)); P.tail.rotation_euler=(math.radians(110+14*fl),math.radians(16*fl),0); hero.hairup(P,hu); G.set(1.06,1.06,0,1,.78); P.fwho='gold'
        P.setexp(ex('grit') if g<44 else ex('angry',o=.72,ba=-1))
        S=g/3*1.42 if g<3 else 1+.42*math.exp(-(g-3)/7)*math.cos((g-3)*.42); pu=max([math.exp(-(g-g0)/5) for g0 in (18,36,54,70) if g>=g0] or [0]); S*=1+.025*fl+.11*pu; amount=1.0; al=1.0; em=1.3+.25*rj.random()+.5*pu+1.2*math.exp(-g/4); spd=1.6 if g<24 else 1.0
        a=eo(g/11); b=eio((g-11)/67); d=7.0+4.6*a-1.2*b; camset((1.4+2.6*b,-d,.8+1.0*b),(0,0,4.3+.8*a+.2*b),23,roll=6*(1-a)-2*b); gl=520+600*math.exp(-q*3)+700*pu
    bpy.context.view_layer.update(); cp=np.array(CO.location)
    for i,(o,sp) in enumerate(VEIL): o.scale=(S,)*3; o.hide_render=S<.02
    for n_ in TV: n_.outputs[0].default_value=-tt*11*.20*spd
    for n_ in TA: n_.outputs[0].default_value=al
    for n_ in TE: n_.outputs[0].default_value=em
    blades(tt,max(S,.001),amount if S>.02 else 0,cp,spd); ch=np.array(P.chest.matrix_world@Vector((0,0,1.0))); hit=bolts(f,max(S,.3),ch); rocks(f)
    gq=g/FPS; ring(1.5+34*eo(gq/.55),5.0,(1-cl(gq/.6))**1.3 if g>=0 else 0)
    GLD.location=(0,-.4,1.4 if g>=0 else 2.2); GLD.data.energy=gl*(1+.25*fl)+hit*(1500 if g>=0 else 400); GLD.data.color=(1,.80,.36); GLD.data.shadow_soft_size=.8
    for o,e in zip(RIMS,((1500,1200,500) if g>=0 else (900,760,420))): o.data.energy=e*(1+.18*fl+hit*.8)
    SUN.data.energy=3.0 if g<0 else 2.4
if __name__=='__main__':
    import os; m=A_[1]
    if m=='mid':
        sc.render.resolution_x,sc.render.resolution_y=960,540; C.samples=8
        for q in A_[2:]: frame(int(q)); sc.render.filepath=f'/home/claude/w/z_{int(q):04d}.jpg'; bpy.ops.render.render(write_still=True)
    elif m=='low':
        sc.render.resolution_x,sc.render.resolution_y=480,270; C.samples=3; os.makedirs(A_[2],exist_ok=True)
        for f in range(int(A_[3]),NFR,int(A_[4])): frame(f); sc.render.filepath=f'{A_[2]}/{f:05d}.jpg'; bpy.ops.render.render(write_still=True)
    elif m=='chunk':
        k,mm,d=int(A_[2]),int(A_[3]),A_[4]; os.makedirs(d,exist_ok=True)
        for f in range(k,NFR,mm): frame(f); sc.render.filepath=f'{d}/{f:05d}.jpg'; bpy.ops.render.render(write_still=True); print('OK',f,flush=True)
    elif m=='range':
        os.makedirs(A_[4],exist_ok=True)
        for f in range(int(A_[2]),int(A_[3])): frame(f); sc.render.filepath=f'{A_[4]}/{f:05d}.jpg'; bpy.ops.render.render(write_still=True)
