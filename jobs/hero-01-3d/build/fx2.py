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
    a=np.linspace(0,2*math.pi,n,endpoint=False); s,cz=np.sin(a),np.cos(a); up=np.clip(cz,0,1); r=rx*(1+.03*math.sin(t*19)); X=r*np.sign(s)*np.abs(s)**1.05*(1-.30*up**2.0); Y=np.where(cz>0,-top*np.abs(cz)**1.12,bot*np.abs(cz)**.92); return np.stack([c[0]+X*U,c[1]+Y*U],1),a
def shell(s,c,U,I=1,grow=1,seed=0,front=.30):
    """c: 막 가운데(화면 px), U: 크기. (뒤쪽 그림, 앞쪽 그림) 을 돌려준다"""
    t=s.t; E,a=egg(c,U*grow,t); n=len(E); body=np.zeros((H,W),np.uint8); poly(body,E); C=np.array(c)
    q=8; bs=cv2.copyMakeBorder(cv2.resize(body,(W//q,H//q),interpolation=cv2.INTER_AREA),1,1,1,1,cv2.BORDER_REPLICATE)
    # 화면 밖까지 이어지는 모양이므로 거리는 식으로 잰다
    dx,dy=(XF-c[0])/(U*grow),(YF-c[1])/(U*grow); ty=np.where(dy<0,-dy/3.75,dy/2.40); up=np.clip(ty*(dy<0),0,1); wd=2.15*(1-.30*up**2.0)*np.sqrt(np.clip(1-np.clip(ty,0,1)**1.8,0,1)); ins=np.minimum(wd-np.abs(dx),(1-ty)*np.where(dy<0,3.0,2.0)); ins=np.maximum(ins,0)*(ty<1)
    N=330; layers=[np.zeros((H,W),np.float32) for _ in range(3)]; tmp=np.zeros((H,W),np.uint8)
    groups=[np.zeros((H,W),np.uint8) for _ in range(5)]; lv=(.42,.55,.68,.82,1.0)
    for i in range(N):
        r0=random.Random(i*13+seed*997); T=t*r0.uniform(3.2,6.0)+r0.random(); k=int(T); ph=T-k; r=random.Random(i*331+k*17+seed); j=int((i+r.random())/N*n)%n; an=a[j]; dn=max(0,-math.cos(an)); 
        nrm=E[(j+2)%n]-E[(j-2)%n]; L_=np.hypot(*nrm)+1e-6; nrm=np.array([nrm[1],-nrm[0]])/L_; nrm*=1 if np.dot(nrm,E[j]-C)>0 else -1
        d=nrm*.62+np.array([0,-1.0]); d/=np.linalg.norm(d); env=math.sin(math.pi*ph)**.6; big=r.random()<.28; ln=U*grow*(r.uniform(.95,1.55) if big else r.uniform(.40,.90))*(1-.78*dn**.6)*(1+.55*max(0,math.cos(an))**2)*env; wd_=U*grow*(r.uniform(.24,.42) if big else r.uniform(.10,.22))*(1-.3*dn); nn=np.array([-d[1],d[0]]); b=E[j]-d*ln*r.uniform(.55,1.0)+np.array([0,-U*.55*ph])*(1-dn); tip=E[j]+d*ln*.95+np.array([0,-U*.55*ph])*(1-dn)
        m=b+(tip-b)*.45; g=groups[r.randrange(5)]; poly(g,[b,m+nn*wd_*.5,tip,m-nn*wd_*.5])
    sp=np.zeros((H,W),np.float32)
    for g,v in zip(groups,lv): sp=np.maximum(sp,blur(g.astype(np.float32)/255,1.0)*v)
    uni=np.maximum.reduce(groups); inside=body.astype(np.float32)/255; soft=wide(inside,max(8,U*.13)); soft=np.clip((soft-.25)/.6,0,1); inside=soft; ed=np.exp(-ins/.34)*inside; wid=np.exp(-ins/.95)*inside; z=70/max(30,U)
    st1=np.clip((samp(NS,XF*z*2.4+dx*30,YF*z*.32+t*1500)-.40)*2.6,0,1); st2=np.clip((samp(NS,XF*z*5+300,YF*z*.6+t*2100)-.55)*3.5,0,1)
    aB=inside*(.10+.09*st1)+wid*(.28+.36*st1)+np.exp(-ins/.55)*inside*(.34+.20*st2)+sp*.86; aB=np.clip(blur(aB.astype(np.float32),.8),0,.93)*I; hot=np.clip(sp*.55+ed*.55+wid*st2*.35,0,1)
    b0=body.astype(np.float32)/255; rim=np.clip(blur(b0,3)*(1-blur(b0,9))*2.6,0,1)*np.clip(dy/2.3,0,1)
    # 안쪽에서 솟는 긴 빛의 결
    fr=np.zeros((H,W),np.uint8); bk=np.zeros((H,W),np.uint8)
    for i in range(26):
        r0=random.Random(i*77+seed); T=t*r0.uniform(2.0,3.4)+r0.random(); k=int(T); ph=T-k; r=random.Random(i*53+k*29); x=r.uniform(-1.75,1.75); y=r.uniform(-1.6,2.3)-2.2*ph; ln=r.uniform(.55,1.7)*math.sin(math.pi*ph)**.7; wd_=r.uniform(.05,.14)*math.sin(math.pi*ph)**.5; p=C+np.array([x,y])*U*grow; b=p+np.array([0,ln*.45])*U*grow; tp=p-np.array([-x*.03,ln*.55])*U*grow; m=b+(tp-b)*.32; o=np.array([wd_*U*grow*.5,0]); poly(fr if i%4==0 else bk,[b,m-o,tp,m+o])
    dt=np.zeros((H,W),np.uint8)
    for i in range(46):
        r0=random.Random(i*19+5+seed); T=t*r0.uniform(.5,1.1)+r0.random(); k=int(T); ph=T-k; r=random.Random(i*7+k*41); p=C+np.array([r.uniform(-2.5,2.5)+.12*math.sin(t*5+i),r.uniform(-2.5,2.6)-3.0*ph])*U*grow; R=U*r.uniform(.012,.034)*(1-ph)**.4
        if r.random()<.85: cv2.circle(dt,tuple(int(v*8) for v in p),max(4,int(R*8)),255,-1,cv2.LINE_AA,3)
    return dict(a=aB,hot=hot,rim=rim*I,bk=blur(bk.astype(np.float32)/255,1.1)*I,fr=blur(fr.astype(np.float32)/255,1.1)*I,dt=dt.astype(np.float32)/255*I,out=np.maximum(uni.astype(np.float32)/255,inside),I=I,front=front,U=U)
YB,YE,YW=(1,.885,.42),(1,.965,.66),(1,1,.90)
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
def tongues(t,c,R,n,seed,r0=.55,r1=1.25,sz=1.0,lean=(-.25,-.75)):
    """바깥으로 휘어 나가며 끊어지는 불꽃 혀 (바깥, 가운데, 속)"""
    im=[np.zeros((H,W),np.uint8) for _ in range(3)]
    for i in range(n):
        q=random.Random(i*17+seed); T=t*q.uniform(1.5,2.8)+q.random(); k=int(T); ph=T-k; r=random.Random(i*613+k*31+seed); an=r.uniform(0,6.283); rad=R*(r.uniform(r0,r1)+.42*ph); p=np.array([c[0]+math.cos(an)*rad*1.25,c[1]+math.sin(an)*rad*.85]); d=np.array([math.cos(an)+lean[0],math.sin(an)*.8+lean[1]]); d/=np.hypot(*d)+1e-6; nn=np.array([-d[1],d[0]]); g=math.sin(math.pi*ph)**.7; big=r.random()<.3; L=R*(r.uniform(.45,.75) if big else r.uniform(.14,.36))*g*sz; wd=L*r.uniform(.26,.42); hk=r.choice((-1,1))*r.uniform(.4,.95); cut=ph>.5
        for im_,kl in zip(im,(1,.70,.40)):
            P0=[];P1=[]
            for u in np.linspace(0,1,15):
                q_=p+d*L*kl*(u-.25)+nn*L*kl*hk*(.30*math.sin(u*3.5)-.42*max(0,u-.5)**1.3*1.9); ww=wd*kl*.5*((1-u)**.75*(.55+.9*math.sin(min(1,u*1.7)*math.pi*.5)) if not cut else math.sin(math.pi*min(1,u*.97+.03))**1.1*.85); P0.append(q_+nn*ww); P1.append(q_-nn*ww)
            poly(im_,P0+P1[::-1])
    return [blur(a.astype(np.float32)/255,1.2) for a in im]
def inferno(s,c,R,I=1,dirx=.5):
    """몸 뒤 새하얀 속빛 → 노랑 → 주황 → 구석의 붉은빛, 그 위로 또렷한 불꽃 혀"""
    t=s.t; wx=samp(NF,XF*.22+t*150,YF*.20+t*420)-.5; wy=samp(NF,XF*.45-t*260+300,YF*.40+t*700)-.5; dx,dy=(XF-c[0])/R/1.18,(YF-c[1])/R/.92; d=np.sqrt(dx*dx+dy*dy)+wx*.55+wy*.28; st=lambda a,w_:np.clip((a-d)/w_+.5,0,1)
    x=np.ones((H,W,3),np.float32)*BB((.56,.10,.03)); x=lay(x,(.93,.33,.03),st(1.15,.55)); x=lay(x,(1,.56,.04),st(.92,.34)); x=lay(x,(1,.78,.10),st(.74,.10)); x=lay(x,(1,.93,.38),st(.60,.09)); x=lay(x,(1,1,.84),st(.44,.22))
    for sd,n,a0,a1,z in((3,46,.62,1.15,1.0),(77,60,.35,.80,.8)):
        o,m,i=tongues(t,c,R,n,sd,a0,a1,z); x=scr(x,(1,.55,.05),wide(o,22)*.45); x=lay(x,(1,.66,.06),o*.92); x=lay(x,(1,.88,.26),m); x=lay(x,(1,1,.80),i)
    return x
def embers(s,x,n,seed,dark=True):
    a=np.zeros((H,W),np.uint8); b=np.zeros((H,W),np.uint8)
    for i in range(n):
        r=random.Random(i*61+seed); T=s.t*r.uniform(.7,1.6)+r.random(); k=int(T); ph=T-k; q=random.Random(i*37+k*11+seed); p=np.array([q.uniform(-100,W+100)+q.uniform(-260,60)*ph,q.uniform(200,H+260)-q.uniform(500,1200)*ph]); r_=q.uniform(3,11)*(1-ph*.5); an=q.uniform(0,6)+ph*9; poly(a if i%3 else b,[p+np.array([math.cos(an+j*1.57),math.sin(an+j*1.57)])*r_*(1.5 if j%2 else .7) for j in range(4)])
    if dark: x=lay(x,(.30,.04,.02),b/255.)
    return scr(lay(x,(1,.93,.45),a/255.),(1,.7,.1),wide(a.astype(np.float32)/255,9)*1.2)
def twotone(x,m,l,sh,li,hi,a=1,yc=(1.0,.74,.42)):
    q=np.clip((l-.44)/.09,0,1); q=(q*q*(3-2*q))[...,None]; q2=np.clip((l-1.0)/.30,0,1)[...,None]; yl=np.clip((x[...,1]-x[...,2])*1.8*np.clip(x[...,0]*1.5-.4,0,1)-.35,0,1)[...,None]; y=(x*(BB(sh[0])*(1-yl)+BB(yc)*yl)+BB(sh[1])*(1-yl*.6))*(1-q)+(x*BB(li[0])+BB(li[1]))*q; y=y*(1-q2)+BB(hi)*q2; return x*(1-a)+y*a
