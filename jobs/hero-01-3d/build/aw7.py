"""각성 장면 전체 (7판, 17.6초). aw6 의 방식(효과=장면 안 3D 물체)으로 처음부터 다시 연출.
장면: 1 구체가 내려온다 2 받아낸다 3 "셋" 4 웅크려 모은다 5 폭발·각성 6 "그래서, 넘쳤음" 7 뒷모습
사용: python3 aw7.py mid 장… | chunk k m 폴더"""
import sys; A7=sys.argv[:]; sys.argv=[A7[0]]
import aw6, ep1
from aw6 import *
SH=[('fall',78),('catch',54),('three',54),('charge',90),('burst',78),('glare',84),('back',90)]; NFR=sum(n for _,n in SH); ST0={}; a0=0
for n,c in SH: ST0[n]=a0; a0+=c
BURSTF=ST0['burst']; DIRO=Vector((0,-.5,.866)).normalized()
STD={'body':(0,0,0),'chest':(-6,0,0),'head':(-24,0,0),'RA':(4,10,0),'RE':(-14,0,0),'LA':(4,-10,0),'LE':(-14,0,0),'RL':(-4,8,0),'RK':(6,0,0),'LL':(-4,-8,0),'LK':(6,0,0),'RF':(-2,0,0),'LF':(-2,0,0)}
BRACE={'body':(-6,0,0),'chest':(-10,0,0),'head':(-26,0,0),'RA':(-150,10,0),'RE':(-18,0,0),'LA':(22,-30,0),'LE':(-72,0,0),'RL':(-30,16,0),'RK':(44,0,0),'LL':(16,-14,0),'LK':(24,0,0),'RF':(-14,0,0),'LF':(-36,0,0)}
PRESS={'body':(8,0,0),'chest':(6,0,0),'head':(-22,0,0),'RA':(-152,8,0),'RE':(-44,0,0),'LA':(26,-34,0),'LE':(-84,0,0),'RL':(-48,18,0),'RK':(74,0,0),'LL':(24,-16,0),'LK':(44,0,0),'RF':(-26,0,0),'LF':(-56,0,0)}
DIP=dict(SQ); DIP.update({'body':(26,0,0),'chest':(30,0,0),'head':(26,0,0),'RK':(84,0,0),'LK':(84,0,0),'RL':(-46,26,0),'LL':(-46,-26,0),'RF':(-38,0,0),'LF':(-38,0,0)})
def aura(S,amount,al,em,spd,tt):
    bpy.context.view_layer.update(); cp=np.array(CO.location)
    for o,sp in VEIL: o.scale=(S,)*3; o.hide_render=S<.02
    for n_ in TV: n_.outputs[0].default_value=-tt*11*.20*spd
    for n_ in TA: n_.outputs[0].default_value=al
    for n_ in TE: n_.outputs[0].default_value=em
    blades(tt,max(S,.001),amount if S>.02 else 0,cp,spd)
def hero_(po,loc=(0,0,0),hair=0,sw=(0,0,.1),wind=(0,.1),tail=(30,0),gold=(0,0,0,0,1),who='pop',face='grit'):
    po=ground(po); P.pose(po,loc,0); hero.hairup(P,hair); P.swing(*sw); P.drape(po,wind); P.tail.rotation_euler=(math.radians(tail[0]),math.radians(tail[1]),0); G.set(*gold); P.fwho=who; P.setexp(face if isinstance(face,dict) else ex(face)); bpy.context.view_layer.update()
def lights(gl=0,gpos=(0,-.4,2.2),rim=(0,0,0),sun=3.0):
    GLD.location=gpos; GLD.data.energy=gl; GLD.data.color=(1,.80,.36); GLD.data.shadow_soft_size=.8; SUN.data.energy=sun
    for o,e in zip(RIMS,rim): o.data.energy=e
def orb(c=None,t=0,g=0,s=1,vis=True):
    ep1.orbset(tuple(c) if c is not None else (0,0,-90),t,g,tuple(-DIRO),s,vis)
    if not vis: ep1.PUR.data.energy=0
# 닿는 자리: 버틴 자세의 주먹 위
hero_(BRACE); C0=Vector(ep1.fist())+DIRO*(ep1.R0-.15)
BEV={'charge':[(8,21,0),(22,22,0),(36,23,0),(48,24,0),(58,25,0),(66,26,0),(72,27,0),(78,28,0),(83,29,0)],'after':[(0,7,1),(0,8,1),(1,9,1),(6,10,1),(18,11,1),(19,12,1),(36,13,1),(54,14,1),(55,15,1),(70,16,1)]+[(90+18*i+(i%3==1),30+i,1) for i in range(10)]}
def frame(F):
    n=[q for q,_ in SH if ST0[q]<=F][-1]; j=F-ST0[n]; t=F/FPS; tt=(F//2)*2/FPS; fl=math.sin(t*61)*.5+math.sin(t*97)*.5; rj=random.Random(F); S=0; hit=0; aw6.EV=[]; rk=0; rg=(1,1,0); ot=t*2
    if n=='fall':      # 1. 거대한 구체가 마을로 내려온다. 팝콘이 그 앞에 선다
        k=j/78; a=eio((j-44)/30); hero_(mix(STD,BRACE,a),sw=(.04*fl,.05,.10),wind=(.05*fl,.18+.1*k),tail=(40+20*k,8*fl),gold=(0,0,0,.66,1.2),face='angry' if j<50 else 'grit')
        c=C0+DIRO*(7+62*(1-k)**1.6); orb(c,ot); ep1.PUR.data.energy=4000+9000*k; lights(0,sun=3.0-.5*k); b=eio(k); camset((3.8-.6*b,8.2-1.0*b,1.1),(0,-7+2*b,9.5-1.5*b),21,roll=-4)
    elif n=='catch':   # 2. 붕대 감은 팔로 받아낸다
        q=j-6; k=max(0,q)/48; snap=(1-math.exp(-q/3.5)*math.cos(q*.55)) if q>=0 else 0; sl=1.3*(1-math.exp(-max(0,q)/9)); tr=.05*math.exp(-max(0,q)/14)+.02
        hero_(mix(BRACE,PRESS,snap*.9),(rj.uniform(-tr,tr),sl+rj.uniform(-tr,tr),0),sw=(.06*fl,.25 if q>=0 else .05,.05),wind=(.1*fl,.5 if q>=0 else .2),tail=(95 if q>=0 else 50,14*fl),gold=(0,0,0,.66,1.4+.5*fl),face='grit' if q<0 else ex('shout',k=-.5,l=.42))
        c=Vector(ep1.fist())+DIRO*(ep1.R0-.15)+(DIRO*(7*(1-j/6)) if q<0 else Vector((0,0,0))); orb(c,ot,.28*eio(k*1.5)); lights(600+500*fl if q>=0 else 0,tuple(ep1.fist()),sun=2.5)
        rg=(1.5+30*eo(q/15),4.0,(1-cl(q/16))**1.2 if q>=0 else 0); sh=.5*math.exp(-max(0,q)/5) if q>=0 else 0; camset((-14.5+1.5*k+rj.uniform(-sh,sh),-3.5,1.3+rj.uniform(-sh,sh)*.5),(0,-2.5,5.2),27,roll=3)
    elif n=='three':   # 3. "셋." 세 번째 칸이 찬다
        k=j/54; pop=math.exp(-max(0,j-16)/5) if j>=16 else 0; a3=.66+.34*cl((j-14)/3); tr=.03+.03*k
        hero_(PRESS,(rj.uniform(-tr,tr),1.3+rj.uniform(-tr,tr),0),sw=(.06*fl,.2,.05),wind=(.1*fl,.5),tail=(95,14*fl),gold=(0,0,0,a3,1.1+1.3*pop+.25*fl),face='grit')
        Fp=Vector(ep1.fist()); orb(Fp+DIRO*(ep1.R0-.15),ot,.28+.72*eio((j-20)/30)); lights(160+520*pop+160*k,tuple(Fp+Vector((-1.2,-1.6,-1.0))),sun=2.3); camset(Fp+Vector((-5.2+.6*k,-6.0+.7*k,-2.2)),Fp+Vector((.9,1.0,-2.3)),33,roll=-8)
        if j>=16: aw6.EV=[(16,41,0),(17,42,0),(30,43,0),(40,44,0),(47,45,0)]; hit=bolts(j,.5,np.array(Fp))
    elif n=='charge':  # 4. 구체 밑에서 웅크려 힘을 모은다
        k=j/90; dip=eio((j-78)/8); tr=.012+.05*k**2; on=1 if (j//3)%4!=3 or k>.7 else .35
        hero_(mix(SQ,DIP,dip*.8),(rj.uniform(-tr,tr),rj.uniform(-tr,tr)*.5,0),sw=(.07*fl,.04,.10+.22*k+.07*fl),wind=(.08*fl,.10+.2*k),tail=(30+40*k,12*fl),gold=(0,0,0,1,2.2+1.2*k+fl*.6),face='grit')
        S=(.50+.26*k+.06*fl)*on*(1-eio((j-82)/6)); a=eio(k); camset((-4.8+.9*a,-10.6+1.8*a,1.3+.3*a),(-.2,-1.0,3.5),40,roll=-10+3*a); aura(S,.75+.45*k,1.0,1.0+.3*k,1.3,tt)
        orb((0,-1.8,ep1.R0+5.3-.5*k),ot,.55+.25*k+.15*fl*k); ep1.PUR.data.energy=9000; lights((380+900*k)*(1+.25*fl),(0,-.4,2.2),tuple(e*(1+.18*fl) for e in (900,760,420)),sun=2.6)
        aw6.EV=BEV['charge']; hit=bolts(j,max(S,.3),np.array(P.chest.matrix_world@Vector((0,0,1.0)))); rk=j*42/90
    else:              # 5~7. 폭발, 각성
        g=F-BURSTF; q=g/FPS; pu=max([math.exp(-(g-g0)/5) for g0 in range(18,260,18) if g>=g0] or [0]); snap=1-math.exp(-g/1.6)*math.cos(g*.9) if g<14 else 1; po=mix(mix(SQ,RO,snap),ST,eio((g-40)/24)); tr=.05*math.exp(-q*1.2)+.008
        hu=1+.30*math.exp(-g/5)*math.cos(g*.8)+.03*fl
        hero_(po,(rj.uniform(-tr,tr),rj.uniform(-tr,tr)*.5,0),hair=hu,sw=(.07*fl,.05,.22+.06*fl),wind=(.12*fl,.55+.1*fl),tail=(110+14*fl,16*fl),gold=(1.06,1.06,0,1,.78),who='gold',face='grit' if g<44 else ex('angry',o=.72,ba=-1))
        S=g/3*1.42 if g<3 else 1+.42*math.exp(-(g-3)/7)*math.cos((g-3)*.42); S*=1+.025*fl+.11*pu; em=1.3+.25*rj.random()+.5*pu+1.2*math.exp(-g/4)
        if n=='burst': a=eo(g/11); b=eio((g-11)/67); d=7.0+4.6*a-1.2*b; camset((1.4+2.6*b,-d,.8+1.0*b),(0,0,4.3+.8*a+.2*b),23,roll=6*(1-a)-2*b)
        elif n=='glare': k=j/84; b=eio(k); camset((2.2-.5*b,-6.9+.9*b,2.7+.3*b),(0,-.1,5.95),38,roll=-5+2*b)
        else: k=j/90; b=eio(k); camset((2.6+1.0*b,9.8+1.4*b,1.5+1.9*b),(0,-5,6.6+1.0*b),24,roll=2)
        aura(S,1.0,.55 if n=='glare' else 1.0,em,1.6 if g<24 else 1.0,tt); orb((0,-1.8,ep1.R0+5.3),ot,1,s=1.0+.25*g,vis=g<2)
        gl=520+600*math.exp(-q*3)+700*pu; aw6.EV=BEV['after']; hit=bolts(g,max(S,.3),np.array(P.chest.matrix_world@Vector((0,0,1.0)))); lights(gl*(1+.25*fl)+hit*1500,(0,-.4,1.4),tuple(e*(1+.18*fl+hit*.8)*(.3 if n=='back' else 1) for e in (1500,1200,500)),sun=2.4)
        rk=aw6.BURST+g; gq=g/FPS; rg=(1.5+34*eo(gq/.55),5.0,(1-cl(gq/.6))**1.3)
    if S==0: aura(0,0,1,1,1,tt)
    if not aw6.EV: bolts(-99,1,np.zeros(3))
    if n in('fall','catch','three'): lights(GLD.data.energy,tuple(GLD.location),(0,0,0),SUN.data.energy)
    rocks(rk); ring(*rg)
if __name__=='__main__':
    import os; m=A7[1]
    if m=='mid':
        sc.render.resolution_x,sc.render.resolution_y=640,360; C.samples=6
        for q in A7[2:]: frame(int(q)); sc.render.filepath=f'/home/claude/w/y7_{int(q):04d}.jpg'; bpy.ops.render.render(write_still=True)
    elif m=='chunk':
        k,mm,d=int(A7[2]),int(A7[3]),A7[4]; os.makedirs(d,exist_ok=True)
        for f in range(k,NFR,mm): frame(f); sc.render.filepath=f'{d}/{f:05d}.jpg'; bpy.ops.render.render(write_still=True); print('OK',f,flush=True)
