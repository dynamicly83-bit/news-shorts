"""빛·번개·기운: 3D 카메라 자리에 맞춰 화면 위에 입힌다"""
import numpy as np,cv2,math,random
W,H=1920,1080; w,h=960,540; FPS=30
T0=dict(jump=0,hit=3.4,white=9.0,charge=9.35,boom=12.8,power=14.5,eye=15.9,burst=17.4,land=19.0); END=23.6; POP=17.82; TD=19.62
cl=lambda x:min(1,max(0,x)); eio=lambda x:cl(x)**2*(3-2*cl(x)); eo=lambda x:1-(1-cl(x))**3
_r=np.random.RandomState(4)
def _noise(n,sx,sy,o=5):
    """이음매 없이 반복되는 잡음"""
    fx=np.fft.fftfreq(n)*n/sx; fy=np.fft.fftfreq(n)[:,None]*n/sy; q=np.sqrt(fx*fx+fy*fy); a=np.fft.ifft2(np.fft.fft2(_r.randn(n,n))*np.where(q>0,1/(1+q**2.1),0)).real; return np.clip(a/a.std()*.19+.5,0,1).astype(np.float32)
NS=_noise(1024,14,4); NF=_noise(1024,6,6); NP=_noise(1024,5,5,6)
YY,XX=np.mgrid[0:h,0:w].astype(np.float32)
def samp(n,x,y): return cv2.remap(n,(x%1024).astype(np.float32),(y%1024).astype(np.float32),cv2.INTER_LINEAR,borderMode=cv2.BORDER_WRAP)
GOLD=((1,.97,.72),(1,.80,.25),(1,.59,.17)); CYAN=((.93,1,1),(.42,.86,1),(.16,.42,1)); PURP=((1,.92,1),(.80,.46,1),(.42,.10,1)); 
class Frame:
    def __init__(s,f,M,K,X,mask):
        s.f=f; s.t=f/FPS; s.M=M; s.k=K/36*W; s.X=X; s.m=mask; s.back=np.zeros((h,w,4),np.float32); s.front=np.zeros((h,w,4),np.float32); s.add=np.zeros((h,w,3),np.float32); s.B={}; s.lit=None
    def pj(s,p):
        q=s.M[:3,:3]@np.array(p)+s.M[:3,3]; z=max(.05,-q[2]); return np.array([W/2+s.k*q[0]/z,H/2-s.k*q[1]/z]),s.k/z
    def over(s,a,col,front=False):
        """a: 0~1 세기, col: (안쪽, 가운데, 바깥) 색"""
        L=s.front if front else s.back; a=np.clip(a,0,1.6)[...,None]; c0,c1,c2=[np.float32(c) for c in col]; rgb=np.where(a<.45,c2+(c1-c2)*(a/.45),c1+(c0-c1)*np.clip((a-.45)/.55,0,1)); al=np.clip(np.clip(a[...,None] if a.ndim==2 else a,0,1)**1.18*1.08,0,1); L[...,:3]=L[...,:3]*(1-al)+rgb*al; L[...,3:]=L[...,3:]*(1-al)+al
    def glow(s,c,R,I,col,rays=0,front=False,seed=0,spin=.3,pw=2.0):
        x,y=c[0]/2,c[1]/2; R=max(2,R/2); dx,dy=XX-x,YY-y; d=np.sqrt(dx*dx+dy*dy)/R; g=np.exp(-d*d*1.1)*.75+.42/(1+(d*1.7)**(pw+.8))*np.clip(1.6-d*.42,0,1)
        if rays:
            an=np.arctan2(dy,dx)/(2*math.pi)+.5; a2=np.arctan2(dy,dx); o1=seed*131+s.t*34*spin; n=samp(NF,3000+o1+330*np.cos(a2),3000+330*np.sin(a2)); n2=samp(NF,5000+470*np.cos(a2+s.t*.3*spin),4000-o1+470*np.sin(a2+s.t*.3*spin)); g+=rays*np.clip((n+n2-1.02)*3.2,0,1)*np.exp(-d*.62)*np.clip(d*1.4,0,1)
        s.over(g*I,col,front)
    # 번개
    def path(s,a,b,rd,dis=.16):
        P=[np.array(a,float),np.array(b,float)]; D=np.linalg.norm(P[1]-P[0])*dis
        for _ in range(6):
            Q=[P[0]]
            for p,q in zip(P,P[1:]): n=np.array([-(q-p)[1],(q-p)[0]]); n=n/(np.linalg.norm(n)+1e-6); Q+=[(p+q)/2+n*rd.gauss(0,1)*D,q]
            P=Q; D*=.54
        return P
    def bolt(s,a,b,col='C',wd=5,I=1,seed=0,br=3,front=True,dis=.16,rate=15,duty=.8,via=None):
        rd=random.Random(seed*991+int(s.t*rate+seed*.37)); 
        if rd.random()>duty: return
        I*=rd.uniform(.65,1.15); P=[]
        pts=[a]+(via or [])+[b]
        for p,q in zip(pts,pts[1:]): P+=s.path(p,q,rd,dis)
        s.B.setdefault((col,front),[]).append((P,wd,I))
        L=np.linalg.norm(np.array(b)-np.array(a))
        for _ in range(br):
            i=rd.randrange(len(P)//6,max(len(P)//6+1,len(P)*5//6)); d=P[min(len(P)-1,i+6)]-P[max(0,i-6)]; an=math.atan2(d[1],d[0])+rd.choice((-1,1))*rd.uniform(.35,1.0); l=L*rd.uniform(.16,.42); s.B[(col,front)].append((s.path(P[i],P[i]+np.array([math.cos(an),math.sin(an)])*l,rd,.2),wd*.55,I*.75))
    def flush(s):
        for (c,fr),L in s.B.items():
            core=np.zeros((H,W),np.uint8); wide=np.zeros((h,w),np.uint8)
            for P,wd,I in L:
                n=len(P); A=np.array(P)
                for j in range(0,n-1,4):
                    u=j/n; ww=max(1,int(round(wd*(1-.65*u)))); q=np.int32(A[j:j+5]*8); v=int(min(255,255*I)); cv2.polylines(core,[q],False,v,ww,cv2.LINE_AA,3); cv2.polylines(wide,[np.int32(A[j:j+5]*4)],False,v,max(1,ww),cv2.LINE_AA,3)
            col={'C':CYAN,'G':GOLD,'P':PURP}[c]; g=wide.astype(np.float32)/255; a=np.clip(cv2.GaussianBlur(g,(0,0),2.2)*1.3+cv2.GaussianBlur(g,(0,0),8)*1.5+cv2.GaussianBlur(cv2.resize(g,(240,135),interpolation=cv2.INTER_AREA),(0,0),7).repeat(4,0).repeat(4,1)*1.5,0,.62); s.over(a*.7,col,fr); gb=np.clip(cv2.GaussianBlur(g,(0,0),1.6)*1.6+cv2.GaussianBlur(g,(0,0),5)*1.5,0,.88)*(1 if fr else 1-s.m); s.bl=getattr(s,'bl',[]); s.bl.append((gb,{'C':(.10,.50,1),'G':(1,.50,.02),'P':(.52,.10,1)}[c])); core=core if fr else (core*(1-cv2.resize(s.m,(W,H)))).astype(np.uint8); s.lit=core if s.lit is None else np.maximum(s.lit,core)
    # 몸을 감싸 타오르는 기운
    def aura(s,I=1,up=1,org=None,rad=9e9,col=GOLD,fr=.16,spread=1):
        m=s.m; t=s.t; q=cv2.resize(m,(240,135),interpolation=cv2.INTER_AREA); hgt=max(20,float((m.max(1)>.3).sum())); A=cv2.GaussianBlur(m,(0,0),hgt*.022*spread+3)*1.15; F=np.clip(A,0,1); N=20; st=hgt*.034*up
        n1=samp(NS,XX*1.3+t*40,YY*1.1+t*760)-.5; n2=samp(NF,XX*.9-t*70,YY*.9+t*520)-.5; bl=cv2.GaussianBlur(m,(0,0),hgt*.016+2)
        for i in range(1,N):
            k=i/N; off=st*i; wob=(n1*70+n2*90)*k*(hgt/420)*1.0; mx=XX+wob; my=YY+off*(1+n2*1.5); v=cv2.remap(bl,mx.astype(np.float32),my.astype(np.float32),cv2.INTER_LINEAR)*(1-k)**1.05; F=np.maximum(F,v)
        F=F*(.62+.85*samp(NS,XX*1.7,YY*.7+t*900)); F=np.clip((F-.10)*1.25,0,1.25)
        if org is not None: d=np.hypot(XX-org[0]/2,YY-org[1]/2); F=F*np.clip((rad/2-d)/60,0,1)
        s.over(F*I*.92,col); s.over(F*fr*I,col,True)
        rim=np.clip(cv2.GaussianBlur(1-m,(0,0),5)*m*1.7,0,1)*I*.55
        if org is not None: rim=rim*np.clip((rad/2-d)/60,0,1)
        s.add+=rim[...,None]*np.float32((1,.78,.30))
    def capsule(s,P,r,I,col,front=True):
        """팔을 감싸는 빛"""
        a=np.zeros((h,w),np.uint8); cv2.polylines(a,[np.int32(np.array(P)*4)],False,255,max(1,int(r)),cv2.LINE_AA,3); g=a.astype(np.float32)/255; g=cv2.GaussianBlur(g,(0,0),r*.28+1)*.55+cv2.GaussianBlur(g,(0,0),r*.8+1)*.8; g*=.7+.7*samp(NF,XX*2+s.t*300,YY*2-s.t*420); s.over(g*I,col,front)
    def stream(s,c,n,R,I,seed=1,sp=1.0):
        """둘레에서 팔로 빨려 드는 빛줄기"""
        a=np.zeros((h,w),np.uint8); rd=random.Random(seed)
        for i in range(n):
            an=rd.uniform(0,6.28); r0=R*rd.uniform(.55,1.25); v=rd.uniform(.8,1.5)*sp; ph=(s.t*v+rd.random())%1; tw=rd.choice((-1,1))*rd.uniform(.5,1.3); P=[]
            for j in range(12):
                u=min(1,max(0,ph-.42*(1-ph*.35)*j/11)); r=r0*(1-u**1.7); b=an+tw*u*u; P.append((c[0]+math.cos(b)*r,c[1]+math.sin(b)*r*.82))
            for j in range(11): cv2.line(a,tuple(int(q*4) for q in P[j]),tuple(int(q*4) for q in P[j+1]),int(255*math.sin((1-j/11)*math.pi)**.8*math.sin(min(1,ph*1.15)*math.pi)**.5),2,cv2.LINE_AA,3)
        g=a.astype(np.float32)/255; s.over((g*.30+cv2.GaussianBlur(g,(0,0),1.6)*1.0+cv2.GaussianBlur(g,(0,0),5)*1.3+cv2.GaussianBlur(g,(0,0),11)*1.4)*I,GOLD,True)
    def wave(s,c,r,th,I,col,front=True,sq=1.0):
        """부드러운 빛의 물결 (안쪽은 빛으로 차 있다)"""
        d=np.hypot(XX-c[0]/2,(YY-c[1]/2)/sq); a2=np.arctan2(YY-c[1]/2,XX-c[0]/2); r2=r/2*(1+.22*(samp(NF,3000+75*np.cos(a2)+s.t*50,3000+75*np.sin(a2))-.5)); e=np.exp(-((d-r2)/(th/2))**2)+.16*np.clip(d/r2,0,1)**3*(d<r2); s.over(e*I,col,front)
    def ringfloor(s,R,I,col,z=.1,th=10):
        P=[s.pj((R*math.cos(a),R*math.sin(a),z)) for a in np.linspace(0,2*math.pi,90)]; a=np.zeros((h,w),np.uint8)
        for (p,k0),(q,k1) in zip(P,P[1:]):
            if k0<900 and max(abs(p).max(),abs(q).max())<20000: cv2.line(a,tuple(int(v*4) for v in p),tuple(int(v*4) for v in q),255,int(np.clip(k0*.0035*th,1,40)),cv2.LINE_AA,3)
        g=a.astype(np.float32)/255; s.over((cv2.GaussianBlur(g,(0,0),3)*.9+cv2.GaussianBlur(g,(0,0),14)*1.5)*I,col)
    def compose(s,im):
        """im: BGR 0~255 (1920x1080)"""
        s.flush(); x=im[...,::-1].astype(np.float32)/255; up=lambda a:cv2.resize(a,(W,H),interpolation=cv2.INTER_LINEAR); m=cv2.resize(s.m,(W,H),interpolation=cv2.INTER_LINEAR)[...,None]
        b=up(s.back); a=b[...,3:]; hero=x; bg=x*(1-a**2.4*.93)+b[...,:3]*a*(1-np.minimum(x,1)*(1-a)*.80); bg+=up(cv2.GaussianBlur(s.back[...,:3]*s.back[...,3:],(0,0),26))*.42; x=bg*(1-m)+(hero+up(s.add)+up(cv2.GaussianBlur(s.back[...,:3]*s.back[...,3:],(0,0),30))*.22)*m
        f=up(s.front); a=f[...,3:]; x=x*(1-a**2.0*.88)+f[...,:3]*a*(1-np.minimum(x,1)*(1-a)*.80); x+=up(cv2.GaussianBlur(s.front[...,:3]*s.front[...,3:],(0,0),24))*.40
        for g,c in getattr(s,'bl',[]): g=up(g)[...,None]; x=x*(1-g*.72)+np.float32(c)*g*.80
        if s.lit is not None: c=s.lit.astype(np.float32)[...,None]/255; x=x*(1-c)+c*np.float32((1.05,1.05,1.05))
        x=np.where(x>.85,.85+.17*np.tanh((x-.85)/.17),x); return np.clip(x,0,1.02)[...,::-1]*250
ON=lambda c,a,r:c+np.array([math.cos(a),math.sin(a)])*r
def body(s,rd,out=1.0):
    """몸 둘레의 점 하나"""
    P=[s.pj(s.X[i]) for i in(0,1,2,4,5,6,7,8,9,10,0,1)]; p,k=P[rd.randrange(len(P))]; return p+np.array([rd.gauss(0,1),rd.gauss(0,1)])*k*.75*out,k
def crackle(s,n,col='C',seed=0,I=1,wd=4,size=1.0,duty=.62,front=.65):
    """몸 둘레에서 파지직"""
    for i in range(n):
        rd=random.Random(seed*7919+i*131+int(s.t*7.5+i*.31)); a,k=body(s,rd,1.0); b,_=body(s,rd,1.25)
        if np.linalg.norm(a-b)<k*1.0: b=a+np.array([rd.choice((-1,1))*rd.uniform(1.2,2.6),rd.uniform(-2.4,1.2)])*k*size
        mid=(a+b)/2+np.array([rd.gauss(0,1),rd.gauss(0,1)])*k*.9; s.bolt(a,b,col,wd,I,seed*31+i,br=2,front=rd.random()<front,dis=.13,rate=15,duty=duty,via=[mid])
def sphere(s,t,n,col,spread,seed,front=False,ctr=None,I=1,wd=4,duty=.7,out=0):
    """구체 겉을 기어 다니는 번개. ctr=시작하는 방향"""
    C=np.array(s.X[11]); cam=-s.M[:3,:3].T@s.M[:3,3]
    for i in range(n):
        rd=random.Random(seed*577+i*97+int(t*6+i*.41)); d=np.array(ctr if ctr is not None else [rd.gauss(0,1) for _ in range(3)],float)
        if ctr is None: d=d/np.linalg.norm(d)+(cam-C)/np.linalg.norm(cam-C)*.9
        d/=np.linalg.norm(d); ax=np.cross(d,[rd.gauss(0,1) for _ in range(3)]); ax/=np.linalg.norm(ax); P=[]
        for j in range(6): a=spread*j/5*rd.uniform(.85,1.15); q=d*math.cos(a)+np.cross(ax,d)*math.sin(a); P.append(s.pj(C+q*(12.05+out*j/5))[0])
        s.bolt(P[0],P[-1],col,wd,I,seed*13+i,br=2,front=front,dis=.10,duty=duty,via=P[1:-1])
def draw(s):
    t=s.t; F,kf=s.pj(s.X[0]); E,ke=s.pj(s.X[1]); S,_=s.pj(s.X[2]); C,kc=s.pj(s.X[11]); hd,kh=s.pj(s.X[3]); ch,kch=s.pj(s.X[4]); fl=.85+.15*math.sin(t*47)+.10*math.sin(t*83)
    if t<T0['hit']:
        sphere(s,t,5,'P',.75,1,duty=.55,wd=4); s.glow(C,kc*17,.30,PURP)
        if t>1.55: u=t-1.55; s.capsule([F,E],kf*1.0,.55,GOLD,False); crackle_arm(s,2,'G',.8); q=ON(F,math.pi/2,kf*2.2*cl(u*3)); s.capsule([F,q],kf*.8,.35*cl(u*4),GOLD,False)
    elif t<T0['white']:
        u=t-T0['hit']; D=np.array(s.X[0])-np.array(s.X[11]); D/=np.linalg.norm(D); g=eio(u/4.8); vis=u>2.6
        s.glow(F,min(620,kf*(1.8+1.7*g+6*math.exp(-u*5))),(.72+.2*g)*fl,GOLD,rays=.75,front=False,seed=2); 
        if vis: s.glow(F,min(230,kf*(.7+.4*g)),.5*fl,GOLD,front=True)
        sphere(s,t,int(5+2*g),'P',1.15,3,ctr=D,duty=.75,wd=5); sphere(s,t,int(2+3*g),'G',.95,5,ctr=D,duty=.7,wd=5)
        for i in range(int(3+2*g)): rd=random.Random(i*37+int(t*7+i*.3)); a=rd.uniform(0,6.28); s.bolt(F,ON(F,a,kf*rd.uniform(2.5,6.5)),'G' if i%2 else 'P',4,.95,40+i,br=2,front=vis and i%3==0,duty=.6)
        s.capsule([F,E,S],min(150,kf*(.7+.2*g)),(.22+.30*g)*fl,GOLD,vis); crackle_arm(s,2+int(3*g),'G',1.0,front=vis)
        if u<.7: s.wave(F,60+1500*eo(u/.7),190,.95*(1-u/.7)**1.3,PURP,False); s.wave(F,30+1100*eo(max(0,u-.05)/.6),120,.9*(1-u/.7)**1.3,GOLD,False)
        for a_,b_ in((5.0,.8),(6.3,.8),(7.6,.8)):
            q=(t-a_)/b_
            if 0<q<1: s.wave(F,40+900*eo(q),150,.45*(1-q)**1.4,GOLD,False)
    elif t<T0['charge']: pass
    elif t<T0['boom']:
        u=t-T0['charge']; g=eio(u/2.7); hold=eio((u-2.95)/.3); A=F*.5+E*.5; pul=.82+.18*math.sin(t*(20+22*g))
        s.stream(A,int(26+64*g),1050-250*g,(.55+.5*g)*(1-hold),3,.9+.7*g); s.glow(A,(170+400*g)*(1-.5*hold),(.35+.55*g)*pul,GOLD,rays=.5+.6*g,front=False,seed=4,spin=1.2); s.capsule([F,E],min(150,kf*(.55+.45*g)),(.24+.46*g+.2*hold)*pul,GOLD,True); s.glow(F,70+130*g-50*hold,(.22+.55*g+.25*hold)*pul,GOLD,front=True)
        for i in range(int(2+6*g*(1-hold))): rd=random.Random(i*53+int(t*8+i*.3)); a=rd.uniform(0,6.28); s.bolt(ON(A,a,rd.uniform(330,900)),A+np.array([rd.gauss(0,1),rd.gauss(0,1)])*min(60,kf*.4),'G' if i%3 else 'C',5,1,60+i,br=3,front=i%2==0,duty=.72)
        crackle_arm(s,2+int(2*g),'C',.9)
    elif t<T0['burst']:
        u=t-T0['boom']; b=math.exp(-u*3.2); bc=(hd+ch)/2
        if t<T0['eye']:
            s.glow(ch,430+500*b,.62+.38*b,GOLD,rays=1.1,front=False,seed=6,spin=1.0); s.aura(1.0,1.25+.9*b,F,120+2600*eo(u/.42),fr=.13+.25*b,spread=1.2+1.2*b)
            if u<1.1:
                s.wave(F,60+2500*eo(u/.6),230,1.1*(1-cl(u/.6))**1.2,GOLD,True); s.wave(F,30+1700*eo((u-.10)/.8),190,.9*(1-cl((u-.1)/.85)),CYAN,False); s.glow(F,120+900*math.exp(-u*9),1.0*math.exp(-u*4.5),GOLD,rays=1.2,front=True,seed=8,spin=2)
                for i in range(int(18*b)+2): rd=random.Random(i*71+int(t*9+i*.3)); a=i/18*6.28+rd.uniform(-.3,.3); s.bolt(F,ON(F,a,rd.uniform(420,1500)*eo(u/.2+.2)),'C' if i%3 else 'G',8,1.1,90+i,br=5,front=i%2==0,duty=.85)
            crackle(s,6,'C',7,1.0,5,duty=.7)
        else:
            v=t-T0['eye']; s.glow(np.array([960.,560.]),760,.72,GOLD,rays=1.0,front=False,seed=6,spin=1.0); s.aura(.95,.85,fr=.10,spread=.6); o=v-.42
            for i in range(5): rd=random.Random(i*41+int(t*7+i*.3)); y0=rd.uniform(80,900); x0=rd.choice((rd.uniform(40,460),rd.uniform(1460,1880))); s.bolt((x0,y0),(x0+rd.uniform(-240,240),y0+rd.uniform(220,520)),'C',5,1,120+i,br=3,front=rd.random()<.5,duty=.55 if o<0 else .8)
            if 0<=o<.5: s.wave((960,500),200+1500*eo(o/.5),200,.55*(1-o/.5),GOLD,False)
    elif t<T0['land']:
        k=t-POP
        if k<0: q=cl(1+k/.42); s.glow(C,kc*(16+10*q),.5+.5*q,GOLD if q>.4 else PURP,rays=.9*q,seed=9,spin=2,front=False); sphere(s,t,int(6+12*q),'P',1.2,8,duty=.85,wd=5,out=3); sphere(s,t,int(12*q),'G',1.0,9,duty=.8,wd=5,out=6)
        else:
            b=math.exp(-k*1.15); r=samp(NP,XX*1.1+k*120,YY*1.1); d=np.hypot(XX-C[0]/2,YY-C[1]/2); R=kc*(12+52*eo(k/1.1))/2; s.over(np.clip((r-.36)*2.6,0,1)*np.exp(-((d-R*.8)/(R*.42))**2)*1.25*(1-cl(k/1.3)),((.93,.78,1),(.72,.42,1),(.55,.22,.95))); s.glow(C,kc*(16+58*eo(k/.6)),1.35*math.exp(-k*.95),GOLD,rays=1.9,seed=11,spin=.8,front=False)
            for q0,RR,c in((0,72,GOLD),(.10,52,CYAN)):
                q=cl((k-q0)/1.15); s.wave(C,kc*(8+RR*eo(q)),kc*7,.85*(1-q)**1.2,c,False,sq=.62)
            for i in range(int(18*b)+3): rd=random.Random(i*67+int(t*8+i*.3)); a=i/17*6.28+rd.uniform(-.25,.25); s.bolt(ON(C,a,kc*1.2),ON(C,a,kc*rd.uniform(22,64)),'C' if i%2 else 'P',7,1.05,150+i,br=5,front=False,duty=.85)
            s.sweep=(C,1.2*math.exp(-k*1.2))
    else:
        k=t-TD; ft,kk=s.pj((0,0,.15))
        if k<0: g0=s.pj((0,0,0))[0]; q=cl((t-T0['land'])/.45); s.capsule([g0,ON(g0,-math.pi/2,1600)],120+90*q,.35+.4*q,GOLD,False); s.glow(g0,120+420*q,.3+.5*q,GOLD,rays=.6,seed=12); s.aura(.9,1.6,fr=.12,spread=1.2); crackle(s,4,'C',9)
        else:
            b=math.exp(-k*3); s.glow(ch,min(520,kch*(4.2+6*b)),.40+.5*b,GOLD,rays=.55+.6*b,seed=12,spin=.6); s.aura(.86+.14*b,1.05+1.0*b+.12*math.sin(t*9),fr=.09+.2*b,spread=1.0+b)
            for q0,RR in((0,26),(.12,38)):
                q=(k-q0)/.95
                if 0<q<1: s.ringfloor(1+RR*eo(q),1.1*(1-q)**1.2,GOLD if q0==0 else CYAN)
            if k<1.0:
                s.glow(ft,kk*(4+6*b),1.0*b,GOLD,front=False)
                for i in range(int(12*b)+1): rd=random.Random(i*59+int(t*8+i*.3)); a=i/12*6.28+rd.uniform(-.2,.2); R=rd.uniform(5,15); P=[s.pj((math.cos(a)*r,math.sin(a)*r,.1)) for r in(.8,R*.5,R)]; (s.bolt(P[0][0],P[2][0],'C',6,1,170+i,br=3,front=math.sin(a)<0,duty=.8,via=[P[1][0]]) if all(p[1]<700 for p in P) else None)
            crackle(s,5 if k>.8 else 8,'C',10,1.0,5,size=1.1,duty=.6)
            for a_ in(1.75,2.9):   # 숨 쉬듯 한 번씩 커지는 기운
                q=(k-a_)/.7
                if 0<q<1: s.wave(ch,120+900*eo(q),150,.38*(1-q)**1.3,GOLD,False)
def crackle_arm(s,n,col,I=1,front=True):
    F,k=s.pj(s.X[0]); E,_=s.pj(s.X[1])
    for i in range(n): rd=random.Random(i*83+int(s.t*9+i*.3)); p=lambda u:F*(1-u)+E*u+np.array([rd.gauss(0,1),rd.gauss(0,1)])*k*.65; s.bolt(p(rd.uniform(-.2,.4)),p(rd.uniform(.5,1.2)),col,4,I,200+i,br=2,front=front,dis=.2,duty=.7,via=[p(.45)])
def run(f,im,mask,Z):
    s=Frame(f,Z['M'][f],float(Z['K'][f]),Z['X'][f],mask); s.sweep=None; draw(s)
    if s.sweep: (C,I)=s.sweep; d=np.hypot(XX*2-C[0],YY*2-C[1])/900; g=cv2.resize(I*np.exp(-d*d*.8),(W,H))[...,None]; im=np.clip(im.astype(np.float32)*(1+g*np.float32((.25,.55,.75))),0,255)
    return s.compose(im)
if __name__=='__main__':
    import sys; Z=np.load('/home/claude/w/meta.npz'); Z={k:Z[k] for k in Z}
    for q in sys.argv[1:]:
        f=round(float(q)*30); im=cv2.resize(cv2.imread(f'/home/claude/w/y_{float(q):05.2f}.jpg'),(W,H),interpolation=cv2.INTER_CUBIC); m=cv2.imread(f'/home/claude/w/mk/{f:05d}.png',-1); m=np.zeros((h,w),np.float32) if m is None else m[...,3].astype(np.float32)/255; cv2.imwrite(f'/home/claude/w/x_{float(q):05.2f}.jpg',run(f,im,m,Z))
