"""팝콘 히어로 시험 장면 '능력 검사' : 배경·인물 그림을 따로 움직여 영상으로 만든다.
python3 scene.py plan | frames t1 t2.. | render k n | audio"""
import cv2, numpy as np, wave, sys, os, math, subprocess, random
from PIL import Image, ImageDraw, ImageFont
HERE=os.path.dirname(os.path.abspath(__file__)); J=os.path.dirname(HERE); W0='/home/claude/w'; OUT=W0+'/out'; os.makedirs(OUT,exist_ok=True)
W,H,FPS,SR=1920,1080,30,48000
FB=W0+'/fonts/BlackHanSans-Regular.ttf'; FD=W0+'/fonts/DoHyeon-Regular.ttf'; FJ=W0+'/fonts/Jua-Regular.ttf'
# ───────── 목소리와 시간표
def voice(i):
    w=wave.open(f'{J}/voice/voice_{i:02d}.wav'); a=np.frombuffer(w.readframes(-1),'<i2').astype(np.float32)/32768
    n=int(SR*.01); e=np.sqrt((a[:len(a)//n*n].reshape(-1,n)**2).mean(1)); on=e>.010; k=np.where(on)[0]
    keep=[];run=0;lim=22 if i not in(9,) else 16
    for j in range(max(0,k[0]-3),min(len(on),k[-1]+8)):
        run=0 if on[j] else run+1
        if run<=lim: keep.append(j)
    seg=[a[j*n:(j+1)*n] for j in keep]; o=[seg[0]]
    for p,(x,y) in enumerate(zip(keep,keep[1:])):
        s=seg[p+1].copy()
        if y!=x+1: s[:240]*=np.linspace(0,1,240)
        o.append(s)
    v=np.concatenate(o); r=np.sqrt((v[np.abs(v)>.01]**2).mean()); return np.clip(v*(.13/r),-.97,.97)
V={i:voice(i) for i in range(1,20)}
TXT={1:'나 초능력 생겼다!',2:'그것도 우리 학교에서 딱 다섯 명만!',3:'320! 다음 학생.',4:'510! 좋아요, 다음.',5:'비켜 봐. 이런 건 내가 보여 줄게.',
6:'이, 2,400?! 현역 히어로급이에요!',7:'봤냐? 나 이제 히어로야.',8:'드디어 내 차례.',9:'제발, 제발, 제발!',10:'능력 반응, 있습니다!',11:'있대! 나 능력 있대!',
12:'출력은...',13:'...0이네요.',14:'...네?',15:'푸하하하! 0? 그럼 그냥 없는 거잖아!',16:'잠깐만요! 하아압!',17:'힘내라, 0!',18:'그땐 아무도 몰랐어. 기계가 고장 난 게 아니라,',19:'재는 방향이 틀렸다는 걸.'}
WHO={1:'P',2:'P',8:'N',9:'P',11:'P',14:'P',16:'P',18:'N',19:'N',5:'T',7:'T',15:'T',17:'T'}
# (장면, 대사, 앞 여유, 뒤 여유)
PLAN=[('hook',1,.12,.22),('line',2,.05,.2),('girl',3,.55,.12),('boy',4,.5,.12),('smug1',5,.08,.12),('taeo',6,.95,.15),('smug2',7,.08,.25),
('hope',8,.15,.2),('touch',9,.15,.35),('ok',10,.35,.12),('joy',11,.05,.15),('exam',12,.12,.1),('zero',13,1.25,.35),('blank',14,.45,.75),
('laugh',15,.05,.1),('pose',16,.1,1.35),('slap',17,.1,.45),('arm',18,.25,.12),('arm2',19,.05,.9),('title',0,1.9,0)]
S=[];t=0
for n,l,a,b in PLAN:
    d=a+(len(V[l])/SR if l else 0)+b; d=round(d*FPS)/FPS; S.append(dict(n=n,l=l,a=a,t0=t,d=d)); t+=d
TOTAL=t; NF=round(TOTAL*FPS); T0={s['n']:s['t0'] for s in S}
env=np.zeros(NF+2)
for s in S:
    if s['l']:
        v=V[s['l']]; f0=round((s['t0']+s['a'])*FPS)
        for k in range(int(len(v)/SR*FPS)+1):
            q=v[int(k*SR/FPS):int((k+1)*SR/FPS)]
            if len(q) and f0+k<len(env): env[f0+k]=min(1,np.sqrt((q**2).mean())/.16)
# ───────── 그림
def key(n):
    im=cv2.imread(f'{J}/img/{n}.jpg').astype(np.float32)
    if n=='pBLANK2':   # 볼의 반창고를 원래 그림에서 가져온다
        o=cv2.imread(f'{J}/img/pBLANK.jpg').astype(np.float32); m=np.zeros(im.shape[:2],np.float32); m[212:244,536:576]=1; m=cv2.GaussianBlur(m,(0,0),2)[...,None]; im=im*(1-m)+np.roll(o,-2,0)*m
    b,g,r=im[...,0],im[...,1],im[...,2]; m=np.maximum(b,r); ex=g-m
    al=1-np.clip((ex-30)/110,0,1); al=np.where(ex>140,0,al); g2=np.minimum(g,m+6); im=np.dstack([b,g2,r]); im[al<.99]*=.75
    al=cv2.GaussianBlur(al.astype(np.float32),(0,0),.6)
    return im,al
SP={}
def sprite(n,crop=None):
    if n in SP: return SP[n]
    src=n.split(':')[0]; im,al=key(src)
    if ':' in n: x0,x1=crop; im=im[:,x0:x1]; al=al[:,x0:x1]
    ys,xs=np.where(al>.5); SP[n]=dict(c=np.dstack([im*al[...,None],al*255]).astype(np.float32),l=xs.min(),r=xs.max(),t=ys.min(),b=ys.max()); return SP[n]
MOUTH={'iCALM':(496,172,26),'pBLANK2':(509,240,24),'tSLAP':(425,208,34),'tSMUG':(431,306,40),'pHOPE2':(409,338,34)}
def talk(n,a):
    s=sprite(n)
    if a<.18 or n not in MOUTH: return s
    lv=1 if a<.5 else 2; k=f'{n}#{lv}'
    if k in SP: return SP[k]
    x,y,w=MOUTH[n]; c=s['c'].copy(); sk=np.median(c[y-w:y+int(w*.5),x-w:x+w].reshape(-1,4),0)
    big=4; pad=int(w*1.3); roi=c[y-pad:y+pad,x-pad:x+pad].copy(); R=cv2.resize(roi,None,fx=big,fy=big,interpolation=cv2.INTER_CUBIC); q=pad*big
    m=np.zeros(R.shape[:2],np.float32); cv2.ellipse(m,(q,q),(int(w*1.0*big),int(w*.46*big)),0,0,360,1,-1); m=cv2.GaussianBlur(m,(0,0),w*.1*big)[...,None]; R=R*(1-m)+sk*m
    ax=(int(w*(.42 if lv==1 else .5)*big),int(w*(.2 if lv==1 else .4)*big)); o=(q,q+int(w*.06*big))
    cv2.ellipse(R,o,(ax[0]+big*2,ax[1]+big*2),0,0,360,(18,16,24,255),-1,cv2.LINE_AA); cv2.ellipse(R,o,ax,0,0,360,(38,30,110,255),-1,cv2.LINE_AA)
    mm=np.zeros(R.shape[:2],np.uint8); cv2.ellipse(mm,o,ax,0,0,360,255,-1); L=R.copy()
    cv2.rectangle(L,(o[0]-ax[0],o[1]-ax[1]),(o[0]+ax[0],o[1]-ax[1]+int(w*.13*big)),(245,245,245,255),-1); cv2.ellipse(L,(o[0],o[1]+ax[1]),(int(ax[0]*.6),int(ax[1]*.6)),0,0,360,(95,95,225,255),-1,cv2.LINE_AA)
    R[mm>0]=L[mm>0]; c[y-pad:y+pad,x-pad:x+pad]=cv2.resize(R,(2*pad,2*pad),interpolation=cv2.INTER_AREA)
    SP[k]={**s,'c':c}; return SP[k]
BG={}
def bg(n):
    if n not in BG: BG[n]=cv2.resize(cv2.imread(f'{J}/img/{n}.jpg'),(W,H),interpolation=cv2.INTER_LANCZOS4)
    return BG[n]
def cam(cx=960,cy=540,z=1,sx=0,sy=0,rot=0):
    c,s=math.cos(math.radians(rot))*z,math.sin(math.radians(rot))*z
    return np.array([[c,-s,960+sx-c*cx+s*cy],[s,c,540+sy-s*cx-c*cy],[0,0,1.]])
def back(n,C,blur=0):
    b=bg(n)
    if blur: b=BG.setdefault((n,blur),cv2.GaussianBlur(b,(0,0),blur))
    return cv2.warpAffine(b,C[:2],(W,H),flags=cv2.INTER_CUBIC,borderMode=cv2.BORDER_REFLECT).astype(np.float32)
def put(F,s,C,x,y,h,rot=0,sq=1,flip=False,shadow=True,ax=None,alpha=1,add=None):
    """발(그림 아래 가운데)을 (x,y)에, 키 h 로. sq<1 이면 납작"""
    k=h/(s['b']-s['t']); px=(s['l']+s['r'])/2 if ax is None else ax; f=-1 if flip else 1
    A=np.array([[k*f/sq**.5,0,-px*k*f/sq**.5],[0,k*sq,-s['b']*k*sq],[0,0,1.]]); r=math.radians(rot); R=np.array([[math.cos(r),-math.sin(r),x],[math.sin(r),math.cos(r),y],[0,0,1.]])
    M=C@R@A
    if shadow:
        p=C@np.array([x,y-6,1]); z=C[0,0]; hw=(s['r']-s['l'])*k*.42
        L=np.zeros((H//4,W//4),np.float32); cv2.ellipse(L,(int(p[0]/4),int(p[1]/4)),(max(1,int(hw*z/4)),max(1,int(h*.03*z/4))),0,0,360,1,-1); L=cv2.resize(cv2.GaussianBlur(L,(0,0),4),(W,H)); F*=1-.33*L[...,None]
    c=s['c']; hh,ww=c.shape[:2]; P=(M@np.array([[0,ww,0,ww],[0,0,hh,hh],[1,1,1,1.]]))[:2]
    x0,y0=np.maximum(np.floor(P.min(1)).astype(int),0); x1=min(W,int(P[0].max())+1); y1=min(H,int(P[1].max())+1)
    if x1<=x0 or y1<=y0: return F
    M2=M.copy(); M2[0,2]-=x0; M2[1,2]-=y0; sc=np.hypot(M[0,0],M[1,0])
    if sc<.7:
        kk='mip'
        if kk not in s: s[kk]=cv2.resize(c,None,fx=.5,fy=.5,interpolation=cv2.INTER_AREA)
        c=s[kk]; M2=M2@np.diag([2,2,1.])
    w=cv2.warpAffine(c,M2[:2],(x1-x0,y1-y0),flags=cv2.INTER_CUBIC if sc>1 else cv2.INTER_LINEAR); a=np.clip(w[...,3:]/255,0,1)*alpha; q=w[...,:3]*alpha
    if add is not None: q=q+np.array(add,np.float32)*a
    F[y0:y1,x0:x1]=F[y0:y1,x0:x1]*(1-a)+np.maximum(q,0); return F
# ───────── 효과
def ease(x): x=min(1,max(0,x)); return 1-(1-x)**3
def pop(x): x=min(1,max(0,x)); return 1+2.7*(x-1)**3+1.7*(x-1)**2
TC={}
def text(F,s,x,y,size,font=FB,col=(255,255,255),st=8,sc=(20,22,34),scale=1,rot=0,alpha=1,glow=None):
    k=(s,size,font,col,st,sc)
    if k not in TC:
        f=ImageFont.truetype(font,size); l,tt,r,b=f.getbbox(s,stroke_width=st); im=Image.new('RGBA',(r-l+40,b-tt+40)); ImageDraw.Draw(im).text((20-l,20-tt),s,font=f,fill=col+(255,),stroke_width=st,stroke_fill=sc+(255,)); a=np.array(im).astype(np.float32); al=a[...,3:]/255
        TC[k]=dict(c=np.dstack([a[...,2::-1]*al,a[...,3]]))
    c=TC[k]['c']; hh,ww=c.shape[:2]; M=cv2.getRotationMatrix2D((ww/2,hh/2),-rot,scale); M[0,2]+=x-ww/2; M[1,2]+=y-hh/2
    w=cv2.warpAffine(c,M,(W,H),flags=cv2.INTER_LINEAR if scale>.7 else cv2.INTER_AREA); a=w[...,3:]/255*alpha
    if glow:
        g=cv2.GaussianBlur(cv2.resize(a,(W//4,H//4)),(0,0),7); F+=cv2.resize(g,(W,H))[...,None]*np.array(glow[::-1],np.float32)*.9
    F*=1-a; F+=w[...,:3]*alpha; return F
YY,XX=np.mgrid[0:H//2,0:W//2].astype(np.float32)*2
def rays(F,c1,c2,t,cx=960,cy=560,n=14,mix=1):
    th=np.arctan2(YY-cy,XX-cx)/math.pi*n+t*1.2; m=np.clip(np.sin(th*math.pi)*6+.5,0,1); d=np.clip(np.hypot(XX-cx,YY-cy)/1100,0,1)
    im=(m[...,None]*np.array(c1[::-1])+(1-m[...,None])*np.array(c2[::-1])).astype(np.float32); im=im+(1-d[...,None])*55
    F[:]=F*(1-mix)+cv2.resize(im.astype(np.float32),(W,H))*mix; return F
def lines(F,t,cx=960,cy=540,r0=520,n=70,col=(255,255,255),a=.8,seed=0):
    rnd=random.Random(int(t*15)+seed*999); L=np.zeros((H,W),np.uint8)
    for _ in range(n):
        th=rnd.random()*6.283; r=r0*(1+rnd.random()*.5)*(1+.35*abs(math.cos(th))); w=.006+rnd.random()*.012; p=[(cx+math.cos(th)*r,cy+math.sin(th)*r)]+[(cx+math.cos(th+u)*1500,cy+math.sin(th+u)*1500) for u in(-w,w)]; cv2.fillPoly(L,[np.array(p,np.int32)],255,cv2.LINE_AA)
    m=(L.astype(np.float32)/255*a)[...,None]; F*=1-m; F+=m*np.array(col[::-1],np.float32); return F
def ring(F,x,y,p,rmax,col,th=26,flat=1):
    if not 0<p<1: return F
    L=np.zeros((H,W),np.uint8); r=rmax*ease(p); cv2.ellipse(L,(int(x),int(y)),(int(r),int(r*flat)),0,0,360,255,max(1,int(th*(1-p))),cv2.LINE_AA); m=L.astype(np.float32)/255*(1-p)
    g=cv2.resize(cv2.GaussianBlur(cv2.resize(m,(W//4,H//4)),(0,0),5),(W,H)); F+=(m*.8+g*1.2)[...,None]*np.array(col[::-1],np.float32); return F
def glow(F,x,y,r,col,a):
    g=np.exp(-((XX-x)**2+(YY-y)**2)/(2*r*r))*a; F+=cv2.resize(g,(W,H))[...,None]*np.array(col[::-1],np.float32); return F
def bolts(F,x,y,t,n,R,col=(110,190,255)):
    rnd=random.Random(int(t*20)); L=np.zeros((H,W),np.uint8)
    for _ in range(n):
        th=rnd.random()*6.283; p=[(x,y)]; 
        for i in range(1,7): r=R*i/6*(.7+rnd.random()*.5); u=th+(rnd.random()-.5)*.7; p.append((x+math.cos(u)*r,y+math.sin(u)*r*.8))
        cv2.polylines(L,[np.array(p,np.int32)],False,255,rnd.choice([3,5,8]),cv2.LINE_AA)
    m=L.astype(np.float32)/255; g=cv2.resize(cv2.GaussianBlur(cv2.resize(m,(W//4,H//4)),(0,0),6),(W,H)); F+=g[...,None]*np.array(col[::-1],np.float32)*2.4; m=m[...,None]; F[:]=F*(1-m)+255*m; return F
def shake(t,a): return a*math.sin(t*71),a*math.cos(t*57)
# 벽 화면 (603,175)-(1474,641)
SX,SY=1038,408
def screen(F,C,label,num=None,col=(110,225,255),bar=None,big=1.0,numsize=300):
    z=C[0,0]; p=C@np.array([SX,SY,1]); X=lambda x,y:(p[0]+(x-SX)*z,p[1]+(y-SY)*z)
    a=X(622,194); b=X(1455,622); cv2.rectangle(F,(int(a[0]),int(a[1])),(int(b[0]),int(b[1])),tuple(int(c*.75) for c in col[::-1]),max(1,int(3*z)),cv2.LINE_AA)
    q=X(SX,248); text(F,label,q[0],q[1],64,FD,col,0,scale=z)
    if num is not None: q=X(SX,428); text(F,num,q[0],q[1],numsize,FB,(255,255,255),0,scale=z*big,glow=col)
    if bar is not None:
        a=X(690,575); b=X(1386,600); cv2.rectangle(F,(int(a[0]),int(a[1])),(int(b[0]),int(b[1])),(88,62,44),-1); cv2.rectangle(F,(int(a[0]),int(a[1])),(int(a[0]+(b[0]-a[0])*min(1,bar)),int(b[1])),col[::-1],-1)
    return F
PLATE=.934
def pedestal(F,C,x,y,hand,lit=0):
    s=sprite('xPED'); put(F,s,C,x,y,hand/PLATE); 
    if lit>0: p=C@np.array([x,y-hand,1]); glow(F,p[0],p[1],110*C[0,0],(90,220,255),lit)
    return F
def toucher(F,C,n,px,fy,hand,frac,edge,t,reach,right=True,add=None):
    """손끝이 측정판에 닿게 세운다"""
    s=sprite(n); h=hand/frac; k=h/(s['b']-s['t']); half=(s['r']-s['l'])/2*k; x=px-half+edge if right else px+half-edge; off=(1-ease(reach))*150*(-1 if right else 1)
    return put(F,s,C,x+off,fy,h,sq=1+.012*math.sin(t*9),add=add)
def st(n): return next(s for s in S if s['n']==n)
def lineup(i):
    s=sprite('xLINE'); 
    if 'LN0' not in SP:
        al=s['c'][...,3].max(0)>120; xs=np.where(al)[0]; cuts=np.split(xs,np.where(np.diff(xs)>8)[0]+1); cuts=[c for c in cuts if len(c)>60]; assert len(cuts)==3,len(cuts)
        for q,c in enumerate(cuts):
            cc=s['c'][:,max(0,c[0]-4):c[-1]+5].copy(); ys,x2=np.where(cc[...,3]>128); SP[f'LN{q}']=dict(c=cc,l=x2.min(),r=x2.max(),t=ys.min(),b=ys.max())
    return SP[f'LN{i}']
ARM={}
def arm():
    if not ARM:
        im=cv2.resize(cv2.imread(f'{J}/img/cARM.jpg'),(W,H),interpolation=cv2.INTER_LANCZOS4).astype(np.float32); b,g,r=cv2.split(im); box=np.zeros((H,W),np.float32); box[520:760,500:1010]=1
        off=im.copy(); off[560:760,440:1030]=im[400:600,455:1045]; R=off[480:760,470:1020]; R[...,2]=np.minimum(R[...,2],R[...,1]+2); R[...,0]=np.minimum(R[...,0],R[...,1]+3)   # 금이 없는 위쪽 붕대를 옮겨 덮는다
        poly=np.zeros((H,W),np.float32); cv2.fillPoly(poly,[np.array([[552,585],[1000,585],[985,748],[545,712],[540,640]],np.int32)],1); m=cv2.GaussianBlur(cv2.erode(poly,np.ones((13,13))),(0,0),7)[...,None]
        ARM['off']=im*(1-m)+off*m; ARM['on']=im; h=np.clip((r-np.maximum(g,b)-60)/60,0,1)*box; ARM['hot']=cv2.GaussianBlur(h,(0,0),3)[...,None]+cv2.GaussianBlur(h,(0,0),22)[...,None]*2.2
    return ARM
def frame(f):
    T=f/FPS; s=[q for q in S if q['t0']<=T+1e-6][-1]; t=T-s['t0']; d=s['d']; p=t/d; e=env[f]; n=s['n']; v=t-s['a']; nod=math.sin(t*15)*e*1.3
    F=np.zeros((H,W,3),np.float32)
    if n=='hook':
        rays(F,(255,214,64),(255,176,32),t); lines(F,t,a=.75); C=cam(z=1+.05*p); j=abs(math.sin(min(t,1.6)*5.2)); put(F,sprite('pJOY2'),C,960,1190-120*j,1010*(.7+.3*pop(t/.25)),rot=math.sin(t*9)*3,shadow=False)
    elif n=='line':
        C=cam(960+(p-.5)*70,560,1.06+.05*p); back('bgWIDE2',C); F=back('bgWIDE2',C); screen(F,C,'초능력 검사')
        fy=1010; who=[lineup(0),lineup(1),lineup(2),talk('tSMUG',0),talk('pHOPE2',e)]
        for i,q in enumerate(who):
            a=(t-.08*i)/.3; put(F,q,C,340+i*310,fy-90*(1-pop(a)) if a<1 else fy,[600,610,600,665,625][i],sq=1+.012*math.sin(t*6+i),alpha=ease(a*2),rot=nod if i==4 else 0)
    elif n in('girl','boy','taeo'):
        tr={'girl':.3,'boy':.28,'taeo':.42}[n]; val={'girl':320,'boy':510,'taeo':2400}[n]; cnt={'girl':.35,'boy':.32,'taeo':.55}[n]; u=(t-tr)/cnt; hit=t-tr
        if n=='taeo' and t>s['a']+.02:   # 놀란 검사관
            C=cam(z=1.0+.03*p); sh=shake(t,5*max(0,1-v*1.5)); F=back('bgSIDE',cam(900,480,1.25,*sh)); lines(F,t,r0=600,a=.55); put(F,sprite('iSHOCK'),cam(960,540,1,*sh),960,1930,1850*(.93+.07*pop(v/.18)),rot=nod*.8,shadow=False)
        else:
            big=n=='taeo'; sh=shake(t,(22 if big else 5)*max(0,1-hit/.5) if hit>0 else 0); C=cam(930,560,1.08+.06*ease(p),*sh); F=back('bgWIDE2',C); num=int(val*ease(u)) if u>0 else 0
            col=(110,225,255); screen(F,C,'출력 측정',f'{num:,}',col,numsize=270 if big else 300,bar=(val/2600)*ease(u) if u>0 else 0,big=1+.12*max(0,1-abs(u-1)*4)*(u>0)); put(F,sprite('iCALM'),C,1610,1000,660,sq=1+.01*math.sin(t*6))
            hand=470; fy=1010; pedestal(F,C,700,fy,hand,.9*(hit>0)*(1 if not big else 1.5)); toucher(F,C,{'girl':'xGIRL','boy':'xBOY','taeo':'tTOUCH'}[n],700,fy,hand,{'girl':.70,'boy':.725,'taeo':.725}[n],30,t,t/tr)
            q=C@np.array([700,fy-hand,1]); ring(F,q[0],q[1],hit/.5,700 if big else 330,(90,190,255),50 if big else 22,.5)
            if big and hit>0: ring(F,q[0],q[1],(hit-.12)/.55,1300,(90,190,255),70,.55); bolts(F,q[0],q[1],t,7,520); F+=70*max(0,1-hit/.14)
    elif n in('smug1','smug2'):
        x=n=='smug2'; C=cam(960,540,1+.04*p); F=back('bgSIDE',cam(700 if x else 1050,470,1.3+.05*p)); 
        if x: glow(F,960,560,520,(60,150,255),.55); lines(F,t,r0=640,col=(190,230,255),a=.5)
        put(F,talk('tSMUG',e),C,960+(1-ease(t/.2))*(400 if not x else 0),1830,1720,rot=nod*.9-1,shadow=False,sq=1+.008*math.sin(t*5))
        if x: bolts(F,560,420,t,2,170); bolts(F,1370,620,t+9,2,170)
    elif n=='hope':
        C=cam(960,540,1.0+.12*p); F=back('bgSIDE',cam(1180,480,1.25+.08*p)); put(F,sprite('pHOPE2'),C,960,1580,1500,sq=1+.01*math.sin(t*11),rot=math.sin(t*6)*.6,shadow=False); glow(F,430,180,420,(255,240,190),.35)
    elif n in('touch','ok'):
        ok=n=='ok'; hand=470; fy=1010; px=1290; z=1.1+.10*ease(p) if not ok else 1.13; C=cam(1130 if not ok else 1080,560 if not ok else 520,z,*( (math.sin(t*60)*2,0) if not ok else shake(t,8*max(0,1-t/.3)))); F=back('bgWIDE2',C)
        if ok: k=pop(t/.22); screen(F,C,'능력 반응','있음!',(120,255,150),big=k,numsize=250)
        else: screen(F,C,'측정 중','.'*(1+int(t*5)%3),(110,225,255),bar=min(.95,p*1.05),numsize=220)
        put(F,talk('iCALM',e if ok else 0),C,560,1000,660,flip=True,sq=1+.01*math.sin(t*6),rot=nod if ok else 0)
        pedestal(F,C,px,fy,hand,.55+.35*math.sin(t*12) if not ok else 1); toucher(F,C,'pTOUCH2',px,fy,hand,.70,34,t*2.2,t/.18 if not ok else 1,right=False)
        if ok: q=C@np.array([px,fy-hand,1]); ring(F,q[0],q[1],t/.6,600,(110,255,150),30,.5)
    elif n=='joy':
        rays(F,(255,224,90),(255,190,50),t); lines(F,t,a=.7); j=abs(math.sin(t*7.4)); put(F,sprite('pJOY2'),cam(z=1.02+.06*p),960,1165-110*j,960,rot=math.sin(t*7.4)*6,sq=.94+.08*j,shadow=False)
        rnd=random.Random(3)
        for i in range(46):
            x=rnd.random()*W; y=(rnd.random()*H+t*(260+rnd.random()*320))%H; a=t*300*(rnd.random()+.3)+i*40; bx=cv2.boxPoints(((x,y),(26,13),a)); cv2.fillConvexPoly(F,bx.astype(np.int32),[(80,90,255),(255,190,70),(255,255,255),(120,220,90)][i%4],cv2.LINE_AA)
    elif n=='exam':
        C=cam(960,540,1+.07*p); F=back('bgSIDE',cam(900,480,1.25+.05*p)); put(F,talk('iCALM',e),C,960,1930,1850,rot=nod*.6,shadow=False)
    elif n=='zero':
        z=1.35+.75*ease(t/1.0); C=cam(SX,SY,z); land=.95; F=back('bgWIDE2',C)
        if t<land: num=f'{random.Random(f).randint(0,9999):04d}'; screen(F,C,'출력',num,(110,225,255))
        else: k=t-land; screen(F,C,'출력','0',(255,120,110),big=1+.55*max(0,1-k/.16),numsize=330)
    elif n=='blank':
        C=cam(960,540,1+.10*p); F=back('bgSIDE',cam(1180,480,1.3+.05*p)); g=F.mean(2,keepdims=True); F=F*.45+g*.55+12; put(F,talk('pBLANK2',e),C,960,2330,2200,shadow=False)
    elif n=='laugh':
        rays(F,(96,176,255),(66,140,240),t*.6); C=cam(960,540,1+.05*p); b=abs(math.sin(t*17))*(.4+.6*e); put(F,sprite('tLAUGH'),C,1010,1560-24*b,1400,rot=math.sin(t*17)*1.6*(.3+e),sq=1-.025*b,shadow=False)
        for i in range(5): u=t*1.3+i*.37; text(F,'하',250+((i*397)%1450),900-((u%1)*760),110,FJ,(255,255,255),8,(40,90,180),rot=math.sin(u*9)*14,alpha=1-(u%1))
    elif n=='pose':
        vd=len(V[16])/SR; sh=v>.55 and v<vd; q=v-vd
        C=cam(960,560,1.12+(.10*ease((v-.5)/.3) if q<0 else .10-.0*q),*shake(t,7*sh)); F=back('bgSIDE',C); 
        if sh: lines(F,t,r0=620,a=.8)
        if q>.55: put(F,sprite('pBLANK2'),C,1000,1700,1500,shadow=False,sq=1+.006*math.sin(t*4)); 
        else: put(F,sprite('pPOSE2'),C,1060,1010,860,sq=1-.03*(1-pop(v/.2)) if v<.2 else 1,rot=0)
        if q>0: text(F,'...',430,430,230,FJ,(255,255,255),14,alpha=ease(q/.2))
    elif n=='slap':
        hit=s['a']+.12; k=t-hit; sh=shake(t,20*max(0,1-k/.3) if k>0 else 0); C=cam(960,560,1.12+.04*p,*sh); F=back('bgSIDE',C)
        lean=ease(k/.12) if k>0 else 0; put(F,sprite('pSLAP') if k>0 else sprite('pBLANK2'),C,1165+75*lean,1100,880,rot=5*lean if k>0 else 0)
        put(F,talk('tSLAP',e),C,560+(80*lean if k>0 else -260*(1-ease(t/hit))),1100,930,rot=2*lean+nod*.5)
        if 0<k<.22:
            q=C@np.array([1000,470,1]); L=[]; 
            for i in range(18): r=(210 if i%2 else 95)*(.6+.4*pop(k/.1)); L.append((q[0]+math.cos(i/18*6.283)*r,q[1]+math.sin(i/18*6.283)*r))
            cv2.fillPoly(F,[np.array(L,np.int32)],(60,210,255),cv2.LINE_AA); cv2.polylines(F,[np.array(L,np.int32)],True,(20,20,30),7,cv2.LINE_AA); text(F,'짝!',q[0],q[1],110,FB,(255,255,255),9,rot=-8)
    elif n in('arm','arm2'):
        A=arm(); base=T0['arm']; w=T-base; tot=st('arm')['d']+st('arm2')['d']; ig=st('arm2')['t0']-base-.55; g=0 if w<ig else min(1,(w-ig)/.12)*(.72+.28*math.sin((w-ig)*9)); C=cam(960-150*ease(w/tot),540+70*ease(w/tot),1.04+.26*(w/tot))
        im=A['off']*(1-min(1,g*1.4))+A['on']*min(1,g*1.4)+A['hot']*np.array([20,120,255],np.float32)*g*1.1; F=cv2.warpAffine(im.astype(np.float32),C[:2],(W,H),flags=cv2.INTER_LINEAR,borderMode=cv2.BORDER_REFLECT)
        if g>0:
            rnd=random.Random(5)
            for i in range(26):
                a=(w-ig)*(.35+rnd.random()*.5)+rnd.random(); a%=1; x=560+rnd.random()*420; q=C@np.array([x+40*math.sin(a*6+i),660-a*420,1]); r=2+rnd.random()*4
                if w-ig>a*.8: cv2.circle(F,(int(q[0]),int(q[1])),int(r*C[0,0]),(90,190,255),-1,cv2.LINE_AA)
        if n=='arm2' and t>d-.18: F+=255*(t-d+.18)/.18
    elif n=='title':
        rays(F,(255,214,64),(255,168,28),t*.5); lines(F,t,r0=760,a=.5); k=.6+.4*pop(t/.28)
        text(F,'팝콘 히어로',960,500,330,FB,(255,255,255),26,(38,22,20),scale=k,rot=-3); 
        if t>.35: text(F,'출력 0의 시작',960,800,96,FD,(255,255,255),12,(200,48,40),alpha=ease((t-.35)/.2))
        F+=255*max(0,1-t/.2)
    # 자막
    if s['l'] and s['a']-.03<=t<s['a']+len(V[s['l']])/SR+.18:
        c={'T':(150,215,255),'N':(255,236,150),'P':(255,255,255)}.get(WHO.get(s['l']),(255,255,255)); text(F,TXT[s['l']],960,980,86,FD,c,10)
    return np.clip(F,0,255).astype(np.uint8)
# ───────── 소리
def audio():
    N=int(TOTAL*SR)+SR; vo=np.zeros(N); fx=np.zeros(N); rng=np.random.default_rng(1)
    def add(b,x,t,g=1): i=int(t*SR); x=x[:max(0,N-i)]; b[i:i+len(x)]+=x*g
    tt=lambda d:np.arange(int(d*SR))/SR
    def tone(f,d,dec=6,h=(1,.3,.1)): x=tt(d); return sum(a*np.sin(2*np.pi*f*(k+1)*x) for k,a in enumerate(h))*np.exp(-dec*x)*np.minimum(1,x/.004)
    def sweep(a,b,d): x=tt(d); f=a*(b/a)**(x/d); return np.sin(2*np.pi*np.cumsum(f)/SR)
    def noise(d,lo,hi):
        n=int(d*SR); X=np.fft.rfft(rng.standard_normal(n)); q=np.fft.rfftfreq(n,1/SR); X[(q<lo)|(q>hi)]=0; y=np.fft.irfft(X,n); return y/np.abs(y).max()
    def whoosh(d=.3): n=noise(d,500,5000); return n*np.sin(np.pi*np.linspace(0,1,len(n)))**2
    def boom(d=.9): x=tt(d); return sweep(120,34,d)*np.exp(-4.5*x)+.5*noise(d,40,1800)*np.exp(-9*x)
    for s in S:
        if s['l']: add(vo,V[s['l']],s['t0']+s['a'])
    add(fx,whoosh(),0,.35); [add(fx,tone(660*2**(k/12),.5,7),.08+k*.012,.12) for k in(0,4,7,12)]
    for i in range(5): add(fx,tone(420+i*70,.14,22),T0['line']+.08*i+.12,.2)
    for n,tr,c,v in(('girl',.3,.35,1),('boy',.28,.32,1),('taeo',.42,.5,1.6)):
        z=T0[n]; m=int(c/.035)
        for i in range(m): add(fx,tone(700+i*(45 if n!='taeo' else 85),.05,50),z+tr+i*.035,.13)
        add(fx,tone(1318,.5,7),z+tr+c,.17*v if n!='taeo' else .1); add(fx,whoosh(.22),z+tr-.2,.2)
    add(fx,boom(1.2),T0['taeo']+.42,.75); add(fx,noise(.7,2500,9000)*np.exp(-5*tt(.7))*(np.sin(2*np.pi*38*tt(.7))>0),T0['taeo']+.42,.14)
    add(fx,noise(1.1,2500,9000)*np.exp(-2*tt(1.1))*(np.sin(2*np.pi*29*tt(1.1))>0),T0['smug2'],.05); add(fx,whoosh(.25),T0['smug1'],.25)
    for b in range(5): add(fx,sweep(75,42,.16)*np.exp(-16*tt(.16)),T0['hope']+.15+b*.45,.55); add(fx,sweep(65,40,.14)*np.exp(-16*tt(.14)),T0['hope']+.31+b*.45,.35)
    d=st('touch')['d']; x=tt(d); add(fx,sweep(180,520,d)*np.linspace(0,1,len(x))*(.6+.4*np.sin(2*np.pi*11*x)),T0['touch'],.07)
    for k,q in((0,0),(4,.08),(7,.16),(12,.24)): add(fx,tone(784*2**(k/12),.7,5),T0['ok']+q,.17)
    for k,q in((0,0),(4,.06),(7,.12),(12,.18),(16,.24)): add(fx,tone(1046*2**(k/12),.5,6),T0['joy']+q,.09)
    for i in range(24): add(fx,tone(500+(i%5)*130,.035,60),T0['zero']+i*.039,.12)
    x=tt(.5); add(fx,np.sign(np.sin(2*np.pi*155*x))*np.exp(-3*x)*.6+boom(.5)*.6,T0['zero']+.95,.27)
    vd=len(V[16])/SR; add(fx,sweep(520,90,.5)*np.exp(-3*tt(.5)),T0['pose']+.1+vd+.1,.16)
    add(fx,whoosh(.16),T0['slap']+.08,.35); add(fx,noise(.12,900,7000)*np.exp(-38*tt(.12)),T0['slap']+.22,.75); add(fx,boom(.25),T0['slap']+.22,.35)
    ig=T0['arm2']-.55; add(fx,noise(.6,3000,11000)*np.exp(-7*tt(.6)),ig,.2); add(fx,tone(220,2.2,1.2,(1,.5,.35,.2)),ig,.16); D=TOTAL-1.9-ig; add(fx,whoosh(D*2)[:int(D*SR)],ig,.22); add(fx,sweep(60,260,D)*np.linspace(0,1,int(D*SR))**2,ig,.15)
    add(fx,boom(1.4),T0['title'],.8); [add(fx,tone(523*2**(k/12),1.6,2.2),T0['title'],.09) for k in(0,4,7,12)]
    m=subprocess.run(['ffmpeg','-v','error','-ss',os.environ.get('MOFF','0'),'-i',f'{J}/../../music/{os.environ.get("MUS","heroic_age.mp3")}','-t',str(N/SR),'-ac','1','-ar',str(SR),'-f','f32le','-'],capture_output=True).stdout
    mu=np.frombuffer(m,np.float32).astype(float); mu=np.pad(mu,(0,max(0,N-len(mu))))[:N]; mu*=.1/np.sqrt((mu**2).mean())
    k=int(.02*SR); ve=np.sqrt(np.convolve(np.repeat((vo[:N//k*k].reshape(-1,k)**2).mean(1),1),np.ones(12)/12,'same')); duck=1-.55*np.clip(ve/.05,0,1); g=np.ones(len(duck))
    for i in range(len(g)):   # 0이 나온 뒤에는 끊지 않고 낮게만 깐다
        z=i*.02
        if T0['exam']<z<T0['laugh']: g[i]=.42
        if T0['pose']+.1+vd<z<T0['slap']: g[i]=.4
        if T0['arm']<z<T0['title']: g[i]=.6
        if z>=T0['title']: g[i]=1.35
    g=np.convolve(np.pad(g,15,'edge'),np.ones(31)/31,'valid'); G=np.interp(np.arange(N),np.arange(len(g))*k,g*duck); mu*=G*.62; e=int(TOTAL*SR); fo=np.ones(N); fo[e-int(.5*SR):e]=np.linspace(1,0,int(.5*SR)); fo[e:]=0
    mix=np.tanh((vo+fx*.62+mu)*1.05)*fo; mix=mix[:e]; w=wave.open(OUT+'/a.wav','w'); w.setparams((1,2,SR,0,'NONE','')); w.writeframes((np.clip(mix,-1,1)*32000).astype('<i2').tobytes()); w.close()
if __name__=='__main__':
    c=sys.argv[1]
    if c=='plan': [print(s['n'],s['l'],round(s['t0'],2),round(s['d'],2)) for s in S]; print(TOTAL)
    if c=='frames':
        for a in sys.argv[2:]:
            n,q=a.split(':'); s=st(n); f=round((s['t0']+float(q))*FPS); cv2.imwrite(f'{OUT}/f_{n}_{q}.jpg',frame(f))
    if c=='render':
        k,m=int(sys.argv[2]),int(sys.argv[3]); a,b=NF*k//m,NF*(k+1)//m; o=f'{OUT}/p{k}.tmp.mp4'
        P=subprocess.Popen(['ffmpeg','-y','-v','error','-f','rawvideo','-pix_fmt','bgr24','-s',f'{W}x{H}','-r','30','-i','-','-c:v','libx264','-crf','17','-preset','veryfast','-pix_fmt','yuv420p','-colorspace','bt709','-vf','scale=out_color_matrix=bt709',o],stdin=subprocess.PIPE)
        for f in range(a,b): P.stdin.write(frame(f).tobytes())
        P.stdin.close(); assert P.wait()==0; os.rename(o,f'{OUT}/p{k}.mp4')
    if c=='audio': audio()
