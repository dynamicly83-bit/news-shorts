"""움직임·그림 개선 시험: python3 reel.py frames 초 … | chunk k n 폴더 | dry"""
import sys,os; ARGS=sys.argv[:]; sys.argv=['film.py','x']; H_=os.path.dirname(os.path.abspath(__file__)); B=os.path.join(H_,'film.py'); __file__=B
exec(compile(open(B).read().split("if __name__=='__main__':")[0],B,'exec'))
import mocap; from mathutils import Matrix
M=lambda n,a,b,sm=1.0: mocap.Clip(os.path.join(H_,'..','motion',n+'.bvh'),a,b,sm)
# (이름, 길이, 동작, 시작)
SHOTS=[('macho',3.0),('happy',3.6),('laugh',3.4),('fight',4.1),('sad',3.0)]; TS=[]; q_=0
for n,d in SHOTS: TS.append((n,q_,d)); q_+=d
NF=round(q_*FPS)
CLP=dict(macho=M('91_33',2.2,6.5),happy=M('79_69',.9,5.2),laugh=M('79_70',.9,5.0),fight=M(*FIGHT) if 'FIGHT' in globals() else M('86_01',33.9,38.1),sad=M('91_13',2.2,6.2))
if os.path.exists(os.path.join(H_,'..','paint','pop_F.png')):
    import paint; [paint.apply(P[w_],w_,os.path.join(H_,'..','paint')) for w_ in('pop','tae')]
def wr(m): return Matrix([[round(x,6) for x in r] for r in m])
class Actor:
    """자료의 자세를 입히고, 발을 바닥에 맞추고, 디딘 발은 미끄러지지 않게 잡고, 넥타이·머리는 뒤늦게 따라오게"""
    def __init__(s,w_,clip,yaw,org,dur,spread=6):
        s.p=P[w_]; s.w=w_; s.c=clip; s.yaw=yaw; n=int(dur*FPS)+2; s.K=[]; k=s.p.root.scale[0]; Rz=Matrix.Rotation(math.radians(yaw),3,'Z'); raw=[]
        for i in range(n):
            po,xy=mocap.pose(clip,min(clip.len-.02,i/FPS),spread); s.p.pose(po,(0,0,0),0); bpy.context.view_layer.update(); f=[s.p.J[a+'F'].matrix_world.translation.copy() for a in 'RL']; f=[Vector((v.x,v.y,v.z/k*1)) if 0 else v/k for v in f]; q=clip.at(min(clip.len-.02,i/FPS)); lo=[min(q[a+'ToeBase'].z,q[a+'Foot'].z-.09/clip.k*.0)*clip.k for a in('Right','Left')]; raw.append((po,Vector((*xy,0)),f,lo))
        base=min(min(r[3]) for r in raw); dz=[]
        for po,xy,f,lo in raw: air=max(0,min(lo)-base-.06); dz.append(.40+air-min(v.z for v in f))
        g=np.exp(-np.arange(-3,4)**2/4.); g/=g.sum(); dz=np.convolve(np.pad(dz,3,'edge'),g,'valid')
        # 디딘 발 고정: 낮고 느린 발이 있으면 몸을 그만큼 되돌린다
        off=Vector((0,0,0)); offs=[]; prev=None
        for i,(po,xy,f,lo) in enumerate(raw):
            wpos=[xy+v for v in f]
            if prev:
                a=0 if lo[0]<lo[1] else 1; h=min(lo)-base
                if h<.22: d=wpos[a]-prev[a]; d.z=0; off=off-d*max(0,1-h/.22)*.92
            offs.append(off.copy()); prev=wpos
        O=np.array([[*(xy+o)] for (po,xy,f,lo),o in zip(raw,offs)]); O=np.stack([np.convolve(np.pad(O[:,j],3,'edge'),g,'valid') for j in range(3)],1)
        # 되튐: 가슴 움직임을 늦게 따라오는 넥타이와 머리
        tie=[0,0,0,0]; hr=[0,0,0,0]; pv=None
        for i,(po,xy,f,lo) in enumerate(raw):
            po=dict(po); po['z']+=dz[i]; loc=Rz@Vector(O[i])*k+Vector(org); ch=po['chest']; bo=po['body']; pos=np.array([O[i][0],O[i][1],po['z']]); lean=ch[0]+bo[0]; side=ch[1]+bo[1]
            if pv is None: v0=np.zeros(3); a=np.zeros(3)
            else: v1=(pos-pv)*FPS; a=(v1-v0)*FPS; v0=v1
            pv=pos
            for st_,kk,cc,gx in((tie,95,7.5,1.15),(hr,210,13,.34)):
                tx=(-lean if st_ is tie else 0)+a[1]*gx*.9+(-a[2]*gx*.55); ty=(-side if st_ is tie else 0)-a[0]*gx*.9
                for _ in range(4): st_[1]+=((tx-st_[0])*kk-st_[1]*cc)/FPS/4; st_[0]+=st_[1]/FPS/4; st_[3]+=((ty-st_[2])*kk-st_[3]*cc)/FPS/4; st_[2]+=st_[3]/FPS/4
            s.K.append((po,loc,(max(-70,min(4,tie[0])),max(-32,min(32,tie[2]))),(max(-9,min(9,hr[0])),max(-9,min(9,hr[2])))))
        s.hair=[o for o in s.p.head.children if o.name.startswith('hair')][0]
    def set(s,t,look=None,**fc):
        i=max(0,min(len(s.K)-1,int(round(t*FPS)))); po,loc,ti,hr=s.K[i]
        if look: po=dict(po); a=[(q+180)%360-180 for q in po['head']]; w,l=look; po['head']=tuple(x*(1-w)+y*w for x,y in zip(a,l))
        s.p.pose(po,W2(tuple(loc)),s.yaw+FR[1]); s.p.setface(**fc); s.loc=loc
        if hasattr(s.p,'tie'): s.p.tie.rotation_euler=(math.radians(ti[0]),math.radians(ti[1]),0)
        s.hair.rotation_euler=(math.radians(hr[0]*.8),math.radians(hr[1]*.8),0); s.hair.location=(0,0,0)
A=dict(macho=Actor('tae',CLP['macho'],-6,(0,5.5,0),3.0),happy=Actor('pop',CLP['happy'],0,(0,0,0),3.6),laugh=Actor('tae',CLP['laugh'],14,(-1.6,0,0),3.4),fight=Actor('pop',CLP['fight'],-8,(0,1,0),4.1),sad=Actor('pop',CLP['sad'],-4,(0,5,0),3.0))
def setup(f):
    T=f/FPS; n,t0,d=[x for x in TS if x[1]<=T+1e-6][-1]; t=T-t0; p=t/d; clearfx(); crack(0); PL.data.energy=0; SE.inputs[1].default_value=1.25; KEY.data.energy=2300; FR[:]=[(-3,-2),54]
    for o in TT: o.hide_render=True
    a=A[n]
    if n=='macho':
        show(['tae','girl','boy']); screen('출력 측정','2,400',bar=.92,size=300); a.set(t,(.35,(-4,0,0)),eye=blink(t+1,'fierce'),brow=-1,mouth='smirk'); y=a.loc[1]; tt=t
        for w_,x,yy,r in(('girl',-5.6,5.5,20),('boy',5.6,6.5,-24)): P[w_].pose(add(add(IDLE,breath(t,1,x)),{'head':(0,0,(18 if x<0 else -18)*(1-p*1.6))}),W2((x,yy,0)),r+FR[1]); P[w_].setface(eye='wide',brow=1,mouth='o1')
        cam((-3.4+1.2*p,y-15.0,3.6),(a.loc[0],y,4.5),30,(a.loc[0],y-.8,6.2),5,t=t,roll=-2)
    elif n=='happy':
        show(['pop','curl','ins']); screen('능력 반응','있음!','#78ff96',size=300); a.set(t,(.4,(-8,0,0)),eye='happy' if .9<t<2.4 else 'sparkle',brow=.7,mouth='big' if (t*5)%2<1.4 else 'o2'); P['curl'].pose(add(IDLE,breath(t)),W2((-6,3.4,0)),24+FR[1]); P['curl'].setface(eye='happy',brow=.5,mouth='o2'); P['ins'].pose(add(TAB,breath(t)),W2((7.6,3.4,0)),-26+FR[1]); P['ins'].setface(eye=blink(t),brow=.4,mouth='smile') if False else P['ins'].setface(eye=blink(t,'normal'),brow=.4,mouth='smile'); bits(W2((0,-1,3)),t,100); an=math.radians(20-34*eio(p)); cam((math.sin(an)*13.5,-math.cos(an)*14.5,3.4),(a.loc[0],a.loc[1],4.7),28,t=t)
    elif n=='laugh':
        show(['tae','pop']); screen('출력','0','#ff786e',size=420); a.set(t,None,eye='happy',brow=.4,mouth='big' if (t*7)%2<1.3 else 'o2'); P['pop'].tie.rotation_euler=(0,0,0); P['pop'].pose(add(add(IDLE,breath(t)),{'head':(14,0,4),'chest':(7,0,0)}),W2((4.6,.8,0)),-44+FR[1]); P['pop'].setface(eye='dot',brow=1,mouth='flat'); cam((2.0-1.4*eio(p),-13.0+.8*p,4.2),(.9,0,4.9),30,t=t,roll=2)
    elif n=='fight':
        show(['pop']); screen('출력','0','#ff786e',size=420); a.set(t,(.5,(0,0,0)),eye='fierce',brow=-1,mouth='clench' if (t*2.2)%1<.7 else 'o2'); g=.6+.3*math.sin(t*9); crack(g); cam((-4.5+5.5*eio(p),-12.4,3.6),(a.loc[0],a.loc[1],4.7),28,t=t,roll=3-5*p)
    elif n=='sad':
        show(['pop','tae','girl']); screen('출력','0','#ff786e',size=420); a.set(t,(.5,(16,0,0)),eye='dot' if t<.9 else 'normal',brow=1,mouth='flat'); y=a.loc[1]; P['tae'].pose(add(CROSS,breath(t)),W2((-5.0,8,0)),18+FR[1]); P['tae'].setface(eye='happy',brow=0,mouth='smirk'); P['girl'].pose(add(IDLE,breath(t)),W2((4.6,8,0)),-14+FR[1]); P['girl'].setface(eye='normal',brow=.8,mouth='flat'); cam((2.6-.8*p,y-15.5,3.8),(a.loc[0],y,4.5),31,(a.loc[0],y-.8,6.2),5,t=t)
    return n
if ARGS[1]=='dry':
    for f in range(0,NF,3): setup(f)
    print('DRY OK',NF)
elif ARGS[1]=='low':
    sc.render.resolution_x,sc.render.resolution_y=480,270; C.samples=3; os.makedirs(ARGS[3],exist_ok=True)
    for f in range(0,NF,int(ARGS[2])): setup(f); sc.render.filepath=f'{ARGS[3]}/{f:05d}.jpg'; bpy.ops.render.render(write_still=True)
elif ARGS[1]=='frames':
    for q in ARGS[2:]: setup(round(float(q)*FPS)); sc.render.filepath=f'/home/claude/w/q_{q}.jpg'; bpy.ops.render.render(write_still=True)
elif ARGS[1]=='chunk':
    k,m,d=int(ARGS[2]),int(ARGS[3]),ARGS[4]; os.makedirs(d,exist_ok=True)
    for f in range(k,NF,m): setup(f); sc.render.filepath=f'{d}/{f:05d}.jpg'; bpy.ops.render.render(write_still=True); print('OK',f,flush=True)
