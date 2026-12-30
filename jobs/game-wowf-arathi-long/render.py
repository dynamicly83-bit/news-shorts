#!/usr/bin/env python3
"""아라시 편. python3 render.py long|short out.mp4 [--check]  화면은 모두 여기서 그린다."""
import sys,os,math,random,subprocess,re,wave,io,contextlib,functools
from math import dist
from multiprocessing import Pool
import numpy as np
from PIL import Image,ImageDraw,ImageFont,ImageEnhance
J=os.path.dirname(os.path.abspath(__file__));sys.path[:0]=[J,J+'/sim']
with contextlib.redirect_stdout(io.StringIO()):
    from gy import GAB as G,AB,DI,sp
from script import L as LL,S as SS
CL='/mnt/user-data/uploads/뉴스쇼츠/클립/'
FP='/usr/share/fonts/opentype/noto/NotoSansCJK-Black.ttc'
@functools.lru_cache(None)
def F(s): return ImageFont.truetype(FP,int(s),index=1)
B,H,BG,INK,SUB,GOLD=(36,110,240),(226,48,40),(247,243,232),(28,28,34),(107,101,87),(184,121,0)
FPS=30
ease=lambda x:1-(1-min(1,max(0,x)))**3
def tx(d,x,y,s,f,c=INK,a='mm',st=0,sc='white'): d.text((x,y),s,font=F(f),fill=c,anchor=a,stroke_width=st,stroke_fill=sc)
def fit(s,f,w):
    while F(f).getlength(s)>w: f-=2
    return f
def pill(d,x,y,s,f,bg=INK,c='white',px=36,py=14):
    w=F(f).getlength(s);h=f*1.2;d.rounded_rectangle((x-w/2-px,y-h/2-py,x+w/2+px,y+h/2+py),(h/2+py)*.55,fill=bg);tx(d,x,y,s,f,c)
def cross(im,cx,cy,r,u):
    if u<=0: return
    d=ImageDraw.Draw(im);w=int(r*.17)
    for k,(a,b) in enumerate((((-1,-1),(1,1)),((1,-1),(-1,1)))):
        v=min(1,max(0,u*2-k))
        if v>0: d.line((cx+a[0]*r,cy+a[1]*r,cx+(a[0]+(b[0]-a[0])*v)*r,cy+(a[1]+(b[1]-a[1])*v)*r),fill=H,width=w)
# ---------- 지도와 점 ----------
S=['GA','GH','ST','BS','FA','LM','GM','gST','gBS','gFA','gLM','gGM','gA','gH'];N=['ST','BS','FA','LM','GM']
BX=(205,190,865,850);K2=1080/660;T=lambda p:((p[0]-BX[0])*K2,(p[1]-BX[1])*K2)
def bright(p,box):
    m=Image.open(p).convert('RGB').crop(box).resize((1080,1080),Image.LANCZOS);m=ImageEnhance.Brightness(m).enhance(2.1);return Image.blend(m,Image.new('RGB',m.size,'white'),.18)
NM={'ST':('마구간',-88,-4),'BS':('대장간',-112,0),'FA':('농장',0,60),'LM':('제재소',0,64),'GM':('금광',78,24)}
@functools.lru_cache(None)
def base(names=99):
    m=bright(J+'/sim/mm_ab.png',BX);d=ImageDraw.Draw(m)
    for r in('gST','gFA','gBS','gLM','gGM'): x,y=T(AB[r]);d.ellipse((x-9,y-9,x+9,y+9),outline='white',width=3)
    for k,n in(('GA','얼라 출발'),('GH','호드 출발')):
        x,y=T(AB[k]);tx(d,x+(30 if k=='GA' else -30),y+(-34 if k=='GA' else 36),n,34,B if k=='GA' else H,'mm',6)
    for i,k in enumerate(('ST','FA','BS','LM','GM')):
        if i<names: n,dx,dy=NM[k];x,y=T(AB[k]);tx(d,x+dx,y+dy,n,42,INK,'mm',7)
    return m
def flag(d,x,y,c,r=20):
    d.ellipse((x-r,y-r,x+r,y+r),fill=c,outline='white',width=4);w='#444' if c==(255,255,255) else 'white'
    d.line((x-4,y-10,x-4,y+11),fill=w,width=3);d.polygon([(x-3,y-10),(x+10,y-5),(x-3,y)],fill=w)
NEU=(150,140,120)
def flags(d,own={}):
    for k in N: flag(d,*T(AB[k]),own.get(k,NEU))
@functools.lru_cache(None)
def path(r,v):
    q=[T(p) for p in sp(G,AB[r],AB[v])[1]];l=[0]
    for a,b in zip(q,q[1:]):l.append(l[-1]+dist(a,b))
    return q,l
def at(r,v,f):
    q,l=path(r,v);e=f*l[-1]
    for i in range(1,len(q)):
        if e<=l[i] or i==len(q)-1:
            u=(e-l[i-1])/max(1e-6,l[i]-l[i-1]);a,b=q[i-1],q[i];n=max(1e-6,dist(a,b));return a[0]+(b[0]-a[0])*u,a[1]+(b[1]-a[1])*u,-(b[1]-a[1])/n,(b[0]-a[0])/n
def trail(d,r,v,f,c,w=11):
    q,l=path(r,v);e=f*l[-1];p=[q[0]]
    for i in range(1,len(q)):
        if l[i]<e:p.append(q[i])
        else:break
    p.append(at(r,v,f)[:2])
    if len(p)>1:d.line(p,fill='white',width=w+7,joint='curve');d.line(p,fill=c,width=w,joint='curve')
    x,y=p[-1];d.ellipse((x-13,y-13,x+13,y+13),fill=c,outline='white',width=4)
@functools.lru_cache(None)
def trace(n):
    o=[]
    for l in open(f'{J}/sim/tr{n}.txt'):
        x=list(map(float,l.split()));o.append((x[0],x[1],x[2],[tuple(x[3+3*i:6+3*i]) for i in range(5)],[tuple(x[18+5*i:23+5*i]) for i in range(30)]))
    return o
RND=random.Random(3);OFF=[(-1)**i*(4+8*(i%4)) for i in range(30)];ALO=[((i*7)%15-7)*7.5 for i in range(30)];pos={};lastdead={}
def slot(s,j): r=32+23*(j//5);a=((-1.15 if s==0 else 1.15)+(-.95+.47*(j%5)));return r*math.cos(a)*1.2,r*math.sin(a)*1.1
def simmap(n,tm,vt,ring=0):
    tr=trace(n);t,sa,sh,nd,pl=tr[min(len(tr)-1,int(tm/.2+.5))];im=base().copy();d=ImageDraw.Draw(im)
    if ring:
        for k,c,s in(('gBS',H,'대장간 부활 지점'),('gST',B,'마구간 부활 지점')):
            x,y=T(AB[k]);r=26+10*math.sin(vt*6);d.ellipse((x-r,y-r,x+r,y+r),outline=c,width=8);tx(d,x+(165 if k=='gBS' else 175),y-32,s,36,c,'mm',7)
    for i,(o,cb,rm) in enumerate(nd):
        c=B if o==0 else H if o==1 else NEU
        if cb>=0: c=(255,255,255) if int(vt*5)%2 else (B if cb==0 else H)
        flag(d,*T(AB[N[i]]),c)
    cnt=[[0]*5,[0]*5];dead=[0,0]
    for i,(st,row,v,f,hp) in enumerate(pl):
        s=0 if i<15 else 1;st,v,row=int(st),int(v),int(row);c=B if s==0 else H
        if st==2:
            dead[s]+=1
            if i not in lastdead and i in pos: lastdead[i]=(vt,)+pos[i]
            if i in lastdead and vt-lastdead[i][0]<.7:
                x,y=lastdead[i][1:];d.line((x-10,y-10,x+10,y+10),fill=c,width=6);d.line((x-10,y+10,x+10,y-10),fill=c,width=6)
            continue
        lastdead.pop(i,None)
        if st==0: L_=path(S[row],N[v])[1][-1];x,y,nx,ny=at(S[row],N[v],min(1,max(0,f+ALO[i]/L_*min(1,f*8)*min(1,(1-f)*8))));x+=nx*OFF[i];y+=ny*OFF[i]
        else:
            j=cnt[s][v];cnt[s][v]+=1;a,b=slot(s,j);x,y=T(AB[N[v]]);x+=a;y+=b
            if any(p[0]==1 and p[2]==v for p in (pl[15:] if s==0 else pl[:15])): x+=RND.uniform(-4,4)-(6 if s else -6);y+=RND.uniform(-4,4)
        pos[i]=(x,y);r=12;d.ellipse((x-r,y-r,x+r,y+r),fill=c,outline='white',width=3)
        if st==1 and hp<99: d.rectangle((x-10,y-18,x+10,y-14),fill='white');d.rectangle((x-10,y-18,x-10+20*hp/100,y-14),fill=(40,170,70))
    return im,t,sa,sh,cnt,dead
AL={8:(1,8,3,3),12:(1,12,1,1)}
def boxes(d,X,y,al,w,c=None,h=120,f=30):
    g=12;bw=(w-3*g)/4
    for q,(n,a) in enumerate(zip(('첫 거점','대장간','제재소','금광'),al)):
        x=X+q*(bw+g);d.rounded_rectangle((x,y,x+bw,y+h),16,fill='#FFE08A' if q==1 else 'white');tx(d,x+bw/2,y+h*.28,n,f);tx(d,x+bw/2,y+h*.68,f'{a}명',f*1.6,c or INK)
def sim(L,n,tm,vt,spd,ring=0,win=0):
    m,t,sa,sh,cnt,dead=simmap(n,tm,vt,ring);im=L.cv()
    if win: d=ImageDraw.Draw(m);w=sh>sa;d.rounded_rectangle((140,430,940,650),34,fill=H if w else B);tx(d,540,540,'호드 승리' if w else '얼라이언스 승리',104,'white')
    if L.v:
        im.paste(m.resize((900,900)),(60,370));d=ImageDraw.Draw(im);tx(d,510,268,'똑같은 전사 15 대 15',62);tx(d,510,335,'대장간 '+('8명, 나머지는 나눠서' if n==8 else '12명, 몰려가기'),46,GOLD)
        for x,nm,sc,c in((60,'얼라',sa,B),(520,'호드',sh,H)):
            d.rounded_rectangle((x,1285,x+440,1375),18,fill='white');sc>80 and d.rounded_rectangle((x,1285,x+440*sc/2000,1375),18,fill=c);tx(d,x+24,1330,nm,44,'white' if sc>400 else c,'lm',3 if sc>400 else 0,c);tx(d,x+420,1330,f'{int(sc)}',50,INK,'rm',4)
        if spd>=2: pill(d,840,425,f'{spd:.0f}배속' if spd<300 else '빨리 감기',42,GOLD,px=22,py=8)
        return im
    im.paste(m.resize((930,930)),(0,0));d=ImageDraw.Draw(im);X,W=985,890
    tx(d,X,58,'똑같은 전사 15 대 15',62,INK,'lm');d.rounded_rectangle((X,112,X+W,212),20,fill='white');tx(d,X+30,162,f'{int(t)//60}:{int(t)%60:02d}',62,INK,'lm')
    if spd>=2: tx(d,X+W-30,162,f'{spd:.0f}배속',54,GOLD,'rm')
    for q,(nm,sc,c) in enumerate((('얼라이언스',sa,B),('호드',sh,H))):
        y=262+q*125;tx(d,X,y,nm,42,c,'lm');tx(d,X+W,y,f'{int(sc)}',56,c,'rm');d.rounded_rectangle((X,y+34,X+W,y+68),14,fill='#E4DDCB')
        if sc>40:d.rounded_rectangle((X,y+34,X+W*sc/2000,y+68),14,fill=c)
    tx(d,X,532,'처음 배치 (양 팀 똑같음)',36,SUB,'lm');boxes(d,X,562,AL[n],W,None,134,34)
    tx(d,X,745,'지금 대장간에 있는 인원',36,SUB,'lm')
    for s,c in((0,B),(1,H)):
        for j in range(cnt[s][1]): x=X+18+j*46;y=800+s*56;d.ellipse((x-16,y-16,x+16,y+16),fill=c)
        tx(d,X+W,800+s*56,f'{cnt[s][1]}명',42,c,'rm')
    tx(d,X,905,f'부활 대기  얼라 {dead[0]}명, 호드 {dead[1]}명',32,SUB,'lm')
    return im
@functools.lru_cache(None)
def res(n): return [l.split()[1]=='1.0' for l in open(f'{J}/sim/games{n}.txt')] if n else [False]*1000
def tally(L,n,u,ttl='같은 조건으로 천 판'):
    im=L.cv();d=ImageDraw.Draw(im);k=int(min(1,max(0,u))**1.6*1000);r=res(n);c=25 if L.v else 50;st=34 if L.v else 33;x0=510-12*st if L.v else 960-24.5*st;y0=390 if L.v else 150;R=13;a=sum(r[:k])
    tx(d,L.cx,300 if L.v else 70,ttl,64)
    if L.v: st2=21.5;R=9
    for i in range(k):
        x=x0+(i%c)*st;y=y0+(i//c)*(st2 if L.v else st);d.ellipse((x-R,y-R,x+R,y+R),fill=H if r[i] else B)
    y=1310 if L.v else 865;o=230 if L.v else 400;f=70 if L.v else 84;tx(d,L.cx-o,y,f'얼라 {k-a}승',f,B);tx(d,L.cx+o,y,f'호드 {a}승',f,H);return im
# ---------- 그림판 ----------
class Lay:
    def __init__(s,v): s.v=v;s.W,s.H=(1080,1920) if v else (1920,1080);s.cx=510 if v else 960;s.capy=1455 if v else 1003
    def cv(s): return Image.new('RGB',(s.W,s.H),BG)
def head(L,d,ttl,tag=None):
    y=270 if L.v else 72;tx(d,L.cx,y,ttl,fit(ttl,72,880 if L.v else 1700))
    if tag: tx(d,L.cx,y+(70 if L.v else 66),tag,fit(tag,36,900),SUB)
def card(im,cx,cy,w,h,s,sub=None,c=INK,out=0,u=1):
    d=ImageDraw.Draw(im);w2=w*max(.03,abs(math.cos((1-ease(u))*math.pi/2)));d.rounded_rectangle((cx-w2/2+8,cy-h/2+10,cx+w2/2+8,cy+h/2+10),28,fill='#D9D1BC');d.rounded_rectangle((cx-w2/2,cy-h/2,cx+w2/2,cy+h/2),28,fill='white',outline=c,width=7)
    if u>.35: tx(d,cx,cy-(h*.12 if sub else 0),s,fit(s,int(h*.34),w-60),c);sub and tx(d,cx,cy+h*.24,sub,fit(sub,int(h*.13),w-60),SUB)
    if out>0: cross(im,cx,cy,min(w,h)*.36,out)
def suspect(L,s,num,out=0,u=1,big=None):
    im=L.cv();d=ImageDraw.Draw(im);tx(d,L.cx,300 if L.v else 100,f'용의자 {num}',70,SUB);card(im,L.cx,800 if L.v else (430 if big else 480),760,430,s,None,INK,out,u)
    if big and u>=1: tx(ImageDraw.Draw(im),L.cx,770,big,fit(big,84,1700),GOLD)
    return im
def bars(L,ttl,tag,items,us,mx=100,line=None,note=None):
    """items=[(이름,값,색,표시)] us=각 막대 0~1"""
    im=L.cv();d=ImageDraw.Draw(im);head(L,d,ttl,tag);n=len(items);x0,x1=(90,930) if L.v else (260,1660);yb=1230 if L.v else 800;yt=470 if L.v else 230;st=(x1-x0)/n;bw=min(230,st*.62)
    if line: y=yb-(yb-yt)*line/mx;d.line((x0-40,y,x1+40,y),fill='#A79F8B',width=4);tx(d,x1+52,y,str(line),40,SUB,'lm') if not L.v else None
    d.line((x0-40,yb,x1+40,yb),fill=INK,width=5)
    for i,(nm,q,c,lb) in enumerate(items):
        x=x0+st*(i+.5);u=ease(us[i]);h=(yb-yt)*q/mx*u
        if u>0: d.rounded_rectangle((x-bw/2,yb-h,x+bw/2,yb),14,fill=c);d.rectangle((x-bw/2,yb-min(h,20),x+bw/2,yb),fill=c);tx(d,x,yb-h-52,lb if u>.98 else str(round(q*u)),84,c,'mm',10,BG)
        for j,p in enumerate(nm.split('|')): tx(d,x,yb+44+j*48,p,fit(p,42,st-10),INK)
    if note: tx(d,L.cx,yb+(150 if L.v else 105) if not any('|' in i[0] for i in items) else yb+(180 if L.v else 125),note,fit(note,54,880 if L.v else 1700),GOLD)
    return im
CN=('사제','드루이드','성기사','흑마법사','사냥꾼','주술사','마법사','도적','전사')
ABA=(34.2,31.4,31.0,29.4,32.0,29.7,29.0,28.8,26.5);ABH=(75.2,71.8,73.4,71.7,70.6,70.5,70.6,70.6,69.5);WSA=(65.8,63.6,60.6,59.6,58.7,60.4,57.9,58.4,58.3);WSH=(45.2,43.2,42.0,39.2,40.2,40.7,38.8,36.3,35.7)
def classes(L,g,w,hi=False,dim=1):
    """g=등장 0~1, w=0 아라시 → 1 전쟁노래"""
    im=L.cv();d=ImageDraw.Draw(im);head(L,d,('아라시 분지' if w<.5 else '전쟁노래 협곡')+(', 직업별 승률' if not L.v else ''),'미국·유럽, 60레벨, 12월 29일');e=ease(w)
    for i,c in enumerate(CN):
        u=ease(g*2.2-i*.13);a=ABA[i]+(WSA[i]-ABA[i])*e;h=ABH[i]+(WSH[i]-ABH[i])*e
        if L.v:
            y=468+i*95;X=lambda v:300+(v-20)*10.4;tx(d,270,y,c,44,INK,'rm');d.line((X(20),y,X(80),y),fill='#DDD5C0',width=6);p=((X(20+(a-20)*u),y),(X(20+(h-20)*u),y));r=30;f=32
        else:
            x=235+i*182;Y=lambda v:790-(v-20)*9.6;tx(d,x,845,c,44);d.line((x,Y(20),x,Y(80)),fill='#DDD5C0',width=6);p=((x,Y(20+(a-20)*u)),(x,Y(20+(h-20)*u)));r=40;f=42
        if u<=0: continue
        d.line(p,fill='#B9B09A',width=10)
        for (x,y),v,c2 in((p[0],a,B),(p[1],h,H)):
            on=hi and((i==0 and c2==B)or(i==8 and c2==H));q=r+(14 if on else 0);d.ellipse((x-q,y-q,x+q,y+q),fill=c2,outline=GOLD if on else 'white',width=9 if on else 4);tx(d,x,y,f'{v:.0f}' if v!=69.5 else '70',f+(12 if on else 0),'white')
    y=1345 if L.v else 895;o=170;tx(d,L.cx-o,y,'● 얼라이언스' if not L.v else '● 얼라',42,B);tx(d,L.cx+o,y,'● 호드',42,H);return im
RC=(('전사',34.0,37.1),('성기사',58.4,65.3),('도적',44.1,48.4),('사제',55.2,59.3),('마법사',29.4,32.6),('흑마법사',50.0,56.3))
def races(L,us,note=None,sel=None):
    im=L.cv();d=ImageDraw.Draw(im);head(L,d,'1대1 결투 승률','60레벨, 같은 직업끼리 비교, 10월 30일~12월 28일');R=[RC[i] for i in sel] if sel else RC;n=len(R);x0,x1=(60,960) if L.v else (190,1730);yb=1200 if L.v else 770;yt=460 if L.v else 210;st=(x1-x0)/n;bw=min(150,st*.36);d.line((x0-20,yb,x1+20,yb),fill=INK,width=5)
    for i,(c,a,h) in enumerate(R):
        x=x0+st*(i+.5);tx(d,x,yb+44,c,fit(c,46,st-8));u=ease(us*1.6-i*.12)
        for k,(v,c2) in enumerate(((a,B),(h,H))):
            X=x+(k-.5)*(bw+8);hh=(yb-yt)*v/75*u
            if u>0: d.rounded_rectangle((X-bw/2,yb-hh,X+bw/2,yb),10,fill=c2);tx(d,X,yb-hh-34,f'{v:.0f}',54 if not L.v else 46,c2)
    y=yb+(108 if L.v else 112);tx(d,L.cx-150,y,'● 인간',44,B);tx(d,L.cx+150,y,'● 언데드',44,H)
    if note: tx(d,x1 if not L.v else L.cx,y if not L.v else 380+20,note,60,GOLD,'rm' if not L.v else 'mm')
    return im
def mapside(L,m,fn):
    im=L.cv();im.paste(m.resize((930,930)),(0,0));fn(ImageDraw.Draw(im),985,890);return im
def routes(L,k,u,big):
    m=base().copy();d=ImageDraw.Draw(m);flags(d);a,h=big
    trail(d,'GA',k,u,B);trail(d,'GH',k,u,H)
    def f(d,X,W):
        tx(d,X,110,'문에서 '+NM[k][0]+'까지',72,INK,'lm')
        for y,n,v,c in((330,'얼라이언스',a,B),(560,'호드',h,H)):
            w=v==min(a,h) and abs(a-h)>10 and u>=1;d.rounded_rectangle((X,y-95,X+W,y+95),26,fill='white',outline=c if w else None,width=9);tx(d,X+40,y,n,56,c,'lm');tx(d,X+W-40,y,f'{round(v*u)}야드',92,c,'rm')
        if u>=1: g=a-h;s='거의 똑같다' if abs(g)<10 else ('호드' if g>0 else '얼라이언스')+f'가 {abs(g)}야드 가깝다';tx(d,X+W/2,780,s,fit(s,72,W),GOLD)
    return mapside(L,m,f)
class Clip:
    def __init__(s,L,f,ss,crop,eq='brightness=0.05:gamma=1.25:saturation=1.1',dur=15):
        x,y,w,h=crop;s.L=L;s.n=L.W*L.H*3;vf=f'crop=iw*{w}:ih*{h}:iw*{x}:ih*{y},scale={L.W}:{L.H}:force_original_aspect_ratio=increase:flags=lanczos,crop={L.W}:{L.H},eq={eq},fps=30';s.p=subprocess.Popen(['ffmpeg','-loglevel','error','-ss',str(ss),'-t',str(dur+1),'-i',CL+f,'-vf',vf,'-f','rawvideo','-pix_fmt','rgb24','-'],stdout=subprocess.PIPE);s.last=None
    def get(s):
        b=s.p.stdout.read(s.n)
        if len(b)==s.n:s.last=b
        return Image.frombytes('RGB',(s.L.W,s.L.H),s.last)
WIDE=(.0,.13,1,.735);ZQ=(.2,.08,.54,.54);WG=(.25,.1,.58,.58);BFA,FOR,TRL,ZIQ,WSG='jSJr3dXZfcg_00000_00430.mp4','xXaXYxcbA6A_00001_00352.mp4','uQuKE0KDgiM_00001_00258.mp4','KRchNwY0PY0.mp4','kYbdyGwNhxY.mp4'
CLIPS={'c1a':(BFA,41,WIDE),'c1b':(BFA,78,WIDE),'c1c':(BFA,229,WIDE),'r4':(WSG,36,WG,'brightness=0.1:gamma=1.6:saturation=1.15'),'b4':(ZIQ,416,ZQ),'z4':(ZIQ,30,ZQ),'e3':(ZIQ,300,ZQ),'e6':(FOR,86,WIDE),'p6':(FOR,86,WIDE)}
STK=dict(st=9,sc=(20,20,28))
def big78(L,im,t):
    d=ImageDraw.Draw(im);u=ease(t/.5);y=760 if L.v else 440;f=int((210 if L.v else 300)*(.7+.3*u));o=210 if L.v else 370
    for x,s,q,c in((L.cx-o,'호드',78,(255,84,70)),(L.cx+o,'얼라' if L.v else '얼라이언스',22,(110,170,255))): tx(d,x,y,str(q),f,c,'mm',14,'white');tx(d,x,y-(170 if L.v else 230),s,80,'white',**STK)
    tx(d,L.cx,y,':',f,'white',**STK);pill(d,L.cx,y+(200 if L.v else 235),'한국 60레벨 아라시, 12월 30일',44,(255,255,255),INK)
def scene(L,k,t,D,w,vt,clip):
    """k 장면, t 장면 시간, D 길이, w(글자조각)=그 말이 나오는 시각"""
    g=lambda s,l=.5,b=0:min(1,max(0,(t-w(s)-b)/l))
    if k in('c1a','e3'): return clip.get()
    if k=='c1b': im=clip.get();big78(L,im,t);return im
    if k=='c1c':
        im=clip.get()
        for x,s,q in((430,'실력','실력'),(960,'직업','직업'),(1490,'종족','종족')):
            u=g(q,.35)
            if u>0: card(im,x,690,430,330,s+'?',u=u)
        return im
    if k=='c1d': return sim(L,12,max(0,t-3.2)*5.5,vt,5 if t>3.4 else 0)
    if k=='c1e':
        im=sim(L,12,max(0,w.pd-3.2)*5.5,vt,0);im=Image.blend(im,Image.new('RGB',im.size,'white'),.45);tx(ImageDraw.Draw(im),960,450,'결과는?',int(150+60*ease(t/.4)),H,'mm',16);return im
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
        if k=='k1': im=bars(L,'실력 탓?',TG+', 얼라 상위권',I,[g('전쟁노래',.5,-.3),g('50',.5,-.3)]);g('50',.1,.4)>=1 and pill(ImageDraw.Draw(im),510,262,'개인 실력만으론 설명 안 됨',50,H);return im
        q=I+J2;u=[g('얼라이언스',.8,.2),g('50')]+[0,0] if k=='s3' else [1,1,g('56',.4,-.3),g('65',.4,-.3)];im=bars(L,'같은 사람들의 승률',TG+', 성적 상위 3분의 1',q,u,85);d=ImageDraw.Draw(im);tx(d,610,890,'얼라이언스 상위권',46,B);k=='s4' and tx(d,1310,890,'호드 상위권',46,H);return im
    if k=='s5': return bars(L,'아라시 승률','미국, 60레벨, 12월 2~6일',[('얼라이언스|상위 3분의 1',50,B,'50%'),('호드|하위 3분의 1',57,H,'약 57%')],[g('얼라이언스 상위',.5),g('호드 하위',.5)],75)
    if k=='s6': return suspect(L,'실력',1,g('설명이',.5))
    if k=='j1': return suspect(L,'직업',2,0,t/.6,'60레벨 캐릭터 약 2만 9천 개' if t>w('60레벨') else None)
    if k=='j2': return classes(L,min(1,t/2.2),0,t>w('사제'))
    if k=='j3': return bars(L,'아라시 승률','미국·유럽, 60레벨, 12월 29일',[('얼라이언스 1등 직업|사제',34,B,'34%'),('호드 꼴찌 직업|전사',70,H,'70%')],[g('얼라이언스',.5),g('호드',.5,-.2)],90)
    if k=='j4': return classes(L,1,g('아홉',1.1))
    if k=='j5': return suspect(L,'직업',2,g('어렵',.5,-.3))
    if k=='k2':
        im=classes(L,min(1,t/1.2+.2),g('전쟁노래',.9));g('전부 얼라',.1)>=1 and pill(ImageDraw.Draw(im),510,262,'전쟁노래에선 전부 얼라 우세',56,B);return im
    if k=='r1': return suspect(L,'종족',3,0,t/.6,'대신, 1대1 결투 약 13만 6천 판' if t>w('대신') else None)
    if k=='r2' and t<w('같은 도적'):
        im=L.cv();d=ImageDraw.Draw(im);tx(d,960,130,'진영마다 가장 많은 종족',84)
        for x,q,c,a in((560,'인간',B,'얼라이언스'),(1360,'언데드',H,'호드')): card(im,x,510,620,440,q,a,c,u=g(q,.4))
        return im
    if k=='r2': return races(L,g('같은 도적',.8),None,(2,3))
    if k=='r3': return races(L,min(1,t/1),'차이 3~7점' if t>w('차이는') else None)
    if k=='k3': im=races(L,min(1,t/1),None);t>w('조금') and pill(ImageDraw.Draw(im),510,262,'차이 3~7점, 이것만으론 부족',54,H);return im
    if k=='r4':
        im=clip.get();d=ImageDraw.Draw(im)
        if t>w('전쟁노래'): pill(d,960,330,'전쟁노래 협곡',70,(255,255,255),INK);tx(d,960,520,'얼라이언스 승률 61%',130,(120,180,255),'mm',12,'white');pill(d,960,680,'미국·유럽, 60레벨, 12월 29일',42,(255,255,255),SUB)
        return im
    if k=='r5':
        im=L.cv();tx(ImageDraw.Draw(im),960,110,'셋 다 아니라면?',84)
        for i,s in enumerate(('실력','직업','종족')): card(im,430+530*i,500,440,440,s,out=1 if i<2 else g('종족만',.5,.5))
        return im
    if k=='b1' and t<w('한국'):
        im=L.cv();tx(ImageDraw.Draw(im),960,110,'남은 용의자',76,SUB);card(im,960,480,760,430,'전장',None,GOLD,0,t/.6);return im
    if k in('b1','b2','b3'):
        u=[0]*4 if k=='b1' else [g('전쟁노래'),g('알터랙'),0,0] if k=='b2' else [1,1,g('검은창'),g('아라시')]
        return bars(L,'전장별 호드 승률','한국, 60레벨, 12월 30일',[('전쟁노래 협곡',45,(214,150,60),'45%'),('알터랙 계곡',52,(214,150,60),'52%'),('검은창 군도',75,H,'75%'),('아라시 분지',78,H,'78%')],u,95,50)
    if k=='b4':
        im=clip.get();u=g('아라시',.4)
        if u>0: tx(ImageDraw.Draw(im),960,440,'아라시 분지',int(120+50*ease(u)),'white',**STK)
        return im
    if k=='m1':
        n=(t>w('마구간'))+(t>w('농장'))+(t>w('대장간'))+(t>w('제재소'))+(t>w('금광'));m=base(n).copy();d=ImageDraw.Draw(m)
        for i,q in enumerate(('ST','FA','BS','LM','GM')):
            if i<n: flag(d,*T(AB[q]),NEU,26)
        def f(d,X,W):
            tx(d,X,110,'거점 다섯 곳',80,INK,'lm')
            for i,(a,b,c) in enumerate((('마구간','얼라이언스 앞',B),('농장','호드 앞',H),('대장간','한가운데',INK),('제재소','왼쪽 아래',INK),('금광','오른쪽 위',INK))):
                if i<n: y=250+i*135;d.rounded_rectangle((X,y-56,X+W,y+56),20,fill='white');tx(d,X+36,y,a,60,c,'lm');tx(d,X+W-36,y,b,48,SUB,'rm')
        return mapside(L,m,f)
    if k=='m2':
        m=base().copy();d=ImageDraw.Draw(m);u=ease(t/max(1.5,D-.4))
        for q in('BS','LM','GM'): trail(d,'GA',q,u,B,9);trail(d,'GH',q,u,H,9)
        flags(d);return mapside(L,m,lambda d,X,W:(tx(d,X+W/2,330,'문에서 깃발까지',84),tx(d,X+W/2,480,'실제 지형 위에서 잰 거리',62,GOLD),tx(d,X+W/2,590,'오차 10~15야드(추정)',44,SUB)))
    if k=='m3': return routes(L,'BS',ease(t/2.6),(503,467))
    if k=='m4': return routes(L,'LM',ease((t-1)/2.6),(486,522))
    if k=='m5': return routes(L,'GM',ease(t/1.6),(466,474))
    if k=='m6':
        im=L.cv();d=ImageDraw.Draw(im);tx(d,960,110,'하나씩 나눠 가졌다',84);a=.22*math.sin(t*3)*math.exp(-t*1.1);x,y=960,330;c,s=math.cos(a)*460,math.sin(a)*460;d.polygon([(960,320),(900,820),(1020,820)],fill='#8C8370');d.line((x-c,y-s,x+c,y+s),fill=INK,width=20)
        for q,n,sub,cc in((-1,'제재소','얼라이언스가 가깝다',B),(1,'대장간','호드가 가깝다',H)): X,Y=x+q*c,y+q*s;d.line((X,Y,X,Y+130),fill=INK,width=6);d.rounded_rectangle((X-280,Y+130,X+280,Y+340),28,fill=cc);tx(d,X,Y+205,n,84,'white');tx(d,X,Y+290,sub,46,'white')
        return im
    if k=='m7':
        tm=min(37.5,(t-.2)/max(1,D-1.4)*37.5);tm=max(0,tm);m=base().copy();d=ImageDraw.Draw(m);flags(d);ua,uh=min(1,tm*14/503.1),min(1,tm*14/467.3);trail(d,'GA','BS',ua,B);trail(d,'GH','BS',uh,H)
        def f(d,X,W):
            tx(d,X+W/2,130,'대장간 도착 시간 차이',70);q=max(0,min(2.6,tm-467.3/14));tx(d,X+W/2,430,f'{q:.1f}초',230,H if q>0 else SUB);tx(d,X+W/2,640,'빠른 탈것 기준 계산값',50,SUB)
            if q>0: tx(d,X+W/2,770,'호드가 먼저 도착',72,H)
        return mapside(L,m,f)
    SIM={'x1':(8,0,0),'x2':(8,0,45),'x3':(8,45,320),'y1':(12,0,33.5),'y2':(12,33.5,41),'y3':(12,41,82),'y4':(12,82,138),'y5':(12,138,450)}
    if k=='x1':
        im=sim(L,8,0,vt,0);d=ImageDraw.Draw(im)
        for i,q in enumerate(('실력','직업','종족')):
            if t>w(q): pill(d,465,310+i*150,q+' 똑같음',70,'white',INK)
        return im
    if k in SIM: n,a,b=SIM[k];return sim(L,n,a+(b-a)*t/D,vt,(b-a)/D,k=='y4' and t>w('대장간을'))
    if k in('x4','y6'):
        n,a=(8,320) if k=='x4' else (12,450);E=trace(n)[-1][0];q=w.pre+(.1 if k=='x4' else 0)
        if t<q: return sim(L,n,a+(E-a)*t/q,vt,(E-a)/q)
        if k=='y6' and t>=w('천 판')-.1: return tally(L,12,(t-w('천 판')+.1)/2.6)
        return sim(L,n,E,vt,0,0,1)
    if k=='x5': return tally(L,8,(t-.2)/3.2)
    if k=='y7': return bars(L,'대장간에 몰리면, 호드 승률','전사 15 대 15 가상 실험, 각 1,000판',[('나눠 가기|대장간 8명',40,(214,150,60),'40%'),('몰려가기|대장간 12명',83,H,'83%')],[g('실력',.6,.1),g('83',.5,-.6)],105,50)
    if k=='z1': return bars(L,'호드 승률','실제 기록은 한국 60레벨, 12월 30일',[('실제 기록|한국 서버',78,H,'78'),('가상 실험|대장간 12명씩',83,(214,150,60),'83')],[g('실제',.5),g('83',.5,-.5)],105,50)
    if k=='z2':
        im=L.cv();d=ImageDraw.Draw(im);tx(d,960,100,'아직 확인하지 못한 것',84)
        for i,(a,q,n,c) in enumerate((('실험에서 대장간에 간 인원','실제 경기',12,H),('공략 글이 권하는 인원','공략',9,GOLD))):
            if t>w(q):
                y=280+i*210;d.rounded_rectangle((200,y-85,1720,y+85),26,fill='white');tx(d,250,y,a,50,INK,'lm')
                for j in range(n): x=950+j*46;d.ellipse((x-17,y-17,x+17,y+17),fill=c if j<7 or n==12 else BG,outline=c,width=5)
                tx(d,1680,y,'12명' if n==12 else '7~9명',62,c,'rm')
        if t>w('팀 조직력'): y=700;d.rounded_rectangle((200,y-85,1720,y+85),26,fill='white');tx(d,250,y,'팀 조직력의 차이',50,INK,'lm');tx(d,1680,y,'따로 떼어 보지 못함',58,H,'rm')
        return im
    if k=='z3':
        m=ds().copy();return mapside(L,m,lambda d,X,W:(tx(d,X,120,'검은창 군도',84,INK,'lm'),tx(d,X,290,'한가운데까지 거리',52,SUB,'lm'),tx(d,X,380,'얼라이언스 300야드',72,B,'lm'),tx(d,X,475,'호드 314야드',72,H,'lm'),t>w('호드가 75') and (tx(d,X,630,'그런데 호드 승률',52,SUB,'lm'),tx(d,X,770,'75%  ?',170,H,'lm'))))
    if k=='z4':
        im=clip.get()
        if t>w('대장간으로'): d=ImageDraw.Draw(im);tx(d,960,420,'대장간으로 몰릴수록',110,'white',**STK);t>w('얼라이언스') and tx(d,960,570,'얼라이언스가 불리',130,(255,226,90),**STK)
        return im
    if k=='e1':
        im=L.cv();d=ImageDraw.Draw(im);tx(d,960,90,'배치를 서로 다르게',84)
        for q,n,c,al,y in(('호드는','호드',H,AL[12],250),('얼라이언스는','얼라이언스',B,AL[8],570)):
            if t>w(q): tx(d,250,y-30,n,64,c,'lm');boxes(d,250,y+20,al,1420,c,180,46)
        return im
    if k=='e2':
        if t<w('대장간을'): return tally(L,0,(t-.1)/2,'호드 12명 대장간 vs 얼라이언스 나눠 가기')
        k='e4'
    if k=='e4':
        m=base().copy();d=ImageDraw.Draw(m);own={'BS':H,'FA':H,'ST':B,'LM':B,'GM':B}
        for q in('ST','LM','GM'): x,y=T(AB[q]);r=44+7*math.sin(vt*5);d.ellipse((x-r,y-r,x+r,y+r),outline=B,width=9)
        flags(d,own);return mapside(L,m,lambda d,X,W:(tx(d,X+W/2,200,'얼라이언스가 지킬 곳',72),[(d.rounded_rectangle((X+80,310+i*170,X+W-80,450+i*170),28,fill=B),tx(d,X+W/2,380+i*170,s,86,'white')) for i,s in enumerate(('마구간','제재소','금광'))]))
    if k in('e5','p5'):
        m=base().copy();d=ImageDraw.Draw(m);flags(d);x,y=T(AB['BS']);n=int(min(1,max(0,(t-w('대장간에'))/2))*9)
        for j in range(n): a,b=slot(0,j);d.ellipse((x+a-14,y+b-14,x+a+14,y+b+14),fill=B,outline='white',width=3)
        r=150;d.ellipse((x-r,y-r,x+r,y+r),outline=(255,206,40),width=10)
        if L.v:
            im=L.cv();im.paste(m.resize((900,900)),(60,400));d=ImageDraw.Draw(im);tx(d,510,280,'오늘 대장간에',64);tx(d,510,355,f'{n}명?' if n else '몇 명?',74,H);return im
        return mapside(L,m,lambda d,X,W:(tx(d,X+W/2,300,'우리 팀은 대장간에',80),tx(d,X+W/2,530,f'{n}명?' if n else '몇 명?',210,H)))
    if k in('e6','p6'):
        im=clip.get();d=ImageDraw.Draw(im);y=800 if L.v else 400;s='팔로우' if L.v else '구독'
        if L.v or t<w('구독'): 
            if not L.v: tx(d,960,y,'대장간에 몇 명 갔나요?',130,'white',**STK);return im
        pill(d,L.cx,y,s,150,H,px=80,py=30);tx(d,L.cx,y+190,'더 다양한 소식 만나 보세요' if L.v else '더 다양한 게임 이야기',68,'white',**STK);return im
    if k=='p1': return sim(L,8,0,vt,0)
    if k=='p2':
        q=w('천 판')-.1;E=trace(8)[-1][0]
        if t<q: u=t/q;return sim(L,8,E*u**2.2,vt,E/q*2.2*u**1.2)
        return tally(L,8,(t-q)/1.8,'나눠 가면')
    if k=='p3': return sim(L,12,41*t/D,vt,41/D)
    if k=='p4':
        q=w('호드, 830')-.1;E=trace(12)[-1][0]
        if t<q: u=t/q;return sim(L,12,41+(E-41)*u**2.6,vt,(E-41)/q*2.6*u**1.6,u<.4)
        return tally(L,12,(t-q)/1.3,'대장간에 몰리면')
    raise KeyError(k)
@functools.lru_cache(None)
def ds():
    P=[DI[q] for q in('CO','TO','CA','RU','FL','gCO','gTO','gCA','gRU','gA','gH')];x0,x1,y0,y1=min(p[0] for p in P),max(p[0] for p in P),min(p[1] for p in P),max(p[1] for p in P);h=max(x1-x0,y1-y0)/2+60;cx,cy=(x0+x1)/2,(y0+y1)/2
    m=bright(J+'/sim/mm_ds.png',tuple(map(int,(cx-h,cy-h,cx+h,cy+h))));d=ImageDraw.Draw(m)
    for q in('CO','TO','CA','RU','FL'): flag(d,*[(a-b)*540/h for a,b in zip(DI[q],(cx-h,cy-h))],NEU,24)
    for q,c,s in(('gA',B,'얼라 출발'),('gH',H,'호드 출발')): x,y=[(a-b)*540/h for a,b in zip(DI[q],(cx-h,cy-h))];d.ellipse((x-14,y-14,x+14,y+14),fill=c,outline='white',width=4);tx(d,min(960,max(120,x)),y-44,s,38,c,'mm',6)
    return m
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
def plan(mode):
    Q=LL if mode=='long' else SS;o=[];t=0;vd=J.replace('-long','-'+mode)+'/voice/';pd=0
    for i,x in enumerate(Q):
        a=voice(vd+f'voice_{i+1:02d}.wav');v=len(a)/48000;pre=PRE.get(x[0],.12);D=round((pre+v+.22+POST.get(x[0],.1))*FPS)/FPS;o.append(dict(k=x[0],text=x[1],a=a,v=v,pre=pre,D=D,t=t,pd=pd));t+=D;pd=D
    return o
def capimg(L,s):
    f=fit(s,58 if L.v else 60,860 if L.v else 1700);w=F(f).getlength(s);h=f*1.25+30;im=Image.new('RGBA',(int(w+72),int(h)),(0,0,0,0));d=ImageDraw.Draw(im);d.rounded_rectangle((0,0,im.width-1,im.height-1),24,fill=(24,30,52,232));d.text((im.width/2,im.height/2),s,font=F(f),fill='white',anchor='mm');return im
def frames(mode,e,only=None):
    L=Lay(mode=='short');w=When(e['text'],e['pre'],e['v'],e['pd']);cl=Clip(L,*(CLIPS[e['k']] if not(L.v and e['k']=='c1b') else (BFA,129,WIDE)),dur=e['D']) if e['k'] in CLIPS else None;cs=chunks(e['text'],19 if L.v else 30);n=sum(map(len,cs));b=[];q=0
    for c in cs: b.append((e['pre']+e['v']*q/n,capimg(L,c)));q+=len(c)
    pos.clear();lastdead.clear();lk=lb=None
    for i in range(round(e['D']*FPS)):
        t=i/FPS
        if only is not None and i not in only:
            if cl:cl.get()
            if e['k'][0] in'xyp' and i%6==0: scene(L,e['k'],t,e['D'],w,e['t']+t,cl)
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
