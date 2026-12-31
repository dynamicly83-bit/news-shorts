"""5판 효과: 물방울 모양 기운, 굵은 Y자 번개, 역광 불길. fx.Frame 위에 얹는다"""
import numpy as np,cv2,math,random
import fx; from fx import W,H,w,h,FPS,cl,eio,eo,samp,NS,NF,NP,XX,YY,GOLD,ON
YF,XF=np.mgrid[0:H,0:W].astype(np.float32); BB=np.float32
def blur(a,s): return cv2.GaussianBlur(a,(0,0),s)
def wide(a,s):
    """큰 번짐은 줄여서"""
    k=8 if s>20 else 4; b=cv2.resize(a,(W//k,H//k),interpolation=cv2.INTER_AREA); return cv2.resize(blur(b,s/k),(W,H),interpolation=cv2.INTER_LINEAR)
def lay(x,c,a): a=np.clip(a,0,1)[...,None]; return x*(1-a)+BB(c)*a
def scr(x,c,a): return 1-(1-np.clip(x,0,1))*(1-np.clip(a[...,None]*BB(c),0,1))
def poly(im,P,v=255): cv2.fillPoly(im,[np.int32(np.array(P)*8)],v,cv2.LINE_AA,3)
# ───────── 물방울 막
def egg(c,U,t,rx=2.15,top=3.75,bot=2.40,n=260):
    """발밑은 둥글고 위는 뾰족한 물방울 둘레. c=가슴 자리, U=한 뼘 크기"""
    a=np.linspace(0,2*math.pi,n,endpoint=False); s,cz=np.sin(a),np.cos(a); up=np.clip(cz,0,1); r=rx*(1+.03*math.sin(t*19)); X=r*np.sign(s)*np.abs(s)**1.05*(1-.42*up**1.9); Y=np.where(cz>0,-top*np.abs(cz)**1.12,bot*np.abs(cz)**.92); return np.stack([c[0]+X*U,c[1]+Y*U],1),a
def shell(s,c,U,I=1,grow=1,seed=0,front=.30):
    """c: 막 가운데(화면 px), U: 크기. (뒤쪽 그림, 앞쪽 그림) 을 돌려준다"""
    t=s.t; E,a=egg(c,U*grow,t); n=len(E); body=np.zeros((H,W),np.uint8); poly(body,E); C=np.array(c)
    q=8; bs=cv2.copyMakeBorder(cv2.resize(body,(W//q,H//q),interpolation=cv2.INTER_AREA),1,1,1,1,cv2.BORDER_REPLICATE)
    # 화면 밖까지 이어지는 모양이므로 거리는 식으로 잰다
    dx,dy=(XF-c[0])/(U*grow),(YF-c[1])/(U*grow); ty=np.where(dy<0,-dy/3.75,dy/2.40); up=np.clip(ty*(dy<0),0,1); wd=2.15*(1-.42*up**1.9)*np.sqrt(np.clip(1-np.clip(ty,0,1)**1.8,0,1)); ins=np.minimum(wd-np.abs(dx),(1-ty)*np.where(dy<0,3.0,2.0)); ins=np.maximum(ins,0)*(ty<1)
    N=330; layers=[np.zeros((H,W),np.float32) for _ in range(3)]; tmp=np.zeros((H,W),np.uint8)
    groups=[np.zeros((H,W),np.uint8) for _ in range(5)]; lv=(.42,.55,.68,.82,1.0)
    for i in range(N):
        r0=random.Random(i*13+seed*997); T=t*r0.uniform(3.2,6.0)+r0.random(); k=int(T); ph=T-k; r=random.Random(i*331+k*17+seed); j=int((i+r.random())/N*n)%n; an=a[j]; dn=max(0,-math.cos(an)); 
        nrm=E[(j+2)%n]-E[(j-2)%n]; L_=np.hypot(*nrm)+1e-6; nrm=np.array([nrm[1],-nrm[0]])/L_; nrm*=1 if np.dot(nrm,E[j]-C)>0 else -1
        d=nrm*.62+np.array([0,-1.0]); d/=np.linalg.norm(d); env=math.sin(math.pi*ph)**.6; big=r.random()<.28; ln=U*grow*(r.uniform(.95,1.55) if big else r.uniform(.40,.90))*(1-.78*dn**.6)*(1+.55*max(0,math.cos(an))**2)*env; wd_=U*grow*(r.uniform(.24,.42) if big else r.uniform(.10,.22))*(1-.3*dn); nn=np.array([-d[1],d[0]]); b=E[j]-d*ln*r.uniform(.55,1.0)+np.array([0,-U*.55*ph])*(1-dn); tip=E[j]+d*ln*.95+np.array([0,-U*.55*ph])*(1-dn)
        m=b+(tip-b)*.45; g=groups[r.randrange(5)]; poly(g,[b,m+nn*wd_*.5,tip,m-nn*wd_*.5])
    sp=np.zeros((H,W),np.float32)
    for g,v in zip(groups,lv): sp=np.maximum(sp,blur(g.astype(np.float32)/255,1.0)*v)
    uni=np.maximum.reduce(groups); inside=body.astype(np.float32)/255; ed=np.exp(-ins/.34)*inside; wid=np.exp(-ins/.95)*inside; z=70/max(30,U)
    st1=np.clip((samp(NS,XF*z*2.4+dx*30,YF*z*.32+t*1500)-.40)*2.6,0,1); st2=np.clip((samp(NS,XF*z*5+300,YF*z*.6+t*2100)-.55)*3.5,0,1)
    aB=inside*(.10+.09*st1)+wid*(.22+.34*st1)+np.exp(-ins/.55)*inside*(.34+.20*st2)+sp*.80; aB=np.clip(blur(aB.astype(np.float32),.8),0,.93)*I; hot=np.clip(sp*.55+ed*.55+wid*st2*.35,0,1)
    rim=np.clip(blur(inside,2)*(1-blur(inside,5))*3.2,0,1)*np.clip(dy/2.3,0,1)
    # 안쪽에서 솟는 긴 빛의 결
    fr=np.zeros((H,W),np.uint8); bk=np.zeros((H,W),np.uint8)
    for i in range(26):
        r0=random.Random(i*77+seed); T=t*r0.uniform(2.0,3.4)+r0.random(); k=int(T); ph=T-k; r=random.Random(i*53+k*29); x=r.uniform(-1.75,1.75); y=r.uniform(-1.6,2.3)-2.2*ph; ln=r.uniform(.55,1.7)*math.sin(math.pi*ph)**.7; wd_=r.uniform(.05,.14)*math.sin(math.pi*ph)**.5; p=C+np.array([x,y])*U*grow; b=p+np.array([0,ln*.45])*U*grow; tp=p-np.array([-x*.03,ln*.55])*U*grow; m=b+(tp-b)*.32; o=np.array([wd_*U*grow*.5,0]); poly(fr if i%4==0 else bk,[b,m-o,tp,m+o])
    dt=np.zeros((H,W),np.uint8)
    for i in range(46):
        r0=random.Random(i*19+5+seed); T=t*r0.uniform(.5,1.1)+r0.random(); k=int(T); ph=T-k; r=random.Random(i*7+k*41); p=C+np.array([r.uniform(-2.5,2.5)+.12*math.sin(t*5+i),r.uniform(-2.5,2.6)-3.0*ph])*U*grow; R=U*r.uniform(.012,.034)*(1-ph)**.4
        if r.random()<.85: cv2.circle(dt,tuple(int(v*8) for v in p),max(4,int(R*8)),255,-1,cv2.LINE_AA,3)
    return dict(a=aB,hot=hot,rim=rim*I,bk=blur(bk.astype(np.float32)/255,1.1)*I,fr=blur(fr.astype(np.float32)/255,1.1)*I,dt=dt.astype(np.float32)/255*I,out=np.maximum(uni.astype(np.float32)/255,inside),I=I,front=front,U=U)
YB,YE,YW=(1,.86,.30),(1,.955,.56),(1,1,.86)
def shell_back(x,S):
    x=scr(x,(1,.80,.22),wide(S['out'],max(24,S['U']*.55))*.42*S['I']); a=S['a'][...,None]; c=BB(YB)*(1-S['hot'][...,None])+BB(YE)*S['hot'][...,None]; x=x*(1-a)+c*a; x=lay(x,YW,S['rim']*.8); x=scr(x,YE,blur(S['bk'],6)*.7); return lay(x,YW,S['bk']*.85)
def shell_front(x,S):
    x=lay(x,YB,S['a']*S['front']*.42); x=scr(x,YE,blur(S['fr'],7)*.75); x=lay(x,YW,S['fr']*.80); return scr(lay(x,(1,1,.95),S['dt']),YE,wide(S['dt'],8)*1.6)
# ───────── 번개: 마디가 굵고 끝이 가는 Y자 갈래, 두세 장만
def fork(L,p,an,ln,wd,rd,dep=0,seg=None):
    seg=seg or (rd.choice((2,3,3)) if ln<260 else rd.choice((4,5))); P=[np.array(p,float)]; ws=[wd*(rd.uniform(.25,.55) if dep==0 else .8)]; sg=rd.choice((-1,1))
    for j in range(seg):
        an2=an+sg*rd.uniform(.30,.72); sg=-sg; l=ln/seg*rd.uniform(.65,1.4); P.append(P[-1]+np.array([math.cos(an2),math.sin(an2)])*l); ws.append(wd*rd.uniform(.75,1.35) if j<seg-1 else wd*.06)
        if dep<2 and j<seg-1+(dep==0) and rd.random()<(.92 if dep==0 else .45): fork(L,P[-1],an2+sg*rd.uniform(.7,1.25)*-1,ln*rd.uniform(.35,.62),wd*rd.uniform(.60,.85),rd,dep+1,rd.choice((1,2,2)))
    for a,b,u,v in zip(P,P[1:],ws,ws[1:]): L.append((a,b,u,v))
def bolts(s,items):
    """items=[(자리, 방향, 길이, 굵기, 나이(0~3), 씨앗, 앞?)] → (앞 심, 앞 빛, 뒤 심, 뒤 빛)"""
    o=[np.zeros((H,W),np.uint8) for _ in range(4)]
    for p,an,ln,wd,age,seed,fr in items:
        rd=random.Random(seed*7919); L=[]; fork(L,p,an,ln*(1+.05*age),wd,rd); k=(1.25,1.0,.62,.30)[age]; rb=random.Random(seed+age)
        for a,b,u,v in L:
            if age==3 and rb.random()<.45: continue
            d=b-a; l=np.hypot(*d)
            if l<1: continue
            d/=l; n=np.array([-d[1],d[0]]); m=a+(b-a)*rb.uniform(.4,.6)+n*rb.uniform(-.5,.5)*wd*.8; mw=(u+v)*.5*.72
            for im,g in((o[0 if fr else 2],0),(o[1 if fr else 3],wd*.55)):
                q=lambda c,w_:max(.35,w_*k*.5)+g*k
                poly(im,[a+n*q(a,u),m+n*q(m,mw),b+n*q(b,v),b-n*q(b,v),m-n*q(m,mw),a-n*q(a,u)]); cv2.circle(im,tuple(int(z*8) for z in b),int(q(b,v)*8*.92),255,-1,cv2.LINE_AA,3)
    return [a.astype(np.float32)/255 for a in o]
def bolt_draw(x,core,halo,U=90):
    if core.max()<=0: return x
    x=scr(x,(1,.62,.05),np.clip(wide(halo,26)*1.5+wide(halo,64)*1.3,0,.85)); e=np.clip(blur(halo,3.2),0,1); x=lay(x,(1,.80,.10),e*.92); return lay(x,(1,.99,.80),blur(core,.9))
# ───────── 등 뒤의 불길: 새하얀 속, 노랑, 주황, 구석은 붉게
def inferno(s,c,R,I=1,dirx=.5):
    t=s.t; dx,dy=(XF-c[0])/R,(YF-c[1])/R; d=np.sqrt(dx*dx+dy*dy*.8); wx=(samp(NF,XF*.55+t*160,YF*.5+t*330)-.5); X2,Y2=XF+wx*260,YF+wx*120; n1=samp(NF,X2*.50-t*dirx*420,Y2*.36+t*760); n2=samp(NF,X2*1.25-t*dirx*700+200,Y2*.95+t*1300); n=.62*n1+.38*n2; g=1.25-d*.92+(n-.5)*2.9; st=lambda a,w_=.05:np.clip((g-a)/w_+.5,0,1)
    x=np.ones((H,W,3),np.float32)*BB((.60,.10,.03)); k=np.clip(1.35-d*.55,0,1)[...,None]; x=x*(1-k)+BB((1,.42,.03))*k; x=lay(x,(1,.60,.05),st(-.05,.5)); x=lay(x,(1,.80,.12),st(.28)); x=lay(x,(1,.95,.45),st(.62,.08)); x=lay(x,(1,1,.88),st(1.0,.25)); return x*I
def embers(s,x,n,seed,dark=True):
    a=np.zeros((H,W),np.uint8); b=np.zeros((H,W),np.uint8)
    for i in range(n):
        r=random.Random(i*61+seed); T=s.t*r.uniform(.7,1.6)+r.random(); k=int(T); ph=T-k; q=random.Random(i*37+k*11+seed); p=np.array([q.uniform(-100,W+100)+q.uniform(-260,60)*ph,q.uniform(200,H+260)-q.uniform(500,1200)*ph]); r_=q.uniform(3,11)*(1-ph*.5); an=q.uniform(0,6)+ph*9; poly(a if i%3 else b,[p+np.array([math.cos(an+j*1.57),math.sin(an+j*1.57)])*r_*(1.5 if j%2 else .7) for j in range(4)])
    if dark: x=lay(x,(.30,.04,.02),b/255.)
    return scr(lay(x,(1,.93,.45),a/255.),(1,.7,.1),wide(a.astype(np.float32)/255,9)*1.2)
def twotone(x,m,l,sh,li,hi,a=1):
    q=np.clip((l-.44)/.09,0,1); q=(q*q*(3-2*q))[...,None]; q2=np.clip((l-1.0)/.30,0,1)[...,None]; yl=np.clip((x[...,1]-x[...,2])*1.8*np.clip(x[...,0]*1.5-.4,0,1)-.35,0,1)[...,None]; y=(x*(BB(sh[0])*(1-yl)+BB((1.0,.74,.42))*yl)+BB(sh[1])*(1-yl*.6))*(1-q)+(x*BB(li[0])+BB(li[1]))*q; y=y*(1-q2)+BB(hi)*q2; return x*(1-a)+y*a
