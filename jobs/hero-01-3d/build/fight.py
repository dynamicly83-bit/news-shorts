"""예고편 쇼츠(세로) 전투 장면: 실제 무술 동작 자료(CMU)로 짠 공방.
 1 팝콘 지르기(막힘) 2 보이드 돌려차기 3 팝콘 연타 4 보이드 옆차기 5 팝콘 앞차기로 띄움 → 주먹을 당김
사용: python3 fight.py mid 장… | low 폴더 k m | chunk k m 폴더"""
import sys; AF=sys.argv[:]; sys.argv=[AF[0]]
import os, aw7, aw6, ep1, void, mocap, tr1
from tr1 import *
MD=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','motion'); CL={n:mocap.Clip(f'{MD}/{n}.bvh',0,None,1.0) for n in('135_04','135_07','135_09','135_11','143_23')}
#        공격자, 자료,   들어감, 맞는 때(들),       나옴, 빠르기, 쓰는 곳, 맞는 곳, 종류
BEATS=[('A','135_09',1.55,(2.52,),          3.00,1.25,('RH',),'chest','block'),
       ('B','135_07',0.25,(0.99,),          1.75,1.20,('RF',),'head','kick'),
       ('A','143_23',0.75,(1.17,2.09,2.82), 3.05,1.30,('RH','LH','RH'),'head','hit'),
       ('B','135_11',2.20,(2.89,),          3.60,1.20,('RF',),'chest','skid'),
       ('A','135_04',2.45,(3.12,),          3.75,1.10,('RF',),'head','launch')]
REP=.22; SCH=[]; t=.30
for b in BEATS:
    st=t+REP; du=(b[4]-b[2])/b[5]; SCH.append(dict(who=b[0],clip=CL[b[1]],tin=b[2],spd=b[5],st=st,en=st+du,peaks=[st+(p-b[2])/b[5] for p in b[3]],eff=b[6],tgt=b[7],kind=b[8])); t=st+du
TEND=t+.9; HITS=sorted((p,i,j) for i,s in enumerate(SCH) for j,p in enumerate(s['peaks']))
GUARD={'body':(4,0,-28),'chest':(6,0,-8),'head':(-2,0,34),'RA':(-42,-14,0),'RE':(-116,0,0),'LA':(-62,12,0),'LE':(-104,0,0),'RL':(24,8,0),'RK':(26,0,0),'LL':(-26,-8,0),'LK':(32,0,0),'z':-.32}; FIG={'A':P,'B':V}; SCL={'A':1.0,'B':V.root.scale[0]}
def blend(a,b,k): K=set(a)|set(b); return {q:(tuple(x*(1-k)+y*k for x,y in zip(a.get(q,(0,0,0)),b.get(q,(0,0,0)))) if q!='z' else a.get('z',0)*(1-k)+b.get('z',0)*k) for q in K}
def rz2(v,deg): c,s=math.cos(math.radians(deg)),math.sin(math.radians(deg)); return Vector((v[0]*c-v[1]*s,v[0]*s+v[1]*c,0))
def clip_pose(s,t):
    tc=s['tin']+(t-s['st'])*s['spd']; po,xy=mocap.pose(s['clip'],tc); _,x0=mocap.pose(s['clip'],s['tin']); return po,Vector((xy[0]-x0[0],xy[1]-x0[1],0))
RECOIL={'body':(-14,0,0),'chest':(-16,0,0),'head':(-24,0,0)}
BLOCKP={'chest':(6,0,0),'head':(8,0,0),'RA':(-70,-18,0),'RE':(-118,0,0),'LA':(-70,18,0),'LE':(-118,0,0)}
FISTB={'body':(-6,0,22),'chest':(-8,0,26),'head':(-16,0,-40),'RA':(58,26,0),'RE':(-120,0,0),'LA':(-62,-10,0),'LE':(-30,0,0),'RL':(30,10,0),'RK':(34,0,0),'LL':(-40,-8,0),'LK':(44,0,0),'z':-.45}
# ── 자리를 미리 셈한다. 자리 = 제 움직임(core) + 맞아서 밀린 양(slid). 공격 손발이 실제 높이 그대로 상대 몸에 닿게 출발 자리와 방향을 정한다
START={'A':Vector((-5.5,0,0)),'B':Vector((5.5,0,0))}; SLIDE=[]; PLAN=[]
def face(a,b): d=b-a; return math.degrees(math.atan2(d.x,-d.y))
def slid(who,t):
    v=Vector((0,0,0))
    for T,w,s,k in SLIDE:
        if w==who and t>=T: v+=s*(1-math.exp(-(t-T)/(.30 if k=='launch' else .13)))
    return v
def core_rest(who,i):
    """i번째 박자가 시작되기 전, who 의 제자리"""
    c=START[who]
    for j in range(i):
        if SCH[j]['who']==who: c=PLAN[j]['end']
    return c
MAG={'block':.8,'kick':2.4,'hit':.9,'skid':4.2,'launch':5.0}
for i,s in enumerate(SCH):
    a,d=s['who'],('B' if s['who']=='A' else 'A'); fa,fd=FIG[a],FIG[d]; T=s['peaks'][0]; A0=core_rest(a,i); Dw=core_rest(d,i)+slid(d,T); Aw=A0+slid(a,T); dirv=Dw-Aw; dirv.z=0; dist=dirv.length; dirv.normalize()
    po,dx=clip_pose(s,T); fa.pose(po,(0,0,0),0); bpy.context.view_layer.update(); e=fa.J[s['eff'][0]].matrix_world.translation.copy(); ez=e.z; e=Vector((e.x,e.y,0))+dx*SCL[a]       # 맞는 순간 손발의 자리(자료 기준)
    rz=math.degrees(math.atan2(dirv.y,dirv.x)-math.atan2(e.y,e.x)); reach=e.length
    fd.pose(GUARD,(0,0,0),0); bpy.context.view_layer.update(); lo=(fd.chest.matrix_world.translation.z+.2); hi=fd.head.matrix_world.translation.z+.5; s['hz']=min(hi,max(lo,ez)); s['miss']=round(ez-s['hz'],2)
    gap={'block':1.35,'hit':1.15}.get(s['kind'],.9); anc=Dw-dirv*(reach+gap)-slid(a,T); anc.z=0
    _,dxe=clip_pose(s,s['en']); end=anc+rz2(dxe*SCL[a],rz); PLAN.append(dict(A0=A0,anc=anc,rz=rz,end=end,dirv=dirv.copy()))
    for j,Tp in enumerate(s['peaks']): SLIDE.append((Tp,d,dirv*MAG[s['kind']]+(Vector((0,0,7.0)) if s['kind']=='launch' else Vector((0,0,0))),s['kind']))
    print('박자',i,a,'거리',round(dist,1),'닿는 거리',round(reach,1),'손발 높이',round(ez,1),'높이 어긋남',s['miss'],'다가감',round((anc-A0).length,1))
def angmix(a,b,k): d=(b-a+180)%360-180; return a+d*k
def state(who,t):
    """→ (자세, 자리, 방향)"""
    c=START[who]; po=GUARD; rz=None; lastrz=None; tl=-9
    for i,s in enumerate(SCH):
        if s['who']!=who: continue
        p=PLAN[i]; t0=s['st']-REP; T=s['peaks'][0]
        if t<t0: break
        if t<=s['en']:
            tc=max(t,s['st']); pc,dx=clip_pose(s,tc); u=eio((t-t0)/(T-.04-t0)); pos=p['anc']+rz2(dx*SCL[who],p['rz'])+(p['A0']-p['anc'])*(1-u)     # 달려들며 거리를 좁힌다
            po=blend(GUARD,pc,eio((t-t0)/REP)) if t<s['st'] else pc; return po,pos+slid(who,t),('fix',p['rz'],cl((t-t0)/REP))
        c=p['end']; pe,_=clip_pose(s,s['en']); po=blend(pe,GUARD,cl((t-s['en'])/.22)); lastrz=p['rz']; tl=s['en']
    return po,c+slid(who,t),('free',lastrz,cl((t-tl)/.22))
def react(who,t,po):
    for T,w,sv,k in SLIDE:
        if w!=who: continue
        if k=='block':
            u=cl((t-(T-.22))/.12)*(1-cl((t-T-.25)/.2)); po=blend(po,{**po,**BLOCKP},u) if u>0 else po
        elif t>=T: u=math.exp(-(t-T)/(.8 if k=='launch' else .28)); sg=1 if int(T*100)%2 else -1; add=lambda q,v:tuple(x+y*u for x,y in zip(po.get(q,(0,0,0)),v)); po={**po,'body':add('body',(-12,0,10*sg)),'chest':add('chest',(-14,0,22*sg)),'head':add('head',(-20,0,26*sg))}
    return po
# ── 카메라: (시작, 끝, 방위각, 거리, 높이, 보는 높이, 렌즈, 기울기, 누구 쪽) 의 처음→나중
S=SCH; AXD=Vector((1,0,0)); LP=S[4]['peaks'][0]
CAMS=[(0,S[0]['en'],(-90,-66),(21,12.5),(1.0,1.3),(5.6,4.9),(30,38),(11,0),0),       # 1 넓은 옆모습 → 달려드는 팝콘을 따라 밀고 들어감
 (S[0]['en'],S[1]['en'],(-128,-62),(12.5,14),(1.6,3.6),(4.9,4.6),(32,30),(-7,5),0),   # 2 두 사람 둘레를 반 바퀴 돌며 돌려차기
 (S[1]['en'],S[2]['en'],(-118,-84),(15.5,12.5),(3.4,2.6),(5.0,5.3),(34,40),(8,-4),.05),  # 3 연타: 옆에서 점점 당겨 잡음
 (S[2]['en'],S[3]['en'],(-70,-92),(10.5,19),(1.0,1.5),(4.5,4.4),(34,26),(-5,3),-.15), # 4 옆차기: 가까이서 시작해 확 물러남
 (S[3]['en'],LP+.5,(-100,-80),(15,18),(.6,.6),(4.6,8.5),(28,24),(5,0),.2),            # 5 낮은 자리에서 올려다보며 차올림
 (LP+.5,TEND+1,(-62,-78),(12,8.5),(6.5,7.5),(4.6,4.8),(38,50),(-8,-3),-1)]             # 6 위에서 내려다봄: 주먹을 당기며 올려다보는 팝콘
NFR=int(TEND*30)+2*len(HITS); HOLD={}; _f=0
def _map():
    ta=[];t=0.0;hi=0;hold=0
    for F in range(NFR+5):
        ta.append(t)
        if hold>0: hold-=1; continue
        if hi<len(HITS) and t+1/30>HITS[hi][0]: hold=2; hi+=1
        t+=1/30
    return ta
TA=_map()
def frame(F):
    t=TA[F]; tt=(F//2)*2/30; fl=math.sin(F*2.03)*.5+math.sin(F*3.23)*.5; rj=random.Random(F); st={}
    for w in 'AB': st[w]=state(w,t)
    hit=None
    for T,i,j in HITS:
        if 0<=t-T<.10: hit=(T,i,j)
    for w in 'AB':
        po,pos,yi=st[w]; o='B' if w=='A' else 'A'; fc=face(pos,st[o][1]); kind,r0,u=yi; yaw=(angmix(fc,r0,u) if kind=='fix' else (fc if r0 is None else angmix(r0,fc,u))); po=react(w,t,dict(po)); f=FIG[w]
        if w=='A' and t>S[4]['peaks'][0]+.45: u=eio((t-S[4]['peaks'][0]-.45)/.35); po=blend(po,FISTB,u)
        if w=='A':
            f.pose(po,tuple(pos),yaw); hero.hairup(P,1+.03*fl); P.swing(.07*fl,.05,.28); P.drape(po,(.12*fl,.6)); P.tail.rotation_euler=(math.radians(110),math.radians(16*fl),0); G.set(1.06,1.06,0,1,.78); P.fwho='gold'; P.setexp(ex('grit'))
        else:
            sp=0
            for T,w2,sv,k in SLIDE:
                if w2=='B' and k=='launch' and t>=T: sp=(t-T)*260
            po=dict(po); po['body']=(po.get('body',(0,0,0))[0]-sp*.35,)+tuple(po.get('body',(0,0,0))[1:]); f.pose(po,tuple(pos),yaw); V.setexp(ex('grit')); void.cape(V,t,.55+.2*fl)
        st[w]=(po,pos,yaw)
    bpy.context.view_layer.update(); pa,pb=st['A'][1],st['B'][1]; mid=(pa+pb)/2
    # 카메라
    ax=math.atan2(AXD.y,AXD.x)
    for a,b,az,di,hh,tz,ln,ro,fo in CAMS:
        if a<=t<b or b>=TEND:
            u=eio((t-a)/(min(b,TEND)-a)); L=lambda q:q[0]+(q[1]-q[0])*u; c=mid+(pa-mid)*(-fo if fo<0 else 0)+(pb-mid)*(fo if fo>0 else 0); zb=pb.z*max(0,fo); c=Vector((c.x,c.y,0))
            punch=max([math.exp(-(t-T)/.10) for T,_,_ in HITS if t>=T] or [0]); sh=.25*punch; azr=ax+math.radians(L(az)); d=L(di)*(1-.10*punch)
            camset(c+Vector((d*math.cos(azr)+rj.uniform(-sh,sh),d*math.sin(azr),L(hh)+rj.uniform(-sh,sh)*.6)),c+Vector((0,0,L(tz)+zb*.8)),L(ln)*(1+.12*punch),roll=L(ro)); break
    bpy.context.view_layer.update(); cp=np.array(CO.location)
    # 기운
    Sg=.62*(1+.03*fl)
    for o,sp_ in VEIL: o.location=(pa.x,pa.y,pa.z)
    aw6.BL.location=(pa.x,pa.y,pa.z); aura(Sg,.8,.9,1.35,1.5,tt)
    ep1.orbset((0,0,-90),t,0,(0,0,-1),1,False); vc=np.array(V.chest.matrix_world@Vector((0,0,1.0))); s_=.21; PV.hide_render=False; PV.location=tuple(vc); PV.rotation_euler=Vector((.15,0,1)).normalized().to_track_quat('Z','Y').to_euler(); PV.scale=(s_,s_,s_*.7)
    for n_ in OTV: n_.outputs[0].default_value=-t*9*.055*1.6
    for n_ in OTA: n_.outputs[0].default_value=.9
    oblades(tt,vc,R0*s_,(.15,0,.98),4.0,.7,cp,1.6)
    # 맞는 자리의 빛
    if hit:
        T,i,j=hit; s=S[i]; cpt=np.array(FIG[s['who']].J[s['eff'][j]].matrix_world.translation); q=t-T; big=s['kind'] in('kick','skid','launch')
        disc(RINGV,cpt,max(.01,.2+(16 if big else 9)*eo(q/.12)-1.4),.2+(16 if big else 9)*eo(q/.12),(1-cl(q/.12))**.8,cp); disc(CORE,cpt,0,(1.5 if big else 1.0)*(1-q/.14),1.0,cp,24); aw6.EV=[(0,70+i*5+j,0),(0,90+i*5+j,0),(1,110+i*5+j,0)]; hv=bolts(int(q*30),1.2,cpt)
    else: disc(RINGV,(0,0,0),0,1,0,cp); disc(CORE,(0,0,0),0,1,0,cp); aw6.EV=[]; bolts(-99,1,np.zeros(3)); hv=0
    rocks(aw6.BURST+70+F*.25); ring(1,1,0); cracks(0); dust(1,1,0)
    k=1+.2*fl+hv; GLD.location=(pa.x,pa.y-2.5,2.5); GLD.data.energy=800*k; GLD.data.color=(1,.80,.36); ep1.PUR.location=(pb.x,pb.y-2.5,pb.z+5); ep1.PUR.data.energy=1400*k; SUN.data.energy=2.7
    for o,e in zip(RIMS,(500,400,200)): o.data.energy=e
print('길이',round(TEND,2),'초',NFR,'장','맞는 때',[round(h[0],2) for h in HITS])
if __name__=='__main__':
    m=AF[1]
    if m=='mid':
        sc.render.resolution_x,sc.render.resolution_y=540,960; C.samples=6
        for q in AF[2:]: frame(int(q)); sc.render.filepath=f'/home/claude/w/f_{int(q):04d}.jpg'; bpy.ops.render.render(write_still=True)
    elif m=='low':
        sc.render.resolution_x,sc.render.resolution_y=270,480; C.samples=3; os.makedirs(AF[2],exist_ok=True)
        for f in range(int(AF[3]),NFR,int(AF[4])): frame(f); sc.render.filepath=f'{AF[2]}/{f:05d}.jpg'; bpy.ops.render.render(write_still=True)
    elif m=='chunk':
        k,mm,d=int(AF[2]),int(AF[3]),AF[4]; os.makedirs(d,exist_ok=True); sc.render.resolution_x,sc.render.resolution_y=1080,1920
        for f in range(k,NFR,mm): frame(f); sc.render.filepath=f'{d}/{f:05d}.jpg'; bpy.ops.render.render(write_still=True); print('OK',f,flush=True)
