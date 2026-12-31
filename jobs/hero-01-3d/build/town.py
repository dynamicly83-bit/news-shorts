"""바다 마을: 돌바닥 광장, 기와집, 종탑, 바다, 노을 하늘"""
import bpy, math, random, numpy as np, cv2
from mathutils import Vector
from people import mat, lin, tbox, plate, obj
from hero import N, mk
def sky():
    W,H=4096,2048; v=np.linspace(1,-1,H)[:,None]*np.pi/2; u=np.linspace(-np.pi,np.pi,W,endpoint=False)[None]; el=np.degrees(np.broadcast_to(v,(H,W))); st=[(-90,(.36,.52,.62)),(-3,(.95,.80,.66)),(0,(1.0,.86,.66)),(7,(1.0,.76,.58)),(18,(.93,.72,.70)),(34,(.62,.68,.88)),(60,(.36,.55,.90)),(90,(.24,.44,.84))]
    im=np.stack([np.interp(el,[a for a,_ in st],[c[i] for _,c in st]) for i in range(3)],2).astype(np.float32); r=np.random.RandomState(5); d=np.stack([np.cos(v)*np.sin(u),np.cos(v)*np.cos(u),np.broadcast_to(np.sin(v),(H,W))],2)
    def noise(sx,sy):   # 가로로 이어지는 잡음
        a=r.rand(sy,sx).astype(np.float32); a=np.concatenate([a,a[:,:3]],1); return cv2.resize(a,(int(W*(sx+3)/sx),H),interpolation=cv2.INTER_CUBIC)[:,:W]
    n=sum(noise(int(9*2**i),int(9*2**i))*.5**i for i in range(6))/1.97; q=np.clip(np.sin(v),.03,1); den=np.clip((n-.50)/.10,0,1)*np.clip(el/5,0,1)*np.clip((62-el)/20,0,1); lit=np.clip((n-np.roll(n,26,0))*7+.55,0,1); cl=np.stack([.80+.20*lit,.62+.32*lit,.66+.22*lit],2); den=den[...,None]*.92; im=im*(1-den)+cl*den
    return np.dstack([np.clip(im,0,1),np.ones((H,W),np.float32)])
def tiles(col):
    m=mat(col,.6,.3).copy(); n=N(m); b=m.node_tree.nodes['Principled BSDF']; u=n.new('UVMap'); x=n.new('SeparateXYZ'); n.L(u.outputs[0],x.inputs[0]); f=n.m('FRACT',x.outputs[1]); g=n.m('ABSOLUTE',n.m('SUBTRACT',n.m('FRACT',n.m('ADD',x.outputs[0],n.m('MULTIPLY',n.m('FLOOR',n.m('MODULO',x.outputs[1],2)),.5))),.5)); k=n.m('MULTIPLY',n.ss(f,.0,.16,.45,1),n.ss(g,.44,.5,1,.6)); wn=n.new('TexWhiteNoise'); wn.noise_dimensions='2D'; cb=n.new('CombineXYZ'); n.L(n.m('FLOOR',n.m('ADD',x.outputs[0],n.m('MULTIPLY',n.m('FLOOR',n.m('MODULO',x.outputs[1],2)),.5))),cb.inputs[0]); n.L(n.m('FLOOR',x.outputs[1]),cb.inputs[1]); n.L(cb.outputs[0],wn.inputs[0]); k=n.m('MULTIPLY',k,n.m('ADD',.82,n.m('MULTIPLY',wn.outputs[0],.34))); s=n.new('VectorMath'); s.operation='SCALE'; s.inputs[0].default_value=lin(col)[:3]; n.L(k,s.inputs[3]); n.L(s.outputs[0],b.inputs['Base Color']); return m
def stone():
    m=mat('#d9cdb8',.75,.25).copy(); n=N(m); b=m.node_tree.nodes['Principled BSDF']; g=n.new('NewGeometry'); x=n.new('SeparateXYZ'); n.L(g.outputs['Position'],x.inputs[0]); r=n.m('SQRT',n.m('ADD',n.m('MULTIPLY',x.outputs[0],x.outputs[0]),n.m('MULTIPLY',x.outputs[1],x.outputs[1]))); a=n.m('ARCTAN2',x.outputs[1],x.outputs[0]); q=n.m('DIVIDE',r,2.1); ri=n.m('FLOOR',q); cn=n.m('MAXIMUM',n.m('ROUND',n.m('MULTIPLY',ri,4.2)),5); t=n.m('ADD',n.m('MULTIPLY',n.m('DIVIDE',a,2*math.pi),cn),n.m('MULTIPLY',ri,.5)); f=n.m('FRACT',q); e=n.m('MULTIPLY',n.m('SUBTRACT',.5,n.m('ABSOLUTE',n.m('SUBTRACT',n.m('FRACT',t),.5))),n.m('DIVIDE',n.m('MULTIPLY',r,6.283),n.m('MULTIPLY',cn,2.1))); h=n.m('SUBTRACT',.5,n.m('ABSOLUTE',n.m('SUBTRACT',f,.5))); k=n.ss(n.m('MINIMUM',e,h),.012,.04,.55,1)
    wn=n.new('TexWhiteNoise'); wn.noise_dimensions='2D'; cb=n.new('CombineXYZ'); n.L(ri,cb.inputs[0]); n.L(n.m('FLOOR',t),cb.inputs[1]); n.L(cb.outputs[0],wn.inputs[0]); band=n.ss(n.m('MODULO',ri,4),2.4,2.6); c=n.mix(band,lin('#dccfb9'),lin('#b9c2c9')); s=n.new('VectorMath'); s.operation='SCALE'; n.L(c,s.inputs[0]); n.L(n.m('MULTIPLY',k,n.m('ADD',.86,n.m('MULTIPLY',wn.outputs[0],.22))),s.inputs[3]); n.L(s.outputs[0],b.inputs['Base Color']); return m
def quadmesh(name,F,m,uv=None,line=0):
    v=[];f=[]
    for q in F: b=len(v); v+=q; f.append(tuple(range(b,b+len(q))))
    me=bpy.data.meshes.new(name); me.from_pydata([tuple(p) for p in v],[],f); me.materials.append(m)
    if uv: l=me.uv_layers.new(); l.data.foreach_set('uv',np.array(uv,np.float32).ravel())
    o=bpy.data.objects.new(name,me); bpy.context.scene.collection.objects.link(o); return o
OB=[]
def house(x,y,rz,w,d,h,wall,roof,seed,rh=None):
    r=random.Random(seed); n0=set(bpy.context.scene.collection.objects); R=bpy.data.objects.new('house',None); bpy.context.scene.collection.objects.link(R); W=mat(wall,.75,.2); fr=mat('#f7f2e8',.6,.3); gl=mat('#8fd0ee',.15,.6); dk=mat('#6b4a35',.6,.3); wr=mat('#ffd98f',.4,.3,emit=1.1); rh=rh or w*.42; B=lambda x0,x1,y0,y1,z0,z1,m,bev=.06,line=.03: tbox('b',(x1-x0,y1-y0),(x1-x0,y1-y0),z0,z1,m,R,((x0+x1)/2,(y0+y1)/2,0),bev=bev,line=line)
    B(-w/2,w/2,-d/2,d/2,0,h,W,.12,.04); B(-w/2-.15,w/2+.15,-d/2-.15,d/2+.15,0,.9,mat('#b7a893',.8,.2),.08); B(-w/2-.1,w/2+.1,-d/2-.1,d/2+.1,h*.5-.12,h*.5+.12,fr,.04)
    quadmesh('gable',[[(-w/2,-d/2,h),(w/2,-d/2,h),(0,-d/2,h+rh)],[(w/2,d/2,h),(-w/2,d/2,h),(0,d/2,h+rh)]],W).parent=R
    e=.9; L=math.hypot(w/2+e,rh*(1+2*e/w)); z0=h-rh*2*e/w
    for sg in(-1,1):
        a,b=(sg*(w/2+e),-d/2-e,z0),(sg*(w/2+e),d/2+e,z0); c,g=(0,d/2+e,h+rh),(0,-d/2-e,h+rh); up=Vector((0,0,.38)); F=[Vector(q) for q in(a,b,c,g)]; T=[q+up for q in F]; U=(d+2*e)/1.1; V=L/1.05; qd=[T,F[::-1],[F[0],F[1],T[1],T[0]],[F[1],F[2],T[2],T[1]],[F[3],F[0],T[0],T[3]]]; uv=[(0,0),(U,0),(U,V),(0,V)]+[(.5,.5)]*16; quadmesh('roof',qd,roof,uv).parent=R
    B(-.28,.28,-d/2-e,d/2+e,h+rh+.18,h+rh+.62,roof,.1,.03)
    nw=max(2,int(w/4.2))
    for side,yy in((-1,-d/2),(1,d/2)):
        for fl in(0,1):
            for i in range(nw):
                cx=-w/2+w*(i+.5)/nw; z=h*.5*fl+h*.19
                if fl==0 and i==nw//2 and side==-1: B(cx-1.1,cx+1.1,yy-.18,yy+.05,0,4.6,fr,.05); B(cx-.9,cx+.9,yy-.26,yy,0,4.3,dk,.05); continue
                yb=(lambda a,b:(min(yy+side*a,yy+side*b),max(yy+side*a,yy+side*b))); a,b=yb(-.1,.16); B(cx-1.0,cx+1.0,a,b,z,z+2.7,fr,.05,.025); a,b=yb(0,.2); B(cx-.78,cx+.78,a,b,z+.2,z+2.5,wr if r.random()<.35 else gl,.02,0); a,b=yb(0,.24); B(cx-.05,cx+.05,a,b,z+.2,z+2.5,fr,0,0); B(cx-.78,cx+.78,a,b,z+1.28,z+1.40,fr,0,0)
                if fl: a,b=yb(0,.75); B(cx-1.0,cx+1.0,a,b,z-.55,z-.05,mat('#a5623f',.7),.05,.02); a,b=yb(.1,.65); B(cx-.9,cx+.9,a,b,z-.08,z+.25,mat(r.choice(('#e8627a','#6ab04f','#f2b84b')),.8),.15,0)
    if r.random()<.6:
        aw=[mat('#e2574c',.7),mat('#fbf4e8',.7)]; k=8; ww=w*.8
        for i in range(k): x0=-ww/2+ww*i/k; quadmesh('awn',[[Vector((x0,-d/2-.1,h*.44)),Vector((x0+ww/k,-d/2-.1,h*.44)),Vector((x0+ww/k,-d/2-2.4,h*.44-1.1)),Vector((x0,-d/2-2.4,h*.44-1.1))],[Vector((x0,-d/2-2.4,h*.44-1.1)),Vector((x0+ww/k,-d/2-2.4,h*.44-1.1)),Vector((x0+ww/k,-d/2-2.4,h*.44-1.6)),Vector((x0,-d/2-2.4,h*.44-1.6))]],aw[i%2]).parent=R
    cx=w*.25; B(cx-.6,cx+.6,d*.1,d*.1+1.2,h+rh*.2,h+rh*1.05,mat('#b5694a',.8),.05,.03); R.location=(x,y,0); R.rotation_euler=(0,0,math.radians(rz)); OB.extend(o for o in bpy.context.scene.collection.objects if o not in n0)
TW=(10,38,40)   # 종탑 위치와 꼭대기 높이
def tower():
    n0=set(bpy.context.scene.collection.objects); x,y,h=TW; W=mat('#f1e6d2',.75,.2); t=mat('#cbb99b',.75,.2); dk=mat('#5a6b7d',.5,.4); B=lambda hw,z0,z1,m,bev=.1,line=.04: tbox('b',(2*hw,2*hw),(2*hw,2*hw),z0,z1,m,None,(x,y,0),bev=bev,line=line)
    B(5,0,2,t); B(4.3,2,28,W); B(4.8,28,29,t)
    for a in(-1,1):
        for b in(-1,1): tbox('b',(1.3,1.3),(1.3,1.3),29,36.6,W,None,(x+a*3.6,y+b*3.6,0),bev=.08,line=.03)
    B(4.9,36.6,38,t); B(4.4,38,h-.3,W); B(5.0,h-.5,h,t,.12); go=mat('#d8a23c',.3,.7); bpy.ops.mesh.primitive_cone_add(radius1=2.0,radius2=.9,depth=3,location=(x,y,33.6),vertices=40); o=bpy.context.object; o.data.materials.append(go); bpy.ops.object.shade_auto_smooth()
    for fy,s in((-4.35,-1),(4.35,1)):
        bpy.ops.mesh.primitive_cylinder_add(radius=2.7,depth=.4,location=(x,y+fy,22),rotation=(math.pi/2,0,0),vertices=48); bpy.context.object.data.materials.append(dk); bpy.ops.mesh.primitive_cylinder_add(radius=2.35,depth=.5,location=(x,y+fy,22),rotation=(math.pi/2,0,0),vertices=48); bpy.context.object.data.materials.append(mat('#fffaf0',.5)); 
        for a,l,w in((-28,1.9,.16),(118,1.3,.22)): plate('hand',[(-w/2,-.2),(w/2,-.2),(w/2,l),(-w/2,l)],s*.30 if s<0 else .34,.05,mat('#2b2f3a'),None,0,0,loc=(x,y+fy,22),rot=(0,a,0))
    for z in(8,14): tbox('b',(2.2,.3),(2.2,.3),z,z+3.4,mat('#8fd0ee',.15,.6),None,(x,y-4.3,0),bev=.05,line=.03)
    OB.extend(o for o in bpy.context.scene.collection.objects if o not in n0)
def tree(x,y,s,seed):
    n0=set(bpy.context.scene.collection.objects); r=random.Random(seed); tbox('trunk',(1.0*s,1.0*s),(.7*s,.7*s),0,4*s,mat('#8a5f40',.8),None,(x,y,0),bev=.08,line=.03)
    for i in range(6): a=i*1.1; q=1.5*s*(i>0); bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=3,radius=(2.1 if i else 2.7)*s*r.uniform(.85,1.1),location=(x+math.cos(a)*q,y+math.sin(a)*q,(5.6+(i%2)*.9+(1 if i==0 else 0))*s)); o=bpy.context.object; o.data.materials.append(mat(('#5fae57','#74bf60','#4f9d55')[i%3],.8)); bpy.ops.object.shade_smooth()
    OB.extend(o for o in bpy.context.scene.collection.objects if o not in n0)
def lamp(x,y):
    n0=set(bpy.context.scene.collection.objects); d=mat('#37485c',.4,.5); tbox('b',(.9,.9),(.7,.7),0,.8,d,None,(x,y,0),line=.03); tbox('b',(.28,.28),(.2,.2),.8,8,d,None,(x,y,0),line=.025); tbox('b',(1.0,1.0),(1.3,1.3),8,9.5,mat('#ffe6a8',.4,.3,emit=1.6),None,(x,y,0),line=.03); tbox('b',(1.6,1.6),(.3,.3),9.5,10.3,d,None,(x,y,0),line=.03); OB.extend(o for o in bpy.context.scene.collection.objects if o not in n0)
def build():
    n0=set(bpy.context.scene.collection.objects); r=random.Random(3); RF=[tiles(c) for c in('#d9694a','#e08a4c','#3f9aa8','#5b7fc4','#c9564f')]; WL=('#fbf0dc','#f6d9b8','#dcebe6','#f8dfd6','#e6e2f2','#fdf3c8')
    bpy.ops.mesh.primitive_plane_add(size=1,location=(0,-60,0)); o=bpy.context.object; o.scale=(420,300,1); o.data.materials.append(stone())
    sea=mat('#2f9fc6',.12,.6).copy(); n=N(sea); b=sea.node_tree.nodes['Principled BSDF']; nz=n.new('TexNoise'); nz.inputs['Scale'].default_value=.35; nz.inputs['Detail'].default_value=4; tc=n.new('TexCoord'); n.L(tc.outputs['Object'],nz.inputs['Vector']); bu=n.new('Bump'); bu.inputs['Strength'].default_value=.35; bu.inputs['Distance'].default_value=1.0; n.L(nz.outputs[0],bu.inputs['Height']); n.L(bu.outputs[0],b.inputs['Normal']); me=bpy.data.meshes.new('sea'); me.from_pydata([(-1500,60,-6),(1500,60,-6),(1500,2500,-6),(-1500,2500,-6)],[],[(0,1,2,3)]); me.materials.append(sea); o=bpy.data.objects.new('sea',me); bpy.context.scene.collection.objects.link(o)
    tbox('wall',(420,3),(420,3),-6,1.6,mat('#cbb99b',.8),None,(0,90,0),bev=.1); 
    for i,(x,y,s,h) in enumerate(((-230,520,120,46),(-120,620,150,64),(180,560,130,52),(300,640,190,80))): bpy.ops.mesh.primitive_uv_sphere_add(radius=1,location=(x,y,-8),segments=40,ring_count=20); o=bpy.context.object; o.scale=(s,40,h); o.data.materials.append(mat(('#7fa3b8','#93b3c4')[i%2],.9)); bpy.ops.object.shade_smooth()
    for i in range(7):   # 배
        x,y=r.uniform(-90,90),r.uniform(130,260); tbox('boat',(5,2),(8,3),-6,-4,mat('#c9564f',.6),None,(x,y,0)); quadmesh('sail',[[(x,y,-4),(x+4,y,-4),(x,y,6)],[(x-.4,y,-4),(x-3,y,-4),(x-.4,y,5)]],mat('#fff8ea',.8))
    gr=mat('#93c76f',.95,.05); gd=mat('#7fb863',.95,.05); quadmesh('grass',[[(-1500,-104,.06),(-1500,-1500,.06),(1500,-1500,.06),(1500,-104,.06)][::-1],[(-1500,58,.06),(-1500,-104,.06),(-108,-104,.06),(-108,58,.06)],[(108,58,.06),(108,-104,.06),(1500,-104,.06),(1500,58,.06)]],gr)
    for i in range(12): x=-520+i*95+r.uniform(-30,30); y=-r.uniform(330,560); bpy.ops.mesh.primitive_uv_sphere_add(radius=1,location=(x,y,-6),segments=40,ring_count=20); o=bpy.context.object; o.scale=(r.uniform(80,140),60,r.uniform(28,62)); o.data.materials.append((gr,gd)[i%2]); bpy.ops.object.shade_smooth()
    for i in range(34): a=r.uniform(-1.25,1.25); q=r.uniform(118,230); tree(q*math.sin(a),-q*math.cos(a),r.uniform(1.6,2.6),100+i)
    tower(); k=0
    for ring,(R,cnt) in enumerate(((36,11),(60,16),(86,20))):
        for i in range(cnt):
            a=2*math.pi*(i+.5*(ring%2))/cnt+.12; x,y=R*math.sin(a),-R*math.cos(a); k+=1
            if y>22 and abs(x)<30+ring*4: continue
            if y>78: continue
            if ring==0 and abs(x)<9 and y<0: continue
            house(x,y,math.degrees(a)+180 if 1 else 0,r.uniform(11,15),r.uniform(10,13),r.uniform(12,18)+ring*1.5,WL[k%6],RF[(k*3)%5],k)
    for i,(x,y) in enumerate(((-21,20),(24,22),(-25,-6),(26,-8),(-30,34),(34,40))): tree(x,y,r.uniform(1.0,1.35),i)
    for x,y in((-13,24),(-22,8),(22,8),(24,33),(-18,-16),(18,-16)): lamp(x,y)
    OB.extend(o for o in bpy.context.scene.collection.objects if o not in n0 and o not in OB)
    return OB
