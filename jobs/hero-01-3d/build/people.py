"""팝콘 히어로 3D 인물: 블록 몸 + 관절 + 가닥 머리 + 표정 그림. 앞은 -Y, 위는 +Z."""
import bpy, math, random, numpy as np
from mathutils import Vector, Matrix, Euler
from PIL import Image, ImageDraw
def lin(h):
    h=h.lstrip('#'); c=[int(h[i:i+2],16)/255 for i in(0,2,4)]; return [((x+.055)/1.055)**2.4 if x>.04045 else x/12.92 for x in c]+[1]
MAT={}
def mat(col,rough=.62,spec=.25,emit=0,name=None,coat=0):
    k=(col,rough,spec,emit,coat)
    if k in MAT: return MAT[k]
    m=bpy.data.materials.new(name or 'm'+col); m.use_nodes=True; b=m.node_tree.nodes['Principled BSDF']; b.inputs['Base Color'].default_value=lin(col); b.inputs['Roughness'].default_value=rough; b.inputs['Specular IOR Level'].default_value=spec
    if coat: b.inputs['Coat Weight'].default_value=coat
    if emit: b.inputs['Emission Color'].default_value=lin(col); b.inputs['Emission Strength'].default_value=emit
    MAT[k]=m; return m
def cloth(col):
    """옷감: 아주 옅은 얼룩과 결"""
    k=('cloth',col)
    if k in MAT: return MAT[k]
    m=mat(col,.8,.18).copy(); n=m.node_tree; b=n.nodes['Principled BSDF']; t=n.nodes.new('ShaderNodeTexNoise'); t.inputs['Scale'].default_value=2.2; t.inputs['Detail'].default_value=5; tc=n.nodes.new('ShaderNodeTexCoord'); n.links.new(tc.outputs['Object'],t.inputs['Vector'])
    r=n.nodes.new('ShaderNodeMapRange'); r.inputs[1].default_value=.3; r.inputs[2].default_value=.7; r.inputs[3].default_value=.82; r.inputs[4].default_value=1.2; n.links.new(t.outputs[0],r.inputs[0])
    hs=n.nodes.new('ShaderNodeHueSaturation'); hs.inputs['Color'].default_value=lin(col); n.links.new(r.outputs[0],hs.inputs['Value']); n.links.new(hs.outputs[0],b.inputs['Base Color'])
    b.inputs['Sheen Weight'].default_value=.15; MAT[k]=m; return m
def ink():
    if 'ink' in MAT: return MAT['ink']
    m=bpy.data.materials.new('ink'); m.use_nodes=True; n=m.node_tree; n.nodes.clear(); o=n.nodes.new('ShaderNodeOutputMaterial'); e=n.nodes.new('ShaderNodeEmission'); e.inputs[0].default_value=(.004,.004,.007,1); t=n.nodes.new('ShaderNodeBsdfTransparent'); x=n.nodes.new('ShaderNodeMixShader')
    g=n.nodes.new('ShaderNodeNewGeometry'); lp=n.nodes.new('ShaderNodeLightPath'); s=n.nodes.new('ShaderNodeMath'); s.operation='SUBTRACT'; s.use_clamp=True; n.links.new(lp.outputs['Is Camera Ray'],s.inputs[0]); n.links.new(g.outputs['Backfacing'],s.inputs[1]); n.links.new(s.outputs[0],x.inputs[0]); n.links.new(t.outputs[0],x.inputs[1]); n.links.new(e.outputs[0],x.inputs[2]); n.links.new(x.outputs[0],o.inputs[0]); MAT['ink']=m; return m
LINE=.026
def obj(name,v,f,m,parent=None,loc=(0,0,0),bev=0,seg=3,smooth=True,line=LINE,rot=(0,0,0)):
    me=bpy.data.meshes.new(name); me.from_pydata([tuple(map(float,p)) for p in v],[],f); me.validate(); o=bpy.data.objects.new(name,me); bpy.context.scene.collection.objects.link(o); me.materials.append(m)
    import bmesh; bm=bmesh.new(); bm.from_mesh(me); bmesh.ops.recalc_face_normals(bm,faces=bm.faces); bm.to_mesh(me); bm.free()
    if smooth:
        for p in me.polygons: p.use_smooth=True
    if parent: o.parent=parent
    o.location=loc; o.rotation_euler=[math.radians(a) for a in rot]
    if bev: b=o.modifiers.new('b','BEVEL'); b.width=bev; b.segments=seg; b.limit_method='ANGLE'; b.angle_limit=.5; b.harden_normals=True
    if line:
        me.materials.append(ink()); s=o.modifiers.new('ink','SOLIDIFY'); s.thickness=line; s.offset=1; s.use_flip_normals=True; s.use_rim=False; s.material_offset=1
    return o
def tbox(name,b,t,z0,z1,m,parent,loc=(0,0,0),bev=.05,cut=1,shift=(0,0),line=LINE,rot=(0,0,0)):
    """아래(b=(가로,세로)) 위(t) 크기가 다른 상자"""
    v=[];f=[]
    for i in range(cut+1):
        k=i/cut; w=b[0]+(t[0]-b[0])*k; d=b[1]+(t[1]-b[1])*k; z=z0+(z1-z0)*k; sx,sy=shift[0]*k,shift[1]*k
        v+=[(-w/2+sx,-d/2+sy,z),(w/2+sx,-d/2+sy,z),(w/2+sx,d/2+sy,z),(-w/2+sx,d/2+sy,z)]
    f=[(3,2,1,0),tuple(cut*4+i for i in range(4))]
    for i in range(cut):
        for j in range(4): f.append((i*4+j,i*4+(j+1)%4,i*4+4+(j+1)%4,i*4+4+j))
    return obj(name,v,f,m,parent,loc,bev,line=line,rot=rot)
def plate(name,pts,y,th,m,parent,bev=.02,line=.014,loc=(0,0,0),rot=(0,0,0)):
    """앞면(xz)에 그린 다각형을 두께 있게"""
    n=len(pts); yy=(lambda p:y(p) if callable(y) else y); v=[(p[0],yy(p),p[1]) for p in pts]+[(p[0],yy(p)-th,p[1]) for p in pts]
    f=[tuple(range(n)),tuple(range(2*n-1,n-1,-1))]+[(i,(i+1)%n,n+(i+1)%n,n+i) for i in range(n)]
    return obj(name,v,f,m,parent,loc,bev,2,line=line,rot=rot)
def empty(name,parent=None,loc=(0,0,0)):
    e=bpy.data.objects.new(name,None); bpy.context.scene.collection.objects.link(e); e.parent=parent; e.location=loc; return e
# ───────── 머리카락
def bez(P,t):
    a=1-t; return P[0]*a**3+P[1]*3*a*a*t+P[2]*3*a*t*t+P[3]*t**3
class Hair:
    def __init__(s): s.v=[];s.f=[];s.c=[]
    def lock(s,P,w,th,cen,tip=0,n=13,root=.55,ridge=.35,blunt=0):
        """굽은 가닥 하나. tip=끝 색 비율"""
        P=[Vector(p) for p in P]; b=len(s.v); K=10
        for i in range(n+1):
            t=i/n; p=bez(P,t); T=(bez(P,min(1,t+.02))-bez(P,max(0,t-.02))).normalized(); N=(p-Vector(cen)); N=(N-T*N.dot(T)); N=N.normalized() if N.length>1e-4 else Vector((0,-1,0)); B=T.cross(N).normalized()
            pr=(root+(1-root)*min(1,t/.35)**.8)*(1-max(0,(t-.35)/.65)**(1.7 if not blunt else 6)*(1-blunt)); pr=max(pr,.004)
            for k in range(K):
                a=2*math.pi*k/K; x=math.cos(a); y=math.sin(a); y=y*(1-ridge*abs(x)**.7) if y>0 else y*.45; q=p+B*x*w/2*pr+N*y*th*pr*(1 if t<.75 else 1); s.v.append(q); s.c.append(max(0,min(1,(t-.60)/.28))*tip)
        for i in range(n):
            for k in range(K): s.f.append((b+i*K+k,b+i*K+(k+1)%K,b+(i+1)*K+(k+1)%K,b+(i+1)*K+k))
        s.f+=[tuple(b+k for k in range(K))[::-1],tuple(b+n*K+k for k in range(K))]
    def build(s,name,parent,c0,c1,line=.022):
        k=('hair',c0,c1)
        if k not in MAT:
            m=mat(c0,.42,.45).copy(); n=m.node_tree; b=n.nodes['Principled BSDF']; a=n.nodes.new('ShaderNodeAttribute'); a.attribute_name='tip'; x=n.nodes.new('ShaderNodeMix'); x.data_type='RGBA'; x.inputs[6].default_value=lin(c0); x.inputs[7].default_value=lin(c1); n.links.new(a.outputs['Fac'],x.inputs[0]); n.links.new(x.outputs[2],b.inputs['Base Color']); MAT[k]=m
        o=obj(name,s.v,s.f,MAT[k],parent,line=line); at=o.data.attributes.new('tip','FLOAT','POINT'); at.data.foreach_set('value',s.c); return o
HC=Vector((0,.04,.12))      # 머리 가운데(머리 관절 기준은 턱 밑)
def around(H,rnd,phis,end,R,w,th,flare,tip,start=.12,lift=.0,jit=.06,blunt=0,ridge=.35):
    """정수리에서 사방으로 내려오는 가닥. phi=0 이 앞, end=끝나는 각도(위에서 잰 도)"""
    for ph in phis:
        e=end(ph) if callable(end) else end; e=math.radians(e+rnd.uniform(-5,5)); p=math.radians(ph+rnd.uniform(-4,4)); d=Vector((math.sin(p),-math.cos(p),0)); fl=flare(ph) if callable(flare) else flare; fl*=rnd.uniform(.8,1.2); tw=rnd.uniform(-jit,jit)
        side=Vector((math.cos(p),math.sin(p),0))
        def S(a,k=1): return HC2+Vector((d.x*math.sin(a)*R[0]*k,d.y*math.sin(a)*R[1]*k,math.cos(a)*R[2]*k))
        HC2=Vector((0,.04,.74)); P=[S(start*e,.93),S(e*.42,1.06+lift),S(e*.78,1.06+lift)+side*tw,S(e,1.0+fl)+side*tw*2.4]; H.lock(P,w*rnd.uniform(.85,1.15),th,HC2,tip(ph) if callable(tip) else tip,blunt=blunt,ridge=ridge)
def skull(parent,col,front=1.12,side=.55,back=.25,k=1.055):
    v=[];f=[];n,m=44,24; a,b,c=.57*k,.54*k,.70*k; sg=lambda x,p:math.copysign(abs(x)**p,x)
    for i in range(m+1):
        for j in range(n):
            p=2*math.pi*j/n; y=math.sin(p); lo=front if y<-.55 else (side if y<.2 else back); lo=(lo-.70)/c; lo=max(-.95,min(.95,math.copysign(abs(lo)**(3.4/2),lo))); t=math.pi/2-(math.pi/2-math.asin(lo))*i/m
            v.append((a*sg(math.cos(t),2/4.2)*sg(math.cos(p),2/4.2),b*sg(math.cos(t),2/4.2)*sg(math.sin(p),2/4.2),c*sg(math.sin(t),2/3.4)+.72))
    for i in range(m):
        for j in range(n): f.append((i*n+j,i*n+(j+1)%n,i*n+n+(j+1)%n,i*n+n+j))
    return obj('skull',v,f,mat(col,.55,.3),parent,line=0)
def hair(kind,parent):
    H=Hair(); r=random.Random(7); c=None
    if kind=='pop':
        c=('#17171c','#8c1620'); red=lambda p:1 if 50<abs((p+180)%360-180)<140 else .15*(abs((p+180)%360-180)>=140)
        A=lambda p:abs((p+180)%360-180)
        F=lambda p:A(p)<46
        around(H,r,range(0,360,15),lambda p:88 if F(p) else (108 if A(p)<125 else 126),(.80,.80,.84),.44,.17,lambda p:.02 if F(p) else .20,red,jit=.05)
        around(H,r,[-50,-37,-24,-11,2,14,27,40,52],lambda p:86+5*math.sin(p*.35),(.76,.80,.80),.33,.13,.02,0,jit=.13)
        around(H,r,range(8,368,18),lambda p:66 if F(p) else 92,(.86,.84,.90),.46,.17,lambda p:.05 if F(p) else .27,lambda p:.9*red(p),jit=.09)
        around(H,r,range(0,360,24),lambda p:46 if F(p) else 70,(.90,.86,.95),.48,.17,lambda p:.06 if F(p) else .30,lambda p:.25*red(p),jit=.09)
        around(H,r,range(12,372,45),32,(.86,.84,.97),.46,.15,.10,0,jit=.10)
        H.lock([(.02,.05,1.55),(.10,.02,1.86),(.02,.02,2.06),(-.26,.0,2.24)],.32,.14,(0,.6,1.4)); H.lock([(.34,.05,1.50),(.50,.05,1.66),(.54,.05,1.82),(.46,.05,1.98)],.17,.09,(0,.6,1.4))
        skull(parent,'#141418',1.05,.5,.2)
    elif kind=='tae':
        c=('#7a5836','#7a5836')
        for i in range(8):   # 앞에서 뒤로 넘긴 큰 물결 (층마다 다르게)
            x=-.50+i*.145; q=r.uniform(-.06,.06); H.lock([(x+.10,-.52,1.14+.04*math.cos(i*1.7)),(x-.02,-.98,1.46+.16*math.sin(i*.45+.4)+q),(x-.20,-.42,1.98+.10*math.sin(i*.45)+q),(x-.30,.42,1.60)],.40,.20,(0,.05,.9),ridge=.6)
        for i in range(7): x=-.52+i*.165; q=r.uniform(-.08,.08); H.lock([(x+.05,-.35,1.55),(x-.05,-.25,1.98+q),(x-.10,.45,1.92+q),(x-.12,1.0,1.22+q*2)],.42,.18,(0,.05,.9),ridge=.6)
        for i in range(6): x=-.50+i*.19; H.lock([(x,.25,1.50),(x*1.1,.62,1.60),(x*1.12,.86,1.10),(x*1.05,.84,.52+.12*(i%2))],.36,.16,(0,.05,.9),ridge=.5)
        for i in range(7): q=r.uniform(-.08,.08); H.lock([(-.22,-.40+.13*i,1.50),(-.72,-.52+.17*i,1.76+q),(-1.02,-.44+.18*i,1.30),(-.92-.16*(i%2),-.62+.22*i,.80+.12*(i%3))],.36,.17,(0,.05,.9),ridge=.5)
        H.lock([(-.10,-.48,1.30),(-.42,-1.02,1.46),(-.72,-.92,1.0),(-.56,-.72,.66)],.32,.15,(0,.05,.9)); H.lock([(.0,-.48,1.26),(-.22,-1.0,1.36),(-.46,-.92,1.02),(-.36,-.72,.86)],.24,.12,(0,.05,.9))
        H.lock([(-.1,-.42,1.6),(-.35,-.65,1.98),(-.72,-.6,1.98),(-1.08,-.42,1.86)],.30,.14,(0,.05,.9)); H.lock([(.1,-.1,1.7),(-.05,-.2,2.1),(-.3,-.1,2.22),(-.62,-.0,2.24)],.28,.13,(0,.05,.9))
        skull(parent,'#33261c',1.18,.50,.25)
    elif kind=='bob':
        c=('#33241e','#33241e'); A=lambda p:abs((p+180)%360-180)
        around(H,r,range(56,308,12),lambda p:140,(.78,.78,.86),.36,.12,-.05,0,jit=.02,blunt=.6,ridge=.1)
        around(H,r,range(62,302,20),64,(.80,.80,.90),.46,.12,.0,0,jit=.02,ridge=.12)
        for sx in(-1,1):
            for k in range(6): o=.055*k; H.lock([(.12,-.42+.12*k,1.50+.02*k),(sx*(.34+o),-.82+.12*k,1.62),(sx*(.80+.02*k),-.70+.11*k,1.10),(sx*(.66+.03*k),-.50+.10*k,.02+.04*k)],.36,.13,(0,.05,.8),blunt=.55,ridge=.12)
        for k in range(5): H.lock([(.16,-.45,1.50),(.02-.10*k,-.96,1.52),(-.30-.09*k,-.90,1.24),(-.52-.05*k,-.70,.98-.05*k)],.30,.11,(0,.05,.8),blunt=.3,ridge=.12)
        for k in range(3): H.lock([(.12,-.45,1.50),(.30+.10*k,-.92,1.50),(.50+.08*k,-.84,1.26),(.62+.03*k,-.66,1.0)],.28,.11,(0,.05,.8),blunt=.3,ridge=.12)
        skull(parent,'#2a1d18',1.16,.2,.0)
    elif kind=='tail':
        c=('#15151b','#15151b'); A=lambda p:abs((p+180)%360-180)
        around(H,r,range(56,310,14),lambda p:112,(.76,.76,.86),.40,.12,-.05,0,jit=.02,ridge=.15); around(H,r,[-52,-40,-27,-14,-1,12,25,38,51],lambda p:86+4*math.sin(p),(.76,.80,.82),.30,.12,.02,0,jit=.06); around(H,r,range(0,360,24),lambda p:58,(.78,.78,.90),.44,.12,.0,0,jit=.03,ridge=.2)
        for s_ in(-1,1): H.lock([(s_*.30,-.35,1.5),(s_*.76,-.7,1.3),(s_*.76,-.66,.7),(s_*.66,-.56,.14)],.24,.11,(0,.05,.8))
        for i in range(9): a=i*.7; H.lock([(math.sin(a)*.05,.60,1.25),(math.sin(a)*.24,1.05,1.55),(math.sin(a)*.30,1.30+.05*math.cos(a),.75),(math.sin(a)*.16,1.15+.1*math.cos(a),-.35+.12*(i%3))],.32,.14,(0,1.05,.7))
        skull(parent,'#15151b',1.05,.45,.2)
    elif kind=='bowl':
        c=('#4a2f20','#4a2f20'); A=lambda p:abs((p+180)%360-180)
        around(H,r,range(0,360,11),lambda p:83 if A(p)<55 else 104,(.80,.80,.88),.34,.14,.0,0,jit=.015,blunt=.55,ridge=.2); around(H,r,range(5,365,24),52,(.80,.80,.92),.44,.13,.0,0,jit=.03,ridge=.2); skull(parent,'#3a251a',1.05,.55,.25)
    elif kind=='curl':
        c=('#a8481f','#a8481f')
        for i in range(210):
            z=1-2*(i+.5)/210; a=i*2.39996; q=math.sqrt(1-z*z); x,y=math.cos(a)*q,math.sin(a)*q
            if y<-.25 and z<.38: continue
            if z<-.75: continue
            p=Vector((x*.80,y*.76+.06,z*.86+.76)); a0=r.uniform(0,6.28); u=.17; H.lock([p+Vector((math.cos(a0)*u,math.sin(a0)*u,.05)),p+Vector((x*.25,y*.25,z*.2+.1)),p+Vector((-math.sin(a0)*u*1.4,math.cos(a0)*u*1.4,-.05)),p+Vector((-math.cos(a0)*u,-math.sin(a0)*u,-.12))],.24,.12,p-Vector((x,y,z))*.3,n=7,blunt=.4)
        skull(parent,'#7a3216',1.12,.4,.15)
    H.build('hair',parent,*c)
# ───────── 표정
SK={'pop':'#d59a68','tae':'#dba06c','ins':'#efbf98','girl':'#e8b48a','boy':'#e0aa7c','curl':'#edb890'}
FT={}
def face(who,eye='normal',brow=0,mouth='smile',look=0):
    """눈 모양, 눈썹(+ 걱정 / - 화남), 입 모양 → 얼굴 그림"""
    k=(who,eye,brow,mouth,look)
    if k in FT: return FT[k]
    N=1024; Z=2; im=Image.new('RGB',(N*Z,N*Z),SK[who]); d=ImageDraw.Draw(im); W=N*Z; U=lambda x,y:(x*W,y*W); BL=(17,16,22)
    fem=who in('ins','girl','curl'); ey=.60
    def poly(p,c): d.polygon([U(*q) for q in p],fill=c)
    def sm(p,n=8,close=True):   # 각진 눈매를 부드럽게
        o=[];m=len(p)
        for i in range(m if close else m-1):
            a,b,c,e=(p[(i+j)%m] if close else p[min(m-1,max(0,i+j))] for j in(-1,0,1,2))
            for q in range(n): t=q/n; o.append(tuple(.5*(2*b[z]+(c[z]-a[z])*t+(2*a[z]-5*b[z]+4*c[z]-e[z])*t*t+(3*b[z]-a[z]-3*c[z]+e[z])*t**3) for z in(0,1)))
        return o+([] if close else [p[-1]])
    def ln(p,w,c=BL):
        q=[U(*a) for a in p]; d.line(q,fill=c,width=int(w*W),joint='curve'); r=w*W/2
        for a in(q[0],q[-1]): d.ellipse([a[0]-r,a[1]-r,a[0]+r,a[1]+r],fill=c)
    # 볼 홍조
    for s,cx in((-1,.24),(1,.76)):
        o=1 if s>0 else -1; x=lambda t:cx+o*t; h=.066 if not fem else .078; w=.118 if not fem else .105; e=eye
        if e=='wink': e='shutR' if s>0 else 'normal'
        if e in('normal','fierce','sparkle'):
            tp=ey-h+(.026 if e=='fierce' else 0); sl=[(x(-w),ey-h*.05+(.03 if e=='fierce' else -.02)),(x(-w*.5),tp+(.012 if e=='fierce' else 0)),(x(w*.45),tp-(.012 if e=='fierce' else 0)),(x(w*1.02),ey-h*.62),(x(w*.92),ey+h*.62),(x(w*.45),ey+h),(x(-w*.55),ey+h),(x(-w*.92),ey+h*.5)]; poly(sm(sl),(250,250,250))
            px=cx+look*.03; pw,ph=(.046,.062) if e!='sparkle' else (.062,.076); 
            d.ellipse([*U(px-pw,ey-ph+.004),*U(px+pw,ey+ph+.004)],fill=(26,24,30))
            if e=='sparkle':
                for a,b,r in((-.018,-.026,.021),(.022,.022,.014),(-.012,.036,.009)): d.ellipse([*U(px+a-r,ey+b-r),*U(px+a+r,ey+b+r)],fill=(255,255,255))
            else: d.ellipse([*U(px-.028,ey-.040),*U(px-.004,ey-.016)],fill=(255,255,255))
            ln(sm(sl[0:4],8,False),.017 if not fem else .02); ln([sl[3],(x(w*1.02),ey-h*.1)],.010); 
            if fem: ln([sl[3],(x(w*1.28),ey-h*.95)],.013)
            ln([(x(-w*.4),ey+h),(x(w*.45),ey+h)],.004,(150,95,62))
        elif e=='dot':
            q=.104; d.rounded_rectangle([*U(cx-q*1.12,ey-q*.98),*U(cx+q*1.12,ey+q*.82)],int(.05*W),fill=(255,255,255),outline=BL,width=int(.011*W)); d.ellipse([*U(cx-.017,ey-.034),*U(cx+.017,ey+.020)],fill=BL)
        elif e=='wide':
            q=.112; d.ellipse([*U(cx-q,ey-q*1.12),*U(cx+q,ey+q)],fill=(255,255,255),outline=BL,width=int(.012*W)); d.ellipse([*U(cx-.034,ey-.045),*U(cx+.034,ey+.035)],fill=BL); d.ellipse([*U(cx-.022,ey-.036),*U(cx-.002,ey-.014)],fill=(255,255,255))
        elif e in('shut','shutR'): ln([(x(w),ey-.05),(x(-w*.7),ey+.005),(x(w*.9),ey+.05)],.017)
        elif e=='happy': ln([(cx+w*math.cos(a),ey+.035-.075*math.sin(a)) for a in np.linspace(0,math.pi,14)],.018)
        elif e=='closed': ln([(cx+w*math.cos(a),ey+.02+.03*math.sin(a)) for a in np.linspace(0,math.pi,14)],.015)
        by=ey-.150-(.03 if eye in('dot','wide') else 0)-(.012 if brow>0 else -.012*(brow<0)); t=.046*brow; bw=.046 if not fem else .024
        a,b=(x(-w*.95),by-t),(x(w*1.05),by+t*.75); m_=(x(.0),by-.012-abs(t)*.15); poly([(a[0],a[1]-bw*.5),(m_[0],m_[1]-bw*.62),(b[0],b[1]-bw*.15),(b[0],b[1]+bw*.12),(m_[0],m_[1]+bw*.42),(a[0],a[1]+bw*.5)],(24,20,22) if who!='tae' else (38,27,20))
    mx,my=.47 if who=='pop' else .49,.835; RD=(122,30,38); TG=(224,96,98)
    def cup(w,h,top=0,teeth=True):
        p=[(mx-w,my-h*.35-top),(mx+w,my-h*.35+top)]+[(mx+w*math.cos(a),my-h*.35+h*1.25*math.sin(a)) for a in np.linspace(.12,math.pi-.12,18)]; q=[U(*z) for z in p]
        M=Image.new('L',im.size,0); ImageDraw.Draw(M).polygon(q,fill=255); L=Image.new('RGB',im.size,RD); e=ImageDraw.Draw(L); e.ellipse([*U(mx-w*.62,my+h*.28),*U(mx+w*.62,my+h*1.5)],fill=TG)
        if teeth: e.rectangle([*U(mx-w,my-h*.6),*U(mx+w,my-h*.35+max(.012,h*.24))],fill=(250,250,250))
        im.paste(L,(0,0),M); d.line(q+[q[0]],fill=BL,width=int(.011*W),joint='curve')
    if mouth=='smile': ln([(mx-.095,my-.012),(mx-.05,my+.008),(mx,my+.012),(mx+.05,my+.008),(mx+.095,my-.012)],.009)
    elif mouth=='flat': ln([(mx-.05,my),(mx+.05,my)],.009)
    elif mouth=='smirk': ln([(mx-.10,my+.022),(mx-.02,my+.018),(mx+.07,my-.006),(mx+.115,my-.030)],.011)
    elif mouth=='grin':
        p=[(mx-.13,my+.03),(mx,my+.012),(mx+.13,my-.04),(mx+.12,my+.000),(mx+.02,my+.048)]; poly(p,(250,250,250)); ln(p+[p[0]],.009)
    elif mouth=='clench': d.rounded_rectangle([*U(mx-.095,my-.034),*U(mx+.095,my+.032)],int(.02*W),fill=(250,250,250),outline=BL,width=int(.010*W)); ln([(mx-.09,my),(mx+.09,my)],.004,(120,120,128))
    elif mouth=='o1': cup(.066,.034,teeth=False)
    elif mouth=='o2': cup(.086,.068)
    elif mouth=='big': cup(.125,.100)
    elif mouth=='gasp': d.ellipse([*U(mx-.065,my-.065),*U(mx+.065,my+.075)],fill=RD,outline=BL,width=int(.011*W)); d.ellipse([*U(mx-.04,my+.015),*U(mx+.04,my+.068)],fill=TG)
    if who=='pop':
        c=(.775,.765); a=math.radians(-28); f=lambda x,y:(c[0]+x*math.cos(a)-y*math.sin(a),c[1]+x*math.sin(a)+y*math.cos(a)); poly([f(-.10,-.040),f(.10,-.040),f(.10,.040),f(-.10,.040)],(236,232,226)); ln([f(-.10,-.040),f(.10,-.040),f(.10,.040),f(-.10,.040),f(-.10,-.040)],.004,(120,108,100)); ln([f(-.034,-.04),f(-.034,.04)],.003,(190,182,174)); ln([f(.034,-.04),f(.034,.04)],.003,(190,182,174))
        if eye=='dot': q=.955; d.ellipse([*U(q-.022,.60),*U(q+.022,.655)],fill=(210,238,255),outline=BL,width=int(.006*W)); 
    if who=='curl':
        for a,b in((.16,.735),(.21,.75),(.26,.735),(.74,.735),(.79,.75),(.84,.735)): d.ellipse([*U(a-.008,b-.008),*U(a+.008,b+.008)],fill=(178,112,76))
    im=im.resize((N,N),Image.LANCZOS); a=np.asarray(im.convert('RGBA')).astype(np.float32)[::-1]/255; I=bpy.data.images.new('face',N,N); I.pixels.foreach_set(a.ravel()); I.update(); I.pack(); FT[k]=I; return I
# ───────── 몸
UNI=dict(coat='#1f2c4a',pants='#4b4d52',shirt='#e2e5ea',tie='#8e1f2b',shoe='#dfe0e3')
class Person:
    def __init__(s,who,scale=1):
        s.who=who; s.J={}; R=s.root=empty(who); R.scale=(scale,)*3; s.body=empty('body',R,(0,0,2.62)); s.chest=empty('chest',s.body,(0,0,0)); fem=who in('ins','girl','curl'); nar=.86 if fem else (1.06 if who=='tae' else 1)
        s.nar=nar; skin=mat(SK[who],.55,.3); s.skin=skin; coat=cloth(UNI['coat']) if who!='ins' else cloth('#d6dbe3'); sh=cloth(UNI['shirt'] if who!='ins' else '#9fc0e2'); pants=cloth(UNI['pants'] if who not in('ins',) else '#222c49'); shoe=mat(UNI['shoe'],.5,.35) if who!='ins' else mat('#1b1b20',.4,.4); w=nar
        if who in('girl','curl'): pants=cloth('#22232b')
        C=s.chest; coatlen=-.02 if who!='ins' else -1.55
        # 셔츠 몸통, 넥타이, 겉옷
        tbox('shirt',(1.98*w,1.02),(1.86*w,.98),.0,2.52,sh,C,bev=.08)
        top,bot=2.56,coatlen; W0,W1=2.30*w,2.08*w; D0=1.26
        op=lambda z:(.50 if z<.9 else .50)*w      # 앞섶 벌어진 폭
        def panel(sg):   # 앞판
            xo=lambda z:(W0/2+(W1/2-W0/2)*max(0,z)/top)*sg*(1.0 if z>=0 else 1+.10*(-z)); g=.44*w if who!='ins' else .40*w
            return plate('front',[(xo(bot),bot),(sg*(g+(0 if who!='ins' else .12)),bot),(sg*g,1.0),(sg*g*.92,2.05),(sg*.42*w,top),(xo(top),top)],-.50,.13,coat,C,.035,.018)
        panel(-1); panel(1)
        plate('backp',[(-W0/2*(1 if bot>-1 else 1.12),bot),(W0/2*(1 if bot>-1 else 1.12),bot),(W1/2,top),(-W1/2,top)],.64,.13,coat,C,.04,.018)
        for sg in(-1,1):
            x0,x1=W0/2,W1/2; v=[(sg*x0*(1 if bot>-1 else 1.11),-.60,bot),(sg*x0*(1 if bot>-1 else 1.11),.62,bot),(sg*x1,.62,top),(sg*x1,-.60,top)]; v+=[(p[0]-sg*.12,p[1],p[2]) for p in v]; obj('side',v,[(0,1,2,3),(7,6,5,4),(0,4,5,1),(1,5,6,2),(2,6,7,3),(3,7,4,0)],coat,C,bev=.035,line=.018)
        for sg in(-1,1): tbox('yoke',(W1/2-.44,1.24),(W1/2-.47,1.04),2.44,2.64,coat,C,(sg*(W1/4+.22),0,0),bev=.05,line=.018)
        tbox('yokeb',(1.2,.5),(1.2,.4),2.44,2.64,coat,C,(0,.36,0),bev=.05,line=0)
        edge='#8d93a3' if who in('tae','girl','curl') else None
        for sg in(-1,1):   # 옷깃
            a=[(sg*.40*w,2.60),(sg*.83*w,2.36),(sg*.74*w,2.10),(sg*.96*w,1.98),(sg*.44*w,.98)]
            plate('lapel',a,-.635,.055,coat if who!='ins' else cloth('#dde2e9'),C,.012,.016)
            if edge: 
                e=mat(edge,.6); P=[a[0],a[1],a[2],a[3],a[4]]
                for p,q in zip(P,P[1:]):
                    dx,dz=q[0]-p[0],q[1]-p[1]; L=math.hypot(dx,dz); nx,nz=-dz/L*.022,dx/L*.022; plate('pipe',[(p[0]-nx,p[1]-nz),(q[0]-nx,q[1]-nz),(q[0]+nx,q[1]+nz),(p[0]+nx,p[1]+nz)],-.69,.022,e,C,0,0)
            up=.20 if who=='tae' else 0; op2=.10 if who=='tae' else 0
            plate('collar',[(sg*(.12+op2*2),2.30-op2),(sg*(.44+op2),2.06),(sg*(.62+op2),2.44),(sg*.56,2.76+up),(sg*.34,2.68+up)],-.58,.09,sh,C,.018,.016)
            tbox('collarS',(.12,.95),(.10,.95),2.5,2.78+up*.6,sh,C,(sg*.60*min(1,w*1.03),0,0),bev=.03,line=.014)
            if who!='ins': plate('pocket',[(sg*.62*w,.52),(sg*1.04*w,.52),(sg*1.05*w,.28),(sg*.62*w,.28)],-.625,.05,coat,C,.012,.012)
        plate('chestp',[(.58*w,1.80),(.98*w,1.84),(.98*w,1.76),(.58*w,1.72)],-.625,.035,coat,C,.008,.010)
        tbox('collarB',(1.2,.12),(1.12,.10),2.5,2.82,sh,C,(0,.46,0),bev=.03,line=.014)
        neck=tbox('neck',(.62,.60),(.60,.58),2.35,2.98,skin,C,bev=.12,line=0)
        plate('vneck',[(-.24,2.62),(.24,2.62),(.0,2.10 if who!='tae' else 1.75)],-.505,.03,skin,C,0,0)
        if who!='ins':
            t=cloth(UNI['tie']); kz=2.02 if who!='tae' else 1.72
            plate('knot',[(-.15,kz+.12),(.15,kz+.12),(.10,kz-.20),(-.10,kz-.20)],-.53,.15,t,C,.03,.016); s.tie=empty('tie',C,(0,-.56,kz-.16)); plate('tie',[(-.10,0),(.10,0),(.20,-1.42),(0,-1.66),(-.20,-1.42)],0,.07,t,s.tie,.018,.016)
            for sg in(-1,1): plate('band',[(sg*.12,kz+.10),(sg*.05,kz-.02),(sg*.36,2.62),(sg*.46,2.62)],-.53,.05,t,C,.01,.012)
            gold=mat('#b98d3e',.3,.6)
            for z in(1.05,.70,.34): bpy.ops.mesh.primitive_cylinder_add(radius=.055,depth=.05,rotation=(math.pi/2,0,0),location=(-.53*w,-.655,z)); o=bpy.context.object; o.parent=C; o.data.materials.append(gold)
        else:
            tbox('belt',(1.80*w,1.10),(1.80*w,1.10),-.10,.10,mat('#16161a',.5),C,bev=.03,line=0); 
        # 머리
        s.head=empty('head',C,(0,0,2.80)); s.head.scale=(1.18,)*3; s._head(skin)
        # 팔
        for sd,sg in(('R',-1),('L',1)):
            sx=sg*(W1/2+.47*w+.03); a=s.J[sd+'A']=empty(sd+'A',C,(sx,0,2.42)); e=s.J[sd+'E']=empty(sd+'E',a,(0,0,-1.22)); aw=w*.98; roll=(who=='pop' and sd=='R') or who=='tae'
            tbox('upper',(.98*aw,.98),(.84*aw,.90),-1.42 if not(who=='pop' and sd=='R') else -1.16,.16,coat,a,bev=.07,shift=(-sg*.02,0))
            if roll:
                cf=cloth('#d2d6dd'); 
                if who=='pop':
                    tbox('cuff',(1.10,1.10),(1.08,1.08),-.40,-.02,cf,e,bev=.06); bd=cloth('#cbc5b9'); r=random.Random(3); z=-.34; tbox('fore',(.92,.92),(.94,.94),-1.36,-.3,bd,e,bev=.05)
                    for i in range(8): g=.975-.004*i; tbox('wrap',(g,g),(g+.022,g+.022),z-.14,z+.012,bd,e,(0,0,0),bev=.022,line=.012,rot=(r.uniform(-1.2,1.2),r.uniform(-2.6,2.6),0)); z-=.128
                    s.crack=empty('crack',e,(0,0,-.98)); hz=-1.36
                else:
                    tbox('roll',(1.06,1.06),(1.0,1.0),-.26,.05,coat,e,bev=.06); tbox('cuff',(1.0,1.02),(1.0,1.02),-.42,-.24,cf,e,bev=.04); tbox('fore',(.78,.78),(.76,.76),-1.12,-.38,skin,e,bev=.08); hz=-1.08
                    if sd=='L': tbox('wrist',(.84,.84),(.84,.84),-.92,-.76,mat('#1668e0',.4,.5),e,bev=.03)
            else: tbox('fore',(1.06*aw,1.02),(1.0*aw,.98),-1.18,.12,coat,e,bev=.07); tbox('hem',(1.0*aw,.96),(1.0*aw,.96),-1.24,-1.12,cloth('#e9ebee') if who!='ins' else coat,e,bev=.03,line=.014); hz=-1.2
            h=s.J[sd+'H']=empty(sd+'H',e,(0,0,hz)); tbox('hand',(.66*aw,.60),(.68*aw,.62),-.36,.08,skin,h,bev=.09); tbox('thumb',(.20,.24),(.20,.24),-.26,.02,skin,h,(-sg*.12,-.36,0),bev=.05,line=.014)
        # 다리
        for sd,sg in(('R',-1),('L',1)):
            l=s.J[sd+'L']=empty(sd+'L',s.body,(sg*.565*w,0,.08)); k=s.J[sd+'K']=empty(sd+'K',l,(0,0,-1.28)); lw=w if not fem else .82
            tbox('thigh',(1.06*lw,1.04),(1.03*lw,.98),-1.42,.02,pants,l,bev=.05); tbox('shin',(1.11*lw,1.08),(1.07*lw,1.05),-.98,.12,pants,k,bev=.05)
            f=s.J[sd+'F']=empty(sd+'F',k,(0,0,-1.02)); fw=1.12*lw; tbox('sole',(fw,1.50),(fw,1.48),-.40,-.24,shoe if who=='ins' else mat('#dcdde0',.5,.3),f,(0,-.18,0),bev=.05); tbox('shoe',(fw*.96,1.42),(fw*.84,.95),-.26,.12,shoe,f,(0,-.18,0),shift=(0,.16),bev=.13)
            if who!='ins':
                for i in range(3): tbox('lace',(.46*lw,.05),(.46*lw,.05),0,.035,mat('#c9cbd0',.6),f,(0,-.62+i*.13,-.02+i*.055),bev=.01,line=0,rot=(-22,0,0))
        if who in('girl','curl'): # 주름치마
            n=26; v=[];g=cloth('#4b4d52')
            for z,q in((.30,1.0),(-.82,1.20)):
                for i in range(n*2): a=math.pi*i/n; k=q*(1.03 if i%2 else .95); v.append((math.copysign(abs(math.cos(a))**.6,math.cos(a))*1.06*w*k,math.copysign(abs(math.sin(a))**.6,math.sin(a))*.66*k,z))
            m=n*2; obj('skirt',v,[(i,(i+1)%m,m+(i+1)%m,m+i) for i in range(m)],g,s.body,smooth=False,line=.018)
        if who=='ins': s.tab=tbox('tablet',(1.05,.07),(1.05,.07),-.72,.72,mat('#20242e',.25,.6),C,(.38,-.98,1.30),bev=.03,rot=(-8,0,-6)); 
        s.pose({}); s.setface()
    def _head(s,skin):
        a,b,c=.58,.58,.66; n=2.6; q=5.0; NU,NV=72,48; v=[];f=[]; sg=lambda x,p:math.copysign(abs(x)**p,x)
        for i in range(NV+1):
            t=math.pi*i/NV-math.pi/2
            for j in range(NU): p=2*math.pi*j/NU; v.append((a*sg(math.cos(t),2/q)*sg(math.cos(p),2/n),b*sg(math.cos(t),2/q)*sg(math.sin(p),2/n),c*sg(math.sin(t),2/q)+c))
        for i in range(NV):
            for j in range(NU): f.append((i*NU+j,i*NU+(j+1)%NU,(i+1)*NU+(j+1)%NU,(i+1)*NU+j))
        o=obj('skull0',v,f,skin,s.head,line=.022); o.location=(0,0,.02); me=o.data; m=mat(SK[s.who],.55,.3).copy(); nt=m.node_tree; s.tex=nt.nodes.new('ShaderNodeTexImage'); s.tex.extension='EXTEND'; s.tex.interpolation='Cubic'; nt.links.new(s.tex.outputs[0],nt.nodes['Principled BSDF'].inputs['Base Color']); me.materials.append(m)
        uv=me.uv_layers.new()
        for p in me.polygons:
            p.material_index=2; fr=p.normal.y<-.12
            for li in p.loop_indices: q=me.vertices[me.loops[li].vertex_index].co; uv.data[li].uv=((q.x/a+1)/2,q.z/(2*c)) if fr else (.5,.06)
        for sg_ in(-1,1):
            bpy.ops.mesh.primitive_uv_sphere_add(radius=1,segments=16,ring_count=10,location=(sg_*.60,.05,.58)); e=bpy.context.object; e.scale=(.10,.13,.17); e.parent=s.head; e.data.materials.append(skin); bpy.ops.object.shade_smooth()
        hair({'pop':'pop','tae':'tae','ins':'bob','girl':'tail','boy':'bowl','curl':'curl'}[s.who],s.head)
        if s.who in('ins','boy'):
            g=mat('#6b6a70',.3,.6) if s.who=='ins' else mat('#15151a',.35,.5)
            for x in(-.29,.29):
                bpy.ops.mesh.primitive_torus_add(major_radius=.215,minor_radius=.014 if s.who=='ins' else .032,major_segments=36 if s.who=='ins' else 4,minor_segments=8,location=(x,-.615,.565),rotation=(math.pi/2,0 if s.who=='ins' else math.pi/4,0)); e=bpy.context.object; e.parent=s.head; e.data.materials.append(g); bpy.ops.object.shade_smooth()
                if s.who=='boy': e.scale=(1.12,.95,1)
            for x0,x1,y0,y1 in((-.08,.08,-.63,-.63),(-.50,-.60,-.60,.05),(.50,.60,-.60,.05)):
                p,q=Vector((x0,y0,.60)),Vector((x1,y1,.62)); bpy.ops.mesh.primitive_cylinder_add(radius=.013 if s.who=='ins' else .026,depth=(q-p).length,location=(p+q)/2,rotation=(q-p).to_track_quat('Z','Y').to_euler()); e=bpy.context.object; e.parent=s.head; e.data.materials.append(g)
    def setface(s,**k): s.tex.image=face(s.who,**k)
    def pose(s,P,loc=None,rz=None):
        """P: 관절 이름 → (rx,ry,rz) 도. body/chest/head/RA/RE/RH/LA/LE/LH/RL/RK/RF/LL/LK/LF, 'z': 몸 높이 변화"""
        for n,o in list(s.J.items())+[('body',s.body),('chest',s.chest),('head',s.head)]: o.rotation_euler=[math.radians(a) for a in P.get(n,(0,0,0))]
        s.body.location=(P.get('x',0),P.get('y',0),3.22+P.get('z',0))
        if loc is not None: s.root.location=loc
        if rz is not None: s.root.rotation_euler=(0,0,math.radians(rz))
