"""각성 장면 5판. python3 cut5.py 출력.mp4 | x 초… | sound"""
import sys,os,subprocess,math,random,numpy as np,cv2
HERE=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,HERE); src=open(HERE+'/ep1_post.py').read(); H0=os.path.dirname; D=863/30; ARG=sys.argv[:]
import fx,fx2; from fx2 import *
FO,FN=[],None
EDL=[('o',f,f/30) for f in range(347)]+[('n',f,(347+f)/30) for f in range(213)]+[('o',f,0) for f in range(477,570)]+[('l',f,0) for f in range(570,708)]+[('n',f,0) for f in range(213,285)]
TF_,TB_,TP_,TE_,TBK=347/30,407/30,434/30,560/30,791/30; R=lambda t:t-15.9+TE_
# ───────── 번개를 모두 Y자 갈래로
def _bolt(s,a,b,col='G',wd=5,I=1,seed=0,br=3,front=True,dis=.16,rate=15,duty=.8,via=None):
    per=7 if duty<.8 else 5; c=(s.f+seed*3)//per; age=(s.f+seed*3)%per
    if age>3 or random.Random(seed*31+c).random()>duty*.85: return
    a,b=np.array(a,float),np.array(b,float); d=b-a; l=np.hypot(*d)
    if l<20: return
    s.bt.append((a+d*random.Random(seed*7+c).uniform(0,.35),math.atan2(d[1],d[0]),min(l*.75,620),float(np.clip(l*.040,7,26)),age,seed*13+c,front))
def ages(s,L):
    for a,n,i,kd in L:
        g=s.f-a
        if kd=='Z' and 4<=g<8: g-=4; i+=5000
        if 0<=g<(3 if kd=='T' else 4): yield g,i,kd
def _arm(s,n,col='G',I=1,front=True,key=None):
    F,k=s.pj(s.X[0]); E,_=s.pj(s.X[1]); d=E-F; L=np.linalg.norm(d)+1e-6; nn=np.array([-d[1],d[0]])/L; kk=min(k,170)
    for g,i,kd in ages(s,fx.EV[key or('arm' if s.t<3.4 else 'hit' if s.t<9 else 'charge')]):
        for j in range(1+(n>2)):
            r=random.Random(i*71+j*13); sg=r.choice((-1,1)); p=F+d*r.uniform(-.2,.8)+nn*sg*kk*r.uniform(.55,1.1); s.bt.append((p,math.atan2(*(nn*sg)[::-1])+r.uniform(-1.1,1.1),kk*r.uniform(.9,1.7),kk*r.uniform(.08,.13),g,i*3+j,front)); s.dots(p,i*5+j,g,kk*.8,5)
fx.Frame.bolt=_bolt; fx.crackle_arm=_arm; fx.crackle=lambda *a,**k:None
_i=fx.Frame.__init__
def init(s,*a): _i(s,*a); s.bt=[]; s.avoid=False
fx.Frame.__init__=init
EVB=fx.sched(26.45,28.65,15,.9); EVF=fx.sched(11.6,13.4,17,1.0); EVP=fx.sched(14.6,18.5,18,.75)
def around(s,L,c,U,rx=(1.5,2.5),sz=1.0,fr=.6):
    """기운 바깥 둘레에서 파직"""
    for g,i,kd in ages(s,L):
        for j in range(2 if kd!='T' else 1):
            r=random.Random(i*91+j*17); a=r.uniform(-math.pi,0) if r.random()<.72 else r.uniform(0,math.pi); q=r.uniform(*rx); p=np.array(c)+np.array([math.cos(a)*q,math.sin(a)*q*(1.45 if math.sin(a)<0 else .95)])*U; s.bt.append((p,r.uniform(0,6.28),U*r.uniform(.75,1.5)*sz*(.7 if kd=='T' else 1),U*r.uniform(.075,.12)*sz,g,i*5+j,r.random()<fr)); s.dots(p,i*3+j,g,U*.8,5)
def frame(k):
    kind,f,_=EDL[k]; Z={'o':ZO,'n':ZN,'l':ZL}[kind]; g=f-570 if kind=='l' else f; mk='/home/claude/w/'+{'o':'mk','n':'mkb','l':'mkc'}[kind]+f'/{g:05d}.png'; m=cv2.imread(mk,-1)[...,3].astype(np.float32)/255; t=k/30; s=fx.Frame(k if kind=='n' else f,Z['M'][g],float(Z['K'][g]),Z['X'][g],m); s.sweep=None; return s,kind,f,t,m
def flashes(t,L): return max([math.exp(-(t-q)*6) for q in L if q<=t+1e-3] or [0])
def shellpos(s):
    z=min(s.X[7][2],s.X[8][2])-.35; p,k=s.pj((s.X[4][0],s.X[4][1],z+4.55)); return p,k*2.05
def rimlight(x,M,w_,a): e=np.clip(blur(1-M,w_)*2.2,0,1)*M*a; return x*(1-e[...,None]*.6)+BB((1,.93,.60))*e[...,None]*.75
def one(a):
    k,b=a; cv2.setNumThreads(1); s,kind,f,t,m=frame(k); im=cv2.imdecode(b,1); 
    if im.shape[0]!=H: im=cv2.resize(im,(W,H),interpolation=cv2.INTER_CUBIC)
    x=im[...,::-1].astype(np.float32)/255; M=cv2.resize(m,(W,H),interpolation=cv2.INTER_LINEAR); M3=M[...,None]; lm=x@BB((.3,.59,.11)); T=t; white=0; zb=0; add=0
    if kind=='o' and (f<477 or 522<=f<570):   # 예전 장면
        fx.draw(s); fx.look(s); s.avoid=f>280
        if s.sweep: (C,I)=s.sweep; d=np.hypot(XX*2-C[0],YY*2-C[1])/900; g=cv2.resize(I*np.exp(-d*d*.8),(W,H))[...,None]; im=np.clip(im.astype(np.float32)*(1+g*BB((.25,.55,.75))),0,255)
        y=s.compose(im); y=bolt_out(y,s); o=f/30
        for t0,d,z,fl in((1.55,.22,.05,0),(3.40,.26,.12,90),(17.82,.34,.14,110)):
            u=(o-t0)/d
            if 0<=u<1: y=ZB(y,z*(1-u)**1.5)+fl*(1-u)**2
        if 8.55<=o<9.0: y=y+255*((o-8.55)/.45)**2
        if 9.0<=o<9.35: y=y*0+255
        if 9.35<=o<9.75: y=y+255*(1-(o-9.35)/.4)**1.5
        return fin(k,t,y)
    s.avoid=True; n='eye' if kind=='o' and f<522 else 'land' if kind=='l' else 'face' if f<60 else 'boom' if f<87 else 'pan' if f<213 else 'back'
    if n in('land','back'):
        c,U=shellpos(s); o=f/30; kk=o-fx.TD if n=='land' else 9; I=1; g=1
        if n=='land': g=.55+.45*eo((kk+.62)/.3) if kk<0 else 1+.9*math.exp(-kk*4)+.05*sum(math.sin(math.pi*cl((kk-q)/.6))*1.2 for q in(1.75,2.9)); 
        S=shell(s,c,U,I,g,front=.30); bg=x
        if n=='land' and kk<0: r=s.rays_ink(c,300,1.0,s.f//2); bg=lay(bg,(1,.80,.35),np.full((H,W),.45,np.float32)); bg=lay(bg,(1,1,.90),r*.7)
        bg=shell_back(bg,S); hero=rimlight(x*(1.05,1.03,1.0),M,max(2,U*.045),.55); y=bg*(1-M3)+hero*M3; y=shell_front(y,S)
        if n=='land':
            ft,kq=s.pj((0,0,.15))
            for q0,RR in((0,26),(.12,38)):
                q=(kk-q0)/.95
                if 0<q<1: s.ringfloor(1+RR*eo(q),1.2*(1-q)**1.2,GOLD)
            if 0<kk<1.0: b_=math.exp(-kk*3); s.glow(ft,kq*(4+6*b_),1.0*b_,GOLD)
            if kk>0: around(s,fx.EV['land'],c,U*min(g,1.15))
            if 0<=kk<.22: u=kk/.22; zb=.10*(1-u)**1.5; add=70*(1-u)**2
            if 0<=s.f-round(fx.TD*30)<4: j=s.f-round(fx.TD*30); s.ink=(s.rays_ink(ft,(250,300,360,440)[j],1.25,s.f,1.25),(1,1,.85),(1,.70,.10),1,(1,.95,.7,.35)[j])
        else: around(s,EVB,c,U,(1.7,2.45),.8,.5)
        im2=y; s.lt={}; keep=s.ink
        if keep is not None: r,lc,fc,a1,fk=keep; bgk=y*(1-fk)+BB(fc)*fk; r=(r*a1)[...,None]; bgk=bgk*(1-r)+BB(lc)*r; y=bgk*(1-M3)+y*M3; s.ink=None
    elif n=='face':
        q=t-TF_; fl=flashes(q,(.10,.55,1.02,1.45)); hd,kh=s.pj(s.X[3]); l=np.clip(blur(1-M,9)*1.9,0,1)*.9+.50*np.exp(-((XF-250)/520)**2-((YF-1000)/700)**2)+(lm-.52)*.62+fl*.85; hero=twotone(x,M,l,((.95,.46,.40),(.085,0,.025)),((1.12,1.02,.62),(.20,.13,.02)),(1,.985,.70)); g=lm[...,None]; bg=np.clip((x-g)*1.2+g,0,1)*BB((.60,.36,.72)); bg=scr(bg*(1-.55*fl),(1,.70,.10),np.clip(fl*1.0+wide(M,60)*.55,0,1)); r=s.streaks(-1.45,3,46,4200); bg=lay(bg,(1,.93,.55),r*(.25+.6*fl)); y=bg*(1-M3)+hero*M3
        for g_,i,kd in ages(s,EVF):
            for j in range(2): r=random.Random(i*41+j); sd=(-1,1)[(i+j)%2]; p=np.array([960+sd*r.uniform(560,860),r.uniform(120,900)]); s.bt.append((p,r.uniform(0,6.28),r.uniform(240,470),r.uniform(20,32),g_,i*3+j,r.random()<.6)); s.dots(p,i+j*7,g_,200,6)
        u=(q-1.74)/.26
        if u>0: gy=(y@BB((.3,.59,.11)))[...,None]; y=y*(1-cl(u*2))+(gy*.45+.52)*cl(u*2); add=170*cl(u)**2; r=s.streaks(1.5708,9,60,5200); y=lay(y,(1,1,.96),r*cl(u*2)*.8)
    elif n=='boom':
        q=t-TB_; ch,kc=s.pj(s.X[4]); F,_=s.pj(s.X[0]); j=int(round(q*30)); l=np.clip(blur(1-M,max(4,kc*.12))*2.6,0,1.2)+(lm-.8)*.5; hero=twotone(x,M,l,((.55,.20,.20),(.10,.01,.03)),((1.0,.75,.35),(.25,.14,.02)),(1,.97,.62)); fc=(1,.86,.26); bg=np.ones((H,W,3),np.float32)*BB(fc); d=np.hypot(XF-ch[0],YF-ch[1])/900; bg=lay(bg,(1,1,.90),np.exp(-d*d*1.6)); r=s.rays_ink(ch,(200,260)[j%2],1.4,j//2+3,1.5); bg=lay(bg,(1,1,.92),r*.95); bg=lay(bg,(1,.52,.04),s.rays_ink(ch,620,.55,j//2+90,1.2)*.75); y=bg*(1-M3)+hero*M3
        s.wave(F,60+2700*eo(q/.7),230,.9*(1-cl(q/.8)),GOLD,True); s.glow(ch,kc*7,.55,GOLD,rays=1.2,front=False,seed=6)
        for i in range(9): r=random.Random(i*7+j//4*31); an=i/9*6.28+r.uniform(-.3,.3); s.bt.append((np.array(ch)+np.array([math.cos(an),math.sin(an)])*kc*r.uniform(2.0,3.4),an,r.uniform(380,820),r.uniform(22,40),j%4,i*11+j//4,r.random()<.45))
        zb=.18*math.exp(-q*9); add=80*math.exp(-q*8)+255*cl((q-.66)/.22)**2
    elif n=='pan':
        q=t-TP_; hp=q-3.02; ch,kc=s.pj(s.X[4]); mm=cv2.moments(m); cx=(mm['m10']/max(1,mm['m00'])*2,mm['m01']/max(1,mm['m00'])*2) if mm['m00']>10 else (960,540); fl=flashes(q,(.75,1.55,2.3,3.02)); e=math.exp(-max(0,hp)*2.2) if hp>0 else 0
        bg=inferno(s,(cx[0]*.7+960*.3,cx[1]*.6+620*.4),900+520*e+150*fl); bg=lay(bg,(1,.99,.76),np.clip(wide(M,58)*1.35,0,.95)); hx=cl(hp/.12); Mo=cv2.warpAffine(M,np.float32([[1,0,-26],[0,1,30]]),(W,H),borderMode=cv2.BORDER_REPLICATE); l=np.clip(blur(1-M,34)*1.95,0,1.2)+np.clip(blur(1-Mo,20)*1.35,0,.9)*M+(np.clip(lm,0,.8)-.62)*.34+fl*.42
        hero=twotone(x,M,l,((.86+.12*hx,.34+.24*hx,.27+.18*hx),(.085,0,.02)),((1.10,1.0,.50),(.20,.14,.01)),(1,.98,.62),1,(.98+.06*hx,.47+.36*hx,.16+.14*hx)); y=bg*(1-M3)+hero*M3; y=scr(y,(1,.60,.08),np.clip(wide(1-M,60)*.34,0,.42)*M); y=embers(s,y,70,3)
        if .25<q<2.7: s.arcs(np.array(cx),520,3,1.5,5,1.15,.35)
        for g_,i,kd in ages(s,EVP): r=random.Random(i*43); p=np.array([r.choice((r.uniform(120,560),r.uniform(1360,1800))),r.uniform(120,960)]); s.bt.append((p,r.uniform(0,6.28),r.uniform(260,520),r.uniform(20,32),g_,i*3,r.random()<.6))
        if q<.30: add=255*(1-q/.30)**1.4
        if 0<=hp<.4: zb=.13*(1-hp/.4)**1.6; add=120*(1-hp/.4)**2.5; s.wave(s.pj(s.X[3])[0],100+1900*eo(hp/.4),240,.9*(1-hp/.4),GOLD,True)
    else:   # 눈
        o=f/30; q=o-16.32; bg=inferno(s,(960,600),980); bg=lay(bg,(1,.985,.72),np.clip(wide(M,40)*1.0,0,.9)); fl=math.exp(-q*4) if q>=0 else 0; l=np.clip(blur(1-M,16)*2.1,0,1.15)+(lm-.50)*.75+fl*.6; hero=twotone(x,M,l,((1.0,.60,.47),(.06,0,.02)),((1.08,1.02,.72),(.12,.08,.01)),(1,.98,.66),1,(1.04,.82,.32)); y=bg*(1-M3)+hero*M3; y=embers(s,y,46,8); 
        if 0<=q<.16: zb=.05*(1-q/.16); add=60*(1-q/.16)**2
        for g_,i,kd in ages(s,fx.sched(16.0,17.35,21,.8)): r=random.Random(i*47); p=np.array([r.choice((r.uniform(80,380),r.uniform(1540,1840))),r.uniform(120,900)]); s.bt.append((p,r.uniform(0,6.28),r.uniform(240,460),r.uniform(18,30),g_,i*3,True))
    s.lt={}; s.fl=None; s.ink=None; y=s.compose(np.clip(y,0,1.0)[...,::-1]*255); y=bolt_out(y,s); 
    if zb>.004: y=ZB(y,zb)
    return fin(k,t,y+add)
def bolt_out(y,s):
    if not s.bt: return y
    if s.avoid: s.bt=[(p,an,l,wd,g,sd,False if s.m[int(np.clip(p[1]/2,0,h-1)),int(np.clip(p[0]/2,0,w-1))]>.3 else fr) for p,an,l,wd,g,sd,fr in s.bt]
    a=bolts(s,s.bt); M=cv2.resize(s.m,(W,H)); x=y[...,::-1]/250.; 
    if a[2].max()>0: b=bolt_draw(x,a[2],a[3]); x=b*(1-M[...,None])+x*M[...,None]
    return bolt_draw(x,a[0],a[1])[...,::-1]*250
def ZB(im,k,cx=960,cy=540):
    im=im.astype(np.float32); a=im.copy()
    for i in range(1,7): z=1+k*i/6; a+=cv2.warpAffine(im,np.float32([[z,0,cx*(1-z)],[0,z,cy*(1-z)]]),(W,H),borderMode=cv2.BORDER_REPLICATE)
    return a/7
exec(src[src.index('import sys,os'):src.index('mix=np.zeros')].replace("H=os.path.dirname(os.path.abspath(__file__)); J=H+'/..'; R=H+'/../../..'; SR=48000; D=23.6;","J=HERE+'/..'; RT=HERE+'/../../..'; SR=48000;"),globals()) if 1 else None
F=lambda s:ImageFont.truetype(J+'/fonts/DoHyeon-Regular.ttf',s)
def fin(k,t,x):
    o=np.clip(x,0,255).astype(np.uint8)
    for i,(a,l,tx,sz,wt) in enumerate(V):
        nx=V[i+1][0]-.04 if i+1<len(V) else 99
        if a-.03<=t<min(a+l+.22,nx): p=Image.fromarray(o[...,::-1]); d=ImageDraw.Draw(p); d.text((960,130 if i==4 else 960),tx,font=F(sz),fill=(255,255,255) if wt else (255,240,176),anchor='mm',stroke_width=11,stroke_fill=(18,16,26)); o=np.asarray(p)[...,::-1].copy()
    return k,cv2.imencode('.jpg',o,[1,97])[1]
# ───────── 소리
def trim(i,at=1.0,ptc=1.0):
    a=load(f'{RT}/jobs/hero-01-ep1/voice/voice_{i:02d}.wav')[:,0]
    if at!=1 or ptc!=1: a=np.frombuffer(subprocess.run(['ffmpeg','-v','error','-f','f32le','-ar',str(SR),'-ac','1','-i','-','-af',f'asetrate={int(SR*ptc)},aresample={SR},atempo={at/ptc:.4f}','-f','f32le','-'],input=a.tobytes(),capture_output=True).stdout,np.float32).copy()
    e=np.convolve(np.abs(a),np.ones(480)/480,'same'); q=np.where(e>.012*max(1,e.max()/.2))[0]; a=a[max(0,q[0]-900):q[-1]+2400]; return a/np.abs(a).max()
v1,v2,v3,v4,v5,v6=trim(1)*.85,trim(2)*.62,trim(3)*.85,trim(4,1.13)*.85,trim(5)*.85,trim(2,.80,.97)*.70
_e=np.convolve(np.abs(v5),np.ones(1200)/1200,'same'); _z=np.where(_e[int(.3*SR):int(1.3*SR)]<.10*_e.max())[0]; gp=(_z.max()+int(.3*SR))/SR; t5=R(16.36)-gp
VO=[(.08,v1),(2.42,v2),(7.72,v3),(9.42,v4),(12.55,v6),(t5,v5)]; TX=[('저것도 결국, 한 대임.',92,0),('으아아아!',120,1),('셋.',150,1),('팔 하나에, 다 안 들어감.',92,0),('으아아아아!!',140,1),('그래서, 넘쳤음.',112,0)]
V=[(t,min(len(a)/SR,1.05) if i==2 else min(len(a)/SR,.98) if i==4 else len(a)/SR,*TX[i]) for i,(t,a) in enumerate(VO)]
def sound():
    global mix,NS,rng
    g=globals(); NS=int(D*SR); rng=np.random.RandomState(3); mix=np.zeros((NS,2)); g.update(mix=mix,NS=NS,rng=rng); a=src.index('def put('); b=src.index('# 효과음'); exec(src[a:b],g); a=src.index('def snap('); exec(src[a:src.index('G_=dict')],g)
    L=src[src.index('hum=T(9.0)'):src.index("for t in(12.36,12.58)")].replace("put(riser(2.75),9.55,.75); put(shimmer(2.8),9.5,.22)","put(riser(3.9),9.6,.8); put(shimmer(3.9),9.5,.22)").replace('range(9): put(whoosh(.55,300,4200,.8),9.6','range(12): put(whoosh(.55,300,4200,.8),9.6'); exec(L,g)
    for t in(TF_+.10,TF_+.55,TF_+1.02,TF_+1.45): put(boom(.6,130,44,.6),t,.75); put(zap(.3),t,.6); put(whoosh(.4,300,4200,.10),t,.45)
    B=TB_+.01; put(boom(3.6,150,26,1.4),B,1.5); put(zap(1.2),B,1.5); put(zap(.9),B+.13,1,.4); put(whoosh(1.5,150,5200,.10),B,1.1)
    pan=T(4.2); fire=(band(rng.randn(len(pan)),90,900)*(.75+.25*np.sin(pan*31)*np.sin(pan*7.3))+low(rng.randn(len(pan)),150)*1.3+band(rng.randn(len(pan))*(rng.rand(len(pan))>.9985)*14,1200,7000)*.8)*.34*np.clip(pan*5,0,1); put(fire,TP_)
    for q in(.35,1.1,1.9): put(whoosh(.9,200,2600,.5),TP_+q,.35,(-1)**int(q*2)*.6)
    for q in(.75,1.55,2.3): put(boom(.6,110,40,.4),TP_+q,.5)
    put(riser(1.1),TP_+1.92,.45); h=TP_+3.02; put(boom(2.4,140,30,1.2),h,1.25); put(zap(.8),h,1.1); put(whoosh(.9,250,6000,.08),h,1.0); put(shimmer(1.4),h,.3)
    put(fire[:int(1.4*SR)]*.6,TE_); put(boom(1.0,90,42,.4),R(16.34),.8); put(zap(.4),R(16.34),.8)
    put(riser(1.2),R(16.65),.45); put(boom(3.2,120,26,1.3),R(17.82),1.25); put(zap(1.1),R(17.84),1.2); put(whoosh(1.4,140,3600,.12),R(17.84),.8); put(whoosh(.75,150,1800,.95),R(18.92),.8); put(boom(2.6,110,28,1.2),R(19.62),1.2); put(zap(.8),R(19.64),1.1); put(whoosh(1.6,120,900,.12),R(19.65),.7)
    for q in(1.75,2.9): put(boom(.7,90,40,.2),R(19.62+q),.5); put(whoosh(.8,200,1800,.3),R(19.62+q),.4)
    put(whoosh(.7,200,2400,.6),TBK-.35,.6)
    au=T(D-R(19.7)); hu=(np.sin(2*np.pi*(98+6*np.sin(au*5))*au)*.35+np.sin(2*np.pi*147*au+np.sin(au*17))*.18)*(.7+.3*np.sin(au*23)); put((band(rng.randn(len(au)),140,1100)*(.7+.3*np.sin(au*27)*np.sin(au*5.3))*.24+hu*.16)*np.clip(au*4,0,1),R(19.7))
    ev=[(f/30,k,g_) for key,g_ in(('arm',.45),('hit',.75)) for f,_,_,k in fx.EV[key]]+[(f/30,k,.85) for f,_,_,k in fx.EV['charge'] if f<347]+[(R(f/30),k,.95) for f,_,_,k in fx.EV['land']]+[(f/30,k,g_) for E,g_ in((EVF,.9),(EVP,.6),(EVB,.95)) for f,_,_,k in E]
    for t0,kd,g_ in ev:
        pn=rng.uniform(-.65,.65)
        for q in {'P':(0,.042,.085),'T':(0,),'Z':(0,.035,.075,.120,.150,.205)}[kd]: put(snap(g_*rng.uniform(.65,1.2)),t0+q+rng.uniform(-.006,.006),1,pn)
        if kd!='T': put(zap(.16 if kd=='P' else .24),t0,.40*g_,pn)
    ir=rng.randn(int(1.4*SR),2)*np.exp(-T(1.4)*4.5)[:,None]; ir/=np.sqrt((ir**2).sum(0)); mix=mix+np.stack([fftconvolve(mix[:,c],ir[:,c])[:NS] for c in(0,1)],1)*.22; vo=np.zeros(NS)
    for t,a in VO: j=int(t*SR); vo[j:j+len(a)]+=a
    j=int(12.55*SR); w6=np.zeros(NS); w6[j:j+len(v6)]=v6; vo+=fftconvolve(w6,ir[:,0])[:NS]*.30
    m=load(RT+'/music/heroic_age.mp3',2); st=int((52.65-B)*SR); mu=m[st:st+NS].copy(); ti=np.arange(NS)/SR; le=np.sqrt(low((mu**2).mean(1),.6,1)+1e-6); gain=np.where(ti<B-.04,np.clip(.085/np.maximum(le,.02),.5,2.6),1.0); gain=low(gain-gain[0],3,1)+gain[0]; gain=np.where(ti<B-.04,gain,1.0); env=np.interp(ti,[0,.4,3.35,3.6,7.6,7.9,9.0,9.4,12.9,13.3,B-.04,B+.02,D-.9,D],[.4,1,1,.8,.75,.4,.4,.8,.95,.5,.45,1.15,1.15,0]); vd=np.convolve(np.abs(vo),np.ones(4800)/4800,'same'); mu*=(gain*env*(1-.42*np.clip(vd/.05,0,1)))[:,None]*.75
    out=mix*.42*(1-.35*np.clip(vd/.05,0,1))[:,None]+mu+vo[:,None]; out=np.tanh(out*1.05); out[-int(.5*SR):]*=np.linspace(1,0,int(.5*SR))[:,None]
    subprocess.run(['ffmpeg','-y','-v','error','-f','f32le','-ar',str(SR),'-ac','2','-i','-','-af','loudnorm=I=-14:TP=-2:LRA=11,volume=-1.3dB,alimiter=limit=0.74:level=false,aresample=48000',WV_],input=out.astype(np.float32).tobytes()); print('소리(초당)',[round(20*np.log10(np.sqrt((out[i*SR:(i+1)*SR]**2).mean())+1e-6)) for i in range(28)]); print('대사',[(a[2],round(a[0],2),round(a[0]+a[1],2)) for a in V])
WV_='/home/claude/w/ep1v5.wav'; ld=lambda p:{k:v for k,v in np.load(p).items()}; ZO=ld('/home/claude/w/meta.npz'); ZN=ld('/home/claude/w/metab.npz'); ZL=ld('/home/claude/w/metac.npz') if os.path.exists('/home/claude/w/metac.npz') else None
def reader():
    co=cv2.VideoCapture(HERE+'/../awake_plate2.mp4'); cn=cv2.VideoCapture(HERE+'/../awake_new.mp4'); cc=cv2.VideoCapture(HERE+'/../awake_land.mp4'); po=pn=pl=-1; want={int(float(q)*30) for q in ARG[2:]} if ARG[1]=='x' else None
    for k,(kd,f,_) in enumerate(EDL):
        if kd=='o':
            while po<f: ok,im=co.read(); po+=1
            fr=f'/home/claude/w/fixr/{f:05d}.jpg'; im=cv2.imread(fr) if os.path.exists(fr) else im
        elif kd=='l':
            while pl<f-570: ok,im=cc.read(); pl+=1
        else:
            while pn<f: ok,im=cn.read(); pn+=1
        if want is None or k in want: yield k,cv2.imencode('.jpg',im,[1,98])[1]
if __name__=='__main__':
    if ARG[1]=='sound': sound(); sys.exit()
    from multiprocessing import Pool; X=ARG[1]=='x'
    P=None if X else subprocess.Popen(['ffmpeg','-y','-v','error','-f','image2pipe','-c:v','mjpeg','-framerate','30','-i','-','-i',WV_,'-map','0:v','-map','1:a','-c:v','libx264','-crf','15','-preset','fast','-pix_fmt','yuv420p','-color_range','tv','-vf','scale=in_range=pc:out_range=tv','-c:a','aac','-b:a','192k','-movflags','+faststart','-shortest',ARG[1]],stdin=subprocess.PIPE); n=0
    with Pool(2) as pool:
        for k,b in pool.imap(one,reader(),chunksize=2):
            if X: open(f'/home/claude/w/p_{k:04d}.jpg','wb').write(b.tobytes())
            else: P.stdin.write(b.tobytes())
            n+=1
    if P: P.stdin.close(); print(n,P.wait())
