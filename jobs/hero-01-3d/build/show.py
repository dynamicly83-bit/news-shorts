"""표정·의상·머리카락·움직임 2판 시연: python3 show.py frames 초… | low 간격 폴더 | chunk k n 폴더 | dry | chk"""
import sys,os; ARGS=sys.argv[:]; sys.argv=['film.py','x']; H_=os.path.dirname(os.path.abspath(__file__)); B=os.path.join(H_,'film.py'); __file__=B
src=open(B).read().split("if __name__=='__main__':")[0].replace("from people import *","from people2 import *").replace("P={w_:Person(w_,k) for w_,k in","P={w_:Person(w_.split('_')[0],k,'hero' if w_.endswith('hero') else 'uni') for w_,k in").replace("('pop',1),","('pop',1),('pop_hero',1),")
src=src.replace("P['pop'].crack","CRK"); src=src.replace("CM,CE=glowmat('#ff4a08',0)","CRK=P['pop_hero'].crack; CM,CE=glowmat('#ff4a08',0)"); exec(compile(src,B,'exec'))
import mocap, faces; from faces import ex, mixf
from mathutils import Matrix
PD=os.path.join(H_,'..','paint')
if True:
    import paint2; [paint2.apply(P[w_],w_,PD) for w_ in P]
M=lambda n,a,b,sm=1.0: mocap.Clip(os.path.join(H_,'..','motion',n+'.bvh'),a,b,sm)
SHOTS=[('turn',4.0),('face',9.6),('laugh',3.4),('happy',3.4),('sad',3.2),('walk',3.0),('punch',3.4)]; TS=[]; q_=0
for n,d in SHOTS: TS.append((n,q_,d)); q_+=d
NF=round(q_*FPS); DUR=dict(SHOTS)
class Spring:
    """뒤늦게 따라오는 끝: 머리카락, 넥타이, 붕대 끝, 옷자락"""
    def __init__(s,k,c): s.k,s.c=k,c; s.x=np.zeros(3); s.v=np.zeros(3)
    def step(s,t,n=6):
        for _ in range(n): s.v+=((t-s.x)*s.k-s.v*s.c)/FPS/n; s.x=s.x+s.v/FPS/n
        return s.x.copy()
def follow(p,seq):
    """seq=[(자세, 위치, 방향)] → 매 프레임 흔들림 값"""
    HP=[];CP=[];HR=[];CR=[]
    for po,loc,rz in seq:
        p1_pose(p,po,loc,rz); bpy.context.view_layer.update(); m=p.head.matrix_world; HP.append(np.array(m@Vector((0,0,1.4)))); HR.append(np.array(m.to_3x3().normalized())); m=p.chest.matrix_world; CP.append(np.array(m@Vector((0,-.6,1.2)))); CR.append(np.array(m.to_3x3().normalized()))
    HP,CP=np.array(HP),np.array(CP); ac=lambda A:np.concatenate([[np.zeros(3)]*1,A[2:]-2*A[1:-1]+A[:-2],[np.zeros(3)]])*FPS*FPS if len(A)>2 else np.zeros_like(A); vel=lambda A:np.gradient(A,axis=0)*FPS
    ah,vh,ac_,vc=ac(HP),vel(HP),ac(CP),vel(CP); h=Spring(230,11); ti=Spring(85,6.5); co_=Spring(120,8); out=[]; g=np.array([0,0,-1.])
    for i in range(len(seq)):
        lim=lambda v,m:v*min(1,m/(np.linalg.norm(v)+1e-9)); d=HR[i].T@(lim(-ah[i],60)*.0052-lim(vh[i],14)*.012+(g-HR[i]@np.array([0,0,-1.]))*.10); a=h.step(d); d=CR[i].T@(lim(-ac_[i],70)*.55-lim(vc[i],14)*1.2+g*60); ang=np.array([math.degrees(math.atan2(d[1],-d[2])),math.degrees(math.atan2(d[0],-d[2])),0]); b=ti.step(ang); d=CR[i].T@(lim(-ac_[i],60)*.0040-lim(vc[i],14)*.012); c=co_.step(d); lm=.09 if p.who=='tae' else .30; out.append((np.clip(a*(lm/.30),-lm,lm),np.clip(b,-75,40),np.clip(c,-.22,.22)))
    return out
import people as p1m; p1_pose=lambda p,po,loc,rz: p1m.Person.pose(p,po,loc,rz)
def dress(p,po,loc,rz,fw):
    a,b,c=fw; p1_pose(p,po,loc,rz); p.swing(a[0],a[1],a[2]*.6)
    if hasattr(p,'tie') and not getattr(p,'simple',True): p.tie.rotation_euler=(math.radians(min(3,b[0]) if 1 else 0),math.radians(-b[1]*.6),0)
    if hasattr(p,'tail'): p.tail.rotation_euler=(math.radians(max(-20,min(70,b[0]*1.2+8))),math.radians(b[1]),0)
    if getattr(p,'coat',None) is not None: p.drape(po,(float(c[0]),float(c[1])))
class Actor:
    def __init__(s,w_,clip,yaw,org,dur,spread=6,mod=None,warp=None):
        s.p=P[w_]; n=int(dur*FPS)+2; Rz=Matrix.Rotation(math.radians(yaw),3,'Z'); raw=[]; k=s.p.root.scale[0]; wf=warp or (lambda t:t); s.yaw=yaw
        for i in range(n):
            tc=min(clip.len-.02,max(0,wf(i/FPS))); po,xy=mocap.pose(clip,tc,spread); po=mod(i/FPS,po) if mod else po; p1_pose(s.p,po,(0,0,0),0); bpy.context.view_layer.update(); f=[s.p.J[a+'F'].matrix_world.translation/k for a in 'RL']; q=clip.at(tc); raw.append((po,Vector((*xy,0)),f,[q[a+'ToeBase'].z*clip.k for a in('Right','Left')]))
        base=min(min(r[3]) for r in raw); g=np.exp(-np.arange(-3,4)**2/4.); g/=g.sum(); dz=[.40+max(0,min(lo)-base-.06)-min(v.z for v in f) for po,xy,f,lo in raw]; dz=np.convolve(np.pad(dz,3,'edge'),g,'valid'); off=Vector((0,0,0)); O=[]; prev=None
        for po,xy,f,lo in raw:
            wp=[xy+v for v in f]
            if prev:
                a=0 if lo[0]<lo[1] else 1; h=min(lo)-base
                if h<.22: d=wp[a]-prev[a]; d.z=0; off=off-d*max(0,1-h/.22)*.92
            O.append(tuple(xy+off)); prev=wp
        O=np.array(O); O=np.stack([np.convolve(np.pad(O[:,j],3,'edge'),g,'valid') for j in range(3)],1); s.seq=[]
        for i,(po,xy,f,lo) in enumerate(raw): po=dict(po); po['z']+=dz[i]; s.seq.append((po,tuple(Rz@Vector(O[i])*k+Vector(org)),yaw))
        s.fw=follow(s.p,s.seq)
    def at(s,t): return max(0,min(len(s.seq)-1,int(round(t*FPS))))
    def loc(s,t): return s.seq[s.at(t)][1]
    def set(s,t,look=None):
        i=s.at(t); po,loc,rz=s.seq[i]
        if look: po=dict(po); a=[(q+180)%360-180 for q in po['head']]; w,l=look; po['head']=tuple(x*(1-w)+y*w for x,y in zip(a,l))
        dress(s.p,po,W2(loc),rz+FR[1],s.fw[i])
class Hand:
    """손으로 짠 자세 줄 + 흔들림"""
    def __init__(s,w_,fn,dur): s.p=P[w_]; s.seq=[fn(i/FPS) for i in range(int(dur*FPS)+2)]; s.fw=follow(s.p,s.seq)
    def set(s,t,look=None): i=max(0,min(len(s.seq)-1,int(round(t*FPS)))); po,loc,rz=s.seq[i]; dress(s.p,po,W2(loc),rz+FR[1],s.fw[i])
# ───────── 표정 흐름
FL=[('calm','보통'),('smile','미소'),('joy','기쁨'),('sparkle','설렘'),('worry','걱정'),('sad','슬픔'),('shock','놀람'),('blank','멍함'),('angry','분노'),('grit','이 악물기'),('shout','외침'),('smirk','자신만만')]; FD_=.8
HEADP={'calm':(0,0,0),'smile':(-3,3,6),'joy':(-12,-4,0),'sparkle':(-8,5,-8),'worry':(6,-5,10),'sad':(20,0,-6),'shock':(-10,0,0),'blank':(2,0,0),'angry':(8,0,-6),'grit':(12,4,8),'shout':(-9,0,0),'smirk':(-8,-7,14)}
def facefn(t):
    i=min(len(FL)-1,int(t/FD_)); u=(t-i*FD_)/FD_; a=FL[max(0,i-1)][0]; b=FL[i][0]; k=eo(u/.24) if i else 1; hk=pop(u/.42) if i else 1; hd=tuple(x*(1-hk)+y*hk for x,y in zip(HEADP[a],HEADP[b])); sh={'joy':-6,'shock':-9,'shout':-7,'sad':7,'angry':5,'grit':7}; s0,s1=sh.get(a,0),sh.get(b,0); c=s0*(1-hk)+s1*hk
    po=add(add(IDLE,breath(t,.8)),{'head':hd,'chest':(c*.6,0,hd[2]*.3),'RA':(-c*.7,abs(c)*.6,0),'LA':(-c*.7,-abs(c)*.6,0),'z':-.05*math.sin(min(1,u*3)*math.pi)}); return a,b,k,u,po
def facep(t):
    a,b,k,u,po=facefn(t); d=mixf(ex(a),ex(b),k); dip=math.sin(min(1,u/.18)*math.pi) if b not in('joy',) and a!='joy' else 0   # 표정이 바뀔 때 눈을 한 번 깜빡
    if t>.3: d['o']*=1-.92*dip
    if b in('joy','shout') and u>.3: d['m']*=.86+.14*math.sin(t*26)
    if b=='worry': d['gx']=.8*math.sin(t*5)
    if b=='angry': d['gx']=.0
    return d
A={}
A['turn']=Hand('pop_hero',lambda t:(add(add(IDLE,breath(t)),{'RL':(0,4,0),'LL':(0,-4,0),'RA':(0,5,0),'LA':(0,-5,0)}),(0,0,0),-20+392*eio(t/3.6)),4.0)
A['face']=Hand('pop',lambda t:(facefn(t)[4],(0,0,0),0),9.6)
A['laugh']=Actor('tae',M('79_70',.9,5.0),14,(-1.6,0,0),3.4); A['happy']=Actor('pop',M('79_69',.9,5.0),0,(0,0,0),3.4); A['sad']=Actor('pop',M('91_13',2.2,6.2),-4,(0,5,0),3.2); A['walk']=Actor('tae',M('91_33',2.2,6.5),-6,(0,5.5,0),3.0)
# 주먹: 준비를 키우고, 때리는 순간은 빠르게, 맞는 순간 멈춘다
HT=1.55; WU={'body':(0,0,30),'chest':(-6,0,34),'head':(2,0,-58),'RA':(70,20,0),'RE':(-100,0,0),'LA':(-72,-6,0),'LE':(-60,0,-20),'RL':(26,8,0),'RK':(30,0,0),'LL':(-46,-8,0),'LK':(54,0,0),'z':-.52}
IM={'body':(14,0,-30),'chest':(16,0,-34),'head':(-14,0,58),'RA':(-104,-4,0),'RE':(0,0,0),'LA':(48,-20,0),'LE':(-86,0,0),'RL':(40,6,0),'RK':(22,0,0),'LL':(-62,-6,0),'LK':(52,0,0),'z':-.66}; GU={'body':(0,0,16),'chest':(6,0,10),'head':(0,0,-24),'RA':(-34,6,0),'RE':(-104,0,16),'LA':(-52,-4,0),'LE':(-92,0,-16),'RL':(16,8,0),'RK':(26,0,0),'LL':(-26,-6,0),'LK':(34,0,0),'z':-.24}
def ez(x): x=min(1,max(0,x)); return x**3
def ground(p,po):   # 가장 낮은 발을 바닥에
    p1_pose(p,po,(0,0,0),0); bpy.context.view_layer.update(); z=min(p.J[a+'F'].matrix_world.translation.z for a in 'RL')/p.root.scale[0]; po=dict(po); po['z']=po.get('z',0)+.40-z; return po
def punchfn(t):
    po=keys(t,[(0,GU,1,eo),(.45,WU,.62,eio),(HT-.13,IM,.13,ez),(HT+.42,add(GU,{'chest':(6,0,0)}),.75,eio)]); po=add(po,breath(t,.6))
    if HT<t<HT+.30: j=math.exp(-(t-HT)*14); po=add(po,{'chest':(1.8*j*math.sin(t*95),0,2*j*math.sin(t*83)),'RA':(2*j*math.sin(t*90),0,0)})
    y=0-.35*eio((t-.45)/.6)*-1; y=.35*eio((t-.45)/.6)-2.2*ez((t-HT+.13)/.13)-.25*eo((t-HT)/.3); f=dict(po); f['RF']=(-(f['body'][0]+f['RL'][0]+f['RK'][0]),0,0); f['LF']=(-(f['body'][0]+f['LL'][0]+f['LK'][0]),0,0); return ground(P['pop_hero'],f),(0,y,0),0
A['punch']=Hand('pop_hero',punchfn,3.4)
def extra(w_,po,loc,rz,d): dress(P[w_],po,W2(loc),rz+FR[1],(np.zeros(3),)*3); P[w_].setexp(d)
def setup(f):
    T=f/FPS; n,t0,d=[x for x in TS if x[1]<=T+1e-6][-1]; t=T-t0; p=t/d; clearfx(); crack(0); PL.data.energy=0; SE.inputs[1].default_value=1.25; KEY.data.energy=2300; FR[:]=[(-3,-2),54]; a=A[n]
    for o in TT: o.hide_render=True
    bl=1-.95*max(0,1-abs(((t+.7)%2.6)-.08)/.08)
    if n=='turn': show(['pop_hero']); screen('팝콘 히어로'); a.set(t); q=ex('calm' if t<2.6 else 'angry'); q=mixf(ex('calm'),ex('angry'),eio((t-2.9)/.3)); q['o']*=bl; P['pop_hero'].setexp(q); crack(.55+.25*math.sin(t*7)); cam((-1.0+2*p,-17.5+5.5*eio((t-2.8)/1.0),4.6),(0,0,4.4+.9*eio((t-2.8)/1.0)),36,t=t)
    elif n=='face': show(['pop']); screen('출력','0','#ff786e',size=420); a.set(t); P['pop'].setexp(facep(t)); cam((.9*math.sin(t*.6),-9.0,6.4),(0,0,6.35),46,(0,-.9,6.5),5,t=t)
    elif n=='laugh':
        show(['tae','pop']); screen('출력','0','#ff786e',size=420); a.set(t); q=ex('joy'); q['m']*=.75+.3*math.sin(t*24); P['tae'].setexp(q); q=ex('blank'); q['gx']=-.9; q['o']*=bl; extra('pop',add(add(IDLE,breath(t)),{'head':(12,0,4),'chest':(7,0,0)}),(4.6,.8,0),-44,q); cam((2.0-1.4*eio(p),-13.0+.8*p,4.4),(.9,0,5.0),30,t=t,roll=2)
    elif n=='happy':
        show(['pop','curl','ins']); screen('능력 반응','있음!','#78ff96',size=300); a.set(t,(.4,(-8,0,0))); q=mixf(ex('sparkle'),ex('joy'),eio((t-.7)/.25)*(1-eio((t-2.5)/.25))); q['m']=.6+.3*math.sin(t*20); P['pop'].setexp(q); extra('curl',add(add(IDLE,breath(t)),{'RA':(-50,0,0),'LA':(-50,0,0),'RE':(-95,0,30),'LE':(-95,0,-30)}),(-6,3.4,0),24,ex('joy')); extra('ins',add(TAB,breath(t)),(7.6,3.4,0),-26,ex('smile',o=bl)); bits(W2((0,-1,3)),t,100); an=math.radians(18-30*eio(p)); l=a.loc(t); cam((math.sin(an)*13.5,-math.cos(an)*13.5,3.8),(l[0],l[1],4.9),29,t=t)
    elif n=='sad':
        show(['pop','tae','girl']); screen('출력','0','#ff786e',size=420); a.set(t,(.5,(18,0,0))); q=mixf(ex('blank',sw=0),ex('sad'),eio((t-.7)/.4)); q['o']*=bl; P['pop'].setexp(q); y=a.loc(t)[1]; extra('tae',add(CROSS,breath(t)),(-5.0,8,0),18,ex('smirk')); extra('girl',add(IDLE,breath(t)),(4.6,8,0),-14,ex('worry',o=bl)); l=a.loc(t); cam((2.4-.8*p,y-12.5+2.5*p,4.4),(l[0],y,5.2),32,(l[0],y-.8,6.4),5,t=t)
    elif n=='walk':
        show(['tae','girl','boy']); screen('출력 측정','2,400',bar=.92,size=300); a.set(t,(.35,(-4,0,0))); q=ex('smirk'); q['o']*=bl; q['gx']=.5*math.sin(t*1.8); P['tae'].setexp(q); l=a.loc(t); y=l[1]
        for w_,x,yy,r in(('girl',-5.6,5.5,20),('boy',5.6,6.5,-24)): extra(w_,add(add(IDLE,breath(t,1,x)),{'head':(0,0,(18 if x<0 else -18)*(1-p*1.6))}),(x,yy,0),r,ex('shock',gx=(.8 if x<0 else -.8)*(1-p)))
        cam((-3.4+1.2*p,y-14.5,3.6),(l[0],y,4.6),30,t=t,roll=-2)
    elif n=='punch':
        show(['pop_hero']); screen('출력','0','#ff786e',size=420); a.set(t); k=t-HT; q=mixf(ex('angry'),ex('grit'),eio((t-.5)/.3)); q=mixf(q,ex('shout'),eo((k+.16)/.12)); q=mixf(q,ex('angry'),eio((k-.55)/.3)); P['pop_hero'].setexp(q); crack(.25+.75*eio((t-.5)/.8) if k<0 else max(.1,1-k*.7)); bpy.context.view_layer.update(); c=P['pop_hero'].J['RH'].matrix_world.translation.copy(); l=a.seq[max(0,min(len(a.seq)-1,int(round(t*FPS))))][1]
        if t>.6 and k<0: embers(c+Vector((0,0,-.6)),t,22)
        if k>=0:
            fw_=Vector(W2((0,-1,0)))-Vector(W2((0,0,0))); c2=c+fw_*.9
            for j,(dl,R) in enumerate(((0,2.6),(.05,4.4),(.12,6.4))):
                u=(k-dl)/.42
                if 0<u<1:
                    r_=R*(1-(1-u)**3); bpy.ops.mesh.primitive_torus_add(major_radius=r_,minor_radius=max(.003,.034*(1-u)**1.5),major_segments=72,minor_segments=8,location=c2+fw_*(j*.8+k*2),rotation=fw_.to_track_quat('Z','Y').to_euler()); o=bpy.context.object; o.data.materials.append(GY); FXO.append(o)
            r_=random.Random(8)
            for i in range(70):
                v_=fw_*r_.uniform(4,15)+Vector((r_.gauss(0,3.4),r_.gauss(0,3.4),r_.gauss(1.2,3.2))); q_=c2+v_*(1-math.exp(-k*3.2))/3.2+Vector((0,0,-2.5*k*k)); sz=.045*r_.uniform(.4,1.7)*max(0,1-k/1.1)
                if sz>.004: bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=1,radius=sz,location=q_,rotation=v_.to_track_quat('Z','Y').to_euler()); o=bpy.context.object; o.scale=(1,1,1+5*max(0,1-k*3)); o.data.materials.append(CMi if i%3 else CM); FXO.append(o)
        zz=eo((k+.05)/.12); cam(lerp((-5.2+1.2*eio(t/1.4),-10.5,4.2),(-5.6,-11.8,3.4),zz),lerp((.1,.2,5.2),(-.5,-2.2,4.9),zz),lerp((31,),(25,),zz)[0],t=t,roll=2-6*zz,sh=.42*max(0,1-k/.35) if k>0 else 0)
    return n
if ARGS[1]=='dry':
    for f in range(0,NF,3): setup(f)
    print('DRY OK',NF)
elif ARGS[1]=='low':
    sc.render.resolution_x,sc.render.resolution_y=480,270; C.samples=3; os.makedirs(ARGS[3],exist_ok=True); a0,a1=(float(ARGS[4])*FPS,float(ARGS[5])*FPS) if len(ARGS)>5 else (0,NF)
    for f in range(int(a0),int(a1),int(ARGS[2])): setup(f); sc.render.filepath=f'{ARGS[3]}/{f:05d}.jpg'; bpy.ops.render.render(write_still=True)
elif ARGS[1]=='frames':
    for q in ARGS[2:]: setup(round(float(q)*FPS)); sc.render.filepath=f'/home/claude/w/z_{float(q):05.2f}.jpg'; bpy.ops.render.render(write_still=True)
elif ARGS[1]=='chunk':
    k,m,d=int(ARGS[2]),int(ARGS[3]),ARGS[4]; os.makedirs(d,exist_ok=True)
    for f in range(k,NF,m): setup(f); sc.render.filepath=f'{d}/{f:05d}.jpg'; bpy.ops.render.render(write_still=True); print('OK',f,flush=True)
