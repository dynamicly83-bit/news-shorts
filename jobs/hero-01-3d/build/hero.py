"""히어로복 마무리(붕대, 왼팔 번개, 부츠)와 노란 각성: 금이 번지고 뒤이어 색이 물든다"""
import bpy, math, random, numpy as np, cv2
from PIL import Image, ImageDraw, ImageFilter
from mathutils import Vector
from people2 import *
import paint2
# ───────── 왼팔 번개무늬: 원본 그림에서 잰 자리
def _arm(quad,pts,front):
    H=cv2.getPerspectiveTransform(np.float32(quad),np.float32([(-1,0),(1,0),(1,1),(-1,1)])); q=cv2.perspectiveTransform(np.float32([pts]),H)[0]; o=[]; c,s_=math.cos(math.radians(7)),math.sin(math.radians(7))
    for u,v in q:
        s=v*2.56-.17
        o.append((1.53+s_*s+c*.50*u,5.04-c*s+s_*.50*u) if front else (.53*u,5.04-c*s))
    return o
FA=_arm([(60,85),(385,50),(520,1040),(130,1090)],[(432,412),(215,605),(262,642),(163,716),(180,1012),(326,1004),(330,862),(442,768),(330,816),(306,630),(450,520)],True)
LQ=[(890,72),(1082,58),(1190,962),(975,948)]
LA=[_arm(LQ,p,False) for p in([(1140,360),(985,515),(992,632),(1112,508),(1146,520)],[(1146,520),(1166,690),(1099,746),(1112,900),(1142,898),(1136,832),(1170,768),(1164,742),(1124,792),(1120,756),(1182,694),(1160,508)],[(890,430),(890,400),(972,410),(972,475),(890,500)])]
_old=paint2.heroart
def heroart():
    src=_old.__code__
    K,S=paint2.K,paint2.S; a=_old(); C=Image.fromarray((a*255).astype(np.uint8)).resize((2*S*K,2*S*K),Image.LANCZOS); d=ImageDraw.Draw(C); VW=paint2.VW
    P=lambda v,q:[((((VW.index(v)%2)+.5+x/8.8)*S*K),((VW.index(v)//2)+.5-(z-4.05)/8.8)*S*K) for x,z in q]
    def wipe(v,x0,x1): p=P(v,[(x0,4.95),(x1,2.80)]); d.rectangle([p[0],p[1]],fill=(0,0,0,0))
    # 예전 왼팔 무늬 지우기 (몸통 무늬는 1.28 안쪽)
    d.polygon(P('F',[(1.30,5.3),(2.4,5.3),(2.4,2.72),(1.46,2.72),(1.30,3.6)]),fill=(0,0,0,0)); d.polygon(P('B',[(-1.30,5.3),(-2.4,5.3),(-2.4,2.72),(-1.46,2.72),(-1.30,3.6)]),fill=(0,0,0,0)); d.polygon(P('L',[(-.62,5.3),(.62,5.3),(.62,2.72),(-.62,2.72)]),fill=(0,0,0,0))
    def poly(v,q): a=P(v,q); d.polygon(a,fill=paint2.RED+(255,)); d.line(a+[a[0],a[1]],fill=paint2.LN+(255,),width=5,joint='curve')
    poly('F',FA); [poly('L',q) for q in LA[:2]]; poly('B',[(-x,z) for x,z in _arm([(60,85),(385,50),(520,1040),(130,1090)],[(432,412),(300,540),(330,600),(230,700),(250,900),(340,880),(360,700),(450,560)],True)])
    return np.asarray(C.resize((2*S,2*S),Image.LANCZOS)).astype(np.float32)/255
paint2.heroart=heroart
# ───────── 붕대 그림: 엇갈린 납작한 띠, 틈에서 새는 금
BL=1.80
def bandart():
    W,H=2400,1080; Z=1; r=random.Random(12); im=Image.new('RGB',(W,H),(150,140,126)); hm=Image.new('L',(W,H),60); cr=[]; n=0
    Y=lambda s:s/BL*H
    for lay,(cnt,sl) in enumerate(((9,.17),(8,-.21),(5,.12))):
        for i in range(cnt):
            y=Y(-.10+(i+.5+r.uniform(-.18,.18))*(BL+.2)/cnt); w=Y(r.uniform(.20,.27)); k=sl*r.uniform(.7,1.3)*H/BL; ph=r.uniform(0,6.28); x0=int(r.uniform(0,W)) if lay else 0; L=W if lay==0 else int(W*r.uniform(.55,.95)); xs=np.linspace(0,L,60); yy=y+k*np.sin((x0+xs)/W*2*math.pi+ph); wo=w*(1+.10*np.sin(xs/210+ph)); base=r.uniform(.93,1.05); col=tuple(int(c*base) for c in(214,205,190))
            for dx in(0,-W,W):
                X=x0+xs+dx; T=[(a,b-c/2) for a,b,c in zip(X,yy,wo)]; B=[(a,b+c/2) for a,b,c in zip(X,yy,wo)]; sh=Image.new('L',(W,H),0); ImageDraw.Draw(sh).polygon([(a,b+12) for a,b in T]+[(a,b+14) for a,b in B[::-1]],fill=120); im.paste((84,72,62),(0,0),sh.filter(ImageFilter.GaussianBlur(9))); d=ImageDraw.Draw(im); d.polygon(T+B[::-1],fill=col)
                for j in range(7): f=(j+.6)/7.4; d.line([(a,b-c/2+c*f+2*math.sin(a/37+j)) for a,b,c in zip(X,yy,wo)],fill=tuple(int(q*(.95 if j%2 else 1.03)) for q in col),width=3)
                d.line([(a,b+3) for a,b in T],fill=tuple(min(255,int(q*1.12)) for q in col),width=5); d.line(B,fill=(70,58,50),width=5); d.line(T,fill=(96,82,72),width=3); hd=ImageDraw.Draw(hm); hd.polygon(T+B[::-1],fill=min(255,120+45*lay)); 
            if r.random()<.75:
                a0=r.randrange(0,30); a1=min(59,a0+r.randrange(14,30)); cr.append([((x0+xs[j])%W,yy[j]+wo[j]/2+4*math.sin(j*1.7)) for j in range(a0,a1)])
    g=Image.new('L',(W,H),0); d=ImageDraw.Draw(g)
    def seg(P,w0):
        for j,(a,b) in enumerate(zip(P,P[1:])):
            if abs(a[0]-b[0])<200: u=(j+.5)/len(P); d.line([a,b],fill=255,width=max(3,int(w0*(1-abs(2*u-1)**1.6)+3)))
    for P in cr: seg(P,13)
    for i in range(26):   # 띠를 가로지르는 갈라짐
        x,y=r.uniform(0,W),r.uniform(0,H); P=[(x,y)]; a=r.choice((1,-1))
        for j in range(r.randrange(5,10)): x+=r.uniform(-46,52); y+=a*r.uniform(18,46); P.append((x%W,y))
        seg(P,12)
    a=np.asarray(g).astype(np.float32)/255; gl=np.asarray(g.filter(ImageFilter.GaussianBlur(15))).astype(np.float32)/255; M=np.stack([a,np.clip(gl*1.8,0,1),np.asarray(hm.filter(ImageFilter.GaussianBlur(2))).astype(np.float32)/255,np.ones_like(a)],2); C=np.dstack([np.asarray(im).astype(np.float32)/255,np.ones((H,W),np.float32)]); return C,M
def mk(name,a,cs):
    I=bpy.data.images.new(name,a.shape[1],a.shape[0]); I.colorspace_settings.name=cs; I.pixels.foreach_set(np.ascontiguousarray(a[::-1].astype(np.float32)).ravel()); I.update(); I.pack(); return I
class N:
    """재질 마디를 짧게 잇는 도우미"""
    def __init__(s,m): s.t=m.node_tree; s.L=s.t.links.new
    def new(s,k): return s.t.nodes.new('ShaderNode'+k)
    def put(s,i,v): (s.L(v,i) if hasattr(v,'links') else setattr(i,'default_value',v))
    def m(s,op,a,b=0,c=None,cl=False):
        q=s.new('Math'); q.operation=op; q.use_clamp=cl; s.put(q.inputs[0],a); s.put(q.inputs[1],b)
        if c is not None: s.put(q.inputs[2],c)
        return q.outputs[0]
    def ss(s,v,a,b,c=0,d=1):
        q=s.new('MapRange'); q.interpolation_type='SMOOTHSTEP'; [s.put(q.inputs[i],x) for i,x in enumerate((v,a,b,c,d))]; return q.outputs[0]
    def mix(s,f,a,b): q=s.new('Mix'); q.data_type='RGBA'; s.put(q.inputs[0],f); s.put(q.inputs[6],a); s.put(q.inputs[7],b); return q.outputs[2]
    def attr(s,n,o='Fac'): q=s.new('Attribute'); q.attribute_name=n; return q.outputs[o]
    def val(s,l): q=s.new('Value'); l.append(q); return q.outputs[0]
class Gold:
    """g: 옷이 물든 정도, h: 머리, c: 몸에 번진 금, a: 팔에 켜진 칸(0~1), k: 금의 밝기"""
    def __init__(s,p):
        s.p=p; s.V={k:[] for k in 'ghcak'}; s.prep(); s.boots(); s.bandage(); s.wave(); s.set()
    def set(s,g=0,h=0,c=0,a=0,k=1):
        for n,v in zip('ghcak',(g*1.3-.15,h*1.3-.15,c*1.3-.15,a*1.15,k)):
            for q in s.V[n]: q.outputs[0].default_value=v
    def prep(s):
        p=s.p; s.sc=p.root.scale.copy(); p.root.scale=(1,1,1); p.pose({'RA':(0,7,0),'LA':(0,-7,0)},(0,0,0),0); bpy.context.view_layer.update()
    def boots(s):
        p=s.p; bo=mat('#1f1f24',.45,.4); s.nb=[]
        for sd in 'RL':
            f,k=p.J[sd+'F'],p.J[sd+'K']
            for o in list(f.children)+list(k.children):
                if o.name.split('.')[0] in('upper','toe','tongue','lace','shaft'): bpy.data.objects.remove(o)
            T=lambda nm,R,par,**kw: tube(nm,[(z,x_,(yb-yf)/2,0,(yb+yf)/2) for z,x_,yf,yb in R],bo,par,n=3.4,**kw)
            T('upper',[(-.23,.655,-1.09,.625),(-.02,.665,-1.10,.63),(.10,.655,-1.06,.63),(.20,.635,-.95,.625),(.27,.61,-.80,.62),(.33,.58,-.68,.60),(.42,.52,-.60,.55)],f)
            T('toe',[(-.225,.672,-1.115,-.50),(-.03,.682,-1.125,-.52),(.05,.672,-1.09,-.60),(.08,.655,-1.04,-.66)],f,line=.012)
            T('shaft',[(-.52,.690,-.695,.69),(-.56,.715,-.725,.715),(-.64,.715,-.725,.715),(-1.10,.665,-.70,.66),(-1.18,.63,-.66,.63)],k)
            lm=mat('#0c0c0f',.6,.2); y=-.725
            plate('lback',[(-.24,-.60),(.24,-.60),(.27,-1.16),(-.27,-1.16)],y+.03,.03,lm,k,.0,.006)
            for q in([(-.30,-.53),(.30,-.53),(.30,-.66),(-.30,-.66)],[(-.30,-.60),(-.21,-.60),(-.25,-1.20),(-.35,-1.20)],[(.30,-.60),(.21,-.60),(.25,-1.20),(.35,-1.20)]): plate('lframe',q,y,.045,bo,k,.014,.012)
            for i in range(3):
                z=-.74-i*.145
                for g in(-1,1): a,b=Vector((-.27*g,y-.045,z)),Vector((.27*g,y-.045,z-.15)); d=(b-a); w=Vector((0,0,1)).cross(d).cross(d).normalized()*.022; w=Vector((-d.z,0,d.x)).normalized()*.022; plate('lace',[((a-w).x,(a-w).z),((b-w).x,(b-w).z),((b+w).x,(b+w).z),((a+w).x,(a+w).z)],y-.035-.012*(g>0),.025,bo,k,.006,.008)
    def bandage(s):
        p=s.p
        for q in('RA','RE'):
            for o in list(p.J[q].children):
                if o.name.startswith('wrap'): bpy.data.objects.remove(o)
        C,M=bandart(); m=mat('#cfc8bb',.8,.15).copy(); n=N(m); b=m.node_tree.nodes['Principled BSDF']; u=n.new('UVMap'); u.uv_map='band'
        def T(I): q=n.new('TexImage'); q.image=I; q.extension='REPEAT'; n.L(u.outputs[0],q.inputs[0]); return q
        c=T(mk('band',C,'sRGB')); k=T(mk('bandm',M,'Non-Color')); sp=n.new('SeparateColor'); n.L(k.outputs[0],sp.inputs[0]); x=n.new('SeparateXYZ'); n.L(u.outputs[0],x.inputs[0]); A=n.val(s.V['a']); K=n.val(s.V['k']); on=n.ss(x.outputs[1],n.m('SUBTRACT',A,.10),A,1,0)   # 손목(0)부터 어깨(1)로 켜진다
        core=n.m('MULTIPLY',sp.outputs[0],on); halo=n.m('MULTIPLY',sp.outputs[1],on); n.L(n.mix(n.m('MULTIPLY',halo,.8),c.outputs[0],lin('#c8752e')),b.inputs['Base Color']); bu=n.new('Bump'); bu.inputs['Distance'].default_value=.05; bu.inputs['Strength'].default_value=.7; n.L(sp.outputs[2],bu.inputs['Height']); n.L(bu.outputs[0],b.inputs['Normal'])
        n.L(n.mix(core,lin('#ff6a10'),lin('#ffd25e')),b.inputs['Emission Color']); n.L(n.m('MULTIPLY',n.m('ADD',n.m('MULTIPLY',core,5.5),n.m('MULTIPLY',halo,1.1)),K),b.inputs['Emission Strength'])
        for j,s0 in(('RA',-.76),('RE',.46)):
            for o in p.J[j].children:
                if o.name.split('.')[0] in('fore','ej','bj'):
                    me=o.data; uv=me.uv_layers.new(name='band'); me.materials[0]=m
                    for f in me.polygons:
                        an=[math.atan2(me.vertices[i].co.x,-me.vertices[i].co.y)/(2*math.pi)%1 for i in f.vertices]
                        if max(an)-min(an)>.5: an=[a+1 if a<.5 else a for a in an]
                        for li,a,i in zip(f.loop_indices,an,f.vertices): z=me.vertices[i].co.z; S_=(-z-.76) if j=='RA' else .46-z; uv.data[li].uv=(a,1-S_/BL)
        s.band=m
    def wave(s):
        p=s.p; bpy.context.view_layer.update(); S0=Vector((-1.5,-.3,5.2)); done={}; YL,WH=lin('#e6b125'),lin('#f1ece2')
        for o in p.root.children_recursive:
            if o.type!='MESH': continue
            me=o.data; mw=o.matrix_world; n_=len(me.vertices); co=np.empty(n_*3,np.float32); me.vertices.foreach_get('co',co); co=co.reshape(-1,3)@np.array(mw.to_3x3()).T+np.array(mw.translation); base=o.name.split('.')[0]; hair=base in('hair2','skull')
            at=me.attributes.new('rp','FLOAT_VECTOR','POINT'); at.data.foreach_set('vector',co.astype(np.float32).ravel()); at=me.attributes.new('gw','FLOAT','POINT'); g=np.linalg.norm(co-np.array(S0),axis=1)/6.4
            if base=='hair2': q=np.empty(n_,np.float32); me.attributes['ht'].data.foreach_get('value',q); g=q*.72+.14*(co[:,2]-7.5)
            at.data.foreach_set('value',g.astype(np.float32)); s.p.root.update_tag()
            for si,m in enumerate(me.materials):
                if m is None or m.name.startswith('ink') or m==s.band or not m.use_nodes or not m.node_tree.nodes.get('Principled BSDF'): continue
                kind='hair' if base=='hair2' else 'skull' if base=='skull' else 'skin' if (base in('neck','hand','thumb','knk') or o.parent is p.head) else 'white' if base in('rag','hrim','hemr','sole','tread','zip','pipe','tag') else 'cloth'
                key=(m.name,kind)
                if key not in done: done[key]=s.dye(m.copy(),kind,YL,WH)
                me.materials[si]=done[key]
                if kind=='skin' and m==getattr(p,'fm',None): p.fm=done[key]
        for o in p.head.children:   # 얼굴 그림은 바뀐 재질의 마디로 이어 준다
            if o.type=='MESH':
                for m in o.data.materials:
                    if m and m.use_nodes:
                        for q in m.node_tree.nodes:
                            if q.type=='TEX_IMAGE' and q.image==p.tex.image: p.tex=q
        p.root.scale=s.sc
    def dye(s,m,kind,YL,WH):
        n=N(m); b=m.node_tree.nodes['Principled BSDF']; bc=b.inputs['Base Color']; src=bc.links[0].from_socket if bc.is_linked else None
        if src is None: q=n.new('RGB'); q.outputs[0].default_value=bc.default_value; src=q.outputs[0]
        nz=n.new('TexNoise'); nz.inputs['Scale'].default_value=2.6; nz.inputs['Detail'].default_value=3; n.L(n.attr('rp','Vector'),nz.inputs['Vector']); w=n.m('ADD',n.attr('gw'),n.m('MULTIPLY',n.m('SUBTRACT',nz.outputs[0],.5),.16)); G=n.val(s.V['h' if kind in('hair','skull') else 'g']); mk_=n.ss(w,n.m('SUBTRACT',G,.035),G,1,0); K=n.val(s.V['k'])
        edge=n.m('MULTIPLY',n.ss(w,n.m('SUBTRACT',G,.13),G,0,1),mk_)
        if kind in('hair','skull'):
            if kind=='hair':
                x=[q for q in m.node_tree.nodes if q.type=='MIX' and q.data_type=='RGBA' and q.inputs[0].is_linked][0]; c0,c1=x.inputs[6].default_value[:],x.inputs[7].default_value[:]; n.L(n.mix(mk_,c0,lin('#f5c63c')),x.inputs[6]); n.L(n.mix(mk_,c1,lin('#f7a63e')),x.inputs[7]); col=src
            else: col=n.mix(mk_,src,lin('#a86f1c'))
            glow=n.m('ADD',n.m('MULTIPLY',mk_,.22),n.m('MULTIPLY',edge,2.6)); crk=0
        else:
            if kind=='skin': col=src
            else:
                ci=[q for q in m.node_tree.nodes if q.type=='TEX_IMAGE' and q.image and q.image.name.startswith('hero')]; gc=WH if kind=='white' else n.mix(ci[0].outputs['Alpha'],YL,WH) if ci else YL
                mu=src.node if src.node.type=='VECT_MATH' and src.node.operation=='MULTIPLY' else None
                if mu: a=mu.inputs[0].links[0].from_socket; n.L(n.mix(mk_,a,gc),mu.inputs[0]); dt=mu.inputs[1].links[0].from_socket; sc_=n.new('Mix'); sc_.data_type='VECTOR'; n.L(n.m('MULTIPLY',mk_,.55),sc_.inputs[0]); n.L(dt,sc_.inputs[4]); sc_.inputs[5].default_value=(1,1,1); n.L(sc_.outputs[1],mu.inputs[1]); col=src
                else: col=n.mix(mk_,src,gc)
            vo=n.new('TexVoronoi'); vo.feature='DISTANCE_TO_EDGE'; vo.inputs['Scale'].default_value=1.25; wv=n.new('VectorMath'); wv.operation='ADD'; n.L(n.attr('rp','Vector'),wv.inputs[0]); q=n.new('VectorMath'); q.operation='SCALE'; q.inputs[3].default_value=.35; n.L(nz.outputs[1],q.inputs[0]); n.L(q.outputs[0],wv.inputs[1]); n.L(wv.outputs[0],vo.inputs['Vector']); C=n.val(s.V['c']); on=n.m('MULTIPLY',n.ss(w,n.m('SUBTRACT',C,.10),C,1,0),n.m('SUBTRACT',1,mk_))
            crk=n.m('MULTIPLY',n.ss(vo.outputs['Distance'],.008,.030,1,0),on); hal=n.m('MULTIPLY',n.ss(vo.outputs['Distance'],.0,.16,1,0),on); glow=n.m('ADD',n.m('MULTIPLY',mk_,.0 if kind=='skin' else .07),n.m('ADD',n.m('MULTIPLY',edge,0 if kind=='skin' else 3.0),n.m('ADD',n.m('MULTIPLY',crk,6.0),n.m('MULTIPLY',hal,.45))))
        n.L(col,bc); n.L(n.mix(n.m('MAXIMUM',edge,crk),n.mix(mk_,lin('#ff7a18'),lin('#ffb52e')),lin('#ffd976')),b.inputs['Emission Color']); n.L(n.m('MULTIPLY',glow,K),b.inputs['Emission Strength']); return m
# ───────── 곤두선 머리: 가닥마다 뿌리를 두피에 두고 위로 뻗은 모양을 따로 만들어 이어 준다
import people2 as _p2
REC=[]
class Rec(Hair2):
    def __init__(s): Hair2.__init__(s); s.calls=[]; REC.append(s)
    def lock(s,P,w,th,*a,**k): s.calls.append(([Vector(p) for p in P],w,th,a,k)); Hair2.lock(s,P,w,th,*a,**k)
def spiky(H):
    G=Hair2(); r=random.Random(8); c=Vector((0,.06,.80)); up=Vector((0,0,1)); keep=0
    for P,w,th,a,k in H.calls:
        t=P[3]; nape=t.z<.44 and t.y>.12; ear=t.z<.44 and abs(t.x)>.66; bang=t.y<-.55 and t.z<.80 and abs(t.x)<.16 and keep<2
        if nape or ear or bang:
            keep+=bang; Q=[p.copy() for p in P]
            if nape: Q[3]+=Vector((t.x*.12,.16,.10))
            G.lock(Q,w*(.85 if bang else 1),th,*a,**k); continue
        q=(bez(P,.62)-c).normalized(); a0=c+Vector((q.x*.74,q.y*.72,max(q.z*.80,.22 if q.y<-.35 else .02))); d=(Vector((q.x*.80,q.y*.45+.10,0))+up*(1.05+.35*max(0,q.z))).normalized(); L=(.92+.62*max(0,q.z))*r.uniform(.86,1.22); sd=Vector((r.uniform(-.12,.12),r.uniform(-.10,.10),0)); o=Vector((q.x,q.y,0))
        G.lock([a0-d*.10,a0+d*L*.34+o*.16,a0+d*L*.70+o*.10+sd*.4,a0+d*L+sd+up*.06],w*1.22,th*1.25,*a,**k)
    return np.array([(p[0]*.90,p[1]*.90,.70+(p[2]-.70)*.95) for p in G.v],np.float32)
def make(paintdir):
    _p2.Hair2=Rec; REC.clear(); p=Person('pop',1,'hero'); _p2.Hair2=Hair2; p.fwho='pop'; paint2.apply(p,'pop_hero',paintdir); p.gold=Gold(p); p.setexp('calm'); p.h0=p.hair2; p.h1=spiky(REC[0]); assert p.h1.shape==p.h0[1].shape; return p
def hairup(p,k):
    o,a,w,ph=p.h0; p.hair2=(o,a*(1-k)+p.h1*k,w*(1-.45*min(1,max(0,k))),ph)
