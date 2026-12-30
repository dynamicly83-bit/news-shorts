#!/usr/bin/env python3
"""아라시 편. python3 render.py long|short out.mp4 [--check]  화면은 모두 여기서 그린다."""
import sys,os,math,random,subprocess,re,wave,io,contextlib,functools
from math import dist
from multiprocessing import Pool
import numpy as np,cv2;cv2.setNumThreads(1)
from PIL import Image,ImageDraw,ImageFont,ImageEnhance
J=os.path.dirname(os.path.abspath(__file__));sys.path[:0]=[J,J+'/sim']
with contextlib.redirect_stdout(io.StringIO()):
    from gy import GAB as G,AB,DI,sp
from script import L as LL,S as SS
CL='/mnt/user-data/uploads/뉴스쇼츠/클립/'
@functools.lru_cache(None)
def F(s): return ImageFont.truetype(J+'/fonts/Pretendard-'+('ExtraBold' if s>=110 else 'Bold' if s>=46 else 'SemiBold')+'.otf',int(s))
B,H,BG,INK,SUB,GOLD=(0,152,186),(238,66,102),(244,246,249),(20,26,40),(88,98,118),(86,84,214);MID=(164,176,196)
FPS=30
ease=lambda x:1-(1-min(1,max(0,x)))**3
@functools.lru_cache(256)
def shadow(s,f):
    b=F(f).getbbox(s,anchor='mm');p=40;w,h=int(b[2]-b[0]+2*p),int(b[3]-b[1]+2*p);m=Image.new('L',(w,h),0);ImageDraw.Draw(m).text((p-b[0],p-b[1]+4),s,font=F(f),fill=255,anchor='mm');a=np.asarray(m).astype(np.float32);a=np.maximum(cv2.GaussianBlur(a,(0,0),12)*.95,cv2.GaussianBlur(a,(0,0),3)*.55).clip(0,200);return Image.fromarray(a.astype(np.uint8)),int(b[0]-p),int(b[1]-p)
def tx(d,x,y,s,f,c=INK,a='mm',st=0,sc='white'):
    if sc=='shadow': m,dx,dy=shadow(s,int(f));d._image.paste((14,20,34),(int(x+dx),int(y+dy)),m);st=0
    d.text((x,y),s,font=F(f),fill=c,anchor=a,stroke_width=st,stroke_fill=sc if sc!='shadow' else None)
def fit(s,f,w):
    while F(f).getlength(s)>w: f-=2
    return f
def pill(d,x,y,s,f,bg='white',c=INK,px=30,py=10):
    f=int(f*.86);y==262 and d.rectangle((0,y-60,1080,y+50),fill=BG);w=F(f).getlength(s);h=f*1.2;d.rounded_rectangle((x-w/2-px,y-h/2-py,x+w/2+px,y+h/2+py),16,fill=bg);tx(d,x,y,s,f,c)
# ---------- 지도와 점 (시뮬레이터) ----------
S=['GA','GH','ST','BS','FA','LM','GM','gST','gBS','gFA','gLM','gGM','gA','gH'];N=['ST','BS','FA','LM','GM']
NEU=(120,134,156);SH=4;Q=1<<SH
VW=dict(full=(1.34,-148,152,1920,1080),side=(1.34,150,152,1920,1080),tall=(1.62,247,3,1080,1920))
NM={'ST':('마구간',-1),'BS':('대장간',-1),'FA':('농장',1),'LM':('제재소',-1),'GM':('금광',1)}
def terrain(src,mode,k,x0,y0,W,Hh,links=()):
    g=cv2.imread(src,0).astype(np.float32);g=cv2.GaussianBlur(g,(0,0),2.0);a,b=np.percentile(g[g>8],(3,97));g=np.clip((g-a)/(b-a),0,1)**.8;h,w=g.shape
    M=np.float32([[k,0,-x0*k],[0,k,-y0*k]]);G2=cv2.warpAffine(g,M,(W,Hh),flags=cv2.INTER_CUBIC,borderValue=1);m=np.ones((h,w),np.float32);f=150 if mode!='tall' else 40;ax=np.minimum(np.arange(w),w-1-np.arange(w))/f;ay=np.minimum(np.arange(h),h-1-np.arange(h))/30
    m=np.clip(np.minimum(ax[None,:],ay[:,None]),0,1).astype(np.float32);m=m*m*(3-2*m);A=cv2.warpAffine(m,M,(W,Hh))[...,None]
    lo,hi=np.float32((158,174,194)),np.float32((240,244,249));im=lo+(hi-lo)*G2[...,None].clip(0,1);im=np.float32(BG)*(1-A)+im*A;im=im*.86+np.float32(BG)*.14
    st=48*k
    o=im.copy()
    for i in range(-20,60):
        for v,ln in(((i*48-x0%48)*k,1),((i*48-y0%48)*k,0)):
            v=int(v)
            if ln and 0<=v<W: o[:,v]=(140,156,180)
            if not ln and 0<=v<Hh: o[v,:]=(140,156,180)
    im=im*.66+o*.34
    im=np.ascontiguousarray(im.clip(0,255).astype(np.uint8));o=im.copy()
    for a in links:
        for b in links[a]: cv2.line(o,*[tuple(int((v-c)*k*Q) for v,c in zip(p,(x0,y0))) for p in(a,b)],(84,102,132),2,cv2.LINE_AA,SH)
    return cv2.addWeighted(im,.6,o,.4,0)
@functools.lru_cache(None)
def base(mode): return terrain(J+'/sim/mm_ab.png',mode,*VW[mode],links=G)
@functools.lru_cache(None)
def glow(r):
    y,x=np.mgrid[-r:r+1,-r:r+1];return (np.clip(1-np.hypot(x,y)/r,0,1)**1.6).astype(np.float32)[...,None]
class Mp:
    def __init__(s,mode,img=None): s.mode=mode;s.k,s.x0,s.y0,s.W,s.H=VW[mode];s.im=(base(mode) if img is None else img).copy()
    def P(s,p): return ((p[0]-s.x0)*s.k,(p[1]-s.y0)*s.k)
    def circ(s,x,y,r,c,w=-1,a=1):
        q=lambda im:cv2.circle(im,(int(x*Q),int(y*Q)),int(r*Q),c,w,cv2.LINE_AA,SH)
        if a>=1: q(s.im);return
        b=int(r+w+4);X,Y=int(x),int(y);x1,y1,x2,y2=max(0,X-b),max(0,Y-b),min(s.W,X+b),min(s.H,Y+b)
        if x2<=x1 or y2<=y1: return
        o=s.im[y1:y2,x1:x2].copy();q(s.im);s.im[y1:y2,x1:x2]=cv2.addWeighted(s.im[y1:y2,x1:x2],a,o,1-a,0)
    def aura(s,x,y,r,c,a):
        X,Y=int(x),int(y);x1,y1,x2,y2=max(0,X-r),max(0,Y-r),min(s.W,X+r+1),min(s.H,Y+r+1)
        if x2<=x1 or y2<=y1: return
        g=glow(r)[y1-Y+r:y2-Y+r,x1-X+r:x2-X+r]*a;z=s.im[y1:y2,x1:x2];z[:]=(z*(1-g)+np.float32(c)*g).astype(np.uint8)
    def line(s,pts,c,w): cv2.polylines(s.im,[np.int32([(x*Q,y*Q) for x,y in pts])],False,c,w,cv2.LINE_AA,SH)
    def node(s,k,own=None,cap=None,pr=0,xy=None):
        x,y=xy or s.P(AB[k]);c=NEU if own is None else (B,H)[own]
        if own is not None: s.aura(x,y,int(118*s.k/1.34),c,.34)
        s.circ(x,y,17,(255,255,255),-1,.85);s.circ(x,y,17,c,3);s.circ(x,y,5,c)
        if cap is not None: cv2.ellipse(s.im,(int(x*Q),int(y*Q)),(27*Q,27*Q),-90,0,360*pr,(B,H)[cap],4,cv2.LINE_AA,SH)
    def dot(s,x,y,c,r=9): s.aura(x,y,26,c,.45);s.circ(x,y,r+2.5,(255,255,255));s.circ(x,y,r,c)
    def pil(s,names=5,gates=True):
        im=Image.fromarray(s.im)
        if names is not None:
            d=ImageDraw.Draw(im);f=26 if s.mode!='tall' else 32
            for i,k in enumerate(('ST','FA','BS','LM','GM')):
                if i<names: n,sd=NM[k];x,y=s.P(AB[k]);tx(d,x+sd*(34 if s.mode!='tall' else 40)+(sd*24 if k=='BS' else 0),y,n,f,INK,'rm' if sd<0 else 'lm',3)
            if gates:
                for k,n,c in(('GA','얼라이언스',B),('GH','호드',H)): x,y=s.P(AB[k]);x=max(x,70) if s.mode=='tall' else x;tx(d,x+(24 if k=='GA' else -24),y+(-30 if k=='GA' else 34),n,f,c,'mm',3)
        return im
@functools.lru_cache(None)
def path(r,v):
    q=list(sp(G,AB[r],AB[v])[1]);l=[0]
    for a,b in zip(q,q[1:]):l.append(l[-1]+dist(a,b))
    return q,l
def at(r,v,f):
    q,l=path(r,v);e=f*l[-1]
    for i in range(1,len(q)):
        if e<=l[i] or i==len(q)-1:
            u=(e-l[i-1])/max(1e-6,l[i]-l[i-1]);a,b=q[i-1],q[i];n=max(1e-6,dist(a,b));return a[0]+(b[0]-a[0])*u,a[1]+(b[1]-a[1])*u,-(b[1]-a[1])/n,(b[0]-a[0])/n
def trail(m,r,v,f,c,w=5):
    q,l=path(r,v);e=f*l[-1];p=[q[0]]
    for i in range(1,len(q)):
        if l[i]<e:p.append(q[i])
        else:break
    p=[m.P(z) for z in p+[at(r,v,f)[:2]]];m.line(p,(255,255,255),w+5);m.line(p,c,w);m.dot(*p[-1],c,8)
@functools.lru_cache(None)
def trace(n):
    o=[]
    for l in open(f'{J}/sim/tr{n}.txt'):
        x=list(map(float,l.split()));o.append((x[0],x[1],x[2],[tuple(x[3+3*i:6+3*i]) for i in range(5)],[tuple(x[18+5*i:23+5*i]) for i in range(30)]))
    return o
OFF=[(-1)**i*(3+6*(i%4)) for i in range(30)];ALO=[((i*7)%15-7)*5.2 for i in range(30)]
def slot(s,j): r=21+16*(j//5);a=(math.pi if s==0 else 0)-math.pi/2*0+(-.95+.47*(j%5))+(.5 if s==0 else .5);return r*math.cos(a)*1.2,r*math.sin(a)*1.15
class ST_: pass
Z=ST_()
def simreset(): Z.pos={};Z.tr=None;Z.rip=[];Z.st={};Z.vt=None
simreset()
def target(pl,i,cnt):
    st,row,v,f,hp=pl[i];s=int(i>14);v,row=int(v),int(row)
    if st==0: L_=path(S[row],N[v])[1][-1];x,y,nx,ny=at(S[row],N[v],min(1,max(0,f+ALO[i]/L_*min(1,f*8)*min(1,(1-f)*8))));e=.35+.65*min(1,f*10);return x+nx*OFF[i]*e,y+ny*OFF[i]*e
    j=cnt[s][v];cnt[s][v]+=1;a,b=slot(s,j);x,y=AB[N[v]];return x+a,y+b
def lattice(i,cx,cy,g=34):
    s=int(i>14);j=i%15;return cx+(-1 if s==0 else 1)*(70+g*(j%3)),cy+(j//3-2)*g
def simframe(mode,n,tm,vt,ring=False,win=False,lat=0,draw=True):
    """지도와 점만 그린다. lat=1 이면 격자로 줄 선 상태, 0 이면 시뮬레이션 위치"""
    tr=trace(n);q=min(len(tr)-1,max(0,tm)/.2);k=int(q);u=q-k;t,sa,sh,nd,pl=tr[k];pb=tr[min(k+1,len(tr)-1)][4];m=Mp(mode);cnt=[[0]*5,[0]*5];c2=[[0]*5,[0]*5];P=[None]*30
    for i in range(30):
        if pl[i][0]!=2: P[i]=target(pl,i,cnt)
        if pb[i][0]!=2:
            b=target(pb,i,c2)
            if P[i] and pl[i][0]==pb[i][0]: P[i]=(P[i][0]+(b[0]-P[i][0])*u,P[i][1]+(b[1]-P[i][1])*u)
    if Z.tr is None: Z.tr=np.zeros((2,m.H//2,m.W//2),np.uint8)
    Z.tr=cv2.multiply(Z.tr,.945) if False else (Z.tr.astype(np.float32)*.945).astype(np.uint8)
    e=ease(lat) if lat<1 else 1;cx,cy=568,497
    for i in range(30):
        s=int(i>14)
        if P[i] is None:
            if i in Z.pos: Z.rip.append((vt,)+Z.pos.pop(i)+(s,))
            continue
        x,y=P[i]
        if lat>0: a,b=lattice(i,cx,cy);x,y=x+(a-x)*e,y+(b-y)*e
        elif pl[i][0]==1: x+=2.2*math.sin(vt*5+i*1.7);y+=2.2*math.cos(vt*4.3+i*2.3)
        x,y=m.P((x,y))
        if i in Z.pos and lat==0: a,b=Z.pos[i];x,y=a+(x-a)*.55,b+(y-b)*.55;cv2.line(Z.tr[s],(int(a*8),int(b*8)),(int(x*8),int(y*8)),255,2,cv2.LINE_AA,SH)
        Z.pos[i]=(x,y)
    if not draw: return None
    if Z.tr.any():
        for s,c in enumerate((B,H)):
            a=cv2.resize(Z.tr[s],(m.W,m.H),interpolation=cv2.INTER_LINEAR);ys=np.where(a.any(1))[0]
            if len(ys): y1,y2=ys[0],ys[-1]+1;a=a[y1:y2,:,None].astype(np.float32)*(.8/255);z=m.im[y1:y2];z[:]=(z*(1-a)+np.float32(c)*a).astype(np.uint8)
    for i,(o,cb,rm) in enumerate(nd): m.node(N[i],None if o<0 or lat>0 else int(o),int(cb) if cb>=0 and lat==0 else None,1-rm)
    if win:
        w=int(sh>sa);x,y=m.P((568,497));r=120+win*900;m.circ(x,y,r,(B,H)[w],6,max(0,.8-win*.6));m.circ(x,y,r*.7,(B,H)[w],3,max(0,.6-win*.5))
    if ring:
        for g,b,s in(('gBS','BS',1),('gST','BS',0)):
            q=[m.P(z) for z in path(g,b)[0]];o=m.im.copy();m.line(q,(B,H)[s],7);m.im=cv2.addWeighted(m.im,.5,o,.5,0);x,y=m.P(AB[g])
            for w in(0,.5): z=(vt*.9+w)%1;m.circ(x,y,8+34*z,(B,H)[s],4,1-z)
            m.circ(x,y,8,(B,H)[s])
    Z.rip=[r for r in Z.rip if 0<=vt-r[0]<.8]
    for r in Z.rip: z=(vt-r[0])/.8;m.circ(r[1],r[2],8+30*z,(B,H)[r[3]],3,(1-z)*.9)
    for b in range(5):
        A=[i for i in range(15) if pl[i][0]==1 and pl[i][2]==b and i in Z.pos];E=[i for i in range(15,30) if pl[i][0]==1 and pl[i][2]==b and i in Z.pos]
        if A and E and lat==0:
            o=m.im.copy()
            for i in A: j=min(E,key=lambda j:dist(Z.pos[i],Z.pos[j])+17*((i*5+j)%4));m.line([Z.pos[i],Z.pos[j]],INK,1)
            m.im=cv2.addWeighted(m.im,.55,o,.45,0)
    if lat>0:
        for i in range(15): o=m.im;m.line([Z.pos[i],Z.pos[i+15]],(150,164,186),1)
    for i,(x,y) in Z.pos.items(): m.dot(x,y,(B,H)[int(i>14)],10 if mode!='tall' else 12)
    return m.pil(5 if lat<=0 else None)
def sim(L,n,tm,vt,ring=False,win=0,lat=0): return simframe('tall' if L.v else 'full',n,tm,vt,ring,win,lat)
@functools.lru_cache(None)
def res(n): return [l.split()[1]=='1.0' for l in open(f'{J}/sim/games{n}.txt')] if n else [False]*1000
def tally(L,n,u,ttl=None):
    im=np.full((L.H,L.W,3),BG,np.uint8);k=int(min(1,max(0,u))**1.6*1000);r=res(n);c,st,y0=(25,34,300) if L.v else (50,32,130);x0=L.cx-(c-1)/2*st;R=8.5;a=sum(r[:k])
    for i in range(1000):
        x,y=x0+(i%c)*st,y0+(i//c)*(st if not L.v else 23.5);q=(int(x*Q),int(y*Q))
        if i<k: cv2.circle(im,q,int(R*Q),H if r[i] else B,-1,cv2.LINE_AA,SH)
        else: cv2.circle(im,q,int(2.5*Q),(196,204,216),-1,cv2.LINE_AA,SH)
    im=Image.fromarray(im);d=ImageDraw.Draw(im);tx(d,L.cx,245 if L.v else 66,'시뮬레이션 1,000회',40,SUB);y=1296 if L.v else 865;o=230 if L.v else 380
    for q,s,v,c2 in((-1,'얼라이언스',k-a,B),(1,'호드',a,H)): tx(d,L.cx+q*o,y-52,s,32,SUB);tx(d,L.cx+q*o,y+18,str(v),88,c2)
    return im
AL={8:(1,8,3,3),12:(1,12,1,1)}
def boxes(d,X,y,al,w,c,h,f):
    bw=w/4
    for q,(n,a) in enumerate(zip(('첫 거점','대장간','제재소','금광'),al)):
        x=X+q*bw;tx(d,x+30,y+34,n,36,SUB,'lm');tx(d,x+28,y+112,str(a),104 if q==1 else 84,c if q==1 else INK,'lm');tx(d,x+40+F(104 if q==1 else 84).getlength(str(a)),y+126,'명',38,SUB,'lm');d.line((x+4,y+14,x+4,y+150),fill=c if q==1 else '#D3DAE5',width=5)
# ---------- 그림판 ----------
class Lay:
    def __init__(s,v): s.v=v;s.W,s.H=(1080,1920) if v else (1920,1080);s.cx=510 if v else 960;s.capy=1455 if v else 1003
    bg=None
    def cv(s): return s.bg.copy() if s.bg is not None else Image.new('RGB',(s.W,s.H),BG)
def tt(L,d,x,y,s,f,c=INK):
    if L.bg is not None: tx(d,x,y,s,f,'white',sc='shadow')
    else: tx(d,x,y,s,f,c)
def head(L,d,ttl,tag=None):
    y=270 if L.v else 72;tx(d,L.cx,y,ttl,fit(ttl,72,880 if L.v else 1700))
    if tag: tx(d,L.cx,y+(70 if L.v else 66),tag,fit(tag,36,900),SUB)
def card(im,cx,cy,w,h,s,sub=None,c=INK,out=0,u=1):
    e=ease(u);cy+=26*(1-e);k=1 if out<=0 else 1-.62*min(1,out);mix=lambda a,b,q:tuple(int(x+(y-x)*q) for x,y in zip(a,b));bx=[int(v) for v in(cx-w/2,cy-h/2,cx+w/2,cy+h/2)];p=50
    q=shade(int(w),int(h));im.paste((40,54,84),(bx[0]-p,bx[1]-p+10),q.point(lambda v:int(v*e)));d=ImageDraw.Draw(im);d.rounded_rectangle(bx,26,fill='white');d.rounded_rectangle((cx-36,cy-h*.32,cx+36,cy-h*.32+6),3,fill=c if c!=INK else GOLD)
    f=fit(s,int(h*.27),w-70);tx(d,cx,cy+(-h*.03 if sub else h*.03),s,f,mix((255,255,255),c,k*e));sub and tx(d,cx,cy+h*.24,sub,fit(sub,int(h*.11),w-60),SUB)
    if out>0: l=F(f).getlength(s)/2+26;d.line((cx-l,cy+h*.035,cx-l+2*l*min(1,out),cy+h*.035),fill=H,width=7)
@functools.lru_cache(None)
def shade(w,h):
    a=np.zeros((h+100,w+100),np.float32);a[50:50+h,50:50+w]=70;return Image.fromarray(cv2.GaussianBlur(a,(0,0),16).astype(np.uint8))
def suspect(L,s,num,out=0,u=1,big=None):
    im=L.cv();d=ImageDraw.Draw(im);tt(L,d,L.cx,300 if L.v else 100,f'용의자 {num}',70,SUB);card(im,L.cx,800 if L.v else (430 if big else 480),760,430,s,None,INK,out,u)
    if big and u>=1: tt(L,ImageDraw.Draw(im),L.cx,780,big,fit(big,88,1700),GOLD)
    return im
def bars(L,ttl,tag,items,us,mx=100,line=None,note=None):
    """items=[(이름,값,색,표시)] us=각 막대 0~1"""
    im=L.cv();d=ImageDraw.Draw(im);head(L,d,ttl,tag);n=len(items);x0,x1=(90,930) if L.v else (260,1660);yb=1230 if L.v else 800;yt=470 if L.v else 230;st=(x1-x0)/n;bw=min(150,st*.46)
    if line: y=yb-(yb-yt)*line/mx;d.line((x0-40,y,x1+40,y),fill='#C3CBD8',width=2);tx(d,x1+52,y,str(line),40,SUB,'lm') if not L.v else None
    d.line((x0-40,yb,x1+40,yb),fill='#C3CBD8',width=3)
    for i,(nm,q,c,lb) in enumerate(items):
        x=x0+st*(i+.5);u=ease(us[i]);h=(yb-yt)*q/mx*u
        if u>0: d.rounded_rectangle((x-bw/2,yb-h,x+bw/2,yb),10,fill=c);d.rectangle((x-bw/2,yb-min(h,14),x+bw/2,yb),fill=c);tx(d,x,yb-h-52,lb if u>.98 else str(round(q*u)),76,c if c!=MID else INK,'mm',10,BG)
        for j,p in enumerate(nm.split('|')): tx(d,x,yb+44+j*48,p,fit(p,42,st-10),INK)
    if note: tx(d,L.cx,yb+(150 if L.v else 105) if not any('|' in i[0] for i in items) else yb+(180 if L.v else 125),note,fit(note,54,880 if L.v else 1700),GOLD)
    return im
RC=(('전사',34.0,37.1),('성기사',58.4,65.3),('도적',44.1,48.4),('사제',55.2,59.3),('마법사',29.4,32.6),('흑마법사',50.0,56.3))
def races(L,us,note=None,sel=None):
    im=L.cv();d=ImageDraw.Draw(im);head(L,d,'1대1 결투 승률','60레벨, 같은 직업끼리 비교, 10월 30일~12월 28일');R=[RC[i] for i in sel] if sel else RC;n=len(R);x0,x1=(60,960) if L.v else (190,1730);yb=1200 if L.v else 770;yt=460 if L.v else 210;st=(x1-x0)/n;bw=min(104,st*.3);d.line((x0-20,yb,x1+20,yb),fill='#C3CBD8',width=3)
    for i,(c,a,h) in enumerate(R):
        x=x0+st*(i+.5);tx(d,x,yb+44,c,fit(c,46,st-8));u=ease(us*1.6-i*.12)
        for k,(v,c2) in enumerate(((a,B),(h,H))):
            X=x+(k-.5)*(bw+8);hh=(yb-yt)*v/75*u
            if u>0: d.rounded_rectangle((X-bw/2,yb-hh,X+bw/2,yb),10,fill=c2);tx(d,X,yb-hh-34,f'{v:.0f}',54 if not L.v else 46,c2)
    y=yb+(108 if L.v else 112);tx(d,L.cx-150,y,'● 인간',44,B);tx(d,L.cx+150,y,'● 언데드',44,H)
    if note: tx(d,x1 if not L.v else L.cx,y if not L.v else 380+20,note,60,GOLD,'rm' if not L.v else 'mm')
    return im
def mapside(m,fn,names=5,gates=True):
    im=m.pil(names,gates) if isinstance(m,Mp) else m;fn(ImageDraw.Draw(im),1210,620);return im
def routes(L,k,u,big):
    m=Mp('side');[m.node(q) for q in N];a,h=big;trail(m,'GA',k,u,B);trail(m,'GH',k,u,H)
    def f(d,X,W):
        tx(d,X,170,'문에서',38,SUB,'lm');tx(d,X,240,NM[k][0]+'까지',76,INK,'lm')
        for y,n,v,c in((430,'얼라이언스',a,B),(620,'호드',h,H)):
            d.rounded_rectangle((X,y-62,X+8,y+62),4,fill=c);tx(d,X+36,y-38,n,36,SUB,'lm');tx(d,X+36,y+26,f'{round(v*u)}',92,INK,'lm');tx(d,X+50+F(92).getlength(str(round(v*u))),y+38,'야드',40,SUB,'lm')
        if u>=1: g=a-h;s='거의 똑같다' if abs(g)<10 else ('호드' if g>0 else '얼라이언스')+f'가 {abs(g)}야드 가깝다';tx(d,X,790,s,fit(s,54,W),H if g>10 else B if g<-10 else INK,'lm')
    return mapside(m,f)
class Clip:
    def __init__(s,L,f,ss,crop,eq='brightness=0.05:gamma=1.25:saturation=1.1',dur=15):
        if L.v and f in(ZIQ,WSG): crop=(.32,.2,.3,.42)
        x,y,w,h=crop;s.L=L;s.n=L.W*L.H*3;vf=f'crop=iw*{w}:ih*{h}:iw*{x}:ih*{y},scale={L.W}:{L.H}:force_original_aspect_ratio=increase:flags=lanczos,crop={L.W}:{L.H},eq={eq},fps=30';s.p=subprocess.Popen(['ffmpeg','-loglevel','error','-ss',str(ss),'-t',str(dur+1),'-i',CL+f,'-vf',vf,'-f','rawvideo','-pix_fmt','rgb24','-'],stdout=subprocess.PIPE);s.last=None
    def get(s):
        b=s.p.stdout.read(s.n)
        if len(b)==s.n:s.last=b
        return Image.frombytes('RGB',(s.L.W,s.L.H),s.last)
WIDE=(.0,.13,1,.735);ZQ=(.23,.13,.465,.465);WG=(.25,.1,.58,.58);BFA,FOR,TRL,ZIQ,WSG='jSJr3dXZfcg_00000_00430.mp4','xXaXYxcbA6A_00001_00352.mp4','uQuKE0KDgiM_00001_00258.mp4','KRchNwY0PY0.mp4','kYbdyGwNhxY.mp4'
CLIPS={'c1a':(BFA,41,WIDE),'c1b':(BFA,78,WIDE),'c1c':(BFA,229,WIDE),'r4':(WSG,36,WG,'brightness=0.1:gamma=1.6:saturation=1.15'),'b4':(ZIQ,416,ZQ),'z4':(ZIQ,30,ZQ),'e3':(ZIQ,300,ZQ),'e6':(FOR,86,WIDE),'p6':(FOR,86,WIDE)}
STK=dict(sc='shadow')
MCS,JAZ='mcS5lmXLAm8.mp4','XW5HWPuG1pk.mp4';MG=(.25,.09,.58,.58);JG=(.27,.15,.36,.36);E1='brightness=0.1:gamma=1.6:saturation=1.15';E2='brightness=0.07:gamma=1.35:saturation=1.1'
BGV={'s1':(WSG,28,WG,E1),'s2':(WSG,48,WG,E1),'s3':(WSG,84,WG,E1),'s4':(MCS,128,MG,E2),'s5':(ZIQ,99,ZQ),'s6':(ZIQ,186,ZQ),'r1':(BFA,130.4,WIDE),'r2':(MCS,113.5,MG,E2),'r3':(WSG,189,WG,E1),'r5':(BFA,148,WIDE),'b1':(JAZ,320,JG,E2),'b2':(WSG,226,WG,E1),'b3':(TRL,107.7,(0,0,1,1)),
 'm1':(ZIQ,403,ZQ),'m2':(ZIQ,210,ZQ),'m3':(ZIQ,37,ZQ),'m4':(ZIQ,266,ZQ),'m5':(ZIQ,154.5,ZQ),'m6':(ZIQ,341,ZQ),'m7':(ZIQ,49,ZQ),'x5':(ZIQ,166,ZQ),'y6':(ZIQ,111,ZQ),'y7':(ZIQ,316,ZQ),'z1':(ZIQ,353,ZQ),'z2':(ZIQ,62,ZQ),'z3':(JAZ,126,JG,E2),'e1':(ZIQ,372,ZQ),'e2':(ZIQ,241,ZQ),'e4':(ZIQ,217,ZQ),'e5':(ZIQ,24,ZQ),
 'k1':(WSG,28,WG,E1),'k3':(MCS,131,MG,E2),'p2':(ZIQ,99,ZQ),'p4':(ZIQ,186,ZQ)}
CLIPS.update(BGV)
def kind(k,t,w):
    if k in('s1','s6','r1','r5','m6','z2'): return 'card'
    if k in('m1','m2','m3','m4','m5','m7','z3','e4','e5'): return 'side'
    if k=='r2': return 'card' if t<w('같은 도적') else 'panel'
    if k=='b1': return 'card' if t<w('한국') else 'panel'
    if k=='k1': return 'card' if t<w('전쟁노래')-.5 else 'panel'
    if k=='e2': return 'panel' if t<w('대장간을') else 'side'
    if k in('y6','p2'): return 'panel' if t>=w('천 판')-.1 else None
    if k=='p4': return 'panel' if t>=w('호드, 830')-.1 else None
    return 'panel'
Z8=.86;NORM=np.stack([np.clip(np.arange(256)*255/c,0,255) for c in BG],-1).astype(np.uint8)[None]
@functools.lru_cache(None)
def pmask(kd,W,Hh):
    if kd=='side':
        a=np.clip((np.arange(W)-1120)/90,0,1);A=np.repeat(a[None],Hh,0);m=Image.new('L',(W,Hh),0);ImageDraw.Draw(m).rounded_rectangle((1165,84,1886,900),30,fill=255);return A.astype(np.float32)[...,None],np.asarray(m).astype(np.float32)[...,None]/255*.74
    m=Image.new('L',(W,Hh),0);ImageDraw.Draw(m).rounded_rectangle((36,196,984,1388) if W<Hh else (250,14,1670,826),34,fill=255);return None,np.asarray(m).astype(np.float32)[...,None]/255*.72
def over(L,g,v,kd):
    G=cv2.LUT(np.asarray(g),NORM);V=np.asarray(v).astype(np.float32);A,M=pmask(kd,L.W,L.H)
    if kd=='panel' and not L.v:
        q=cv2.resize(G,None,fx=Z8,fy=Z8,interpolation=cv2.INTER_AREA);G=np.full((L.H,L.W,3),255,np.uint8);x=(L.W-q.shape[1])//2;h=min(q.shape[0],815);G[14:14+h,x:x+q.shape[1]]=q[:h]
    b=cv2.resize(cv2.GaussianBlur(cv2.resize(np.asarray(v),(L.W//8,L.H//8),interpolation=cv2.INTER_AREA),(0,0),2.2),(L.W,L.H),interpolation=cv2.INTER_CUBIC).astype(np.float32);K=(M>0)*np.minimum(1,M*1.36)
    P=(V*(1-K)+b*K)*(1-M)+255*M
    if A is not None: P=P*A+np.float32(BG)*(1-A)
    return Image.fromarray(cv2.multiply(P.astype(np.uint8),G,scale=1/255))
def scene(L,k,t,D,w,vt,clip):
    v=clip.get() if k in BGV and clip else None;kd=kind(k,t,w) if v is not None else None
    L.bg=v if kd=='card' else None
    try: im=scene0(L,k,t,D,w,vt,clip)
    finally: L.bg=None
    return over(L,im,v,kd) if kd in('panel','side') else im
def big78(L,im,t):
    d=ImageDraw.Draw(im);u=ease(t/.5);y=760 if L.v else 440;f=int((210 if L.v else 300)*(.7+.3*u));o=210 if L.v else 370
    for x,s,q,c in((L.cx-o,'호드',78,(255,255,255)),(L.cx+o,'얼라' if L.v else '얼라이언스',22,(255,255,255))): tx(d,x,y,str(q),f,c,**STK);tx(d,x,y-(150 if L.v else 205),s,60,'white',**STK);w2=70;yy=y+(115 if L.v else 160);d.rounded_rectangle((x-w2,yy,x+w2,yy+9),4,fill=H if s=='호드' else B)
    tx(d,L.cx,y,':',f,'white',**STK);pill(d,L.cx,y+(200 if L.v else 235),'한국 60레벨 아라시, 12월 30일',42)
def scene0(L,k,t,D,w,vt,clip):
    """k 장면, t 장면 시간, D 길이, w(글자조각)=그 말이 나오는 시각"""
    g=lambda s,l=.5,b=0:min(1,max(0,(t-w(s)-b)/l))
    if k in('c1a','e3'): return clip.get()
    if k=='c1b': im=clip.get();big78(L,im,t);return im
    if k=='c1c':
        im=clip.get()
        for x,s,q in((640,'실력','실력'),(1280,'종족','종족')):
            u=g(q,.35)
            if u>0: card(im,x,690,430,330,s+'?',u=u)
        return im
    if k in('c1d','c1e'):
        q=t if k=='c1d' else t+w.pd;return sim(L,12,max(0,q-4.2)*6,vt,lat=min(1,max(0,(4.2-q)/1.2)))
    if k=='s1': return suspect(L,'실력',1,0,t/.6,'캐릭터 3만 5천여 개의 전장 기록' if t>w('캐릭터') else None)
    if k=='s2':
        im=L.cv();d=ImageDraw.Draw(im);head(L,d,'전쟁노래 킬과 데스 성적','미국, 60레벨, 두 전장을 25판 이상씩 한 캐릭터');r=random.Random(5);u=g('상위',.8);yl=390
        for i in range(420):
            s=i%2;x=(1 if s else 0)*800+260+r.random()*600;y=200+r.random()*660;top=y<yl
            c=(H if s else B) if top else tuple(int(a+(b-a)*u*.85) for a,b in zip(H if s else B,BG));q=11+(4*u if top else 0);d.ellipse((x-q,y-q,x+q,y+q),fill=c)
        if u>0: d.line((200,yl,200+1520*u,yl),fill=GOLD,width=8);tx(d,960,yl+60,'상위 3분의 1만',74,GOLD,'mm',10,BG)
        tx(d,560,890,'얼라이언스',44,B);tx(d,1360,890,'호드',44,H);return im
    if k=='k1' and t<w('전쟁노래')-.5:
        im=L.cv();card(im,510,800,700,460,'실력 탓?',None,INK,0,t/.4);return im
    if k in('s3','s4','k1'):
        al=k!='s4';I=[('전쟁노래',63,B,'63%'),('아라시',50,B,'50%')];J2=[('전쟁노래',56,H,'56%'),('아라시',65,H,'65%')];TG='미국, 60레벨, 12월 2~6일'
        if k=='k1': im=bars(L,'실력 탓?',TG+', 얼라 상위권',I,[g('전쟁노래',.5,-.3),g('50',.5,-.3)]);g('50',.1,.4)>=1 and pill(ImageDraw.Draw(im),510,262,'개인 실력만으론 설명 안 됨',50,H,'white');return im
        q=I+J2;u=[g('얼라이언스',.8,.2),g('50')]+[0,0] if k=='s3' else [1,1,g('56',.4,-.3),g('65',.4,-.3)];im=bars(L,'같은 사람들의 승률',TG+', 성적 상위 3분의 1',q,u,85);d=ImageDraw.Draw(im);tx(d,610,900,'얼라이언스 상위권',46,B);k=='s4' and tx(d,1310,900,'호드 상위권',46,H);return im
    if k=='s5': return bars(L,'아라시 승률','미국, 60레벨, 12월 2~6일',[('얼라이언스|상위 3분의 1',50,B,'50%'),('호드|하위 3분의 1',57,H,'약 57%')],[g('얼라이언스 상위',.5),g('호드 하위',.5)],75)
    if k=='s6': return suspect(L,'실력',1,g('설명이',.5))
    if k=='r1': return suspect(L,'종족',2,0,t/.6,'대신, 1대1 결투 약 13만 6천 판' if t>w('대신') else None)
    if k=='r2' and t<w('같은 도적'):
        im=L.cv();d=ImageDraw.Draw(im);tt(L,d,960,130,'진영마다 가장 많은 종족',84)
        for x,q,c,a in((560,'인간',B,'얼라이언스'),(1360,'언데드',H,'호드')): card(im,x,510,620,440,q,a,c,u=g(q,.4))
        return im
    if k=='r2': return races(L,g('같은 도적',.8),None,(2,3))
    if k=='r3': return races(L,min(1,t/1),'차이 3~7점' if t>w('차이는') else None)
    if k=='k3': im=races(L,min(1,t/1),None);t>w('조금') and pill(ImageDraw.Draw(im),510,262,'차이 3~7점, 이것만으론 부족',54,H,'white');return im
    if k=='r4':
        im=clip.get();d=ImageDraw.Draw(im)
        if t>w('전쟁노래'): tx(d,960,350,'전쟁노래 협곡',64,'white',**STK);tx(d,960,500,'얼라이언스 승률 61%',128,'white',**STK);pill(d,960,650,'미국·유럽, 60레벨, 12월 29일',42)
        return im
    if k=='r5':
        im=L.cv();tt(L,ImageDraw.Draw(im),960,110,'둘 다 아니라면?',84)
        for i,s in enumerate(('실력','종족')): card(im,650+620*i,500,480,440,s,out=1 if i<1 else g('종족만',.5,.5))
        return im
    if k=='b1' and t<w('한국'):
        im=L.cv();tt(L,ImageDraw.Draw(im),960,110,'남은 용의자',76,SUB);card(im,960,480,760,430,'전장',None,GOLD,0,t/.6);return im
    if k in('b1','b2','b3'):
        u=[0]*4 if k=='b1' else [g('전쟁노래'),g('알터랙'),0,0] if k=='b2' else [1,1,g('검은창'),g('아라시')]
        return bars(L,'전장별 호드 승률','한국, 60레벨, 12월 30일',[('전쟁노래 협곡',45,MID,'45%'),('알터랙 계곡',52,MID,'52%'),('검은창 군도',75,H,'75%'),('아라시 분지',78,H,'78%')],u,95,50)
    if k=='b4':
        im=clip.get();u=g('아라시',.4)
        if u>0: tx(ImageDraw.Draw(im),960,440,'아라시 분지',int(120+50*ease(u)),'white',**STK)
        return im
    if k=='m1':
        n=(t>w('마구간'))+(t>w('농장'))+(t>w('대장간'))+(t>w('제재소'))+(t>w('금광'));m=Mp('side')
        for i,q in enumerate(('ST','FA','BS','LM','GM')):
            if i<n: m.node(q,(0,1,None,None,None)[i])
        def f(d,X,W):
            tx(d,X,170,'거점 다섯 곳',76,INK,'lm')
            for i,(a,b,c) in enumerate((('마구간','얼라이언스 앞',B),('농장','호드 앞',H),('대장간','한가운데',INK),('제재소','왼쪽 아래',INK),('금광','오른쪽 위',INK))):
                if i<n: y=310+i*112;tx(d,X,y,a,54,c,'lm');tx(d,X+W,y,b,40,SUB,'rm');d.line((X,y+54,X+W,y+54),fill='#D3DAE5',width=2)
        return mapside(m,f,n)
    if k=='m2':
        m=Mp('side');[m.node(q) for q in N];u=ease(t/max(1.5,D-.4))
        for q in('BS','LM','GM'): trail(m,'GA',q,u,B);trail(m,'GH',q,u,H)
        return mapside(m,lambda d,X,W:(tx(d,X,360,'문에서',76,INK,'lm'),tx(d,X,455,'깃발까지',76,INK,'lm'),tx(d,X,570,'실제 지형 위에서 측정',42,GOLD,'lm'),tx(d,X,630,'오차 10~15야드(추정)',36,SUB,'lm')))
    if k=='m3': return routes(L,'BS',ease(t/2.6),(503,467))
    if k=='m4': return routes(L,'LM',ease((t-1)/2.6),(486,522))
    if k=='m5': return routes(L,'GM',ease(t/1.6),(466,474))
    if k=='m6':
        im=L.cv();d=ImageDraw.Draw(im);tt(L,d,960,110,'하나씩 나눠 가졌다',84);a=.22*math.sin(t*3)*math.exp(-t*1.1);x,y=960,330;c,s=math.cos(a)*460,math.sin(a)*460;d.polygon([(960,320),(900,820),(1020,820)],fill='#EEF2F8');d.line((x-c,y-s,x+c,y+s),fill='white',width=20)
        for q,n,sub,cc in((-1,'제재소','얼라이언스가 가깝다',B),(1,'대장간','호드가 가깝다',H)): X,Y=x+q*c,y+q*s;d.line((X,Y,X,Y+130),fill='white',width=6);d.rounded_rectangle((X-280,Y+130,X+280,Y+340),28,fill=cc);tx(d,X,Y+205,n,84,'white');tx(d,X,Y+290,sub,46,'white')
        return im
    if k=='m7':
        tm=min(37.5,(t-.2)/max(1,D-1.4)*37.5);tm=max(0,tm);m=Mp('side');[m.node(q) for q in N];ua,uh=min(1,tm*14/503.1),min(1,tm*14/467.3);trail(m,'GA','BS',ua,B);trail(m,'GH','BS',uh,H);q=max(0,min(2.6,tm-467.3/14))
        return mapside(m,lambda d,X,W:(tx(d,X,240,'대장간 도착 시간 차이',46,SUB,'lm'),tx(d,X-8,430,f'{q:.1f}초',210,H if q>0 else MID,'lm'),tx(d,X,590,'빠른 탈것 기준 계산값',38,SUB,'lm'),q>0 and tx(d,X,700,'호드가 먼저 도착',58,INK,'lm')))
    SIM={'x1':(8,0,0),'x2':(8,0,45),'x3':(8,45,320),'y1':(12,0,33.5),'y2':(12,33.5,41),'y3':(12,41,82),'y4':(12,82,138),'y5':(12,138,450)}
    if k=='x1': return sim(L,8,0,vt,lat=min(1,max(.001,(D-.2-t)/1.3)))
    if k in SIM: n,a,b=SIM[k];return sim(L,n,a+(b-a)*t/D,vt,k=='y4' and t>w('대장간을'))
    if k in('x4','y6'):
        n,a=(8,320) if k=='x4' else (12,450);E=trace(n)[-1][0];q=w.pre+(.1 if k=='x4' else 0)
        if t<q: return sim(L,n,a+(E-a)*t/q,vt)
        if k=='y6' and t>=w('천 판')-.1: return tally(L,12,(t-w('천 판')+.1)/2.6)
        return sim(L,n,E,vt,win=max(.01,((t-q)*.75)%1))
    if k=='x5': return tally(L,8,(t-.2)/3.2)
    if k=='y7': return bars(L,'대장간에 몰리면, 호드 승률','전사 15 대 15 가상 실험, 각 1,000판',[('나눠 가기|대장간 8명',40,MID,'40%'),('몰려가기|대장간 12명',83,H,'83%')],[g('실력',.6,.1),g('83',.5,-.6)],105,50)
    if k=='z1': return bars(L,'호드 승률','실제 기록은 한국 60레벨, 12월 30일',[('실제 기록|한국 서버',78,H,'78'),('가상 실험|대장간 12명씩',83,MID,'83')],[g('실제',.5),g('83',.5,-.5)],105,50)
    if k=='z2':
        im=L.cv();d=ImageDraw.Draw(im);tt(L,d,960,100,'아직 확인하지 못한 것',84)
        for i,(a,q,n,c) in enumerate((('실험에서 대장간에 간 인원','실제 경기',12,H),('공략 글이 권하는 인원','공략',9,GOLD))):
            if t>w(q):
                y=280+i*210;d.rounded_rectangle((200,y-85,1720,y+85),26,fill='white');tx(d,250,y,a,50,INK,'lm')
                for j in range(n): x=950+j*46;d.ellipse((x-17,y-17,x+17,y+17),fill=c if j<7 or n==12 else BG,outline=c,width=5)
                tx(d,1680,y,'12명' if n==12 else '7~9명',62,c,'rm')
        if t>w('팀 조직력'): y=700;d.rounded_rectangle((200,y-85,1720,y+85),26,fill='white');tx(d,250,y,'팀 조직력의 차이',50,INK,'lm');tx(d,1680,y,'따로 떼어 보지 못함',58,H,'rm')
        return im
    if k=='z3':
        return mapside(ds().copy(),lambda d,X,W:(tx(d,X,170,'검은창 군도',76,INK,'lm'),tx(d,X,310,'한가운데까지 거리',38,SUB,'lm'),tx(d,X,385,'얼라이언스 300야드',58,B,'lm'),tx(d,X,465,'호드 314야드',58,H,'lm'),t>w('호드가 75') and (tx(d,X,620,'그런데 호드 승률',38,SUB,'lm'),tx(d,X,740,'75%?',160,INK,'lm'))))
    if k=='z4':
        im=clip.get()
        if t>w('대장간으로'): d=ImageDraw.Draw(im);tx(d,960,420,'대장간으로 몰릴수록',110,'white',**STK);t>w('얼라이언스') and tx(d,960,570,'얼라이언스가 불리',130,'white',**STK)
        return im
    if k=='e1':
        im=L.cv();d=ImageDraw.Draw(im);tx(d,960,90,'배치를 서로 다르게',84)
        for q,n,c,al,y in(('호드는','호드',H,AL[12],250),('얼라이언스는','얼라이언스',B,AL[8],570)):
            if t>w(q): tx(d,250,y-30,n,64,c,'lm');boxes(d,250,y+20,al,1420,c,180,46)
        return im
    if k=='e2':
        if t<w('대장간을'): return tally(L,0,(t-.1)/2)
        k='e4'
    if k=='e4':
        m=Mp('side');[m.node(q,o) for q,o in(('BS',1),('FA',1),('ST',0),('LM',0),('GM',0))]
        for q in('ST','LM','GM'): x,y=m.P(AB[q]);z=(vt*.8)%1;m.circ(x,y,20+40*z,B,4,1-z)
        return mapside(m,lambda d,X,W:(tx(d,X,250,'얼라이언스가 지킬 곳',46,SUB,'lm'),[(d.rounded_rectangle((X,345+i*140,X+8,435+i*140),4,fill=B),tx(d,X+40,390+i*140,s,84,INK,'lm')) for i,s in enumerate(('마구간','제재소','금광'))]))
    if k in('e5','p5'):
        m=Mp('tall' if L.v else 'side');[m.node(q) for q in N];n=int(min(1,max(0,(t-w('대장간에'))/2))*9);x,y=m.P(AB['BS']);z=(vt*.7)%1;m.circ(x,y,40+70*z,GOLD,4,1-z)
        for j in range(n): a,b=slot(0,j);m.dot(*m.P((AB['BS'][0]+a,AB['BS'][1]+b)),B,9)
        if L.v:
            im=m.pil();d=ImageDraw.Draw(im);d.rounded_rectangle((180,250,840,430),30,fill='white');tx(d,510,300,'오늘 대장간에',40,SUB);tx(d,510,372,f'{n}명?' if n else '몇 명?',76,GOLD);return im
        return mapside(m,lambda d,X,W:(tx(d,X,350,'우리 팀은 대장간에',46,SUB,'lm'),tx(d,X-6,500,f'{n}명?' if n else '몇 명?',180,GOLD,'lm')))
    if k in('e6','p6'):
        im=clip.get();d=ImageDraw.Draw(im);y=800 if L.v else 400;s='팔로우' if L.v else '구독'
        if L.v or t<w('구독'): 
            if not L.v: tx(d,960,y,'대장간에 몇 명 갔나요?',130,'white',**STK);return im
        pill(d,L.cx,y,s,120,H,'white',px=70,py=24);tx(d,L.cx,y+190,'더 다양한 소식 만나 보세요' if L.v else '더 다양한 게임 이야기',68,'white',**STK);return im
    if k=='p1': return sim(L,8,0,vt,lat=min(1,max(.001,(D-.1-t)/1.1)))
    if k=='p2':
        q=w('천 판')-.1;E=trace(8)[-1][0]
        return sim(L,8,E*(t/q)**2.2,vt) if t<q else tally(L,8,(t-q)/1.8)
    if k=='p3': return sim(L,12,41*t/D,vt)
    if k=='p4':
        q=w('호드, 830')-.1;E=trace(12)[-1][0]
        return sim(L,12,41+(E-41)*(t/q)**2.6,vt,t/q<.4) if t<q else tally(L,12,(t-q)/1.3)
    raise KeyError(k)
@functools.lru_cache(None)
def ds():
    P=[DI[q] for q in('CO','TO','CA','RU','FL','gA','gH')];x0,x1,y0,y1=min(p[0] for p in P),max(p[0] for p in P),min(p[1] for p in P),max(p[1] for p in P);k=780/(y1-y0);v=(k,(x0+x1)/2-560/k,y0-70/k,1920,1080)
    m=Mp('side',terrain(J+'/sim/mm_ds.png','side',*v));m.k,m.x0,m.y0=v[:3];[m.node(None,xy=m.P(DI[q])) for q in('CO','TO','CA','RU','FL')]
    for q,c in(('gA',B),('gH',H)): m.dot(*m.P(DI[q]),c,11)
    im=m.pil(None);d=ImageDraw.Draw(im)
    for q,c,n,dy in(('gA',B,'얼라이언스',34),('gH',H,'호드',-34)): x,y=m.P(DI[q]);tx(d,x,y+dy,n,28,c,'mm',3)
    return im
# ---------- 자막·시간 ----------
def chunks(s,mx):
    o=[]
    for p in re.findall(r'[^.,?]+[.,?]*(?:\d[^.,?]*[.,?]*)*',s):
        p=p.strip()
        if o and len(o[-1])+len(p)<mx and not o[-1][-1] in'.?': o[-1]+=' '+p;continue
        k=math.ceil(len(p)/mx)
        while k>1:
            z=len(p)/k;c=min((i for i,ch in enumerate(p) if ch==' '),key=lambda i:abs(i-z)+50*p[i+1:].startswith(('개','판','명','야드')));o.append(p[:c]);p=p[c+1:];k-=1
        o.append(p)
    return o
PRE={'x4':2.6,'y6':2.8,'c1a':.25};POST={'c1e':.7,'x4':1.0,'x5':.9,'y6':1.0,'y7':.8,'s5':.5,'s4':.7,'b3':.6,'m7':.8,'e2':.6,'e6':1.6,'p6':1.0,'p4':.7,'p2':.5,'k1':.9,'k2':.3,'k3':.3,'s6':.3,'j5':.3,'r5':.5,'c1b':.5}
class When:
    def __init__(s,text,pre,v,pd): s.t,s.pre,s.v,s.pd=text,pre,v,pd
    def __call__(s,q):
        i=s.t.find(q);assert i>=0,(q,s.t);return s.pre+s.v*i/len(s.t)
def voice(p):
    w=wave.open(p);a=np.frombuffer(w.readframes(w.getnframes()),np.int16).reshape(-1,w.getnchannels()).mean(1)/32768;sr=w.getframerate();on=np.where(np.abs(a)>.012)[0];a=a[max(0,on[0]-int(.04*sr)):on[-1]+int(.1*sr)]
    if sr!=48000: a=np.interp(np.arange(0,len(a),sr/48000),np.arange(len(a)),a)
    return a.astype(np.float32)
@functools.lru_cache(None)
def plan(mode):
    Q=LL if mode=='long' else SS;o=[];t=0;vd=J.replace('-long','-'+mode)+'/voice/';pd=0
    for i,x in enumerate(Q):
        a=voice(vd+f'voice_{i+1:02d}.wav');v=len(a)/48000;pre=PRE.get(x[0],.12);D=round((pre+v+.22+POST.get(x[0],.1))*FPS)/FPS;o.append(dict(k=x[0],text=x[1],a=a,v=v,pre=pre,D=D,t=t,pd=pd));t+=D;pd=D
    return o
@functools.lru_cache(200)
def capimg(L,s):
    f=fit(s,52 if L.v else 48,860 if L.v else 1700);w=F(f).getlength(s);p=30;W,h=int(w+64),int(f*1.2+30);a=np.zeros((h+2*p,W+2*p),np.float32);a[p+5:p+5+h,p:p+W]=74;a=cv2.GaussianBlur(a,(0,0),9);im=Image.new('RGBA',(W+2*p,h+2*p),(30,42,70,0));im.putalpha(Image.fromarray(a.astype(np.uint8)))
    t=Image.new('RGBA',im.size,(255,255,255,0));d=ImageDraw.Draw(t);d.rounded_rectangle((p,p,p+W-1,p+h-1),18,fill=(255,255,255,242));d.text((im.width/2,im.height/2),s,font=F(f),fill=INK+(255,),anchor='mm');return Image.alpha_composite(im,t)
def frames(mode,e,only=None):
    L=Lay(mode=='short');w=When(e['text'],e['pre'],e['v'],e['pd']);cl=Clip(L,*(CLIPS[e['k']] if not(L.v and e['k']=='c1b') else (BFA,129,WIDE)),dur=e['D']) if e['k'] in CLIPS else None;cs=chunks(e['text'],19 if L.v else 30);n=sum(map(len,cs));b=[];q=0
    for c in cs: b.append((e['pre']+e['v']*q/n,capimg(L,c)));q+=len(c)
    simreset();pv={'c1e':'c1d','x2':'x1','x3':'x2','x4':'x3','y2':'y1','y3':'y2','y4':'y3','y5':'y4','y6':'y5','p2':'p1','p4':'p3'}.get(e['k'])
    if pv:   # 앞 장면의 끝 1초를 미리 돌려 점의 자취가 이어지게 한다
        z=next(x for x in plan(mode) if x['k']==pv);w2=When(z['text'],z['pre'],z['v'],z['pd'])
        for i in range(round(z['D']*FPS)-30,round(z['D']*FPS)): scene(L,pv,i/FPS,z['D'],w2,z['t']+i/FPS,None)
    for i in range(round(e['D']*FPS)):
        t=i/FPS
        if only is not None and i not in only:
            if cl:cl.get()
            if e['k'][0] in'xypc' and not cl and i>=min(only)-25 if only else False: scene(L,e['k'],t,e['D'],w,e['t']+t,cl)
            continue
        im=scene(L,e['k'],t,e['D'],w,e['t']+t,cl);c=[x for x in b if x[0]<=t+.05]
        if c: c=c[-1][1];im.paste(c,(int(L.cx-c.width/2),int(L.capy-c.height/2)),c)
        yield i,im
def seg(a):
    mode,i,e=a;L=Lay(mode=='short');o=f'/tmp/ar/{mode}_{i:02d}.mp4'
    p=subprocess.Popen(['ffmpeg','-y','-loglevel','error','-f','rawvideo','-pix_fmt','rgb24','-s',f'{L.W}x{L.H}','-r','30','-i','-','-c:v','libx264','-preset','veryfast','-crf','18','-threads','2','-pix_fmt','yuv420p','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709',o+'.t.mp4'],stdin=subprocess.PIPE)
    th=J+'/thumb_short.jpg'
    for q,im in frames(mode,e):
        if mode=='short' and i==0 and q<15 and os.path.exists(th): im=Image.open(th).convert('RGB').resize((1080,1920))
        p.stdin.write(im.tobytes())
    p.stdin.close();assert p.wait()==0;os.rename(o+'.t.mp4',o);return o
def check(mode,out,ks=None):
    P=plan(mode);L=Lay(mode=='short');ims=[]
    for e in P:
        if ks and e['k'] not in ks: continue
        n=round(e['D']*FPS);pick={int(n*.88)} if len(e['text'])<60 else {int(n*.4),int(n*.9)}
        for i,im in frames(mode,e,pick): im=im.resize((270,480) if L.v else (640,360));ImageDraw.Draw(im).text((6,4),e['k'],font=F(22),fill=(255,0,255));ims.append(im)
    c=5 if L.v else 4;pg=20 if L.v else 20
    for p in range(0,len(ims),pg):
        q=ims[p:p+pg];s=q[0].size;g=Image.new('RGB',(s[0]*c,s[1]*-(-len(q)//c)))
        for i,im in enumerate(q): g.paste(im,(i%c*s[0],i//c*s[1]))
        g.save(f'{out}_{p//pg}.jpg',quality=85)
    print('길이',P[-1]['t']+P[-1]['D'],len(ims))
if __name__=='__main__':
    mode,out=sys.argv[1:3]
    if '--check' in sys.argv: check(mode,out,sys.argv[4].split(',') if len(sys.argv)>4 else None);sys.exit()
    os.makedirs('/tmp/ar',exist_ok=True);P=plan(mode);tot=P[-1]['t']+P[-1]['D'];only=set(os.environ.get('ONLY','').split(','))-{''}
    job=[(mode,i,e) for i,e in enumerate(P) if not only or e['k'] in only]
    with Pool(2) as p:
        for _ in p.imap_unordered(seg,sorted(job,key=lambda x:-x[2]['D'])): pass
    a=np.zeros(int(tot*48000)+10,np.float32)
    for e in P: q=int((e['t']+e['pre'])*48000);a[q:q+len(e['a'])]+=e['a']
    a.tofile('/tmp/ar/v.f32');open('/tmp/ar/l.txt','w').write(''.join(f"file '/tmp/ar/{mode}_{i:02d}.mp4'\n" for i in range(len(P))))
    mus=J+'/../../music/'+('interloper.mp3' if mode=='long' else 'volatile_reaction.mp3')
    subprocess.run(['ffmpeg','-y','-loglevel','error','-f','concat','-safe','0','-i','/tmp/ar/l.txt','-f','f32le','-ar','48000','-ac','1','-i','/tmp/ar/v.f32','-stream_loop','-1','-i',mus,'-filter_complex',f'[1:a]loudnorm=I=-15:TP=-1.5,aresample=48000[a];[2:a]loudnorm=I=-29:TP=-6,aresample=48000,afade=t=in:d=0.6,afade=t=out:st={tot-2:.2f}:d=2[m];[a][m]amix=inputs=2:duration=first:normalize=0,alimiter=limit=0.8:level=false[x]','-map','0:v','-map','[x]','-t',f'{tot:.3f}','-c:v','copy','-c:a','aac','-b:a','192k','-movflags','+faststart',out],check=True)
    import json;json.dump([[e['k'],round(e['t'],2),round(e['D'],2)] for e in P],open(J.replace('-long','-'+mode)+'/timeline.json','w'));print(out,tot)
