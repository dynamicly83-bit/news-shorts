"""예고편 쇼츠(세로) 전투 핵심 3.7초: 사라졌다 나타나 한 방 → 날아감 → 공중에서 내리찍음 → 구덩이.
손으로 짠 과장 자세를 뚝뚝 끊어 쓴다(실제 동작 자료 안 씀). 사용: python3 fight2.py mid 장… | low 폴더 k m | chunk k m 폴더"""
import sys; AF=sys.argv[:]; sys.argv=[AF[0]]
import os, aw7, aw6, ep1, void, tr1
from tr1 import *
NFR=112; H1,H2,H3=15,38,47      # 한 방, 내리찍기, 땅에 박힘
CR=Vector((17,0,0))             # 구덩이 자리
# ── 자세 (팝콘은 +x 를 보고, 보이드는 -x 를 본다)
CROUCH=dict(aw6.SQ); CROUCH.update({'body':(30,0,0),'chest':(24,0,0),'head':(-34,0,0),'RA':(50,30,0),'LA':(50,-30,0)})
WIND={'body':(-12,0,-24),'chest':(-8,0,-30),'head':(8,0,50),'RA':(84,36,0),'RE':(-136,0,0),'LA':(-96,-4,0),'LE':(-6,0,0),'RL':(44,12,0),'RK':(40,0,0),'LL':(-62,-8,0),'LK':(78,0,0),'RF':(-10,0,0),'LF':(-20,0,0)}
PUNCH2={'body':(20,0,16),'chest':(10,0,26),'head':(-24,0,-36),'RA':(-102,4,0),'RE':(-2,0,0),'LA':(56,-24,0),'LE':(-110,0,0),'RL':(-58,8,0),'RK':(70,0,0),'LL':(46,-8,0),'LK':(6,0,0),'RF':(-14,0,0),'LF':(-46,0,0)}
HAMUP={'body':(-14,0,0),'chest':(-16,0,0),'head':(22,0,0),'RA':(-176,14,0),'RE':(-46,0,0),'LA':(-176,-14,0),'LE':(-46,0,0),'RL':(24,10,0),'RK':(80,0,0),'LL':(-20,-10,0),'LK':(60,0,0)}
HAMDN={'body':(34,0,0),'chest':(26,0,0),'head':(-30,0,0),'RA':(-56,-14,0),'RE':(-8,0,0),'LA':(-56,14,0),'LE':(-8,0,0),'RL':(10,10,0),'RK':(70,0,0),'LL':(34,-10,0),'LK':(96,0,0)}
HOVER={'body':(6,0,0),'chest':(-6,0,0),'head':(26,0,0),'RA':(14,30,0),'RE':(-70,0,0),'LA':(14,-30,0),'LE':(-70,0,0),'RL':(-10,10,0),'RK':(20,0,0),'LL':(6,-10,0),'LK':(34,0,0)}
VSTAND={'body':(-4,0,0),'chest':(-6,0,0),'head':(6,0,0),'RA':(10,22,0),'RE':(-30,0,0),'LA':(10,-22,0),'LE':(-30,0,0),'RL':(-6,12,0),'RK':(8,0,0),'LL':(-6,-12,0),'LK':(8,0,0)}
VFOLD={'body':(-34,0,0),'chest':(58,0,0),'head':(34,0,0),'RA':(-84,10,0),'RE':(-10,0,0),'LA':(-84,-10,0),'LE':(-10,0,0),'RL':(-86,8,0),'RK':(16,0,0),'LL':(-70,-8,0),'LK':(30,0,0)}
VHIT={'body':(-22,0,0),'chest':(-14,0,0),'head':(-30,0,0),'RA':(-50,16,0),'RE':(-30,0,0),'LA':(-62,-16,0),'LE':(-20,0,0),'RL':(-40,8,0),'RK':(30,0,0),'LL':(-22,-8,0),'LK':(44,0,0)}
VFALL={'body':(-96,0,0),'chest':(30,0,0),'head':(24,0,0),'RA':(-70,26,0),'RE':(-16,0,0),'LA':(-60,-26,0),'LE':(-16,0,0),'RL':(-64,12,0),'RK':(24,0,0),'LL':(-46,-12,0),'LK':(40,0,0)}
def blend(a,b,k): K=set(a)|set(b); return {q:tuple(x*(1-k)+y*k for x,y in zip(a.get(q,(0,0,0)),b.get(q,(0,0,0)))) for q in K if q!='z'}
GND={}
def gnd(name,po):
    if name not in GND: GND[name]=ground(po)
    return GND[name]
# ── 장면 안 물체: 잔상 띠, 구덩이, 솟는 돌판, 튀는 돌, 먼지 기둥, 땅 고리
STK=obj('stk',flatmat('stk',(1,.86,.32),7.0)); STV=obj('stv',flatmat('stv',(.74,.42,1),6.0)); GRG=obj('grg',flatmat('grg',(1,.97,.88),4.0)); PIT=obj('pit',flatmat('pit',(.10,.085,.08),.35)); DCOL=obj('dcol',flatmat('dcol',(.93,.86,.74),.85))
def streak(o,a,b,w,cp,a0=0,a1=1):
    a,b=np.array(a,float),np.array(b,float)
    if w<=0: fill(o,[],[]); return
    d=b-a; n=np.cross(d,np.array(cp)-(a+b)/2); n/=np.linalg.norm(n)+1e-9; m=a+d*.72; fill(o,[a,m+n*w*.5,b+n*w*.16,b-n*w*.16,m-n*w*.5],[(0,1,4),(1,2,3,4)],a=np.array([a0,a1*.8,a1,a1,a1*.8]))
def gring(c,R,w,a):
    if a<=.01: fill(GRG,[],[]); return
    n=96; th=np.arange(n)/n*2*np.pi; Vv=np.concatenate([np.stack([c[0]+np.cos(th)*r,c[1]+np.sin(th)*r,np.full(n,.31)],-1) for r in (max(.01,R-w),R)]); q=np.arange(n); fill(GRG,Vv,np.stack([q,np.roll(q,-1),np.roll(q,-1)+n,q+n],-1),a=np.concatenate([np.zeros(n),np.full(n,a)]))
def pit(R):
    if R<=0: fill(PIT,[],[]); return
    n=40; r_=random.Random(8); th=np.arange(n)/n*2*np.pi; Vv=[(CR.x,CR.y,.285)]+[(CR.x+math.cos(t)*R*r_.uniform(.86,1.1),CR.y+math.sin(t)*R*r_.uniform(.86,1.1),.285) for t in th]; fill(PIT,Vv,[(0,1+i,1+(i+1)%n) for i in range(n)],a=np.ones(n+1))
def dcol(q):
    """먼지 기둥: q = 박힌 뒤 지난 시간(초)"""
    if q<0 or q>2.2: fill(DCOL,[],[]); return
    n=48; th=np.arange(n)/n*2*np.pi; gr=eo(q/.45); hgt=(3+15*gr+3*q)*(1+.22*np.sin(th*3+1)+.16*np.sin(th*7+q*3)); r0=3.2+3.8*gr+1.2*q; r1=r0*(1.15+.25*gr); al=.62*(1-cl((q-.4)/1.3))**1.3
    Vv=np.concatenate([np.stack([CR.x+np.cos(th)*r,CR.y+np.sin(th)*r,z],-1) for r,z in ((r0,np.full(n,.3)),(r0*1.08,hgt*.45),(r1,hgt))]); qq=np.arange(n); F=np.concatenate([np.stack([qq+i*n,np.roll(qq,-1)+i*n,np.roll(qq,-1)+(i+1)*n,qq+(i+1)*n],-1) for i in (0,1)]); fill(DCOL,Vv,F,a=np.concatenate([np.full(n,al),np.full(n,al*.7),np.zeros(n)]))
def _pm():
    m=bpy.data.materials.new('puff'); m.use_nodes=True; b=m.node_tree.nodes['Principled BSDF']; b.inputs['Base Color'].default_value=(.74,.68,.58,1); b.inputs['Roughness'].default_value=1
    for nm in ('Emission Color','Emission'):
        if nm in b.inputs: b.inputs[nm].default_value=(.80,.74,.64,1); break
    b.inputs['Emission Strength'].default_value=.12; return m
PM=_pm(); _rp=random.Random(5); PUFF=[]
for i in range(46):
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=2,radius=1); o=bpy.context.object; o.name='puff'; o.data.materials.append(PM); bpy.ops.object.shade_smooth(); o.visible_shadow=False
    PUFF.append((o,_rp.uniform(0,6.283),_rp.uniform(3,13),_rp.uniform(.5,9) if i%3 else _rp.uniform(8,15),_rp.uniform(.7,1.7),_rp.uniform(0,.12),_rp.uniform(.8,1.25)))
def puffs(q):
    for o,th,vr,hz,sz,dl,sq in PUFF:
        u=q-dl; o.hide_render=not (0<=u<1.9)
        if o.hide_render: continue
        g=eo(u/.5); life=1-cl((u-.55)/1.3); s=sz*(.35+.9*g)*life**.7; o.location=(CR.x+math.cos(th)*(2.2+vr*g+1.5*u),CR.y+math.sin(th)*(2.2+vr*g+1.5*u),.6+hz*g+1.2*u); o.scale=(s,s*sq,s*.82); o.rotation_euler=(0,0,th+u)
def cube(name,sz):
    bpy.ops.mesh.primitive_cube_add(size=1); o=bpy.context.object; o.name=name; o.scale=sz; o.data.materials.append(sm); return o
_r=random.Random(21); SLAB=[(cube('slab',(_r.uniform(1.2,1.9),_r.uniform(1.2,1.9),.36)),2*math.pi*i/13+_r.uniform(-.15,.15),_r.uniform(4.6,5.8),_r.uniform(28,50)) for i in range(13)]
DEB=[(cube('deb',(s_:=_r.uniform(.22,.7),s_*_r.uniform(.7,1.3),s_*_r.uniform(.6,1.1))),_r.uniform(0,2*math.pi),_r.uniform(5,17),_r.uniform(13,31),_r.uniform(0,6.28),_r.uniform(3,9)) for i in range(30)]
def crater(q):
    on=q>=0
    for o,th,R,tilt in SLAB:
        o.hide_render=not on
        if on: k=eo(q/.10); o.location=(CR.x+math.cos(th)*R,CR.y+math.sin(th)*R,.25+.6*k); o.rotation_euler=(0,-math.radians(tilt*k),th)
    for o,th,vr,vz,ph,sp in DEB:
        o.hide_render=not on
        if on: tl=2*vz/40; tq=min(q,tl); o.location=(CR.x+math.cos(th)*(3+vr*tq),CR.y+math.sin(th)*(3+vr*tq),max(.25,.3+vz*tq-20*tq*tq)); o.rotation_euler=(ph+sp*tq,ph*.7+sp*.8*tq,ph)
    pit(5.6*eo(q/.08) if on else 0); fill(DCOL,[],[]); puffs(q if on else -1); cracks(eo(q/.12) if on else 0,(CR.x,CR.y)); gring(CR,2+34*eo(q/.55),2.4,.8*(1-cl(q/.6))**1.2 if on else 0); dust(3+14*eo(q/.9),3.0,.55*(1-cl(q/.9)) if on else 0,(CR.x,CR.y))
FAR=(0,0,-400)
def frame(F):
    t=F/30; tt=(F//2)*2/30; fl=math.sin(F*2.03)*.5+math.sin(F*3.23)*.5; rj=random.Random(F); J=lambda s: Vector((rj.uniform(-s,s),0,rj.uniform(-s,s)))
    sa=sb=None; va=vb=None; sw=vw=0; face='grit'; hairk=1; tail=(110,0); wind=(.12*fl,.6); vface=ex('angry',o=.72,ba=-1); vwind=.5; shake=0; flash=0
    Vp=Vector((5,0,0)); vpo=gnd('vs',VSTAND) if 0 else VSTAND; vspin=0; pa=None; aur=1.0
    # ── 보이드의 길
    if F<H1: Vp=Vector((5,0,0)); vpo=VSTAND; vz0=True
    elif F<H1+4: Vp=Vector((5.6,0,.45))+J(.07); vpo=VHIT; vface=ex('grit'); vz0=False
    elif F<31: k=(F-(H1+3))/12; Vp=Vector((5.3+10.7*eo(k),0,.5+15*eo(k))); vpo=VFOLD; vspin=-40*k; vface=ex('grit'); vwind=1; vz0=False
    elif F<H2: k=(F-31)/7; Vp=Vector((16+.35*k,0,15.5+.5*math.sin(k*3.1))); vpo=blend(VFOLD,VFALL,eio(k)); vspin=-40*(1-k); vface=ex('grit'); vz0=False
    elif F<H2+5: Vp=Vector((16.35,0,15.2))+J(.08); vpo=VFALL; vface=ex('grit'); vz0=False
    elif F<H3: k=(F-(H2+4))/4; Vp=Vector((16.35+.65*k,0,15.2-14.4*k)); vpo=VFALL; vface=ex('grit'); vwind=1; vz0=False; va=Vp+Vector((-.1,0,8+6*k)); vb=Vp+Vector((0,0,1.5)); vw=3.2
    else: Vp=Vector((17,0,-2.7)); vpo=VFALL; vz0=False
    # ── 팝콘의 길
    if F<10: k=F/9; po=blend(aw6.RO,CROUCH,eo(k)); po=gnd('c%d'%F,po); Pp=Vector((-10,0,0)); aur=1+.5*k; hairk=1+.05*k
    elif F<12: Pp=None; sa=Vector((-10,0,4)); sb=Vector((1.2,0,4.2)); sw=3.4 if F==10 else 1.6          # 사라짐: 노란 잔상만
    elif F<H1: po=gnd('wind',WIND); Pp=Vector((-.6+.25*(F-12),0,0)); wind=(-.5,.7)
    elif F<H1+4: po=gnd('pun',PUNCH2); Pp=Vector((2.1,0,0))+J(.05); wind=(.6,.9); shake=.22 if F<H1+2 else .08
    elif F<26: po=gnd('pun',PUNCH2); Pp=Vector((2.1,0,0)); wind=(.4,.7)
    elif F<28: po=gnd('cr9',blend(aw6.RO,CROUCH,1)); Pp=Vector((2.1,0,0)); aur=1.5
    elif F<34: Pp=None
    elif F<H2: po=dict(HAMUP); Pp=Vector((14.4,0,15.6+.12*(F-34))); wind=(-.4,.9); tail=(150,0)
    elif F<H2+5: po=dict(HAMDN); Pp=Vector((14.7,0,13.4))+J(.06); wind=(.5,1.0); tail=(60,0); shake=.28 if F<H2+2 else .10
    elif F<52: po=dict(HAMDN); Pp=Vector((14.7,0,13.4)); tail=(60,0)
    else: k=eio((F-52)/16); po=blend(HAMDN,HOVER,k); Pp=Vector((14.7-.7*k,0,13.4-7.2*k+.12*math.sin(t*2.6))); tail=(100,0)
    if 28<=F<31: sa=Vector((2.1,0,4)); sb=Vector((2.1+9*(F-27)/3,0,4+13*(F-27)/3)); sw=2.6-.6*(F-28)      # 위로 솟구치는 잔상
    if F in(34,35): sa=Vector((13.2,0,24)); sb=Vector((14.4,0,19.5)); sw=1.8 if F==34 else .8
    # 팝콘 놓기
    if Pp is None: P.pose(aw6.RO,FAR,90); pa=None
    else:
        P.pose(po,tuple(Pp),90); bpy.context.view_layer.update()
        if H1<=F<26:   # 주먹이 보이드의 배에 닿도록 맞춘다
            fp=Vector(ep1.fist()); Pp=Pp+Vector((5.6-1.25-fp.x,0,0)); P.pose(po,tuple(Pp),90)
        hero.hairup(P,hairk+.03*fl); P.swing(.07*fl,.05,.28); P.drape(po,wind); P.tail.rotation_euler=(math.radians(tail[0]),math.radians(16*fl),0); G.set(1.06,1.06,0,1,.78); P.fwho='gold'; P.setexp(ex(face)); pa=Pp
    # 보이드 놓기
    vpo=dict(vpo); vpo['body']=(vpo.get('body',(0,0,0))[0]+vspin,0,0)
    if F<H1: vpo=gnd('vst',vpo) if False else vpo
    V.pose(vpo,tuple(Vp),-90); V.setexp(vface); void.cape(V,t,vwind); bpy.context.view_layer.update()
    if H2<=F<H2+5 and pa is not None:   # 내리찍는 두 손이 보이드 몸통에 닿도록
        hp=(P.J['RH'].matrix_world.translation+P.J['LH'].matrix_world.translation)/2; vc_=V.chest.matrix_world.translation; d=Vector((vc_.x-.4-hp.x,0,vc_.z+1.0-hp.z)); pa=pa+d; P.pose(po,tuple(pa),90); P.drape(po,wind); GND['ham']=d
    elif H2+5<=F and pa is not None and 'ham' in GND: pa=pa+GND['ham']*(1 if F<52 else 1); P.pose(po,tuple(pa),90); P.drape(po,wind)
    elif 34<=F<H2 and pa is not None: pa=pa+Vector((0,0,4.6)); P.pose(po,tuple(pa),90); P.drape(po,wind)
    bpy.context.view_layer.update()
    # ── 카메라
    q1=max(0,F-H1)/30; q3=(F-H3)/30; p1=math.exp(-max(0,F-H1)/3) if F>=H1 else 0; p2=math.exp(-max(0,F-H2)/3) if F>=H2 else 0; p3=math.exp(-max(0,F-H3)/5) if F>=H3 else 0; sk=shake+(.45*p3 if F>=H3 else 0); jx,jz=rj.uniform(-sk,sk),rj.uniform(-sk,sk)*.7
    if F<12: k=eo(F/11); camset((-3+1.5*k+jx,-37+5*k,1.2+jz),(-2.5,0,5.6),30,roll=7)
    elif F<H1: camset((.4,-17.5+.5*(F-12),1.4),(1.8,0,4.6),31+1.5*(F-12),roll=-9)
    elif F<19: k=(F-12)/6; camset((2.6+jx,-16.5+1.8*p1,1.4+jz),(3.4,0,4.7),33*(1+.14*p1),roll=-11+3*k)
    elif F<31: k=eo((F-19)/11); camset((5+jx,-31,1.0),(5+Vp.x*.5-1,0,4+Vp.z*.55),24+3*k,roll=9)
    elif F<43: k=(F-31)/11; camset((15.0+.6*k+jx,-21+1.8*p2,13.5+jz),(15.6,0,17.6),30*(1+.12*p2),roll=-12+4*k)
    elif F<H3: camset((14,-27,1.5),(16.4,0,9.0),17,roll=5)
    else: k=eio((F-62)/24); camset((9.0+4.5*k+jx,-27+16*k,1.5-.4*k+jz),(16.4-1.8*k,0,3.2+4.0*k),26-2*k,roll=-6+3*k)
    bpy.context.view_layer.update(); cp=np.array(CO.location)
    # ── 잔상 띠
    streak(STK,sa,sb,sw,cp) if sa is not None else fill(STK,[],[])
    streak(STV,va,vb,vw,cp) if va is not None else fill(STV,[],[])
    # ── 기운
    if pa is not None:
        Sg=.62*aur*(1+.03*fl+.3*max(p1,p2))
        for o,sp_ in VEIL: o.location=tuple(pa)
        aw6.BL.location=tuple(pa); aura(Sg,.8,.9,1.35+.7*max(p1,p2),1.5,tt)
    else:
        for o,sp_ in VEIL: o.location=FAR
        aw6.BL.location=FAR; aura(.1,0,0,0,1,tt)
    ep1.orbset((0,0,-90),t,0,(0,0,-1),1,False); vc=np.array(V.chest.matrix_world@Vector((0,0,1.0))); vis=F<H1; s_=.21
    PV.hide_render=not vis; PV.location=tuple(vc); PV.rotation_euler=Vector((.15,0,1)).normalized().to_track_quat('Z','Y').to_euler(); PV.scale=(s_,s_,s_*.7)
    for n_ in OTV: n_.outputs[0].default_value=-t*9*.055*1.6
    for n_ in OTA: n_.outputs[0].default_value=.9
    oblades(tt,vc,R0*s_,(.15,0,.98),4.0,.7 if vis else 0,cp,1.6)
    # ── 맞는 자리
    hv=0; on=None
    if H1<=F<H1+9: on=(F-H1,np.array(ep1.fist())+np.array((.5,0,0)),16,0)
    if H2<=F<H2+9: on=(F-H2,np.array(V.chest.matrix_world.translation)+np.array((0,0,.9)),20,1)
    if on:
        g,cpt,big,i=on; q=g/30; disc(RINGV,cpt,max(.01,.2+big*eo(q/.22)-1.6),.2+big*eo(q/.22),(1-cl(q/.26))**.8,cp); disc(CORE,cpt,0,1.7*max(0,1-g/5),1.0,cp,24); aw6.EV=[(0,70+i,0),(0,80+i,0),(1,90+i,0),(3,95+i,0)]; hv=bolts(g,1.5,cpt)
    else: disc(RINGV,(0,0,0),0,1,0,cp); disc(CORE,(0,0,0),0,1,0,cp); aw6.EV=[]; bolts(-99,1,np.zeros(3))
    rocks(0); ring(1,1,0); crater(q3)
    k=1+.2*fl+hv; gp=pa if pa is not None else Vector(FAR); GLD.location=(gp.x,gp.y-2.5,gp.z+2.5); GLD.data.energy=800*k if pa is not None else 0; GLD.data.color=(1,.80,.36); ep1.PUR.location=(Vp.x,-2.5,Vp.z+5); ep1.PUR.data.energy=1400*k if F<H3 else 0; SUN.data.energy=2.7
    for o,e in zip(RIMS,(500,400,200)): o.data.energy=e
if __name__=='__main__':
    m=AF[1]
    if m=='mid':
        sc.render.resolution_x,sc.render.resolution_y=540,960; C.samples=6
        for q in AF[2:]: frame(int(q)); sc.render.filepath=f'/home/claude/w/g_{int(q):04d}.jpg'; bpy.ops.render.render(write_still=True)
    elif m=='low':
        sc.render.resolution_x,sc.render.resolution_y=270,480; C.samples=3; os.makedirs(AF[2],exist_ok=True)
        for f in range(int(AF[3]),NFR,int(AF[4])): frame(f); sc.render.filepath=f'{AF[2]}/{f:05d}.jpg'; bpy.ops.render.render(write_still=True)
    elif m=='chunk':
        k,mm,d=int(AF[2]),int(AF[3]),AF[4]; os.makedirs(d,exist_ok=True); sc.render.resolution_x,sc.render.resolution_y=1080,1920
        for f in range(k,NFR,mm): frame(f); sc.render.filepath=f'{d}/{f:05d}.jpg'; bpy.ops.render.render(write_still=True); print('OK',f,flush=True)
