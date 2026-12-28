# FPS: 30
# 실사 계단·나무·눈 (블렌더 Cycles) — three 좌표 (x,y,z) → 블렌더 (x,-z,y)
import bpy,math,random,sys,numpy as np
from mathutils import Vector,noise,Matrix,Euler
import os
CAMS=dict(T1=((0,5.6,9.6),(0,4.2,-12),60),T2=((0,6.2,13),(0,7.0,-14),50),T3=((0,3.2,5.4),(0,2.6,-4),62),T4=((0,2.6,2.0),(0,2.35,-4),56),
 W1=((-.1,5.4,6.6),(.1,.5,-2.6),62),W2=((.3,2.6,6.2),(0,1.7,-1),58),W3=((0,5.6,1.2),(0,-4.6,-9),62),W4=((1.1,1.9,.2),(0,-1.0,-6),58),W5=((1.75,.95,4.4),(.05,.7,-.2),46),W6=((.3,.55,-1.9),(0,-.5,-6),54))
ORDER=['T1','W1','T2','W2','T3','W3','T4','W4','W5','W6']
if 'CHUNK' in os.environ:
    k=int(os.environ['CHUNK']); MY=[['W1','W3','W5'],['W2','W4','W6'],['T1','T3'],['T2','T4']][k]; SC='way' if MY[0][0]=='W' else 'top'; OUT=sys.argv[-1]+'/'; PCT=100; SPP=36
else: A=sys.argv; MY=A[1].split(','); SC='way' if MY[0][0]=='W' else 'top'; OUT=A[2]; PCT=int(A[3]); SPP=int(A[4])
bpy.ops.wm.read_factory_settings(use_empty=True)
import addon_utils; addon_utils.enable('cycles')
S=bpy.context.scene; S.render.engine='CYCLES'; S.cycles.device='CPU'; S.cycles.samples=SPP; S.cycles.use_denoising=True; S.cycles.max_bounces=5; S.cycles.diffuse_bounces=3; S.cycles.transmission_bounces=2; S.render.threads_mode='AUTO'
S.render.film_transparent=True; S.render.resolution_x=1080; S.render.resolution_y=1920; S.render.resolution_percentage=PCT; S.view_settings.view_transform='Standard'; S.render.image_settings.file_format='PNG'; S.render.image_settings.color_mode='RGBA'
R=random.Random(4); col=S.collection
P3=lambda x,y,z:Vector((x,-z,y))
def mat(n):
    m=bpy.data.materials.new(n); m.use_nodes=True; t=m.node_tree; return m,t,t.nodes['Principled BSDF']
def nd(t,k,**kw):
    n=t.nodes.new(k)
    for a,b in kw.items():
        if a in('_in',): 
            for q,v in b.items(): n.inputs[q].default_value=v
        else: setattr(n,a,b)
    return n
def ramp(t,fac,stops):
    r=t.nodes.new('ShaderNodeValToRGB'); e=r.color_ramp.elements
    while len(e)<len(stops): e.new(.5)
    for q,(p,c) in zip(e,stops): q.position=p; q.color=(*c,1)
    t.links.new(fac,r.inputs[0]); return r.outputs[0]
def nz(t,sc,det=8,rough=.6,co=None):
    n=nd(t,'ShaderNodeTexNoise'); n.inputs['Scale'].default_value=sc; n.inputs['Detail'].default_value=det; n.inputs['Roughness'].default_value=rough
    if co: t.links.new(co,n.inputs['Vector'])
    return n.outputs[0]
def mth(t,op,a,b):
    n=nd(t,'ShaderNodeMath',operation=op)
    for i,q in enumerate((a,b)):
        if isinstance(q,(int,float)): n.inputs[i].default_value=q
        else: t.links.new(q,n.inputs[i])
    return n.outputs[0]
def snowmat():
    m,t,b=mat('snow'); co=nd(t,'ShaderNodeNewGeometry').outputs['Position']
    b.inputs['Base Color'].default_value=(.86,.90,.96,1); b.inputs['Roughness'].default_value=.55; b.inputs['Subsurface Weight'].default_value=.35; b.inputs['Subsurface Radius'].default_value=(.35,.45,.6); b.inputs['Subsurface Scale'].default_value=.12
    h=mth(t,'ADD',mth(t,'MULTIPLY',nz(t,3.0,6,.55,co),1.0),mth(t,'MULTIPLY',nz(t,60,4,.7,co),.10)); bp=nd(t,'ShaderNodeBump'); bp.inputs['Strength'].default_value=.55; bp.inputs['Distance'].default_value=.12; t.links.new(h,bp.inputs['Height']); t.links.new(bp.outputs[0],b.inputs['Normal'])
    # 반짝이는 눈 결정
    v=nd(t,'ShaderNodeTexVoronoi'); v.inputs['Scale'].default_value=90; t.links.new(co,v.inputs['Vector']); sp=mth(t,'LESS_THAN',v.outputs['Distance'],.10); wn=nd(t,'ShaderNodeSeparateColor'); t.links.new(v.outputs['Color'],wn.inputs[0]); k=mth(t,'MULTIPLY',sp,mth(t,'GREATER_THAN',wn.outputs[0],.965)); b.inputs['Emission Color'].default_value=(1,.95,.88,1); t.links.new(mth(t,'MULTIPLY',k,1.6),b.inputs['Emission Strength']); return m
def rockmat(snowy=.55,tint=(1,1,1),crk=.8):
    m,t,b=mat('rock'); g=nd(t,'ShaderNodeNewGeometry'); co=g.outputs['Position']
    base=ramp(t,nz(t,1.6,12,.66,co),[(.25,(.055*tint[0],.050*tint[1],.052*tint[2])),(.48,(.17*tint[0],.150*tint[1],.140*tint[2])),(.62,(.27*tint[0],.235*tint[1],.205*tint[2])),(.8,(.40*tint[0],.36*tint[1],.32*tint[2]))])
    ck=nd(t,'ShaderNodeTexVoronoi',feature='DISTANCE_TO_EDGE'); ck.inputs['Scale'].default_value=1.7
    wv=nd(t,'ShaderNodeVectorMath',operation='ADD'); nn=nd(t,'ShaderNodeTexNoise'); nn.inputs['Scale'].default_value=2.2; t.links.new(co,nn.inputs['Vector']); t.links.new(co,wv.inputs[0]); t.links.new(nn.outputs[1],wv.inputs[1]); t.links.new(wv.outputs[0],ck.inputs['Vector'])
    cr=ramp(t,ck.outputs['Distance'],[(0,(.35,.35,.35)),(.035,(1,1,1))]); mx=nd(t,'ShaderNodeMix',data_type='RGBA',blend_type='MULTIPLY'); mx.inputs[0].default_value=crk; t.links.new(base,mx.inputs[6]); t.links.new(cr,mx.inputs[7])
    sx=nd(t,'ShaderNodeSeparateXYZ'); t.links.new(g.outputs['Normal'],sx.inputs[0]); f=mth(t,'ADD',mth(t,'MULTIPLY',sx.outputs[2],.55),mth(t,'MULTIPLY',nz(t,1.1,9,.68,co),1.0)); fr=ramp(t,f,[(1.10-snowy*.32,(0,0,0)),(1.16-snowy*.32,(1,1,1))])
    m2=nd(t,'ShaderNodeMix',data_type='RGBA'); t.links.new(fr,m2.inputs[0]); t.links.new(mx.outputs[2],m2.inputs[6]); m2.inputs[7].default_value=(.84,.88,.95,1); t.links.new(m2.outputs[2],b.inputs['Base Color']); b.inputs['Roughness'].default_value=.82
    h=mth(t,'ADD',nz(t,5,12,.72,co),mth(t,'ADD',mth(t,'MULTIPLY',cr,.6*crk),mth(t,'MULTIPLY',fr,.35))); bp=nd(t,'ShaderNodeBump'); bp.inputs['Strength'].default_value=.9; bp.inputs['Distance'].default_value=.09; t.links.new(h,bp.inputs['Height']); t.links.new(bp.outputs[0],b.inputs['Normal']); return m
def flat(n,c,r=.8,e=0,ec=None):
    m,t,b=mat(n); b.inputs['Base Color'].default_value=(*c,1); b.inputs['Roughness'].default_value=r
    if e: b.inputs['Emission Color'].default_value=(*(ec or c),1); b.inputs['Emission Strength'].default_value=e
    return m
SNOW=snowmat(); ROCK=rockmat(.35); STEP=rockmat(.10,(1.5,1.42,1.34),.16)
def mesh(n,v,f,m,smooth=True):
    me=bpy.data.meshes.new(n); me.from_pydata(v,[],f); me.materials.append(m)
    if smooth: me.polygons.foreach_set('use_smooth',[True]*len(me.polygons))
    me.update(); return me
def ob(me,loc=(0,0,0),rot=(0,0,0),sc=(1,1,1),c=None):
    o=bpy.data.objects.new(me.name,me); o.location=loc; o.rotation_euler=rot; o.scale=sc; (c or col).objects.link(o); return o
fb=lambda x,y,o=6,s=0:noise.fractal(Vector((x,y,s)),1.0,2.0,o,noise_basis='PERLIN_ORIGINAL')
def grid(x0,x1,z0,z1,nx,nz_,fy,m,n='g'):
    v=[];f=[]
    for j in range(nz_+1):
        for i in range(nx+1):
            x=x0+(x1-x0)*i/nx; z=z0+(z1-z0)*j/nz_; v.append(P3(x,fy(x,z),z))
    for j in range(nz_):
        for i in range(nx): a=j*(nx+1)+i; f.append((a,a+nx+1,a+nx+2,a+1))
    return ob(mesh(n,v,f,m))
# ---- 전나무
def fir(seed,H=6.2,rad=1.75,snow=1.0):
    r=random.Random(seed); c=bpy.data.collections.new(f'fir{seed}'); BK=flat('bark',(.10,.065,.045),.9)
    m,t,b=mat('needle'); g=nd(t,'ShaderNodeNewGeometry'); sx=nd(t,'ShaderNodeSeparateXYZ'); t.links.new(g.outputs['Normal'],sx.inputs[0]); oi=nd(t,'ShaderNodeObjectInfo')
    gc=ramp(t,mth(t,'FRACT',mth(t,'MULTIPLY',oi.outputs['Random'],7.3),0),[(0,(.018,.062,.032)),(1,(.05,.13,.055))]); fr=ramp(t,mth(t,'ADD',mth(t,'ABSOLUTE',sx.outputs[2],0),mth(t,'MULTIPLY',nz(t,7,4,.6,g.outputs['Position']),1.0)),[(1.16,(0,0,0)),(1.30,(1,1,1))]); mx=nd(t,'ShaderNodeMix',data_type='RGBA'); t.links.new(fr,mx.inputs[0]); t.links.new(gc,mx.inputs[6]); mx.inputs[7].default_value=(.80,.86,.94,1); t.links.new(mx.outputs[2],b.inputs['Base Color']); b.inputs['Roughness'].default_value=.6
    brs=[]
    for q in range(4): # 가지 하나: 잔가지마다 바늘잎
        v=[];f=[];sv=[];sf=[]
        def needles(a,d,L,up):
            s=d.cross(up).normalized(); n=int(L*95)
            for i in range(n):
                k=i/n; p=a+d*(L*k); an=r.uniform(-1.1,1.1); w=(s*math.cos(an)*(1 if i%2 else -1)+up*math.sin(abs(an))*.55+d*.75).normalized(); l=.105*(1-.45*k)*r.uniform(.8,1.2); e=p+w*l; t_=w.cross(up).normalized()*.0065; i0=len(v); v.extend((p-t_,p+t_,e)); f.append((i0,i0+1,i0+2))
        X=Vector((1,0,0)); up=Vector((0,0,1)); needles(Vector((0,0,0)),X,1.0,up)
        pads=[(Vector((k,0,.02)),.07+.05*(1-k)) for k in np.linspace(.18,.95,9)]
        for i in range(13):
            k=.10+i*.066; s=1 if i%2 else -1; L=.48*(1-k)**.8+.07; d=Vector((.62,s*.8,-.06+r.uniform(-.06,.06))).normalized(); a=Vector((k,0,0)); needles(a,d,L,up)
            for h in np.linspace(.25,.9,max(2,int(L*9))): pads.append((a+d*L*h+Vector((0,0,.02)),.05+.03*(1-h)))
            for j in range(2):
                k2=.35+.3*j; needles(a+d*L*k2,(d+X*.8+Vector((0,-s*.3,0))).normalized(),L*.42,up)
        me=mesh(f'br{seed}{q}',v,f,m,False)
        # 가지 위에 얹힌 눈
        for p,rr in pads:
            if r.random()>.52*snow: continue
            rr*=r.uniform(.8,1.5); i0=len(sv); n=8
            for ring,(h,w) in enumerate(((0,.95),(.42,.85),(.72,.45))):
                for a in range(n): an=a/n*6.283; w2=rr*w*(1+.28*noise.noise(p*9+Vector((math.cos(an),math.sin(an),ring)))); sv.append(p+Vector((math.cos(an)*w2*1.25,math.sin(an)*w2,h*rr*.8)))
            sv.append(p+Vector((0,0,rr*.66)))
            for ring in range(2):
                for a in range(n): b0=i0+ring*n; sf.append((b0+a,b0+(a+1)%n,b0+n+(a+1)%n,b0+n+a))
            for a in range(n): sf.append((i0+2*n+a,i0+2*n+(a+1)%n,i0+3*n))
        brs.append((me,mesh(f'sn{seed}{q}',sv,sf,SNOW)))
    v=[];f=[]
    for j in range(9):
        for a in range(8): an=a/8*6.283; w=.13*(1-j/8.3); v.append((math.cos(an)*w,math.sin(an)*w,H*j/8))
    for j in range(8):
        for a in range(8): f.append((j*8+a,j*8+(a+1)%8,j*8+8+(a+1)%8,j*8+8+a))
    ob(mesh('tr',v,f,BK),c=c); h=.55;an=0
    while h<H*.985:
        k=h/H; L=rad*(1-k)**.85+.10
        for i in range(max(4,int(9*(1-k)+3))):
            an+=2.399+r.uniform(-.25,.25); l=L*r.uniform(.78,1.12); dr=.10+.42*(1-k)+r.uniform(-.08,.08)-(.55 if k>.93 else 0); me,sn=brs[r.randrange(4)]; rot=Euler((r.uniform(-.2,.2),dr,an)); w=min(1.25,.55+l*.5)
            for q in (me,sn): ob(q,(0,0,h+r.uniform(-.05,.05)),rot,(l,l*w/1.0,l),c)
        h+=.15+.10*(1-k)
    return c
def tree(c,x,y,z,k):
    e=bpy.data.objects.new('t',None); e.instance_type='COLLECTION'; e.instance_collection=c; e.location=P3(x,y,z); e.rotation_euler=(R.uniform(-.03,.03),R.uniform(-.03,.03),R.uniform(0,6.28)); e.scale=(k,k,k*R.uniform(.95,1.15)); col.objects.link(e)
def boulder(x,y,z,k,m=None,sq=.7):
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=5,radius=1); o=bpy.context.object; me=o.data; s=R.uniform(0,99)
    for q in me.vertices:
        c=q.co.normalized(); d=.75+.5*noise.noise(c*1.1+Vector((s,0,0)))+.22*abs(noise.noise(c*2.7+Vector((0,s,0))))+.05*noise.noise(c*9); q.co=Vector((c.x*d,c.y*d*.9,c.z*d*sq))
    me.materials.append(m or ROCK); me.polygons.foreach_set('use_smooth',[True]*len(me.polygons)); o.location=P3(x,y,z); o.scale=(k,k,k); o.rotation_euler=(R.uniform(-.3,.3),R.uniform(-.3,.3),R.uniform(0,6.28)); return o
def box(w,h,d,x,y,z,m,bev=.02,rot=0):
    bpy.ops.mesh.primitive_cube_add(size=1); o=bpy.context.object; o.scale=(w,d,h); o.location=P3(x,y,z); o.rotation_euler=(0,0,rot); o.data.materials.append(m); bpy.ops.object.transform_apply(location=False,rotation=False,scale=True); b=o.modifiers.new('b','BEVEL'); b.width=bev; b.segments=2; return o
SD,SH=.85,.42; wy=lambda z:min(0,z*SH/SD)
if SC=='way':
    WOOD=rockmat(-.6,(1.1,.62,.36)); WOOD.name='wood'
    LAMP=flat('lamp',(1,.62,.25),.5,5.0,(1,.55,.18))
    # 돌계단: 돌덩이 두세 개를 이어 붙여 낡은 느낌
    for i in range(44):
        x=-2.2; cuts=[-2.2]+sorted([R.uniform(-1.1,-.3),R.uniform(.35,1.2)])+[2.2]
        for a,b in zip(cuts,cuts[1:]):
            bpy.ops.mesh.primitive_cube_add(size=1); o=bpy.context.object; o.scale=(b-a-.035,SD+.10,SH+.5); o.location=P3((a+b)/2,-i*SH-(SH+.5)/2+R.uniform(-.012,.012),-i*SD-SD/2+R.uniform(-.02,.02)); o.rotation_euler=(R.uniform(-.008,.008),R.uniform(-.012,.012),R.uniform(-.012,.012)); bpy.ops.object.transform_apply(location=False,rotation=False,scale=True)
            q=o.modifiers.new('b','BEVEL'); q.width=.045; q.segments=2; q=o.modifiers.new('s','SUBSURF'); q.subdivision_type='SIMPLE'; q.levels=q.render_levels=4 if i<16 else 2
            tx=bpy.data.textures.get('ds') or bpy.data.textures.new('ds','CLOUDS'); tx.noise_scale=.35; tx.noise_depth=4; q=o.modifiers.new('d','DISPLACE'); q.texture=tx; q.texture_coords='GLOBAL'; q.strength=.07; q.mid_level=.5; o.data.materials.append(STEP)
    plat=lambda x,z:(fb(x*.9,z*.9,5)*.05+fb(x*4,z*4,4,3)*.015)-.02
    grid(-6,6,-.02,9,240,180,plat,STEP,'plat')
    side=lambda x,z:(wy(z)-.35+max(0,min(1,(abs(x)-2.15)/.42))**.6*.72+fb(x*.55,z*.55,5,2)*.55*max(0,min(1,(abs(x)-2.2)/1.2))+fb(x*2.5,z*2.5,4,5)*.05+max(0,abs(x)-4)*.10)
    for s in(-1,1): grid(*( (2.05,16) if s>0 else (-16,-2.05)),-44,8.5,190,520,side,SNOW,'bank')
    # 계단 가장자리에 쓸어 모은 눈덩이
    for i in range(150):
        s=R.choice((-1,1)); z=R.uniform(-22,1.5); o=boulder(s*R.uniform(1.95,2.45),side(s*2.45,z)-.12+R.uniform(-.1,.08),z,R.uniform(.05,.17),SNOW,.8)
    F=[fir(1),fir(2,7.4,1.9),fir(3,5.2,1.6)]
    for i in range(46):
        s=1 if i%2 else -1; z=-.6-i*.82; x=s*(3.75+R.random()**1.3*7); tree(R.choice(F),x,side(x,z)-.12,z,R.uniform(.62,1.12))
    for i in range(26): s=R.choice((-1,1)); z=R.uniform(-36,-4); x=s*R.uniform(8,15); tree(R.choice(F),x,side(x,z)-.12,z,R.uniform(.9,1.5))
    for i in range(12): s=R.choice((-1,1)); z=R.uniform(-20,1); x=s*R.uniform(2.9,5); boulder(x,side(x,z)+.02,z,R.uniform(.22,.55))
    for i in range(9):
        for s in(-1,1):
            z=-1.2-i*3.6; y=side(s*2.7,z); box(.13,1.7,.13,s*2.7,y+.55,z,WOOD,.015,R.uniform(-.1,.1)); box(.34,.40,.34,s*2.7,y+1.52,z,LAMP,.02)
            for q in((-1,-1),(-1,1),(1,-1),(1,1)): box(.05,.48,.05,s*2.7+q[0]*.18,y+1.52,z+q[1]*.18,WOOD,.005)
            box(.50,.06,.50,s*2.7,y+1.78,z,WOOD,.01); box(.46,.03,.46,s*2.7,y+1.29,z,WOOD,.005); ob(bpy.data.meshes['g'] if 0 else mesh('cap',*(lambda v,f:(v,f))(*(lambda n:([(math.cos(a/n*6.283)*r_*.30*(1+.1*math.sin(a*2.1)),math.sin(a/n*6.283)*r_*.30,h) for r_,h in((1,0),(.95,.10),(.6,.17)) for a in range(n)]+[(0,0,.19)],[(b*n+a,b*n+(a+1)%n,b*n+n+(a+1)%n,b*n+n+a) for b in range(2) for a in range(n)]+[(2*n+a,2*n+(a+1)%n,3*n) for a in range(n)]))(16)),SNOW),P3(s*2.7,y+1.81,z))
else:
    edge=lambda x:-8.2+fb(x*.35,1.3,4)*1.3+max(0,x-3.6)**1.5*1.5+max(0,-x-3.8)**1.5*1.5
    def top(x,z):
        y=fb(x*.30+9,z*.30,6)*.35+fb(x*1.3,z*1.3,6,4)*.10+abs(fb(x*.7,z*.7,5,8))*.16-.10; d=edge(x)-z
        if d>0: y-=d**1.2*(2.6+1.6*fb(x*.9,z*.9,5,2))
        return y
    grid(-15,15,-13,11,520,420,top,ROCK,'top')
    sn=lambda x,z:top(x,z)+fb(x*.42+3,z*.42,6,7)*.55-.16-max(0,.45-abs(x)*.10-abs(z+2)*.03)+max(0,abs(x)-4.6)*.07-(0 if z-edge(x)>.7 else (.7-z+edge(x))*.9)+max(0,z-3)*.05
    grid(-15,15,-12,11,420,340,sn,SNOW,'tsnow')
    for i in range(46):
        x=R.uniform(-9,9); z=edge(x)+.25+R.random()**1.6*13
        if abs(x)<5.2 and z>-7.2: continue
        boulder(x,top(x,z)-.03,z,.12+R.random()**2.5*.85)
# 빛: 하늘빛(amb) / 해(sun) 를 따로 렌더
W=bpy.data.worlds.new('w'); S.world=W; W.use_nodes=True; t=W.node_tree; bg=t.nodes['Background']; tc=nd(t,'ShaderNodeTexCoord'); sx=nd(t,'ShaderNodeSeparateXYZ'); t.links.new(tc.outputs['Generated'],sx.inputs[0]); up=ramp(t,sx.outputs[2],[(.0,(.95,.78,.70)),(.12,(1.0,.70,.52)),(.45,(.62,.55,.82)),(1,(.42,.48,.88))]); dr=mth(t,'ADD',mth(t,'MULTIPLY',sx.outputs[1],.55),.75); mx=nd(t,'ShaderNodeMix',data_type='RGBA',blend_type='MULTIPLY'); mx.inputs[0].default_value=1; t.links.new(up,mx.inputs[6]); cc=nd(t,'ShaderNodeCombineColor'); [t.links.new(dr,cc.inputs[i]) for i in range(3)]; t.links.new(cc.outputs[0],mx.inputs[7]); t.links.new(mx.outputs[2],bg.inputs[0])
cam=bpy.data.cameras.new('c'); co=bpy.data.objects.new('c',cam); col.objects.link(co); S.camera=co; cam.sensor_fit='VERTICAL'; cam.clip_end=300
sun=bpy.data.lights.new('s','SUN'); so=bpy.data.objects.new('s',sun); col.objects.link(so); d=P3(5,11,-44).normalized(); so.rotation_euler=d.to_track_quat('Z','Y').to_euler(); sun.angle=.05; sun.color=(1,.66,.40)
if SC=='top' and 'CHUNK' not in os.environ:
    import json; json.dump([round(max(top(x*.1,z*.1),sn(x*.1,z*.1)),3) for z in range(-130,111) for x in range(-150,151)],open('/home/claude/town/height.json','w'))
def go(n,w,s,lamp):
    bg.inputs[1].default_value=w; sun.energy=s
    if SC=='way': LAMP.node_tree.nodes['Principled BSDF'].inputs['Emission Strength'].default_value=lamp
    S.render.filepath=OUT+n+'.png'; bpy.ops.render.render(write_still=True)
for c in MY:
    e,a,f=CAMS[c]; e=P3(*e);a=P3(*a); co.location=e; co.rotation_euler=(a-e).to_track_quat('-Z','Y').to_euler(); cam.angle=math.radians(f); k=ORDER.index(c)*3
    go(f'{k:03d}',1.0,0,6.0); go(f'{k+1:03d}',0,5.0,0)
    im=bpy.data.images.load(OUT+f'{k:03d}.png'); im.colorspace_settings.name='Non-Color'; w,h=im.size; p=np.empty(w*h*4,np.float32); im.pixels.foreach_get(p); p=p.reshape(-1,4); p[:,:3]=p[:,3:]; p[:,3]=1
    q=bpy.data.images.new('al',w,h,alpha=False); q.colorspace_settings.name='Non-Color'; q.pixels.foreach_set(p.ravel()); q.filepath_raw=OUT+f'{k+2:03d}.png'; q.file_format='PNG'; q.save()
