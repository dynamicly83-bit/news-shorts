"""「팝콘 히어로」 예고편 쇼츠 전체(세로 1080x1920). 장면 표대로 화면을 이어 그린다. 제목 화면은 마감에서 붙인다.
사용: python3 trailer.py mid 장… | low 폴더 k m | chunk k m 폴더 | info"""
import sys; AT_=sys.argv[:]; sys.argv=[AT_[0]]
import os, fight2, aw7, aw6, ep1, void
from fight2 import *
_cs=aw6.camset; WIDE=[1.0]
def _camset(pos,tgt,lens,roll=0): _cs(pos,tgt,lens*WIDE[0],roll)
aw7.camset=_camset
BV=[obj('bv%d'%i,flatmat('bv%d'%i,(.74,.42,1),6.5)) for i in range(4)]; DTR=obj('dtr',flatmat('dtr',(.93,.86,.74),.8))
TWP=Vector((10,38,40))
VRAISE={**VSTAND,'RA':(-172,12,0),'RE':(-14,0,0),'head':(-14,0,0),'chest':(-10,0,0)}
VLAND={'body':(22,0,0),'chest':(10,0,0),'head':(-20,0,0),'RA':(30,40,0),'RE':(-40,0,0),'LA':(30,-40,0),'LE':(-40,0,0),'RL':(-60,16,0),'RK':(96,0,0),'LL':(-60,-16,0),'LK':(96,0,0),'RF':(-36,0,0),'LF':(-36,0,0)}
VTHRUST={**VSTAND,'body':(8,0,0),'chest':(4,0,-16),'LA':(-94,0,0),'LE':(-4,0,0),'RA':(30,30,0),'RE':(-60,0,0)}
VKICK={'body':(-26,0,0),'chest':(10,0,0),'head':(16,0,0),'RL':(-104,0,0),'RK':(4,0,0),'LL':(8,-6,0),'LK':(14,0,0),'RA':(40,30,0),'RE':(-60,0,0),'LA':(-40,-30,0),'LE':(-70,0,0)}
RUNA={'body':(46,0,0),'chest':(10,0,0),'head':(-44,0,0),'RA':(72,24,0),'RE':(-20,0,0),'LA':(72,-24,0),'LE':(-20,0,0),'RL':(-70,6,0),'RK':(80,0,0),'LL':(50,-6,0),'LK':(30,0,0)}
RUNB={**RUNA,'RL':(50,6,0),'RK':(30,0,0),'LL':(-70,-6,0),'LK':(80,0,0)}
GUARDX={'body':(-10,0,0),'chest':(-6,0,0),'head':(4,0,0),'RA':(-78,-34,0),'RE':(-112,0,0),'LA':(-78,34,0),'LE':(-112,0,0),'RL':(-20,10,0),'RK':(40,0,0),'LL':(30,-10,0),'LK':(20,0,0)}
SKID={'body':(30,0,0),'chest':(10,0,0),'head':(-36,0,0),'RA':(-60,-20,0),'RE':(-100,0,0),'LA':(40,-30,0),'LE':(-30,0,0),'RL':(-50,14,0),'RK':(70,0,0),'LL':(40,-14,0),'LK':(30,0,0)}
DIVE={**PUNCH2,'body':(118,0,0),'chest':(10,0,0),'head':(-60,0,0),'RL':(20,8,0),'RK':(30,0,0),'LL':(40,-8,0),'LK':(70,0,0)}
FISTUP={**aw7.STD,'RA':(-30,14,0),'RE':(-96,0,0),'head':(-8,0,0)}
def clear():
    """모든 효과를 끈다(장면마다 처음에 부른다)"""
    P.pose(aw6.RO,FAR,0); V.pose(VSTAND,FAR,0); crater(-1); fill(STK,[],[]); fill(STV,[],[]); fill(DTR,[],[])
    for o in BV: fill(o,[],[])
    for o,sp_ in VEIL: o.location=FAR
    aw6.BL.location=FAR; aura(.1,0,0,0,1,0); aw7.orb(None,0,0,1,False); cp=np.array(CO.location); disc(RINGV,(0,0,0),0,1,0,cp); disc(CORE,(0,0,0),0,1,0,cp); aw6.EV=[]; bolts(-99,1,np.zeros(3)); rocks(0); ring(1,1,0)
    GLD.data.energy=0; ep1.PUR.data.energy=0; SUN.data.energy=2.9
    for o in RIMS: o.data.energy=0
def vset(po,loc,rz,t,wind=.5,face=None,au=.21,amt=.7):
    V.pose(po,tuple(loc),rz); V.setexp(face or ex('angry',o=.72,ba=-1)); void.cape(V,t,wind); bpy.context.view_layer.update()
def vaura(t,tt,s_=.21,amt=.7):
    cp=np.array(CO.location); vc=np.array(V.chest.matrix_world@Vector((0,0,1.0))); ep1.orbset((0,0,-90),t,0,(0,0,-1),1,False); PV.hide_render=False; PV.location=tuple(vc); PV.rotation_euler=Vector((.15,0,1)).normalized().to_track_quat('Z','Y').to_euler(); PV.scale=(s_,s_,s_*.7)
    for n_ in OTV: n_.outputs[0].default_value=-t*9*.055*1.6
    for n_ in OTA: n_.outputs[0].default_value=.9
    oblades(tt,vc,R0*s_,(.15,0,.98),4.0,amt,cp,1.6); ep1.PUR.location=(vc[0],vc[1]-3,vc[2]+3); ep1.PUR.data.energy=1400
def gset(po,loc,rz,fl,wind=(.1,.6),tail=(110,0),face='grit',S=.62,em=1.35,tt=0,amt=.8):
    """각성한(노란) 팝콘"""
    P.pose(po,tuple(loc),rz); hero.hairup(P,1+.03*fl); P.swing(.07*fl,.05,.28); P.drape(po,wind); P.tail.rotation_euler=(math.radians(tail[0]),math.radians(16*fl),0); G.set(1.06,1.06,0,1,.78); P.fwho='gold'; P.setexp(ex(face)); bpy.context.view_layer.update()
    for o,sp_ in VEIL: o.location=tuple(loc)
    aw6.BL.location=tuple(loc); aura(S*(1+.03*fl),amt,.9,em,1.5,tt); GLD.location=(loc[0],loc[1]-2.5,loc[2]+2.5); GLD.data.energy=800*(1+.2*fl); GLD.data.color=(1,.80,.36)
    for o,e in zip(RIMS,(500,400,200)): o.data.energy=e
def nset(po,fl,w=.2,face='angry',loc=(0,0,0)):
    """평소 모습 팝콘(원점, -y 를 본다)"""
    aw7.hero_(po,loc,sw=(.05*fl,.05+.3*w,.10),wind=(.06*fl,.18+.5*w),tail=(40+50*w,10*fl),gold=(0,0,0,.66,1.2),face=face)
# ───────── 장면들: f(j, n, F)
def s_town(j,n,F):
    clear(); k=eio(j/n); camset((-30+24*k,-40+22*k,34-27*k),(8.5+1*k,36,16+12*k),22+4*k,roll=-9+9*k)
def s_vdown(j,n,F):
    clear(); t=F/30; k=eo(j/52); z=62-22*k; vset(VSTAND if j<52 else blend(VLAND,VSTAND,eo((j-52)/14)),TWP+Vector((0,0,z-40)),0,t,1.0 if j<52 else .6); camset((4.6+.6*j/n,23.5+1.2*j/n,38.6),(10,38,46.5-2.8*k),34,roll=8); bpy.context.view_layer.update(); vaura(t,(F//2)*2/30,.21,.8)
def s_vstand(j,n,F):
    clear(); t=F/30; k=j/n; vset({**VSTAND,'head':(20,0,0)},TWP,0,t,.65+.15*math.sin(t*5)); camset((6.5+.4*k,28.5+.8*k,38.2),(10,38,45.4),40,roll=-6); bpy.context.view_layer.update(); vaura(t,(F//2)*2/30)
def s_veye(j,n,F):
    clear(); t=F/30; k=j/n; vset({**VSTAND,'head':(20,0,0)},TWP,0,t,.6,ex('angry',o=.55+.3*eo(k*2),ba=-1)); h=V.head.matrix_world.translation; camset((h.x+.5,h.y-5.6+.8*k,h.z+1.0),(h.x,h.y,h.z+1.3),70,roll=-4); bpy.context.view_layer.update(); vaura(t,(F//2)*2/30,.21,.5)
def s_vorb(j,n,F):
    clear(); t=F/30; k=j/n; vset(blend({**VSTAND,'head':(20,0,0)},VRAISE,eo(j/8)),TWP,0,t,.8); camset((6.5,29-1*k,39.5),(10.3,38,49.5+1*k),30,roll=9); bpy.context.view_layer.update(); hp=V.J['RH'].matrix_world.translation; s=.02+.20*eo(k)**1.5
    aw7.orb(Vector((hp.x,hp.y,hp.z+1.2+R0*s)),t*2,0,s=s,td=(0,0,1),tl=1.0,L=5,spd=1.4); ep1.PUR.location=(hp.x,hp.y-3,hp.z+2); ep1.PUR.data.energy=3000+9000*k
def s_alone(j,n,F):
    clear(); fl=math.sin(F*2.03)*.5; k=j/n; nset(aw7.STD,fl,.15); camset((15-2*k,-31+4*k,23-2*k),(0,0,3.2),30,roll=3)
def s_fist(j,n,F):
    clear(); fl=math.sin(F*2.03)*.5; k=eo(j/16); rj=random.Random(F); nset(blend(aw7.STD,FISTUP,k),fl,.2); fp=Vector(ep1.fist())+Vector((rj.uniform(-1,1),0,rj.uniform(-1,1)))*.015*k; camset((fp.x-2.6,fp.y-4.4+.5*j/n,fp.z+.2),(fp.x,fp.y,fp.z+.15),58,roll=-7)
def s_eyes(j,n,F):
    clear(); fl=math.sin(F*2.03)*.5; k=j/n; nset({**aw7.STD,'head':(-16,0,0)},fl,.25,'angry' if j<14 else 'grit'); h=P.head.matrix_world.translation; camset((h.x-.6,h.y-5.4+.8*k,h.z+.5),(h.x,h.y,h.z+1.0),85,roll=5)
def s_hero(j,n,F):
    clear(); fl=math.sin(F*2.03)*.5; k=j/n; nset(blend(aw7.STD,aw7.BRACE,.25*eo(k)),fl,.55,'grit'); camset((-3.2+.5*k,-9.5+1.2*k,.8),(0,0,5.0),26,roll=-7+2*k)
def s_awake(j,n,F):
    V.pose(VSTAND,FAR,0); crater(-1); fill(STK,[],[]); fill(STV,[],[]); fill(DTR,[],[])
    for o in BV: fill(o,[],[])
    cp=np.array(CO.location); disc(RINGV,(0,0,0),0,1,0,cp); disc(CORE,(0,0,0),0,1,0,cp); WIDE[0]=.86 if 78<=j<186 else 1.0; aw7.frame(j); WIDE[0]=1.0
def s_vland(j,n,F):
    clear(); t=F/30; fl=math.sin(F*2.03)*.5; z=14*(1-j/9)**1.0 if j<9 else 0; po=VFALL if 0 else (VSTAND if j<7 else blend(VLAND,VSTAND,eo((j-13)/10))); vset(po if j>=7 else {**VSTAND,'RL':(-20,12,0),'RK':(40,0,0),'LL':(-20,-12,0),'LK':(40,0,0)},(5,0,z),-90,t,1.0 if j<9 else .6)
    gset(aw6.RO,(-10,0,0),90,fl,tt=(F//2)*2/30); sk=.25*math.exp(-(j-9)/3) if j>=9 else 0; rj=random.Random(F); camset((-.5+rj.uniform(-sk,sk),-15.5,1.2+rj.uniform(-sk,sk)),(5,0,4.8),30,roll=5); bpy.context.view_layer.update(); vaura(t,(F//2)*2/30)
    q=(j-9)/30
    if q>=0: gring((5,0),1+18*eo(q/.4),2.0,.8*(1-cl(q/.45))); dust(1.5+9*eo(q/.6),2.4,.6*(1-cl(q/.7)),(5,0))
def s_grin(j,n,F):
    clear(); t=F/30; fl=math.sin(F*2.03)*.5; k=j/n; gset(blend(aw6.RO,aw6.ST,.5),(-10,0,0),90,fl,tt=(F//2)*2/30,amt=.25,em=.7); vset(VSTAND,(5,0,0),-90,t); h=P.head.matrix_world.translation; camset((h.x+5.4-.5*k,h.y-5.0,h.z+.2),(h.x,h.y,h.z+.8),36,roll=-8); bpy.context.view_layer.update(); vaura(t,(F//2)*2/30)
KJ=46
def s_clash(j,n,F):
    """보이드의 보라 공격 → 팝콘이 뚫고 달려듦 → 보이드의 발차기에 밀려남"""
    clear(); t=F/30; tt=(F//2)*2/30; fl=math.sin(F*2.03)*.5; rj=random.Random(F); run=.5+.5*math.sin(j*1.9)
    # 보이드
    if j<KJ-4: vpo=blend(VSTAND,VTHRUST,eo(j/4)); vloc=Vector((5,0,0))
    elif j<KJ: vpo=blend(VTHRUST,{**VKICK,'RL':(40,0,0),'RK':(60,0,0)},(j-(KJ-4))/3); vloc=Vector((5,0,0))
    elif j<KJ+14: vpo=VKICK; vloc=Vector((5,0,0))+(Vector((rj.uniform(-1,1),0,rj.uniform(-1,1)))*.05 if j<KJ+4 else Vector((0,0,0)))
    else: vpo=blend(VKICK,VSTAND,eo((j-KJ-14)/8)); vloc=Vector((5,0,0))
    vset(vpo,vloc,-90,t,.7)
    # 팝콘
    if j<8: po=gnd('cr9',blend(aw6.RO,CROUCH,1)); pl=Vector((-10,0,0)); wind=(.1,.6)
    elif j<KJ-3: k=(j-8)/(KJ-11); po=blend(RUNA,RUNB,run); po['z']=-.5; pl=Vector((-10+11.2*k,0,.15*abs(math.sin(j*1.9)))); wind=(.7,1.0)
    elif j<KJ: po=gnd('wind',WIND); pl=Vector((1.4,0,0)); wind=(-.4,.8)
    elif j<KJ+4: po=gnd('gx',GUARDX); pl=Vector((1.4,0,0))+Vector((rj.uniform(-1,1),0,rj.uniform(-1,1)))*.06; wind=(-.6,.9)
    else: k=eo((j-KJ-4)/20); po=gnd('sk',SKID) if j<KJ+30 else gnd('sk2',blend(SKID,aw6.RO,eo((j-KJ-30)/8))); pl=Vector((1.4-11.4*k,0,0)); wind=(-.7*(1-k),.9)
    if KJ<=j<KJ+4:   # 발이 막은 두 팔에 닿게
        V.pose(vpo,tuple(vloc),-90); bpy.context.view_layer.update(); ft=V.J['RF'].matrix_world.translation; pl=Vector((ft.x-1.3,0,0))+Vector((rj.uniform(-1,1),0,0))*.05; GND['kx']=ft.x-1.3
    elif j>=KJ+4 and 'kx' in GND: pl=Vector((GND['kx']-(GND['kx']+10)*eo((j-KJ-4)/20),0,0))
    gset(po,pl,90,fl,wind=wind,tail=(130 if 8<=j<KJ else 70,0),tt=tt,amt=.8 if j<KJ+20 else .10,em=1.35 if j<KJ+20 else .7)
    # 카메라
    p=math.exp(-(j-KJ)/3) if j>=KJ else 0; sk=.25*p; jx,jz=rj.uniform(-sk,sk),rj.uniform(-sk,sk)
    if j<16: camset((8.2,-8.5+.5*j/16,4.4),(-3,0,4.4),26,roll=-7)
    elif j<KJ-3: camset((pl.x+4.5,-15.5,1.6),(pl.x+2.2,0,4.2),30,roll=9)
    elif j<KJ+8: camset((3.0+jx,-14+1.5*p,1.3+jz),(3.3,0,4.8),32*(1+.12*p),roll=-10)
    elif j<KJ+20: k=(j-KJ-8)/12; camset((-17+1.5*k,-8.5+1*k,1.2),(pl.x+1.5,0,3.8),30+6*k,roll=-7)
    else: k=(j-KJ-20)/(n-KJ-20); h=P.head.matrix_world.translation; camset((h.x+6.2-.8*k,-5.2+.4*k,h.z-.6),(h.x,0,h.z+.7),40+4*k,roll=7)
    bpy.context.view_layer.update(); cp=np.array(CO.location); vaura(t,tt,.21,.12 if j<KJ-6 else .7); PV.hide_render=j<KJ-6
    # 보라 공격(빛줄기)
    hand=Vector((3.2,0,5.2))
    for i,(j0,y,z) in enumerate(((3,-1.0,.3),(9,1.1,-.4),(15,.2,.9),(24,-1.6,-.2))):
        g=j-j0; o=BV[i]
        if 0<=g<16:
            hx=hand.x-3.4*g; tail=min(9,3.4*g); hitx=pl.x+1.2
            if i==3 and hx<hitx: fill(o,[],[]); q=(j-(j0+int((hand.x-hitx)/3.4)+1)); 
            else: streak(o,(hx+tail,y,hand.z+z),(hx,y,hand.z+z),2.1,cp)
        else: fill(o,[],[])
    # 맞는 자리
    if KJ<=j<KJ+9:
        g=j-KJ; q=g/30; cpt=np.array(V.J['RF'].matrix_world.translation)+np.array((-.5,0,0)); disc(RINGV,cpt,max(.01,.2+16*eo(q/.22)-1.6),.2+16*eo(q/.22),(1-cl(q/.26))**.8,cp); disc(CORE,cpt,0,1.6*max(0,1-g/5),1.0,cp,24); aw6.EV=[(0,41,0),(0,42,0),(1,43,0)]; bolts(g,1.4,cpt)
    # 미끄러지며 이는 먼지
    if KJ+4<=j<KJ+30: a=.7*(1-cl((j-KJ-18)/12)); streak(DTR,(pl.x+7,-.1,.5),(pl.x+.5,-.1,.5),1.6,cp,0,a)
def s_core(j,n,F): aw7.orb(None,0,0,1,False); fill(DTR,[],[]); [fill(o,[],[]) for o in BV]; fight2.frame(j)
def s_dive(j,n,F):
    clear(); t=F/30; fl=math.sin(F*2.03)*.5; k=(j/n)**1.6; crater(2.0+j/30); pl=Vector((14.0+2.2*k,-.6*k,7.4-3.6*k)); gset(DIVE if j>=6 else blend(HOVER,DIVE,j/6),pl,90,fl,wind=(.6,1.0),tail=(150,0),S=.62*(1+.5*k),em=1.6,tt=(F//2)*2/30); camset((20.5,-9.5,1.0),(pl.x+.6,pl.y,pl.z+2.2),26+14*k,roll=-8+6*k)
SHOTS=[('town',130,s_town),('vdown',75,s_vdown),('vstand',60,s_vstand),('veye',40,s_veye),('vorb',35,s_vorb),('alone',60,s_alone),('fist',45,s_fist),('eyes',40,s_eyes),('hero',60,s_hero),('awake',528,s_awake),('vland',24,s_vland),('grin',30,s_grin),('clash',84,s_clash),('core',112,s_core),('dive',26,s_dive)]
START={}; _a=0
for nm,n,fn in SHOTS: START[nm]=_a; _a+=n
NFR=_a
def frame(F):
    for nm,n,fn in SHOTS:
        if START[nm]<=F<START[nm]+n: fn(F-START[nm],n,F); return nm
if __name__=='__main__':
    m=AT_[1]
    if m=='info': print(NFR,{k:(v,round(v/30,2)) for k,v in START.items()})
    elif m=='mid':
        sc.render.resolution_x,sc.render.resolution_y=540,960; C.samples=6
        for q in AT_[2:]: frame(int(q)); sc.render.filepath=f'/home/claude/w/tr_{int(q):04d}.jpg'; bpy.ops.render.render(write_still=True)
    elif m=='low':
        sc.render.resolution_x,sc.render.resolution_y=270,480; C.samples=3; os.makedirs(AT_[2],exist_ok=True)
        for f in range(int(AT_[3]),NFR,int(AT_[4])): frame(f); sc.render.filepath=f'{AT_[2]}/{f:05d}.jpg'; bpy.ops.render.render(write_still=True)
    elif m=='chunk':
        k,mm,d=int(AT_[2]),int(AT_[3]),AT_[4]; os.makedirs(d,exist_ok=True); sc.render.resolution_x,sc.render.resolution_y=1080,1920
        for f in range(k,NFR,mm): frame(f); sc.render.filepath=f'{d}/{f:05d}.jpg'; bpy.ops.render.render(write_still=True); print('OK',f,flush=True)
