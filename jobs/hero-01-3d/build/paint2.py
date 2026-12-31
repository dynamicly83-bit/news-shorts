"""옷 칠하기: 교복 주름·재봉선은 전에 칠한 그림에서 뽑아 새 옷에 맞추고, 히어로복 무늬는 원본에서 잰 자리에 직접 그린다"""
import bpy, numpy as np, math, cv2, os
from PIL import Image, ImageDraw
VW='FBLR'; S=1024; K=2
li=lambda a:(a/255.)**2.2
def detail(d,src):
    """주름의 진하기만 (밑그림 대비 비율)"""
    R=np.full((2*S,2*S,4),.5,np.float32); O=np.ones_like(R)
    for i,v in enumerate(VW):
        p=cv2.resize(cv2.imread(f'{d}/paint/{src}_{v}.png').astype(np.float32),(S,S),interpolation=cv2.INTER_AREA); o=cv2.imread(f'{d}/refs/{src}_{v}.png').astype(np.float32); ob=cv2.medianBlur(o.astype(np.uint8),7).astype(np.float32); lp=li(p).mean(2)+.004; lo=li(cv2.GaussianBlur(ob,(0,0),2.5)).mean(2)+.004; r=lp/lo; bg=cv2.dilate((o.min(2)>250).astype(np.uint8),np.ones((9,9)))>0; ink=cv2.dilate((li(ob).mean(2)<.0035).astype(np.uint8),np.ones((5,5)))>0; ok=(~bg)&(~ink); r=np.where(ok,r,1); r=np.clip(r/np.median(r[ok]),.30,1.40); y,x=(i//2)*S,(i%2)*S; R[y:y+S,x:x+S,:3]=(r*.5)[...,None]; O[y:y+S,x:x+S,:3]=ob[...,::-1]/255
    return R,O
RED=(116,27,36); RD2=(106,20,30); LN=(22,12,14)
def heroart():
    """히어로복의 붉은 판과 선. 좌표는 (가로, 높이) 몸 단위"""
    C=Image.new('RGBA',(2*S*K,2*S*K),(0,0,0,0)); d=ImageDraw.Draw(C); P=lambda v,q:[((((VW.index(v)%2)+.5+x/8.8)*S*K),((VW.index(v)//2)+.5-(z-4.05)/8.8)*S*K) for x,z in q]
    def poly(v,q,c=RED,ln=True):
        a=P(v,q); d.polygon(a,fill=c+(255,))
        if ln: d.line(a+[a[0],a[1]],fill=LN+(255,),width=5*K//2,joint='curve')
    def seam(v,q,w=3): d.line(P(v,q),fill=LN+(150,),width=w,joint='curve')
    def stitch(v,q,c=(150,120,118),n=26):
        for (a,b),(e,f) in zip(q,q[1:]):
            m=max(2,int(math.hypot(e-a,f-b)*n))
            for i in range(m):
                if i%2==0: d.line(P(v,[(a+(e-a)*i/m,b+(f-b)*i/m),(a+(e-a)*(i+1)/m,b+(f-b)*(i+1)/m)]),fill=c+(170,),width=3)
    for g in(-1,1):
        f=lambda q:[(g*x,z) for x,z in q]
        poly('F',f([(.80,5.24),(1.09,5.24),(1.10,4.20),(1.02,4.06),(1.03,3.34),(1.24,2.98),(1.26,2.50),(.62,2.50),(.62,2.72),(.86,2.98),(.72,3.20),(.70,4.06),(.84,4.30)])); poly('F',f([(.93,4.95),(1.0,4.95),(1.0,4.36),(.93,4.42)]),RD2,False); stitch('F',f([(.76,4.02),(.76,3.24),(.92,2.98),(.72,2.66)])); seam('F',f([(.62,2.62),(1.24,2.62)]))
        poly('B',f([(1.08,5.24),(.74,5.24),(.72,4.52),(.52,4.30),(.42,3.50),(.66,3.26),(1.02,3.18),(1.02,3.36),(.74,3.44),(.60,3.58),(.68,4.18),(.90,4.42),(1.08,4.46)]));
        for v in 'LR': poly(v,[(-.075,2.60),(.075,2.60),(.075,.98),(-.075,.98)]); seam(v,[(-.40,2.3),(-.42,1.0)])
        seam('F',f([(.58,2.45),(.60,.98)])); seam('B',f([(.58,2.45),(.60,.98)])); poly('F',f([(1.07,2.5),(1.18,2.5),(1.20,.98),(1.11,.98)]))
        for z in(.94,.52): seam('F',f([(.12,z),(1.1,z)],),3)
    poly('B',[(-1.27,2.40),(0,2.86),(1.27,2.40),(1.27,2.62),(0,3.08),(-1.27,2.62)]); seam('B',[(0,5.2),(0,3.08)])
    # 왼팔 번개무늬
    poly('F',[(2.06,4.50),(1.50,3.98),(1.66,3.84),(1.40,3.36),(1.34,3.02),(1.86,2.98),(1.90,3.34),(2.10,3.66),(1.94,3.74),(2.14,4.12)]); poly('B',[(-1.60,4.46),(-2.04,4.06),(-1.90,3.90),(-2.14,3.50),(-2.16,3.02),(-1.72,3.02),(-1.76,3.46),(-1.56,3.80),(-1.70,3.92)])
    poly('L',[(-.50,4.56),(-.06,4.10),(-.20,3.94),(.10,3.44),(-.06,3.04),(-.50,3.04),(-.50,3.40),(-.32,3.72),(-.50,3.86)]); poly('L',[(.50,4.70),(.20,4.30),(.34,4.16),(.12,3.86),(.30,3.52),(.24,3.04),(.50,3.04)])
    poly('F',[(-1.30,4.78),(-1.62,4.50),(-1.50,4.44),(-1.76,4.20),(-1.30,4.24)]); poly('R',[(-.5,4.70),(-.16,4.42),(-.30,4.36),(.12,4.12),(-.5,4.12)])
    return np.asarray(C.resize((2*S,2*S),Image.LANCZOS)).astype(np.float32)/255
_I={}
def im(n,a,cs):
    if n not in _I: I=bpy.data.images.new(n,2*S,2*S,alpha=True); I.colorspace_settings.name=cs; I.alpha_mode='CHANNEL_PACKED'; I.pixels.foreach_set(np.ascontiguousarray(a[::-1]).ravel()); I.update(); I.pack(); _I[n]=I
    return _I[n]
_D={}
PANEL=('coat','upper','fore','thigh','shin','seat')
SKIP=('skull0','shirt','Torus','Cylinder','Sphere','skull','knk','hair','hair2','hand','thumb','neck','vneck','btn','gbtn','zip','tag','tail','tablet','skirt','lace','tread','crack','wrap','collar','colS','colB','placket','pipe','stand','cuff','hemw')
def apply(p,who,d):
    d=os.path.join(d,'..'); src='tae' if who=='tae' else 'pop'; hero=who=='pop_hero'
    if src not in _D: _D[src]=detail(d,src)
    RI,OI=im('d_'+src,_D[src][0],'Non-Color'),im('o_'+src,_D[src][1],'sRGB'); CI=im('hero',heroart(),'sRGB') if hero else None; nar=getattr(p,'nar',1) if p.simple else 1; sc=p.root.scale.copy(); p.root.scale=(1,1,1); p.pose({'RA':(0,7,0),'LA':(0,-7,0)},(0,0,0),0); bpy.context.view_layer.update(); cache={}
    for o in p.root.children_recursive:
        base=o.name.split('.')[0]
        if o.type!='MESH' or base in SKIP or (who=='tae' and base in('fore','wrist')) or (who=='ins' and base not in('upper','fore','thigh','shin')): continue
        onarm=o.parent in(p.J['RA'],p.J['RE'],p.J['LA'],p.J['LE']); band=src=='pop' and o.parent in(p.J['RE'],p.J['RA']) and hero and base in('fore','ej','bj'); me=o.data; Mw=o.matrix_world; N=Mw.to_3x3(); uv=me.uv_layers.new(name='paint'); col=hero and base in PANEL and not band
        up=onarm or o.parent is p.chest or o.parent is p.body; zm=(lambda z:z-.6) if up else (lambda z:z if z<.6 else .6+(z-.6)*2.0/2.6 if z<3.2 else z-.6)
        for f in me.polygons:
            nn=(N@f.normal).normalized(); v=('F' if nn.y<0 else 'B') if abs(nn.y)>=abs(nn.x)*.9 else ('L' if nn.x>0 else 'R'); i=VW.index(v)
            for q in f.loop_indices: w=Mw@me.vertices[me.loops[q].vertex_index].co; h={'F':w.x,'B':-w.x,'L':w.y/1.12,'R':-w.y/1.12}[v]/(nar if v in 'FB' else 1); uv.data[q].uv=((.5+h/8.8+(i%2))/2,(.5+(zm(w.z)-4.05)/8.8+(1-i//2))/2)
        for si,m in enumerate(me.materials):
            if m is None or m.name.startswith('ink') or not m.use_nodes or not m.node_tree.nodes.get('Principled BSDF'): continue
            key=(m.name,col,band); chk=not hero and who!='ins'
            if key not in cache:
                c=m.copy(); t=c.node_tree; L=t.links.new; b=t.nodes['Principled BSDF']; bc=b.inputs['Base Color']; u=t.nodes.new('ShaderNodeUVMap'); u.uv_map='paint'
                def T(I): q=t.nodes.new('ShaderNodeTexImage'); q.image=I; L(u.outputs[0],q.inputs[0]); return q
                rgb=t.nodes.new('ShaderNodeRGB'); rgb.outputs[0].default_value=bc.default_value; ps=bc.links[0].from_socket if bc.is_linked else rgb.outputs[0]
                if col: q=T(CI); mx=t.nodes.new('ShaderNodeMix'); mx.data_type='RGBA'; L(q.outputs['Alpha'],mx.inputs[0]); L(ps,mx.inputs[6]); L(q.outputs[0],mx.inputs[7]); ps=mx.outputs[2]
                a=T(RI); sl=t.nodes.new('ShaderNodeVectorMath'); sl.operation='SCALE'; sl.inputs[3].default_value=2; L(a.outputs[0],sl.inputs[0]); m2=t.nodes.new('ShaderNodeMix'); m2.data_type='VECTOR'; m2.inputs[4].default_value=(1,1,1); m2.inputs[0].default_value=.9; L(sl.outputs[0],m2.inputs[5])
                if chk: g=T(OI); di=t.nodes.new('ShaderNodeVectorMath'); di.operation='DISTANCE'; L(ps,di.inputs[0]); L(g.outputs[0],di.inputs[1]); mr=t.nodes.new('ShaderNodeMapRange'); mr.interpolation_type='SMOOTHSTEP'; mr.inputs[1].default_value=.14; mr.inputs[2].default_value=.32; mr.inputs[3].default_value=1; mr.inputs[4].default_value=0; L(di.outputs['Value'],mr.inputs[0]); L(mr.outputs[0],m2.inputs[0])
                mu=t.nodes.new('ShaderNodeVectorMath'); mu.operation='MULTIPLY'; L(ps,mu.inputs[0]); L(m2.outputs[1],mu.inputs[1]); L(mu.outputs[0],bc); cache[key]=c
            me.materials[si]=cache[key]
    p.root.scale=sc
