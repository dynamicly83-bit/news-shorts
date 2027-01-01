"""예고편 쇼츠(세로) 전투 컷 시험: 격돌. 사용: python3 tr1.py mid 장… | chunk k m 폴더"""
import sys; AT=sys.argv[:]; sys.argv=[AT[0]]
import aw7, aw6, ep1, void
from aw7 import *
V=void.make(); sc.render.resolution_x,sc.render.resolution_y=1080,1920
PUNCH={'body':(18,0,0),'chest':(8,0,0),'head':(-14,0,0),'RA':(-98,8,0),'RE':(-6,0,0),'LA':(40,-20,0),'LE':(-84,0,0),'RL':(-40,8,0),'RK':(52,0,0),'LL':(34,-8,0),'LK':(12,0,0),'RF':(-10,0,0),'LF':(-40,0,0)}
BLOCK={'body':(22,0,0),'chest':(10,0,0),'head':(-12,0,0),'LA':(-78,-6,0),'LE':(-8,0,0),'RA':(32,24,0),'RE':(-62,0,0),'RL':(22,10,0),'RK':(40,0,0),'LL':(-12,-10,0),'LK':(62,0,0),'RF':(20,0,0),'LF':(30,0,0)}
RINGV=obj('vring',flatmat('vring',(1,.95,.80),3.0)); CORE=obj('core',flatmat('core',(1,1,.92),9.0))
def disc(o,c,R0_,R1,a,cp,n=72):
    """카메라를 보는 고리"""
    if a<=.01: fill(o,[],[]); return
    c=np.array(c); z=np.array(cp)-c; z/=np.linalg.norm(z); x=np.cross([0,0,1],z); x/=np.linalg.norm(x); y=np.cross(z,x); th=np.arange(n)/n*2*np.pi; ring=lambda r:[c+(x*math.cos(t)+y*math.sin(t))*r for t in th]
    Vv=ring(R0_)+ring(R1); q=np.arange(n); fill(o,Vv,np.stack([q,np.roll(q,-1),np.roll(q,-1)+n,q+n],-1),a=np.concatenate([np.zeros(n),np.full(n,a)]) if R0_>.01 else np.concatenate([np.full(n,a),np.zeros(n)]))
NF1=66; HITF=9
def frame(F):
    t=F/FPS; tt=(F//2)*2/FPS; fl=math.sin(t*61)*.5+math.sin(t*97)*.5; rj=random.Random(F); g=F-HITF; q=max(0,g)/FPS
    app=0 if g>=0 else (1-F/HITF)**1.3; stop=0<=g<3; push=.5*(1-math.exp(-max(0,g-3)/10)); tr=(.09*math.exp(-max(0,g)/10)+.03) if g>=0 else .01
    # 팝콘: 아래 왼쪽에서 솟구쳐 지른다
    pl=Vector((-2.6-9*app+push+rj.uniform(-tr,tr),0,1.1-.5*app+rj.uniform(-tr,tr)))
    po=dict(PUNCH); 
    if g<0: po=mix({**PUNCH,'RA':(20,20,0),'RE':(-110,0,0)},PUNCH,eo(F/HITF)**2)
    P.pose(po,tuple(pl),90); hero.hairup(P,1+.03*fl); P.swing(.07*fl,.05,.30); P.drape(po,(.12*fl,.7)); P.tail.rotation_euler=(math.radians(120),math.radians(16*fl),0); G.set(1.06,1.06,0,1,.78); P.fwho='gold'; P.setexp(ex('shout',k=-.5,l=.42)); bpy.context.view_layer.update()
    Fp=Vector(ep1.fist())
    # 보이드: 위 오른쪽에서 손바닥으로 막는다
    vb=Vector((3.0+9*app-push,0,4.9+.4*app)); V.pose(BLOCK,tuple(vb),-90); V.setexp(ex('grit') if g>=0 else ex('angry',o=.72,ba=-1)); void.cape(V,t,.9 if g<0 else .55+.2*fl); bpy.context.view_layer.update()
    lh=V.J['LH'].matrix_world.translation.copy(); 
    if g>=0: vb=vb+(Fp-lh)+Vector((.45,0,.25)); V.pose(BLOCK,tuple(vb),-90); bpy.context.view_layer.update()
    cpt=Fp+Vector((.3,0,.15)); camset((.8,-17.0+1.5*eo(q/1.5),1.0),(1.3,0,5.2),37,roll=24-4*eo(q/1.5)); bpy.context.view_layer.update(); cp=np.array(CO.location)
    # 노란 기운 (팝콘)
    S=.78*(1+.03*fl+(.25*math.exp(-g/6) if g>=0 else 0))
    for o,sp in VEIL: o.location=(pl.x,pl.y,0)
    aw6.BL.location=(pl.x,pl.y,0); aura(S,1.0,1.0,1.4+.8*math.exp(-max(0,g)/5),1.6,tt)
    # 보라 기운 (보이드)
    ep1.orbset((0,0,-90),t,0,(0,0,-1),1,False); vc=np.array(V.chest.matrix_world@Vector((0,0,1.2))); s_=.24*(1+(.25*math.exp(-g/6) if g>=0 else 0)); PV.hide_render=False; PV.location=tuple(vc); PV.rotation_euler=Vector((.25,0,1)).normalized().to_track_quat('Z','Y').to_euler(); PV.scale=(s_,s_,s_*.75)
    for n_ in OTV: n_.outputs[0].default_value=-t*9*.055*1.6
    for n_ in OTA: n_.outputs[0].default_value=1.0
    oblades(tt,vc,R0*s_,(.25,0,.97),4.5,.8,cp,1.6)
    # 부딪힌 자리
    if g>=0:
        disc(RINGV,cpt,max(.01,.3+26*eo(q/.45)-2.2),.3+26*eo(q/.45),(1-cl(q/.5))**1.2,cp); disc(CORE,cpt,0,(1.6 if stop else .55+.25*fl+.5*math.exp(-g/4)),1.0,cp,28)
        aw6.EV=[(0,51,0),(0,52,0),(1,53,0),(5,54,0),(11,55,0),(12,56,0),(19,57,0),(27,58,0),(34,59,0),(41,60,0),(49,61,0)]; hit=bolts(g,1.6,np.array(cpt)); rocks(aw6.BURST+g*.8)
    else: disc(RINGV,cpt,0,1,0,cp); disc(CORE,cpt,0,1,0,cp); aw6.EV=[]; bolts(-99,1,np.zeros(3)); hit=0; rocks(0)
    ring(1.5+30*eo(q/.5),5.0,(1-cl(q/.55))**1.3 if g>=0 else 0); cracks(eo(q/.2) if g>=0 else 0,(0,0)); dust(1,1,0)
    k=(1+.25*fl+hit); GLD.location=(pl.x-1,-2.5,2.5); GLD.data.energy=900*k; GLD.data.color=(1,.80,.36); ep1.PUR.location=(vb.x+1,-2.5,5.5); ep1.PUR.data.energy=1600*k; SUN.data.energy=2.6
    for o,e in zip(RIMS,(700,600,300)): o.data.energy=e
if __name__=='__main__':
    import os; m=AT[1]
    if m=='mid':
        sc.render.resolution_x,sc.render.resolution_y=540,960; C.samples=8
        for q in AT[2:]: frame(int(q)); sc.render.filepath=f'/home/claude/w/t1_{int(q):04d}.jpg'; bpy.ops.render.render(write_still=True)
    elif m=='chunk':
        k,mm,d=int(AT[2]),int(AT[3]),AT[4]; os.makedirs(d,exist_ok=True)
        for f in range(k,NF1,mm): frame(f); sc.render.filepath=f'{d}/{f:05d}.jpg'; bpy.ops.render.render(write_still=True); print('OK',f,flush=True)
