"""팝콘 히어로 3D 인물 2판: 원본 그림에서 잰 머리 가닥, 둥근 관절의 옷, 움직이는 표정, 흔들리는 머리와 옷자락"""
import people as p1
from people import *
import faces
S2=lambda x,p:math.copysign(abs(x)**p,x)
# ───────── 머리
def strands(n,src,dst):
    """머릿결: 뿌리는 어둡고, 한쪽 면은 진하고, 능선은 밝고, 가는 선 두 줄"""
    A=lambda k:(lambda q:(setattr(q,'attribute_name',k),q.outputs['Fac'])[1])(n.nodes.new('ShaderNodeAttribute')); hx,ht=A('hx'),A('ht')
    def MR(v,a,b,c,d):
        m=n.nodes.new('ShaderNodeMapRange'); m.interpolation_type='SMOOTHSTEP'; n.links.new(v,m.inputs[0]); [setattr(m.inputs[i+1],'default_value',q) for i,q in enumerate((a,b,c,d))]; return m.outputs[0]
    def MU(a,b,op='MULTIPLY'):
        m=n.nodes.new('ShaderNodeMath'); m.operation=op
        for i,q in enumerate((a,b)):
            if isinstance(q,(int,float)): m.inputs[i].default_value=q
            else: n.links.new(q,m.inputs[i])
        return m.outputs[0]
    def line(c,w): d=MU(MU(hx,c,'SUBTRACT'),0,'ADD'); m=n.nodes.new('ShaderNodeMath'); m.operation='ABSOLUTE'; n.links.new(d,m.inputs[0]); return MR(m.outputs[0],w*.6,w,.52,1)
    k=MU(MR(ht,.10,.34,.55,1),MR(hx,-.34,-.28,.66,1)); hi=MU(MR(hx,.02,.08,0,1),MU(MR(hx,.34,.40,1,0),MU(MR(ht,.30,.36,0,1),MR(ht,.72,.80,1,0)))); k=MU(k,MU(1,MU(hi,.95),'ADD')); k=MU(k,MU(line(-.62,.05),line(.62,.045))); v=n.nodes.new('ShaderNodeVectorMath'); v.operation='SCALE'; n.links.new(src,v.inputs[0]); n.links.new(k,v.inputs[3]); n.links.new(v.outputs[0],dst)
class Hair2:
    def __init__(s): s.v=[];s.f=[];s.c=[];s.w=[];s.ph=[];s.a=[];s.t=[];s.n=0
    def lock(s,P,w,th,cen=(0,.05,.8),tip=0,n=20,t0=.60,groove=.10,root=.62,flat=.42):
        P=[Vector(p) for p in P]; b=len(s.v); K=16; cen=Vector(cen); N0=None; ph=random.Random(s.n*7+3).uniform(.55,1.35); s.n+=1
        for i in range(n+1):
            t=i/n; p=bez(P,t); T=(bez(P,min(1,t+.02))-bez(P,max(0,t-.02))).normalized(); N=p-cen; N=N-T*N.dot(T); q_=N.length/max(1e-6,(p-cen).length); N=N.normalized() if N.length>1e-4 else Vector((0,-1,0))
            if N0 is not None: k_=min(1,q_*1.2) if N.dot(N0)>0 else 0; M_=N0-T*N0.dot(T); N=(M_.normalized()*(1-k_*.5)+N*k_*.5).normalized()
            N0=N; B=T.cross(N).normalized()
            pr=(root+(1-root)*math.sin(min(1,t/.34)*math.pi/2))*(1-max(0,(t-.34)/.66)**1.18); pr=max(pr,.002)   # 삼분의 일에서 가장 넓고 끝은 뾰족
            for k in range(K):
                a=2*math.pi*k/K; x=math.cos(a); y=math.sin(a); r=1
                if y>0: y=y*(1-.42*abs(x)**1.2)*(1-groove*(1-math.cos(4*math.pi*x))*.9*min(1,t*4))
                else: y*=flat
                s.v.append(p+B*x*w/2*pr+N*y*th*(pr**.8)); s.c.append(max(0,min(1,(t-t0)/(1-t0)*1.5))*tip); s.w.append(max(0,t-.18)**1.6); s.ph.append(ph); s.a.append(x if math.sin(a)>-.2 else 0); s.t.append(t)
        for i in range(n):
            for k in range(K): s.f.append((b+i*K+k,b+i*K+(k+1)%K,b+(i+1)*K+(k+1)%K,b+(i+1)*K+k))
        s.f+=[tuple(b+k for k in range(K))[::-1],tuple(b+n*K+k for k in range(K))]
    def build(s,parent,c0,c1,line=.02):
        m=mat(c0,.60,.22).copy(); n=m.node_tree; b=n.nodes['Principled BSDF']; a=n.nodes.new('ShaderNodeAttribute'); a.attribute_name='tip'; x=n.nodes.new('ShaderNodeMix'); x.data_type='RGBA'; x.inputs[6].default_value=lin(c0); x.inputs[7].default_value=lin(c1); n.links.new(a.outputs['Fac'],x.inputs[0]); strands(n,x.outputs[2],b.inputs['Base Color'])
        o=obj('hair2',s.v,s.f,m,parent,line=line); at=o.data.attributes.new('tip','FLOAT','POINT'); at.data.foreach_set('value',s.c)
        for q_,w_ in(('hx',s.a),('ht',s.t)): at=o.data.attributes.new(q_,'FLOAT','POINT'); at.data.foreach_set('value',w_)
        return o,np.array([tuple(v) for v in s.v],np.float32),np.array(s.w,np.float32),np.array(s.ph,np.float32)
def surf(az,th,k=1,R=(.90,.88,.92),c=(0,.06,.80)):
    a,t=math.radians(az),math.radians(th); return Vector((c[0]+R[0]*k*math.sin(t)*math.sin(a),c[1]-R[1]*k*math.sin(t)*math.cos(a),c[2]+R[2]*k*math.cos(t)))
def fall(H,rnd,az,th0,th1,w,thk,k0=.93,k1=1.0,bulge=1.10,out=0,up=0,tip=0,twist=0,**kw):
    """머리 위를 따라 흘러내리는 가닥. out=끝이 밖으로, up=끝이 위로"""
    a1=az+twist; P=[surf(az,th0,k0),surf(az+twist*.3,th0+(th1-th0)*.38,bulge),surf(az+twist*.7,th0+(th1-th0)*.76,bulge),surf(a1,th1,k1)]; d=Vector((math.sin(math.radians(a1)),-math.cos(math.radians(a1)),0)); P[3]+=d*out+Vector((0,0,up)); P[2]+=Vector((0,0,-abs(up)*.35)); H.lock(P,w,thk,tip=tip,**kw)
def pt(H,root,tip,w,th,bul=.12,tipc=0,curl=0,**kw):
    """뿌리와 끝을 직접 정한 가닥 (원본 그림에서 잰 값)"""
    a,b=Vector(root),Vector(tip); c=Vector((0,.05,.80)); d=(b-c); d.z*=.35; d=d.normalized(); H.lock([a,a.lerp(b,.38)+((a.lerp(b,.38)-c).normalized())*bul,a.lerp(b,.78)+d*bul*.7-Vector((0,0,curl)),b],w,th,tip=tipc,**kw)
def hair2(kind,parent):
    H=Hair2(); r=random.Random(11)
    if kind=='pop':
        c=('#1d1d24','#97202c')
        for az in range(95,266,17): fall(H,r,az+r.uniform(-4,4),62,150-6*math.cos(math.radians(az*2)),.34,.12,bulge=1.05,k1=.86,out=r.uniform(-.02,.05))     # 목덜미
        for az in range(88,273,16): fall(H,r,az+r.uniform(-4,4),44,121+r.uniform(-9,9),.38,.14,bulge=1.09,k1=1.03,out=r.uniform(.0,.09),up=r.uniform(-.02,.05))
        for sg in(-1,1):   # 옆: 끝이 바깥으로 꺾여 올라간다 (붉은 끝)
            J=lambda q:r.uniform(-q,q)
            for (rz,mx_,mz,tx,tz,ty,w,red) in ((1.62,.98,1.02,1.30,1.27,-.06,.46,1),(1.40,.99,.62,1.24,.83,-.16,.46,1),(1.10,.90,.40,1.04,.52,-.28,.36,1),(1.50,1.00,.86,1.20,1.05,.32,.46,1),(1.25,.96,.52,1.12,.66,.26,.42,1),(1.68,.72,1.44,.92,1.70,.02,.40,.45),(1.66,.80,1.24,1.06,1.46,.44,.42,.6)):
                k=1 if sg<0 else .92; a_=(sg*.14,ty*.4+.05,rz-.02); H.lock([a_,(sg*(mx_*.66+.10),ty*.8-.02,rz+.02),(sg*(mx_*.98)*k,ty,mz+.10),(sg*(tx*1.04*k+J(.02)),ty+J(.04),tz-.13+J(.02))],w*1.22,.19,tip=red*.9,t0=.58)
            for (tx,tz,ty,w) in ((.80,.28,-.34,.24),(.86,.36,-.10,.26),(.80,.22,.16,.28),(.74,.40,-.50,.22)): pt(H,(sg*.40,ty*.6,1.30),(sg*tx,ty,tz+J(.03)),w,.11,bul=.15)   # 귀 앞뒤
        for az in range(-180,180,24): fall(H,r,az+r.uniform(-6,6),4,104+r.uniform(-10,10) if abs(az)>50 else 62,.50,.13,bulge=1.10,k0=.98,k1=1.04,out=r.uniform(.0,.04),up=r.uniform(-.01,.03),twist=r.uniform(-10,10))          # 정수리 덮개
        for (rx,tx,tz,w,b) in ((-.50,-.68,.50,.30,.20),(-.36,-.50,.62,.32,.22),(-.22,-.38,.74,.30,.23),(-.14,-.12,.60,.36,.25),(.02,.05,.74,.28,.24),(.10,.26,.92,.26,.22),(.24,.38,.76,.28,.23),(.36,.52,.66,.34,.22),(.50,.64,.46,.28,.20)): pt(H,(rx*.55+.03,-.22,1.62),(tx,-.72+.22*tx*tx,tz+.02),w*1.42,.15,bul=b+.08)   # 앞머리
        for (rx,tx,tz,w) in ((-.10,-.28,1.02,.34),(.10,.16,1.10,.32),(-.34,-.62,.98,.34),(.34,.58,1.00,.34)): pt(H,(rx,-.05,1.70),(tx,-.80,tz+.06),w*1.35,.14,bul=.20)
        H.lock([(.13,.0,1.56),(.24,-.04,1.96),(.04,-.04,2.06),(-.20,-.04,2.26)],.29,.15,(0,.7,1.4),root=1.0,groove=.03); H.lock([(.40,.05,1.52),(.56,.05,1.72),(.58,.05,1.86),(.50,.05,2.06)],.15,.09,(0,.7,1.4),root=1.0,groove=0)
        for (rx,ry,tx,ty,tz) in ((.45,.1,.92,.05,1.50),(-.3,.3,-.72,.62,1.62),(.2,.45,.42,.86,1.55)): pt(H,(rx,ry,1.60),(tx,ty,tz),.24,.10,bul=.10,curl=.05)
        core=('#131318',1.02,.42,.12); 
    elif kind=='tae':
        c=('#7d5a37','#7d5a37'); Q=[(-.60,.92),(-.47,1.12),(-.33,1.22),(-.17,1.28),(.0,1.30),(.16,1.28),(.31,1.22),(.45,1.12),(.56,1.02)]
        for i,(x,z) in enumerate(Q):   # 이마에서 솟아 뒤로 넘어가는 굵은 물결
            h=1.86-.045*abs(i-4)+.05*(i%2); H.lock([(x+.05,-.50,z-.10),(x+.03,-.92-.05*(i%2),z+.20),(x-.32,-.84+.07*i,h+.06),(x-.60-.07*(i%2),-.12+.07*i,h-.12-.07*(i%3))],.36,.17,(0,.1,.9),root=.62)
        for i in range(8): x=-.56+i*.16; H.lock([(x+.05,-.30,1.52),(x-.04,-.25,1.96+.06*(i%2)),(x-.10,.45,1.94),(x-.14+.06*(i%2),.98,1.34+.12*(i%3))],.38,.16,(0,.1,.9))
        for i in range(9): x=-.62+i*.155; H.lock([(x*.8,.20,1.56),(x*1.05,.66,1.70),(x*1.14,.98,1.24),(x*1.12+.04*(i%2),.92,.66+.13*(i%3))],.32,.14,(0,.1,.9))
        for (y0,tx,ty,tz,w) in ((-.42,-.98,-.62,.66,.34),(-.30,-1.10,-.40,.92,.34),(-.12,-1.12,-.12,.66,.36),(.06,-1.16,.14,.98,.34),(.24,-1.08,.40,.72,.34),(.40,-.98,.66,1.02,.32),(-.36,-.84,-.82,.46,.26)): H.lock([(-.24,y0,1.52),(-.70,y0-.10,1.82),(-1.04,ty,1.36),(tx,ty,tz)],w,.16,(0,.1,.9))   # 왼쪽으로 흘러내린 옆머리
        for (y0,tx,ty,tz,w) in ((-.30,.86,-.50,1.16,.28),(-.05,.92,-.10,1.24,.30),(.20,.90,.25,1.18,.30),(.42,.80,.58,1.10,.28)): H.lock([(.26,y0,1.56),(.58,y0,1.82),(.86,ty,1.60),(tx,ty,tz)],w,.13,(0,.1,.9))
        H.lock([(-.12,-.50,1.20),(-.40,-1.04,1.42),(-.70,-.98,.98),(-.50,-.74,.60)],.32,.14,(0,.05,.9)); H.lock([(-.02,-.52,1.18),(-.20,-1.0,1.30),(-.44,-.96,1.02),(-.30,-.74,.80)],.22,.10,(0,.05,.9))
        for (x,y,tx,ty,tz) in ((.05,-.1,-.28,.05,2.16),(-.3,.0,-.78,.05,1.98),(.3,.3,.52,.55,1.98),(-.1,.5,-.30,.95,1.86)): H.lock([(x,y,1.80),(x*.9,y,2.06),(tx*.7,ty,tz+.05),(tx,ty,tz)],.20,.10,(0,.6,1.3),root=1,groove=0)
        core=('#3a291d',1.26,.42,.16)
    kx,ky,kz=(.86,.90,.85) if kind=='pop' else (.87,.90,.93); H.v=[(p[0]*kx,p[1]*ky+(.0),.70+(p[2]-.70)*kz) for p in H.v]   # 원본에서 잰 머리카락 부피
    o,rest,w,ph=H.build(parent,*c); skull2(parent,*core); return o,rest,w,ph
def skull2(parent,col,front,side,back,k=1.05):
    """머리카락 밑 바탕: 이마에서 옆, 뒤로 부드럽게 이어지는 경계"""
    v=[];f=[];n,m=72,22; a,b,c=.58*k,.58*k,.66*k; ss=lambda x:max(0,min(1,x))**2*(3-2*max(0,min(1,x)))
    for i in range(m+1):
        for j in range(n):
            p=2*math.pi*j/n; y=S2(math.sin(p),2/2.6); lo=front+(side-front)*ss((y+.92)/.42)+(back-side)*ss((y+.05)/.75); lo+=.05*math.sin(p*17)*(1 if abs(y)<.9 else .5); q=max(-.97,min(.95,(lo-.68)/c)); t0=math.asin(math.copysign(abs(q)**(5.0/2),q)); t=math.pi/2-(math.pi/2-t0)*i/m
            v.append((a*S2(math.cos(t),2/5.0)*S2(math.cos(p),2/2.6),b*S2(math.cos(t),2/5.0)*S2(math.sin(p),2/2.6),c*S2(math.sin(t),2/5.0)+.68))
    for i in range(m):
        for j in range(n): f.append((i*n+j,i*n+(j+1)%n,i*n+n+(j+1)%n,i*n+n+j))
    return obj('skull',v,f,mat(col,.65,.2),parent,line=0)
# ───────── 옷 모양
def se(a,hw,hd,n=5.2): return hw*S2(math.sin(a),2/n),-hd*S2(math.cos(a),2/n)
def tube(name,rows,m,parent,K=44,n=5.2,fold=None,line=.022,loc=(0,0,0),rot=(0,0,0),step=.085):
    """높이마다 (z, 반너비, 반깊이, x밀림, y밀림) 을 잇는 옷감 통. fold(각도,z) → 주름 높이"""
    R=[tuple(r)+(0,)*(5-len(r)) for r in rows]; Q=[R[0]]
    for a,b in zip(R,R[1:]):
        k=max(1,int(abs(a[0]-b[0])/step)); Q+=[tuple(a[j]+(b[j]-a[j])*i/k for j in range(5)) for i in range(1,k+1)]
    v=[];f=[]
    for z,hw,hd,ox,oy in Q:
        for k in range(K):
            a=2*math.pi*k/K; x,y=se(a,hw,hd,n); q=fold(a,z) if fold else 0; L=math.hypot(x,y) or 1; v.append((x*(1+q/L)+ox,y*(1+q/L)+oy,z))
    m_=len(Q)
    for i in range(m_-1):
        for k in range(K): f.append((i*K+k,i*K+(k+1)%K,(i+1)*K+(k+1)%K,(i+1)*K+k))
    f+=[tuple(range(K)),tuple((m_-1)*K+k for k in range(K))[::-1]]; return obj(name,v,f,m,parent,loc,0,line=line,rot=rot)
def dome(r,hw,top,k=.985,n=7):
    """관절에서 굴러가는 둥근 끝. top=True 위쪽"""
    o=[]
    for i in range(n+1):
        a=math.pi/2*(1-i/n) if top else math.pi/2*i/n; o.append(((r*math.sin(a))*(1 if top else -1),hw*(k if i not in((0,) if top else (n,)) else k*.98),max(.02,r*math.cos(a))))
    return o
def crease(z0,sl,w,h,c=0,s=1.2):   # 비스듬한 주름 하나: 각도 c 근처에서 가장 깊다
    return lambda a,z:h*math.exp(-((z-z0-sl*math.sin(a-c))/w)**2)*max(0,math.cos((a-c)/s) if abs((a-c+math.pi)%(2*math.pi)-math.pi)<s*math.pi/2 else 0)
def folds(*F): return lambda a,z:sum(q(a,z) for q in F)
def coat(name,rows,gap,m,parent,th=.075,n=5.6,K=78,fold=None):
    """앞이 열린 겉옷: 두께가 있고 끝단이 둥글게 말린다"""
    R=rows; Q=[R[0]]
    for a,b in zip(R,R[1:]):
        k=max(1,int(abs(a[0]-b[0])/.10)); Q+=[tuple(a[j]+(b[j]-a[j])*i/k for j in range(3)) for i in range(1,k+1)]
    v=[];f=[]
    for z,hw,hd in Q:
        g=gap(z); a0=math.asin(min(1,(g/hw))**(n/2))
        for k in range(K+1):
            u=k/K; u=.5+(u-.5)*(1.0); a=a0+(2*math.pi-2*a0)*u; x,y=se(a,hw,hd,n); q=fold(a,z) if fold else 0; L=math.hypot(x,y); v.append((x*(1+q/L),y*(1+q/L),z))
    for i in range(len(Q)-1):
        for k in range(K): f.append((i*(K+1)+k,i*(K+1)+k+1,(i+1)*(K+1)+k+1,(i+1)*(K+1)+k))
    o=obj(name,v,f,m,parent,line=0); me=o.data
    import bmesh; bm=bmesh.new(); bm.from_mesh(me); bm.faces.ensure_lookup_table(); c=bm.faces[5]; ce=c.calc_center_median(); flip=c.normal.dot(Vector((ce.x,ce.y,0)))<0
    if flip: [q.normal_flip() for q in bm.faces]
    bm.to_mesh(me); bm.free(); s=o.modifiers.new('thick','SOLIDIFY'); s.thickness=th; s.offset=-1; s.use_even_offset=False; b=o.modifiers.new('b','BEVEL'); b.width=.026; b.segments=2; b.limit_method='ANGLE'; b.angle_limit=.9
    me.materials.append(ink()); k=o.modifiers.new('ink','SOLIDIFY'); k.thickness=.022; k.offset=1; k.use_flip_normals=True; k.use_rim=False; k.material_offset=1; return o
def ribbon(name,path,w,th,m,parent,line=.010):
    """띠: path = [(위치, 바깥 방향)]"""
    v=[];f=[]
    for i,(p,n) in enumerate(path):
        p=Vector(p);n=Vector(n).normalized(); T=(Vector(path[min(i+1,len(path)-1)][0])-Vector(path[max(0,i-1)][0])).normalized(); B=T.cross(n).normalized(); v+=[p+B*w/2,p+B*w*.44+n*th,p-B*w*.44+n*th,p-B*w/2]
    for i in range(len(path)-1):
        for k in range(3): f.append((i*4+k,i*4+k+1,i*4+k+5,i*4+k+4))
    return obj(name,v,f,m,parent,line=line)
def bandage(parent,z0,z1,hw,hd,m,rnd):
    """한 줄로 감은 붕대: 두 방향으로 엇갈려 감고 끝자락이 남는다"""
    tube('fore',[(z0,hw,hd),(z1,hw*1.02,hd*1.02)],m,parent,line=0)
    for q,(turn,tl,off,wd) in enumerate(((5.0,.13,.008,.27),(3.4,-.20,.018,.25))):
        turn*=min(1,abs(z1-z0)/1.25); P=[]; N=int(turn*40)
        for i in range(N+1):
            t=i/N; a=t*turn*2*math.pi*(1 if q==0 else -1)+q; k=1.0; x,y=se(a,hw*k+off,hd*k+off,5); z=z0-.09+(z1+.10-(z0-.09))*t+tl*math.sin(a+q)*.7; nx,ny=se(a,1,1,2.6); P.append(((x,y,z),(nx,ny,0)))
        ribbon('wrap',P,wd,.020,m,parent)
class Person(p1.Person):
    def __init__(s,who,scale=1,outfit='uni'):
        s.outfit=outfit; s.hair2=None; s.coat=None; s.exp=None
        if who not in('pop','tae'): p1.Person.__init__(s,who,scale); s.simple=True; s._post(); return
        s.simple=False; s.who=who; s.J={}; R=s.root=empty(who); R.scale=(scale,)*3; s.body=empty('body',R,(0,0,2.62)); C=s.chest=empty('chest',s.body); w=s.nar=1.06 if who=='tae' else 1.0; s.skin=skin=mat(SK[who],.55,.3); hero=outfit=='hero'
        rnd=random.Random(5); coatm=cloth(UNI['coat'] if not hero else '#1c1c21'); pants=cloth(UNI['pants'] if not hero else '#202025'); red=cloth('#8d1f29'); sh=cloth('#e4e7ec'); cf=cloth('#d4d8df')
        P2=math.pi; W0,W1=1.17*w,1.05*w
        # 안쪽 옷
        if not hero:
            tube('shirt',[(-.20 if who=='tae' else -.08,.93*w,.50),(.10,.96*w,.53),(1.0,.95*w,.535),(2.3,.92*w,.52),(2.52,.84*w,.46)],sh,C,fold=folds(crease(.35,.10,.05,.030,.35),crease(.62,-.12,.05,.026,-.3),crease(.98,.10,.05,.02,.3)))
            for z in(.30,.72,1.14): plate('btn',[(.045*math.cos(a),z+.045*math.sin(a)) for a in np.linspace(0,2*P2,13)[:-1]],-.555,.02,mat('#f6f7f9',.4,.4),C,0,.006)
        else:
            v_=cloth('#1a1a1f'); tube('vest',[(-.10,.96*w,.53),(1.2,.96*w,.54),(2.3,.93*w,.53),(2.54,.80*w,.46)],v_,C,fold=folds(crease(.45,.10,.05,.022,.35),crease(.85,-.10,.05,.02,-.3)))
            tube('stand',[(2.44,.50,.47),(2.74,.52,.49)],v_,C); tube('pipe',[(2.73,.53,.50),(2.78,.53,.50)],mat('#b9bcc4',.45,.4),C,line=.008); plate('placket',[(-.09,2.52),(.09,2.52),(.09,-.05),(-.09,-.05)],-.545,.022,v_,C,0,.010)
            go=mat('#c29a4e',.3,.7)
            for z in(2.22,1.72,1.22,.72): plate('btn',[(.075*math.cos(a),z+.075*math.sin(a)) for a in np.linspace(0,2*P2,15)[:-1]],-.572,.045,go,C,.012,.010)
        # 겉옷
        cut=lambda z:max(0,.34-z)**1.6*(.55 if not hero else .15); g0=.47*w if not hero else .40*w; gap=lambda z:g0+cut(z)+(.03*max(0,z-1.8) if who=='tae' else 0)
        hem=-.10 if not hero else -.26
        s.coat=coat('coat',[(hem,W0*1.045,.735),(.15,W0*1.01,.70),(1.0,(W0*.55+W1*.45),.665),(2.0,W1*1.01,.655),(2.42,W1,.635),(2.56,W1*.955,.575),(2.655,W1*.80,.44)],lambda z:min(gap(z),.86*w if z<2.5 else .42*w),coatm,C,fold=folds(crease(.52,.16,.055,.026,2.6),crease(.80,-.16,.05,.022,-2.6),crease(1.95,.22,.06,.022,1.5),crease(1.90,-.22,.06,.022,-1.5),crease(.42,.10,.05,.02,.95),crease(.42,-.10,.05,.02,-.95)))
        s._coat0()
        if not hero:
            edge=mat('#9aa0ae',.6) if who=='tae' else None
            for sg in(-1,1):
                a=[(sg*.40*w,2.58),(sg*.86*w,2.36),(sg*.76*w,2.10),(sg*.97*w,2.00),(sg*.50*w,1.02)]; plate('lapel',a,-.675,.055,coatm,C,.018,.016)
                if edge:
                    for p,q in zip(a[1:],a[2:]):
                        dx,dz=q[0]-p[0],q[1]-p[1]; L=math.hypot(dx,dz); nx,nz=-dz/L*.022,dx/L*.022; plate('pipe',[(p[0]-nx,p[1]-nz),(q[0]-nx,q[1]-nz),(q[0]+nx,q[1]+nz),(p[0]+nx,p[1]+nz)],-.728,.018,edge,C,0,0)
                up=.17 if who=='tae' else .02; o2=.12 if who=='tae' else 0
                plate('collar',[(sg*(.13+o2*1.6),2.28-o2),(sg*(.47+o2),2.02),(sg*(.66+o2),2.42),(sg*.60,2.74+up),(sg*.36,2.70+up)],-.60,.11,sh,C,.03,.016)
                tube('colS',[(2.46,.075,.46),(2.78+up*.6,.065,.45)],sh,C,K=20,loc=(sg*.60,0,0),line=.014); plate('pocket',[(sg*.64*w,.60),(sg*1.02*w,.60),(sg*1.03*w,.38),(sg*.64*w,.38)],-.69,.05,coatm,C,.02,.012)
            tube('colB',[(2.46,.60,.07),(2.82,.57,.06)],sh,C,K=20,loc=(0,.44,0),line=.014); plate('chestp',[(.60*w,1.80),(.98*w,1.84),(.98*w,1.75),(.60*w,1.71)],-.672,.035,coatm,C,.01,.010)
            tube('neck',[(2.3,.30,.29),(3.0,.30,.29)],skin,C,line=0,n=3); plate('vneck',[(-.26,2.62),(.26,2.62),(.0,2.08 if who=='pop' else 1.72)],-.522,.03,skin,C,0,0)
            t=cloth(UNI['tie']); kz=2.00 if who=='pop' else 1.70; plate('knot',[(-.15,kz+.13),(.15,kz+.13),(.095,kz-.19),(-.095,kz-.19)],-.55,.15,t,C,.045,.016); s.tie=empty('tie',C,(0,-.60,kz-.15)); plate('tie',[(-.095,0),(.095,0),(.21,-1.36),(0,-1.62),(-.21,-1.36)],0,.075,t,s.tie,.03,.016)
            for sg in(-1,1): plate('band',[(sg*.12,kz+.10),(sg*.05,kz-.02),(sg*.38,2.62),(sg*.48,2.62)],-.55,.05,t,C,.015,.012)
            gm=mat('#c29a4e',.3,.7)
            for z in(1.00,.66): plate('gbtn',[(-.62*w+.07*math.cos(a),z+.07*math.sin(a)) for a in np.linspace(0,2*P2,15)[:-1]],-.705,.045,gm,C,.014,.010)
        else:   # 높은 깃, 붉은 선, 지퍼
            def stand(k0,k1,z0,z1,m_,th,nm): return coat(nm,[(z0,.66*k0,.62*k0),((z0+z1)/2,.70*(k0+k1)/2*1.02,.66*(k0+k1)/2),(z1,.76*k1,.72*k1)],lambda z:.34+.10*(z-2.5),m_,C,th=th,n=4,K=60)
            stand(1,1.07,2.48,3.03,coatm,.085,'hcol'); stand(1.085,1.10,2.95,3.04,red,.10,'hrim'); tube('neck',[(2.3,.30,.29),(3.0,.30,.29)],skin,C,line=0,n=3)
            zi=mat('#9a9ea8',.35,.7)
            for sg in(-1,1):
                P=[]; 
                for i in range(24): z=hem+.03+(2.44-hem)*i/23; P.append(((sg*(gap(z)+.035),-.735+.03*max(0,z-1)/1.5+.02,z),(0,-1,0)))
                ribbon('zip',P,.055,.02,zi,C,.008)
            plate('tag',[(.56,1.98),(.84,1.98),(.84,2.06),(.56,2.06)],-.672,.03,zi,C,.008,.008)
        # 머리
        s.head=empty('head',C,(0,0,2.94 if hero else 2.80)); s.head.scale=(1.20,)*3; s._head2(skin)
        # 팔
        rj=.475
        for sd,sg in(('R',-1),('L',1)):
            a=s.J[sd+'A']=empty(sd+'A',C,(sg*(W1+.45*w+.03),0,2.42)); e=s.J[sd+'E']=empty(sd+'E',a,(0,0,-1.22)); hw=.47*w; ban=(who=='pop' and sd=='R'); roll=who=='tae'
            Fu=folds(crease(-.95,.13,.05,.040,-sg*1.2),crease(-.74,-.13,.05,.034,sg*.6),crease(-.48,.10,.05,.018,0)); Ff=folds(crease(-.10,-.13,.05,.040,-sg*1.0),crease(-.32,.13,.05,.030,sg*.8),crease(-.90,.09,.05,.020,.4))
            if ban and hero:
                tube('upper',[(.17,hw*.90,.40),(.10,hw*.99,.475),(-.30,hw,rj),(-.62,hw*1.03,rj*1.03)],coatm,a,fold=Fu); tube('rag',[(-.58,hw*1.05,rj*1.05),(-.70,hw*1.06,rj*1.06)],red,a); bd=cloth('#cfc8bb'); bandage(a,-.76,-1.18,hw*.97,rj*.97,bd,rnd); tube('bj',[(z-1.22,x_,y_) for z,x_,y_ in dome(rj*.98,hw*.975,False)],bd,a,line=0)
            else:
                tube('upper',[(.17,hw*.90,.40),(.10,hw*.99,.475),(-.40,hw,rj),(-1.22 if not ban else -1.0,hw*(1.0 if not roll else 1.05),rj)]+([(z-1.22,x_,y_) for z,x_,y_ in dome(rj,hw*(1.0 if not roll else 1.05),False)[1:]] if not ban else [(-1.06,hw*.98,rj*.96)]),coatm,a,fold=Fu)
            if ban:
                bd=cloth('#cfc8bb')
                if not hero: tube('cuff',[(.27,hw*.98,.42),(.20,hw*1.10,.53),(-.10,hw*1.12,.54),(-.17,hw*1.05,.50)],cf,e,fold=folds(crease(.04,.05,.03,.02,.5)))
                tube('ej',dome(rj*.99,hw*.985,True)+[(-.2,hw*.98,rj*.98)],bd,e,line=0); bandage(e,-.02,-1.34,hw*.97,rj*.97,bd,rnd); s.tail=empty('tail',e,(sg*.20,.50,-1.16)); plate('tail',[(-.09,0),(.09,0),(.075,-.62),(.0,-.54),(-.075,-.62)],0,.018,bd,s.tail,0,.010); s.crack=empty('crack',e,(0,0,-.98)); hz=-1.34
            elif roll:
                for i in range(3): tube('bunch',[(.20-i*.13,hw*1.0,.46),(.15-i*.13,hw*(1.10+.02*(i%2)),.535),(.05-i*.13,hw*(1.09-.01*i),.53),(.0-i*.13,hw*1.0,.47)],coatm,e,loc=(0,0,.10),rot=(rnd.uniform(-5,5),rnd.uniform(-6,6),0),line=.016)
                tube('cuff',[(-.12,hw*1.03,.49),(-.16,hw*1.10,.53),(-.36,hw*1.10,.53),(-.41,hw*1.02,.48)],cf,e); tube('fore',dome(rj*.86,hw*.86,True)+[(-1.14,hw*.86,rj*.86)],skin,e,K=36,n=4.6); hz=-1.12
                if sd=='L': tube('wrist',[(-.72,hw*.93,rj*.93),(-.92,hw*.93,rj*.93)],mat('#1668e0',.4,.5),e)
            else:
                tube('fore',dome(rj,hw*.985,True)+[(-.6,hw*1.0,rj),(-1.08,hw*1.05,rj*1.05),(-1.16,hw*1.055,rj*1.05),(-1.19,hw*1.0,rj*.98)],coatm,e,fold=Ff)
                if not hero: tube('hemw',[(-1.14,hw*.95,rj*.93),(-1.25,hw*.96,rj*.94),(-1.27,hw*.90,rj*.88)],cf,e,line=.014)
                else: tube('hemr',[(-1.06,hw*1.075,rj*1.075),(-1.15,hw*1.08,rj*1.08)],red,e,line=.010)
                hz=-1.22
            h=s.J[sd+'H']=empty(sd+'H',e,(0,0,hz)); tube('hand',[(.10,.29,.25),(-.02,.325,.30),(-.26,.335,.315),(-.36,.31,.28),(-.40,.25,.22)],skin,h,K=32,n=4.4); tube('thumb',[(.02,.085,.10),(-.06,.105,.125),(-.20,.10,.12),(-.26,.07,.08)],skin,h,K=20,n=3.4,loc=(-sg*.13,-.33,0),rot=(0,-sg*14,0),line=.014)
            nl=mat('#8a5a38',.7,.1)
            for x_ in(-.13,.03,.19): plate('knk',[(x_-.007,-.12),(x_+.007,-.12),(x_+.005,-.355),(x_-.005,-.355)],-.312,.006,nl,h,0,0)
        # 다리
        rk=.52; tube('seat',[(.36,1.06*w,.50),(.20,1.09*w,.53),(-.10,1.10*w,.54),(-.26,1.02*w,.42),(-.30,.80*w,.25)],pants,s.body)
        if hero: tube('belt',[(.22,1.10*w,.545),(.36,1.09*w,.545)],mat('#17171a',.45,.4),s.body)
        for sd,sg in(('R',-1),('L',1)):
            l=s.J[sd+'L']=empty(sd+'L',s.body,(sg*.565*w,0,.08)); k=s.J[sd+'K']=empty(sd+'K',l,(0,0,-1.28)); lw=.53*w
            Ft=folds(crease(-.22,.16,.05,.030,sg*.5),crease(-.98,.14,.05,.040,P2),crease(-1.10,-.12,.05,.034,.3),crease(-.45,-.14,.05,.02,-sg*.4)); Fs=folds(crease(-.14,-.13,.05,.040,P2),crease(-.10,.12,.05,.030,-.3),crease(-.70,.12,.05,.036,.5),crease(-.86,-.12,.05,.040,-.6),crease(-.60,.10,.05,.02,2.4))
            tube('thigh',[(z,x_*1.0,y_) for z,x_,y_ in dome(rk*.98,lw*.99,True)]+[(-.6,lw*1.0,rk),(-1.28,lw,rk)]+[(z-1.28,x_,y_) for z,x_,y_ in dome(rk,lw*1.0,False)[1:]],pants,l,fold=Ft)
            if not hero:
                tube('shin',dome(rk*.985,lw*.985,True)+[(-.5,lw*1.02,rk*1.02),(-.92,lw*1.07,rk*1.06),(-1.02,lw*1.075,rk*1.065),(-1.05,lw*1.0,rk)],pants,k,fold=Fs)
                if who=='tae': tube('tcuff',[(-.78,lw*1.09,rk*1.09),(-.80,lw*1.13,rk*1.12),(-1.00,lw*1.13,rk*1.12),(-1.03,lw*1.09,rk*1.09)],pants,k)
            else: tube('shin',dome(rk*.985,lw*.985,True)+[(-.5,lw*1.02,rk*1.02),(-.70,lw*1.03,rk)],pants,k,fold=Fs); bo=mat('#1d1d22',.5,.35); tube('shaft',[(-.50,lw*1.09,rk*1.10),(-.54,lw*1.14,rk*1.15),(-.66,lw*1.13,rk*1.14),(-1.10,lw*1.10,rk*1.14)],bo,k)
            f=s.J[sd+'F']=empty(sd+'F',k,(0,0,-1.02)); so=mat('#cfd2d8',.5,.3) if not hero else cloth('#8d1f29'); up=mat('#e6e8ec',.48,.35) if not hero else bo
            def foot(nm,R,m_,**kw): return tube(nm,[(z,x_,(yb-yf)/2,0,(yb+yf)/2) for z,x_,yf,yb in R],m_,f,n=3.6,**kw)
            foot('sole',[(-.40,.585,-1.02,.58),(-.385,.605,-1.05,.60),(-.24,.605,-1.05,.60),(-.21,.585,-1.02,.58)],so); foot('upper',[(-.22,.565,-.99,.56),(-.10,.565,-.97,.56),(-.02,.555,-.86,.555),(.06,.54,-.66,.55),(.13,.53,-.54,.545),(.24,.50,-.48,.52)],up)
            foot('toe',[(-.215,.572,-1.0,-.52),(-.12,.572,-.985,-.55),(-.06,.55,-.93,-.60)],so if not hero else up,line=.010); tube('tongue',[(0,.20,.05),(.36,.22,.05)],up,f,K=20,loc=(0,-.70,-.02),rot=(-50 if not hero else -40,0,0),line=.012); lc=mat('#b9bec8',.6) if not hero else mat('#0d0d10',.6)
            for i in range(4): y_=-.80+i*.105; z_=.02+i*.062; tube('lace',[(-.22,.028,.024),(.22,.028,.024)],lc,f,K=10,n=2.4,loc=(0,y_,z_),rot=(0,90,(9 if i%2 else -9)),line=.007)
            if hero:
                for i in range(6): plate('tread',[(-.42+i*.17-.03,-.40),(-.42+i*.17+.03,-.40),(-.42+i*.17+.03,-.31),(-.42+i*.17-.03,-.31)],-1.035,.03,mat('#4d1016',.7),f,0,0)
        s.pose({}); s._post()
    def _post(s): s.proportion(); s.pose({}); s.setexp('calm')
    def proportion(s):
        """원본 비율: 다리를 늘리고(합 .60) 앞뒤 두께를 키운다"""
        def ed(o,fn):
            me=o.data; n=len(me.vertices); a=np.empty(n*3,np.float32); me.vertices.foreach_get('co',a); a=a.reshape(-1,3); fn(a); me.vertices.foreach_set('co',a.ravel()); me.update()
        def deep(o,k):
            def f(a): a[:,1]*=k
            if o.type=='MESH': ed(o,f)
            o.location.y*=k
        def longer(L,k):
            def f(a): z=a[:,2]; a[:,2]=np.where(z>0,z,np.where(z>-L,z*k,z-L*(k-1)))
            return f
        for o in list(s.chest.children):
            if o is not s.head and not any(o is j for j in s.J.values()) and not o.name.startswith(('tablet','neck')): deep(o,1.20)
        for o in list(s.body.children):
            if o.type=='MESH': deep(o,1.13)
        for sd in 'RL':
            for n in(sd+'A',sd+'E'):
                for o in list(s.J[n].children):
                    if o.type=='MESH' or o.name.startswith('tail'): deep(o,1.20)
            for n,L,k in((sd+'L',1.28,1.58/1.28),(sd+'K',1.02,1.32/1.02)):
                for o in list(s.J[n].children):
                    if o.type=='MESH':
                        deep(o,1.10); ed(o,longer(L,k)); fl=1 if s.outfit=='hero' else .45; k0,k1=(1,1+.05*fl) if n[1]=='L' else (1+.05*fl,1+.15*fl); LL=L*k
                        def flare(a): u=np.clip(-a[:,2]/LL,0,1); a[:,0]=a[:,0]*(k0+(k1-k0)*u)+(-1 if sd=='R' else 1)*.035*(k1-1)/.15*u
                        ed(o,flare)
            for o in list(s.J[sd+'F'].children):
                if o.type=='MESH' and not o.name.startswith(('lace','tongue')): ed(o,lambda a:np.multiply(a,(1.10,1.05,1.0),out=a))
            s.J[sd+'K'].location.z=-1.58; s.J[sd+'F'].location.z=-1.32
        s.root.scale=[q*.94 for q in s.root.scale]
        if s.coat is not None: s._coat0()
    def _head2(s,skin):
        """머리 틀과 얼굴은 1판 것을 쓰고 머리카락만 새로"""
        keep=p1.hair; box=[]
        def h(kind,parent): box.append(hair2(kind,parent))
        p1.hair=h
        try: p1.Person._head(s,skin)
        finally: p1.hair=keep
        s.hair2=box[0]; s.hs=(0,0)
    # 표정
    def setexp(s,d,e=0):
        if isinstance(d,str): d=faces.ex(d)
        d=faces.talk(d,e); k=tuple(round(d[q]*50) for q in faces.D); fw=getattr(s,'fwho',s.who); K=(fw,)+k
        if K not in FT:
            a=np.asarray(faces.draw(fw,d).convert('RGBA')).astype(np.float32)[::-1]/255; I=bpy.data.images.new('face',1024,1024); I.pixels.foreach_set(a.ravel()); I.update(); I.pack(); FT[K]=I
            if len(FT)>60: q=next(iter(FT)); old=FT.pop(q); (bpy.data.images.remove(old) if old.users==0 else None)
        s.tex.image=FT[K]; s.exp=d
    def setface(s,**k): s.setexp(faces.old(**k))
    # 머리카락·옷자락 흔들림
    def swing(s,x=0,y=0,z=0):
        """머리 기준 좌표로 끝이 밀리는 양"""
        if not s.hair2: return
        o,rest,w,ph=s.hair2; q=(w*ph)[:,None]*np.array([[x,y,z]],np.float32); o.data.vertices.foreach_set('co',(rest+q).ravel()); o.data.update()
    def _coat0(s): me=s.coat.data; n=len(me.vertices); a=np.empty(n*3,np.float32); me.vertices.foreach_get('co',a); s.c0=a.reshape(-1,3).copy()
    def drape(s,P,wind=(0,0)):
        """다리가 올라오면 옷자락이 그 위에 얹힌다"""
        if s.coat is None: return
        R=lambda n:np.array(Euler([math.radians(a) for a in P.get(n,(0,0,0))]).to_matrix()); v=s.c0.copy(); lo=np.clip((.95-v[:,2])/1.05,0,1); v[:,0]+=lo**1.5*wind[0]; v[:,1]+=lo**1.5*wind[1]; c=R('chest'); b=v@c.T
        for sd,sg in(('R',-1),('L',1)):
            L=R(sd+'L'); loc=np.array([sg*.565*s.nar,0,.08]); q=(b-loc)@L; hx,hy=.53*s.nar+.05,.66; ins=(np.abs(q[:,0])<hx+.10)&(np.abs(q[:,1])<hy)&(q[:,2]<.32); fr=s.c0[:,1]<0
            f=np.clip((.32-q[:,2])/.25,0,1); m1=ins&fr; q[m1,1]=q[m1,1]*(1-f[m1])-hy*f[m1]; m2=ins&~fr; q[m2,1]=q[m2,1]*(1-f[m2])+hy*f[m2]; b=q@L.T+loc
        v=b@c; s.coat.data.vertices.foreach_set('co',v.astype(np.float32).ravel()); s.coat.data.update()
    def pose(s,P,loc=None,rz=None):
        p1.Person.pose(s,P,loc,rz)
        if not getattr(s,'simple',True): s.drape(P)
