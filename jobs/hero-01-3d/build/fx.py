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
GOLD=((1,.97,.72),(1,.80,.25),(1,.59,.17)); CYAN=((1,1,.86),(1,.88,.35),(1,.66,.15)); PURP=((1,.92,1),(.80,.46,1),(.42,.10,1)); 
def sched(a,b,seed,dens=1):
    """파직 파직 파직 팟팟 파지직 파직: (시작 프레임, 길이, 번호)"""
    rd=random.Random(seed); t=a; o=[]
    while t<b:
        for k,g in(('P',.17),('P',.16),('P',.20),('T',.075),('T',.17),('Z',.30),('P',.26)):
            if t>=b: break
            o.append((int(round(t*FPS)),dict(P=3,T=2,Z=7)[k],len(o)+seed*100,k)); t+=g*rd.uniform(.8,1.25)/dens
        t+=rd.uniform(.05,.16)/dens
    return o
EV=dict(arm=sched(1.6,3.35,1),hit=sched(3.45,8.95,2),charge=sched(9.5,12.35,3,1.15),power=sched(13.0,17.35,4),land=sched(19.7,23.5,5,.9))
def live(s,k): return [(s.f-a,n,i,q) for a,n,i,q in EV[k] if 0<=s.f-a<n+7]
class Frame:
    def __init__(s,f,M,K,X,mask):
        s.f=f; s.t=f/FPS; s.M=M; s.k=K/36*W; s.X=X; s.m=mask; s.back=np.zeros((h,w,4),np.float32); s.front=np.zeros((h,w,4),np.float32); s.add=np.zeros((h,w,3),np.float32); s.B={}; s.pops=[]; s.fl=None; s.ink=None; s.lt={}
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
    def zig(s,a,b,rd,amp=.20,via=None):
        """각지게 꺾이는 길: 마디 길이도 꺾임도 들쭉날쭉"""
        K=[np.array(p,float) for p in [a]+(via or [])+[b]]; o=[K[0]]; sg=rd.choice((-1,1))
        for p,q in zip(K,K[1:]):
            L=np.linalg.norm(q-p); n=max(2,min(7,int(L/70)+2)); u=np.cumsum([rd.uniform(.4,1.7) for _ in range(n)]); u=u/u[-1]; d=(q-p)/(L+1e-6); nn=np.array([-d[1],d[0]])
            for v in u[:-1]: sg=-sg if rd.random()<.82 else sg; o.append(p+(q-p)*(v+rd.uniform(-.07,.07))+nn*sg*L*amp*rd.uniform(.25,1.0)/max(1,n*.38))
            o.append(q)
        return o
    def spark(s,P,wd,I=1,front=True,broken=0,rd=None,sub=1):
        """전기 불꽃: 굵기가 심하게 튀는 몸통 + 엉킨 잔줄기 + 가시 같은 잔가지"""
        rd=rd or random.Random(1); L=s.B.setdefault(front,[])
        def frac(P,k,lv):
            for _ in range(lv):
                Q=[P[0]]
                for p,q in zip(P,P[1:]): d=q-p; Q+=[(p+q)/2+np.array([-d[1],d[0]])*rd.gauss(0,k),q]
                P=Q; k*=.8
            return P
        def put(P,w0,lo):
            n=len(P); w=[]; b=1.0
            for j in range(n): b=b*.45+.55*(rd.uniform(lo,1.0) if rd.random()<.62 else rd.uniform(1.1,1.9)); w.append(max(.25,w0*b*(.12+math.sin(math.pi*(j+.15)/(n-.3))**.7)))
            w[-1]=.1; gone=0
            for j in range(n-1):
                if gone>0: gone-=1; continue
                if rd.random()<broken*.45: gone=rd.randrange(1,4); continue
                L.append((P[j],P[j+1],w[j],w[j+1],I))
        F_=frac(P,.13,2); put(F_,wd*2.0,.10)
        if not sub: return
        for _ in range(2): o=wd*rd.uniform(.9,2.0); G_=[p+np.array([rd.gauss(0,1),rd.gauss(0,1)])*o*math.sin(math.pi*j/(len(F_)-1)) for j,p in enumerate(F_)]; put(G_,wd*.55,.05)
        for j in range(1,len(F_)-1,1):
            if rd.random()<.42: d=F_[j+1]-F_[j-1]; a=math.atan2(d[1],d[0])+rd.choice((-1,1))*rd.uniform(.5,1.4); l=wd*rd.uniform(2.0,6.5); p=F_[j]; e=p+np.array([math.cos(a),math.sin(a)])*l; mid=(p+e)/2+np.array([rd.gauss(0,1),rd.gauss(0,1)])*l*.16; put([p,mid,e],wd*.62,.3)
    def bolt(s,a,b,col='G',wd=5,I=1,seed=0,br=3,front=True,dis=.16,rate=15,duty=.8,via=None):
        """팟! 하고 두세 장만 보였다 사라진다"""
        per=6 if duty<.8 else 5; c=(s.f+seed*3)//per; age=(s.f+seed*3)%per
        if age>2: return
        rd=random.Random(seed*991+c*17+s.f); 
        if random.Random(seed*31+c).random()>duty+.12: return
        P=s.zig(a,b,rd,.22,via); k=(1.25,.95,.55)[age]; s.spark(P,wd*1.25*k,I,front,(0,.12,.6)[age],rd); L=np.linalg.norm(np.array(b)-np.array(a))
        for _ in range(br if age<2 else 1):
            i=rd.randrange(1,max(2,len(P)-1)); d=P[min(len(P)-1,i+1)]-P[i-1]; an=math.atan2(d[1],d[0])+rd.choice((-1,1))*rd.uniform(.45,1.15); l=L*rd.uniform(.14,.34); s.spark(s.zig(P[i],P[i]+np.array([math.cos(an),math.sin(an)])*l,rd,.24),wd*.8*k,I,front,.1,rd,0)
        if age==0: s.pops.append((np.array(a,float),14+wd*5,1.0,front))
    def dots(s,c,seed,age,R,n=7,front=True):
        """타닥타닥 튀는 불티"""
        rd=random.Random(seed*53+7)
        for _ in range(n):
            a=rd.uniform(0,6.28); v=R*rd.uniform(.10,.32); f0=lambda q:np.array(c)+np.array([math.cos(a)*v*q*(1-.045*q),math.sin(a)*v*q*(1-.045*q)+R*.010*q*q]); l=rd.randrange(4,10)
            if age<l: k=1-age/l; s.B.setdefault(front,[]).append((f0(max(0,age-.7)),f0(age+.1),-(5.5*k+1.5),0,1))
    def flush(s):
        x=s.x; M=cv2.resize(s.m,(W,H),interpolation=cv2.INTER_LINEAR)
        for fr in(False,True):
            L=s.B.get(fr,[]); 
            if not L and not any(p[3]==fr for p in s.pops): continue
            im=[np.zeros((H,W),np.uint8) for _ in range(2)]; dot=np.zeros((H,W),np.uint8)
            for a,b,w0,w1,I in L:
                if w0<0: cv2.line(dot,tuple(int(v*8) for v in a),tuple(int(v*8) for v in b),255,max(1,int(-w0)),cv2.LINE_AA,3); continue
                d=b-a; l=np.linalg.norm(d)
                if l<1: continue
                d=d/l; n=np.array([-d[1],d[0]])
                for q,(kw,g) in enumerate(((.46,0),(1,1.2))): e0=d*w0*.22; e1=d*w1*.22; poly=np.array([a-e0+n*(w0*kw/2+g),b+e1+n*(w1*kw/2+g*.5),b+e1-n*(w1*kw/2+g*.5),a-e0-n*(w0*kw/2+g)]); cv2.fillConvexPoly(im[q],np.int32(poly*8),int(255*min(1,I)),cv2.LINE_AA,3)
            k=1 if fr else 1-M; c,m=[q.astype(np.float32)/255*k for q in im]; dt=dot.astype(np.float32)/255*k; c=cv2.GaussianBlur(c,(0,0),1.1); m0=m; m=np.maximum(cv2.GaussianBlur(m,(0,0),1.0),cv2.GaussianBlur(dt,(0,0),1.2)*1.3).clip(0,1); src=np.maximum(m0,dt); e=np.clip(cv2.GaussianBlur(src,(0,0),7)*1.8,0,1); w_=cv2.resize(src,(480,270),interpolation=cv2.INTER_AREA); hal=cv2.resize(cv2.GaussianBlur(w_,(0,0),5)*1.8+cv2.GaussianBlur(w_,(0,0),16)*2.0,(W,H))
            fl=np.zeros((270,480),np.float32); yy,xx=np.mgrid[0:270,0:480]
            for p,R,I,f_ in s.pops:
                if f_!=fr: continue
                dx,dy=xx-p[0]/4,yy-p[1]/4; d2=dx*dx+dy*dy; q=R/4; an=np.arctan2(dy,dx); fl+=I*(np.exp(-d2/(q*q))+.8*np.exp(-np.sqrt(d2)/(q*1.6))*np.clip(np.cos(an*3+p[0])*1.6-.75,0,1))
            fl=np.clip(cv2.resize(fl,(W,H)),0,1)*k; g=np.clip(hal,0,.62)[...,None]; x=x*(1-g*.62)+np.float32((1,.66,.02))*g*.80; e=e[...,None]; x=x*(1-e*.55)+np.float32((1,.60,0))*e*.55; m=m[...,None]; x=x*(1-m)+np.float32((1,.89,.10))*m; f2=fl[...,None]; x=x*(1-f2*.9)+np.float32((1,.97,.62))*f2*.95; c=c[...,None]; x=x*(1-c)+np.float32((1,1,.84))*c
        s.x=x
    def lay(s,rgb,a,front=False):
        L=s.front if front else s.back; a=np.clip(a,0,1)[...,None]; L[...,:3]=L[...,:3]*(1-a)+rgb*a; L[...,3:]=L[...,3:]*(1-a)+a
    # 몸을 감싸 타오르는 기운: 가장자리가 또렷한 만화 불꽃
    def aura(s,I=1,up=1,org=None,rad=9e9,col=None,fr=.16,spread=1,U=None):
        t=s.t; U=float(np.clip((U or s.pj(s.X[4])[1])/2,14,150)); m=(s.m>.4).astype(np.uint8)
        if m.sum()<50: return
        pad=int(min(330,U*3))+10; q=cv2.copyMakeBorder(m,pad,pad,pad,pad,cv2.BORDER_REPLICATE); dt=cv2.distanceTransform(1-q,cv2.DIST_L2,5)/U; r=.40*spread*(1+.10*math.sin(t*37)); base=(dt<r).astype(np.uint8); cs,_=cv2.findContours(base,cv2.RETR_EXTERNAL,cv2.CHAIN_APPROX_NONE); ct=max(cs,key=len)[:,0,:].astype(float); n=len(ct); y0,y1=ct[:,1].min(),ct[:,1].max(); cx=ct[:,0].mean(); KL=(1,.74,.50,.26); ims=[(dt<r*k).astype(np.uint8)*255 for k in(1,.72,.46,.24)]
        N=int(np.clip(n/(U*.26),34,120))
        for i in range(N):
            r1=random.Random(i*7+3); T=t*r1.uniform(2.4,4.0)+r1.random(); c=int(T); ph=T-c; rq=random.Random(i*911+c*13); p=ct[int((i+rq.uniform(-.7,.7))/N*n)%n]; v=(p[1]-y0)/max(1,y1-y0)
            if v>.93 and rq.random()<.75: continue
            sd=np.clip((p[0]-cx)/(U*2.2),-1,1); d=np.array([sd*(.62 if v<.75 else .9),-1.0]); d/=np.linalg.norm(d); g=math.sin(math.pi*min(1,ph*1.05)**.7)**.75; big=rq.random()<.30; L=U*(rq.uniform(1.7,2.7) if big else rq.uniform(.7,1.4))*g*up*(1.5 if v<.22 else 1)*spread**.5; wd=U*(rq.uniform(.75,1.05) if big else rq.uniform(.38,.62))*g**.5; nn=np.array([-d[1],d[0]]); b=p-d*U*.30+np.array([0,-U*1.1*ph]); hook=rq.choice((-1,1))*rq.uniform(.25,.62); gone=ph>.72 and rq.random()<.6
            for im,kl in zip(ims,KL):
                P0=[];P1=[]
                for j,u in enumerate(np.linspace(0,1,13)): q_=b+d*L*kl*u*1.3+nn*L*kl*hook*(.42*math.sin(u*3.3)-.55*max(0,u-.55)**1.4*2.2)+(d*U*.55*(ph-.72)*3 if gone else 0); ww=wd*kl**.8*.5*((1-u)**.8*(1+.55*math.sin(u*3.1)) if not gone else math.sin(math.pi*min(1,u*1.0+.02))**.8*.62); P0.append(q_+nn*ww); P1.append(q_-nn*ww)
                cv2.fillPoly(im,[np.int32(np.array(P0+P1[::-1])*8)],255,cv2.LINE_AA,3)
        for im in ims[:2]:
            cs,hi=cv2.findContours((im>127).astype(np.uint8),cv2.RETR_CCOMP,cv2.CHAIN_APPROX_SIMPLE)
            for c,q_ in zip(cs,hi[0]):
                if q_[3]>=0 and cv2.contourArea(c)<(U*.7)**2: cv2.drawContours(im,[c],-1,255,-1)
        z=9/U; dx=(samp(NF,XX*z*2.2,YY*z*1.6+t*560)-.5)*U*.55; o=[]
        for im,sg in zip(ims,(.030,.035,.05,.10)):
            a=cv2.GaussianBlur(im[pad:-pad,pad:-pad].astype(np.float32)/255,(0,0),max(.9,U*sg)); a=cv2.remap(a,XX+dx,YY+dx*.35,cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE); a=cv2.resize(a,(W,H),interpolation=cv2.INTER_CUBIC); o.append(np.clip((a-.5)*(4.2 if sg<.09 else 1.6)+.5,0,1))
        G=1
        if org is not None: yy2,xx2=np.mgrid[0:H,0:W].astype(np.float32); G=np.clip((rad-np.hypot(xx2-org[0],yy2-org[1]))/90,0,1)
        s.fl=(*[k*G for k in o],I,fr,U)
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
    def arcs(s,c,R,n,I,seed=0,sp=1.0,tilt=.30,front=None):
        """몸 둘레를 휙 도는 가는 빛 고리"""
        for i in range(n):
            rd=random.Random(seed*17+i); ph=(s.t*sp*rd.uniform(.9,1.3)+rd.random())%1; a0=rd.uniform(0,6.28)+ph*7; ln=2.6*math.sin(ph*math.pi); r=R*(rd.uniform(.7,1.0)+.35*ph); ti=rd.uniform(-.5,.5); cy=rd.uniform(-.7,.9)*R; P=[]
            for j in range(26): a=a0-ln*j/25; x,y=r*math.cos(a),r*tilt*math.sin(a); P.append((np.array([c[0]+x*math.cos(ti)-y*math.sin(ti),c[1]+cy+x*math.sin(ti)+y*math.cos(ti)]),math.sin(a)>0))
            for j in range(25):
                w_=7*I*(1-j/25)**.8*math.sin(ph*math.pi)
                if w_>.6: s.B.setdefault(P[j][1],[]).append((P[j][0],P[j+1][0],w_,w_,1))
    def rays_ink(s,c,r0,dens,seed,th=1.0):
        """가운데로 몰리는 속도선: 끝으로 갈수록 굵어지는 쐐기"""
        im=np.zeros((H,W),np.uint8); rd=random.Random(seed); n=int(90*dens)
        for i in range(n):
            a=(i+rd.random())/n*6.283; q=r0*rd.uniform(.85,2.1); d=np.array([math.cos(a),math.sin(a)]); nn=np.array([-d[1],d[0]]); w_=rd.choice((3,5,8,14,26))*th*rd.uniform(.6,1.3); p=np.array(c)+d*q*np.array([1.25,.85]); e=np.array(c)+d*2300; cv2.fillConvexPoly(im,np.int32(np.array([p,e+nn*w_,e-nn*w_])*8),255,cv2.LINE_AA,3)
        return cv2.GaussianBlur(im,(0,0),.9).astype(np.float32)/255
    def streaks(s,ang,seed,n=60,sp=3200):
        """비스듬히 스쳐 가는 긴 빛줄기"""
        im=np.zeros((H,W),np.uint8); rd=random.Random(seed); d=np.array([math.cos(ang),math.sin(ang)]); nn=np.array([-d[1],d[0]])
        for i in range(n):
            o=nn*rd.uniform(-1150,1150); L=rd.uniform(500,1700); v=((s.t*sp*rd.uniform(.7,1.4)+rd.uniform(0,4400))%4400)-2200; p=np.array([W/2,H/2])+o+d*v; w_=rd.choice((2,3,5,9,20)); cv2.fillConvexPoly(im,np.int32(np.array([p-d*L/2,p+nn*w_/2,p+d*L/2,p-nn*w_/2])*8),255,cv2.LINE_AA,3)
        return cv2.GaussianBlur(im,(0,0),1.0).astype(np.float32)/255
    def light(s,m):
        """몸에 드는 빛: 가장자리 역광 + 주먹 쪽 빛"""
        U=max(20,min(300,s.pj(s.X[4])[1])); mm=s.m; e=cv2.GaussianBlur(1-mm,(0,0),max(1.2,U*(.10 if s.t>12.95 else .030))); l=np.clip(e*(2.5 if s.t>12.95 else 2.0),0,1.1)*s.lt.get('rim',0)
        if 'pt' in s.lt: c,R,k=s.lt['pt']; l=l+k*np.exp(-(np.hypot(XX-c[0]/2,YY-c[1]/2)/(R/2))**2)
        return cv2.resize(l+ (samp(NF,XX*1.6,YY*1.6+s.t*600)-.5)*.10,(W,H))
    def compose(s,im):
        """im: BGR 0~255 (1920x1080)"""
        x=im[...,::-1].astype(np.float32)/255; up=lambda a:cv2.resize(a,(W,H),interpolation=cv2.INTER_LINEAR); m=up(s.m)[...,None]; L=s.lt
        hero=x; bg=x
        if L.get('a',0)>0:   # 두 톤: 붉은 그늘 / 노란 역광
            a=L['a']; fl=L.get('flash',0); lm=x@np.float32((.3,.59,.11)); l=s.light(m)+(lm-.55)*.45+fl*.75; q=np.clip((l-.44)/.10,0,1); q=(q*q*(3-2*q))[...,None]; q2=np.clip((l-.95)/.25,0,1)[...,None]
            yl=np.clip((x[...,1]-x[...,2])*1.6*np.clip(x[...,0]*1.5-.4,0,1)-.15,0,1)[...,None]; sh=x*(np.float32((1.0,.67,.54))*(1-yl)+np.float32((1.02,.87,.52))*yl)+np.float32((.07,.0,.02))*(1-yl); li=x*np.float32((1.14,1.12,.85))+np.float32((.26,.17,.0))*(.22+.78*np.clip(lm*2.0,0,1))[...,None]*(1 if s.t>12.95 else .8); e_=np.clip(l-fl*.75-.55,0,1)[...,None]; q2=q2*np.clip(lm[...,None]*.9+e_*1.6,0,1); hi=np.float32((1,.94,.64)); tn=sh*(1-q)+li*q; tn=tn*(1-q2*.85)+hi*q2*.85; hero=x*(1-a)+tn*a
        if L.get('bg',0)>0: k=L['bg']; c=np.float32(L.get('bgc',(.70,.50,.86))); g=bg@np.float32((.3,.59,.11)); g=g[...,None]; bb=np.clip((bg-g)*1.25+g,0,1)*c; bg=bg*(1-k)+bb*k
        if s.ink is not None: r,lc,fc,k,fk=s.ink; bg=bg*(1-fk)+np.float32(fc)*fk; r=(r*k)[...,None]; bg=bg*(1-r)+np.float32(lc)*r
        b=up(s.back); a=b[...,3:]; bg=bg*(1-a**2.4*.93)+b[...,:3]*a*(1-np.minimum(bg,1)*(1-a)*.80); bg+=up(cv2.GaussianBlur(s.back[...,:3]*s.back[...,3:],(0,0),26))*.36
        if s.fl is not None:
            o,c1,c2,c3,I,fr,U=s.fl; sm=cv2.resize(o,(480,270),interpolation=cv2.INTER_AREA); gl=cv2.resize(cv2.GaussianBlur(sm,(0,0),max(5,U*.22)),(W,H)); gl2=cv2.resize(cv2.GaussianBlur(sm,(0,0),max(12,U*.7)),(W,H)); g=np.clip(gl*.75+gl2*.55,0,.92)[...,None]*I; bg=bg*(1-g*.75)+np.float32((1,.52,.03))*g*.80
            fc=np.float32((1,.56,.04)); 
            for k_,c in((o,(1,.60,.05)),(c1,(1,.83,.16)),(c2,(1,.95,.50)),(c3,(1,1,.86))): k_=(k_*I)[...,None]; bg=bg*(1-k_)+np.float32(c)*k_
            hz=np.clip(gl*1.0,0,1)[...,None]*fr*I; hero=hero*(1-hz)+np.float32((1,.86,.35))*hz
        x=bg*(1-m)+(hero+up(s.add)*.5)*m
        f=up(s.front); a=f[...,3:]; x=x*(1-a**2.0*.88)+f[...,:3]*a*(1-np.minimum(x,1)*(1-a)*.80); x+=up(cv2.GaussianBlur(s.front[...,:3]*s.front[...,3:],(0,0),24))*.36
        s.x=x; s.flush(); x=s.x
        x=np.where(x>.85,.85+.17*np.tanh((x-.85)/.17),x); return np.clip(x,0,1.02)[...,::-1]*250
ON=lambda c,a,r:c+np.array([math.cos(a),math.sin(a)])*r
def body(s,rd,out=1.0):
    """몸 둘레의 점 하나"""
    P=[s.pj(s.X[i]) for i in(0,1,2,4,5,6,7,8,9,10,0,1)]; p,k=P[rd.randrange(len(P))]; return p+np.array([rd.gauss(0,1),rd.gauss(0,1)])*k*.75*out,k
def contour(s):
    if not hasattr(s,'ct'):
        c,_=cv2.findContours((s.m>.5).astype(np.uint8),cv2.RETR_EXTERNAL,cv2.CHAIN_APPROX_NONE); s.ct=max(c,key=len)[:,0,:].astype(float)*2 if c else np.array([[960.,540.]]); s.cc=s.ct.mean(0)
    return s.ct
def crackle(s,key,n=2,wd=9,size=1.0,front=.7):
    """몸 겉을 타고 파직, 불티가 타닥"""
    C=contour(s); N=len(C); k=s.pj(s.X[4])[1]; hd,kh=s.pj(s.X[3])
    if N<40: return
    for age,life,i,kd in live(s,key):
        for j in range(n if kd!='T' else n+1):
            r0=random.Random(i*131+j*17); a0=r0.randrange(N); ln=k*r0.uniform(1.3,3.0)*size*(.6 if kd=='T' else 1); 
            for _ in range(12):   # 얼굴 앞은 비운다
                if np.hypot(*(C[a0]-hd))>kh*1.25: break
                a0=r0.randrange(N)
            p=C[a0]; o=(p-s.cc)/(np.linalg.norm(p-s.cc)+1e-6); sg=r0.choice((-1,1)); fr=r0.random()<front; Q=[p]; 
            for u in(.35,.7,1.0): q=C[int(a0+sg*ln*u*.62)%N]; ou=(q-s.cc)/(np.linalg.norm(q-s.cc)+1e-6); Q.append(q+ou*k*r0.uniform(.10,.75)*math.sin(u*2.6)*size)
            s.dots(p,i*7+j,age,k*.62*size,6 if kd!='Z' else 9)
            if age>=life: continue
            rd=random.Random(i*977+j*31+age*7); on=kd!='Z' or age not in(2,)
            if not on: continue
            z=age/life; P=s.zig(Q[0],Q[-1],rd,.16,Q[1:-1]); w=wd*(1.3-.7*z)*(k/90)**.5; s.spark(P,w,1,fr,0 if z<.55 else .45,rd)
            for _ in range(3 if z<.5 else 1): b=P[rd.randrange(len(P))]; an=math.atan2(o[1],o[0])+rd.uniform(-1.2,1.2); s.spark(s.zig(b,b+np.array([math.cos(an),math.sin(an)])*k*rd.uniform(.35,1.0)*size,rd,.26),w*.7,1,fr,0,rd,0)
            if age==0 or (kd=='Z' and age==3): s.pops.append((p,k*.24*size,1,fr))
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
        if t>1.55: u=t-1.55; s.capsule([F,E],kf*1.0,.55,GOLD,False); crackle_arm(s,1); q=ON(F,math.pi/2,kf*2.2*cl(u*3)); s.capsule([F,q],kf*.8,.35*cl(u*4),GOLD,False)
    elif t<T0['white']:
        u=t-T0['hit']; D=np.array(s.X[0])-np.array(s.X[11]); D/=np.linalg.norm(D); g=eio(u/4.8); vis=u>2.6
        s.glow(F,min(620,kf*(1.8+1.7*g+6*math.exp(-u*5))),(.72+.2*g)*fl,GOLD,rays=.75,front=False,seed=2); 
        if vis: s.glow(F,min(230,kf*(.7+.4*g)),.5*fl,GOLD,front=True)
        sphere(s,t,int(5+2*g),'P',1.15,3,ctr=D,duty=.75,wd=5); sphere(s,t,int(2+3*g),'G',.95,5,ctr=D,duty=.7,wd=5)
        for i in range(int(3+2*g)): rd=random.Random(i*37+int(t*7+i*.3)); a=rd.uniform(0,6.28); s.bolt(F,ON(F,a,kf*rd.uniform(2.5,6.5)),'G',4,.95,40+i,br=2,front=vis and i%3==0,duty=.6)
        s.capsule([F,E,S],min(150,kf*(.7+.2*g)),(.22+.30*g)*fl,GOLD,vis); crackle_arm(s,1+int(1.5*g),front=vis)
        if u<.7: s.wave(F,60+1500*eo(u/.7),190,.95*(1-u/.7)**1.3,PURP,False); s.wave(F,30+1100*eo(max(0,u-.05)/.6),120,.9*(1-u/.7)**1.3,GOLD,False)
        for a_,b_ in((5.0,.8),(6.3,.8),(7.6,.8)):
            q=(t-a_)/b_
            if 0<q<1: s.wave(F,40+900*eo(q),150,.45*(1-q)**1.4,GOLD,False)
    elif t<T0['charge']: pass
    elif t<T0['boom']:
        u=t-T0['charge']; g=eio(u/2.7); hold=eio((u-2.95)/.3); A=F*.5+E*.5; pul=.82+.18*math.sin(t*(20+22*g))
        s.stream(A,int(26+64*g),1050-250*g,(.55+.5*g)*(1-hold),3,.9+.7*g); s.glow(A,(170+400*g)*(1-.5*hold),(.35+.55*g)*pul,GOLD,rays=.5+.6*g,front=False,seed=4,spin=1.2); s.capsule([F,E],min(150,kf*(.55+.45*g)),(.24+.46*g+.2*hold)*pul,GOLD,True); s.glow(F,70+130*g-50*hold,(.22+.55*g+.25*hold)*pul,GOLD,front=True)
        for i in range(int(2+6*g*(1-hold))): rd=random.Random(i*53+int(t*8+i*.3)); a=rd.uniform(0,6.28); s.bolt(ON(A,a,rd.uniform(330,900)),A+np.array([rd.gauss(0,1),rd.gauss(0,1)])*min(60,kf*.4),'G',5,1,60+i,br=3,front=i%2==0,duty=.72)
        crackle_arm(s,2+int(2*g))
    elif t<T0['burst']:
        u=t-T0['boom']; b=math.exp(-u*3.2); bc=(hd+ch)/2
        if t<T0['eye']:
            s.glow(ch,430+500*b,.25+.45*b,GOLD,rays=1.1,front=False,seed=6,spin=1.0); s.aura(1.0,1.25+.9*b,F,120+2600*eo(u/.42),fr=.05+.2*b,spread=1.0+.7*b)
            if u<1.1:
                s.wave(F,60+2500*eo(u/.6),200,.85*(1-cl(u/.6))**1.3,GOLD,True); s.wave(F,30+1700*eo((u-.10)/.8),190,.9*(1-cl((u-.1)/.85)),CYAN,False); s.glow(F,110+520*math.exp(-u*9),.9*math.exp(-u*5),GOLD,rays=1.2,front=True,seed=8,spin=2)
                for i in range(int(18*b)+2): rd=random.Random(i*71+int(t*9+i*.3)); a=i/18*6.28+rd.uniform(-.3,.3); s.bolt(F,ON(F,a,rd.uniform(420,1500)*eo(u/.2+.2)),'G',8,1.1,90+i,br=5,front=i%2==0,duty=.85)
            crackle(s,'power',3,12,1.45,.8)
        else:
            v=t-T0['eye']; s.aura(1,.8,fr=.05,spread=.42); o=v-.42
            for i in range(5): rd=random.Random(i*41+int(t*7+i*.3)); y0=rd.uniform(80,900); x0=rd.choice((rd.uniform(40,460),rd.uniform(1460,1880))); s.bolt((x0,y0),(x0+rd.uniform(-240,240),y0+rd.uniform(220,520)),'G',5,1,120+i,br=3,front=rd.random()<.5,duty=.55 if o<0 else .8)
            if 0<=o<.5: s.wave((960,500),200+1500*eo(o/.5),200,.55*(1-o/.5),GOLD,False)
    elif t<T0['land']:
        k=t-POP
        if k<0: q=cl(1+k/.42); s.glow(C,kc*(16+10*q),.5+.5*q,GOLD if q>.4 else PURP,rays=.9*q,seed=9,spin=2,front=False); sphere(s,t,int(6+12*q),'P',1.2,8,duty=.85,wd=5,out=3); sphere(s,t,int(12*q),'G',1.0,9,duty=.8,wd=5,out=6)
        else:
            b=math.exp(-k*1.15); r=samp(NP,XX*1.1+k*120,YY*1.1); d=np.hypot(XX-C[0]/2,YY-C[1]/2); R=kc*(12+52*eo(k/1.1))/2; s.over(np.clip((r-.36)*2.6,0,1)*np.exp(-((d-R*.8)/(R*.42))**2)*1.25*(1-cl(k/1.3)),((.93,.78,1),(.72,.42,1),(.55,.22,.95))); s.glow(C,kc*(16+58*eo(k/.6)),1.35*math.exp(-k*.95),GOLD,rays=1.9,seed=11,spin=.8,front=False)
            for q0,RR,c in((0,72,GOLD),(.10,52,CYAN)):
                q=cl((k-q0)/1.15); s.wave(C,kc*(8+RR*eo(q)),kc*7,.85*(1-q)**1.2,c,False,sq=.62)
            for i in range(int(18*b)+3): rd=random.Random(i*67+int(t*8+i*.3)); a=i/17*6.28+rd.uniform(-.25,.25); s.bolt(ON(C,a,kc*1.2),ON(C,a,kc*rd.uniform(22,64)),'G',13,1.05,150+i,br=5,front=False,duty=.85)
            s.sweep=(C,1.2*math.exp(-k*1.2))
    else:
        k=t-TD; ft,kk=s.pj((0,0,.15))
        if k<0: g0=s.pj((0,0,0))[0]; q=cl((t-T0['land'])/.45); s.capsule([g0,ON(g0,-math.pi/2,1600)],120+90*q,.35+.4*q,GOLD,False); s.glow(g0,120+420*q,.3+.5*q,GOLD,rays=.6,seed=12); s.aura(1,1.5,fr=.06,spread=1.1)
        else:
            b=math.exp(-k*3); s.glow(ch,min(520,kch*(4.2+6*b)),.10+.5*b,GOLD,rays=.55+.6*b,seed=12,spin=.6); s.aura(1,1.05+.8*b+.12*math.sin(t*9),fr=.04+.18*b,spread=.95+.7*b)
            for q0,RR in((0,26),(.12,38)):
                q=(k-q0)/.95
                if 0<q<1: s.ringfloor(1+RR*eo(q),1.1*(1-q)**1.2,GOLD if q0==0 else CYAN)
            if k<1.0:
                s.glow(ft,kk*(4+6*b),1.0*b,GOLD,front=False)
                for i in range(int(12*b)+1): rd=random.Random(i*59+int(t*8+i*.3)); a=i/12*6.28+rd.uniform(-.2,.2); R=rd.uniform(5,15); P=[s.pj((math.cos(a)*r,math.sin(a)*r,.1)) for r in(.8,R*.5,R)]; (s.bolt(P[0][0],P[2][0],'G',6,1,170+i,br=3,front=math.sin(a)<0,duty=.8,via=[P[1][0]]) if all(p[1]<700 for p in P) else None)
            crackle(s,'land',4 if k<1 else 3,12,1.35,.8)
            for a_ in(1.75,2.9):   # 숨 쉬듯 한 번씩 커지는 기운
                q=(k-a_)/.7
                if 0<q<1: s.wave(ch,120+900*eo(q),150,.38*(1-q)**1.3,GOLD,False)
def crackle_arm(s,n,col='G',I=1,front=True,key=None):
    F,k=s.pj(s.X[0]); E,_=s.pj(s.X[1]); d=E-F; L=np.linalg.norm(d)+1e-6; nn=np.array([-d[1],d[0]])/L; key=key or('arm' if s.t<3.4 else 'hit' if s.t<9 else 'charge'); kk=min(k,150)
    for age,life,i,kd in live(s,key):
        for j in range(max(1,n)):
            r0=random.Random(i*71+j*13); sg=r0.choice((-1,1)); p=F+d*r0.uniform(-.15,.7)+nn*sg*kk*r0.uniform(.3,.6); q=p+d/L*kk*r0.uniform(.6,1.5)*r0.choice((-1,1))+nn*sg*kk*r0.uniform(.1,.9); s.dots(p,i*5+j,age,kk*.55,6)
            if age<life: rd=random.Random(i*337+j*7+age); s.spark(s.zig(p,q,rd,.26,[(p+q)/2+nn*sg*kk*.35]),8*(1.2-.7*age/life),1,front,0 if age<life*.6 else .4,rd)
            if age==0: s.pops.append((p,kk*.26,1,front))
FLASH=(1.60,2.35,3.05,4.3,5.2,6.1,7.0,7.9,9.95,10.55,11.10,11.62,12.10,12.45,13.75,14.35,15.35,16.32,20.9,22.0,22.9)   # 빛이 확 뒤집히는 순간(1초에 3번 이하)
HIT=((3.40,(.33,.08,.72),(1,.97,.80)),(12.80,(1,.80,.10),(1,1,.92)),(17.82,(.33,.08,.72),(1,.95,.55)),(19.62,(1,.62,.05),(1,1,.85)))
def look(s):
    """빛과 배경: 어두워졌다 확 뒤집히고, 때리는 순간엔 배경이 속도선으로 바뀐다"""
    t=s.t; T=T0; F,kf=s.pj(s.X[0]); ch,kch=s.pj(s.X[4]); hd,kh=s.pj(s.X[3]); fl=max([math.exp(-(t-q)*5.5) for q in FLASH if q<=t+1e-3] or [0]); L=s.lt; L['flash']=fl; CTR=(ch*.6+hd*.4)
    if t<T['hit']: g=cl((t-1.5)/.5); L.update(a=.75*g,rim=.75,pt=(F,min(900,kf*4),.9),bg=.5*g)
    elif t<T['white']: L.update(a=.85,rim=.75,pt=(F,min(900,kf*(4+3*fl)),1.0),bg=.55)
    elif T['charge']<=t<T['boom']: u=eio((t-T['charge'])/2.6); L.update(a=.9,rim=.70+.2*u,pt=(F,min(900,kf*(2.6+1.6*u+2*fl)),1.05),bg=.55+.30*u,bgc=(.66,.44,.84)); s.arcs(CTR,kch*2.6,2+int(3*u),.8,3,1.3)
    elif T['boom']<=t<T['eye']: L.update(a=.9,rim=1.0,bg=.75,bgc=(.62,.40,.80)); s.arcs(CTR,kch*3.0,4,1.0,7,1.5)
    elif T['eye']<=t<T['burst']:
        L.update(a=.55,rim=1.1,bg=1); r=s.streaks(-1.15,5,70); o=t-T['eye']-.42; s.ink=(r,(1,.97,.66),(1,.70,.07),.95,.94)
        s.lt['flash']=fl*.45
    elif T['burst']<=t<T['land']: L.update(a=.6,rim=.9)
    elif t>=T['land']:
        k=t-TD; L.update(a=.68,rim=1.1,bg=.34 if k>0 else .2,bgc=(.86,.62,.74))
        if k<0: s.ink=(s.rays_ink(CTR,300,1.0,s.f//2),(1,1,.90),(1,.66,.08),.85,.55)
        elif k>.1: s.arcs(CTR,kch*2.7,3,.9,11,1.2)
    for a,fc,lc in HIT:
        n=s.f-round(a*30)
        if 0<=n<4: s.ink=(s.rays_ink(CTR if a!=3.40 else F,(250,300,360,440)[n],1.25,s.f+int(a*10),1.25),lc,fc,1,(1,1,.9,.6)[n]); s.lt.update(a=1,rim=1.15,bg=0); s.lt['flash']=(.55,.15,0,0)[n]; s.back*=(0,.15,.45,.75)[n]; s.front*=(.1,.25,.5,.8)[n]
        elif 4<=n<16: k=1-(n-4)/12; s.ink=(s.rays_ink(CTR if a!=3.40 else F,470+n*16,.9,s.f//2+int(a*10)),lc,fc,.85*k,.25*k) if s.ink is None else s.ink
def run(f,im,mask,Z):
    s=Frame(f,Z['M'][f],float(Z['K'][f]),Z['X'][f],mask); s.sweep=None; draw(s); look(s)
    if s.sweep: (C,I)=s.sweep; d=np.hypot(XX*2-C[0],YY*2-C[1])/900; g=cv2.resize(I*np.exp(-d*d*.8),(W,H))[...,None]; im=np.clip(im.astype(np.float32)*(1+g*np.float32((.25,.55,.75))),0,255)
    return s.compose(im)
if __name__=='__main__':
    import sys; Z=np.load('/home/claude/w/meta.npz'); Z={k:Z[k] for k in Z}
    for q in sys.argv[1:]:
        f=round(float(q)*30); im=cv2.resize(cv2.imread(f'/home/claude/w/y_{float(q):05.2f}.jpg'),(W,H),interpolation=cv2.INTER_CUBIC); m=cv2.imread(f'/home/claude/w/mk/{f:05d}.png',-1); m=np.zeros((h,w),np.float32) if m is None else m[...,3].astype(np.float32)/255; cv2.imwrite(f'/home/claude/w/x_{float(q):05.2f}.jpg',run(f,im,m,Z))
