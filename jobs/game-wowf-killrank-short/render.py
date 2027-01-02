#!/usr/bin/env python3
"""몹 사냥 순위 쇼츠. python3 render.py out.mp4 | --check out.jpg | --thumb"""
import sys,os,math,subprocess,importlib.util
import numpy as np,cv2
from multiprocessing import Pool
from PIL import Image,ImageDraw,ImageFilter
J=os.path.dirname(os.path.abspath(__file__));A=J.replace('killrank-short','arathi-long')
sp=importlib.util.spec_from_file_location('ar',A+'/render.py');ar=importlib.util.module_from_spec(sp);sys.path.insert(0,A);sp.loader.exec_module(ar)
F,tx,fit,ease,shadow,voice=ar.F,ar.tx,ar.fit,ar.ease,ar.shadow,ar.voice
W,H,FPS,CX=1080,1920,30,510
INK,SUB,ACC,RED,LINE=(24,20,44),(104,98,128),(112,62,232),(112,62,232),(222,227,236);MUT=(190,184,210);YEL=(255,226,84)
CL='/mnt/user-data/uploads/뉴스쇼츠/클립/'
S='tsKwK6VoQFQ.mp4';D_='3bIYGQtDotk.mp4'
EQ="curves=all='0/0 0.06/0.22 0.15/0.48 0.35/0.76 1/1',eq=saturation=1.05"
EM="curves=all='0/0 0.06/0.21 0.15/0.43 0.35/0.7 1/1',eq=saturation=1.0"
CS,CM=(.272,.86,.364,0),(.272,.86,.33,0)
# 장면: 키, 배경[(파일,시작)], [(말, 자막)]
SC=[('a1',0,[("세계에서 몬스터를 가장 많이","세계에서 몬스터를 가장 많이"),(" 잡은 캐릭터, 톱텐.","잡은 캐릭터 {톱10}"),("일 위, 이 위, 삼 위를 포함해","1위, 2위, 3위를 포함해"),("일곱 자리가 한국 서버입니다.","{7자리}가 한국 서버입니다")]),
('a2',0,[("왜 유독 한국 서버에서,","왜 유독 한국 서버에서"),("이렇게 많이 잡았을까요?","이렇게 많이 잡았을까요?")]),
('a3',0,[("서버별 골드 시세를 보니,","서버별 골드 시세를 보니"),("유럽 칠십육 원, 미국 백사 원,","유럽 76원, 미국 104원"),("한국 약 백삼십 원.","한국 약 {130원}"),("셋 중 한국이 가장 비쌉니다.","{한국}이 가장 비쌉니다")]),
('a4',0,[("그럼, 골드 앵벌일까요?","그럼, 골드 앵벌일까요?"),("일 위의 기록을 뜯어봤습니다.","{1위}의 기록을 뜯어봤습니다")]),
('a5',0,[("던전 입장 구백팔십육 번.","던전 입장 {986번}"),("잡은 몬스터 열에 일곱은 언데드.","열에 일곱은 {언데드}"),("가장 유력한 사냥터는, 스트라솔름입니다.","가장 유력한 사냥터는, 스트라솔름입니다")]),
('a6',0,[("해골은 한 마리에 약 십칠 실버.","해골 한 마리에 약 {17실버}"),("정예 송장은 불사의 정수에","정예 송장은 불사의 정수에"),("검은 다이아몬드까지, 약 구십 실버.","검은 다이아몬드까지 {90실버}")]),
('a7',0,[("평균 사십삼 실버.","평균 {43실버}"),("언데드 십사만 칠천 마리면,","언데드 14만 7천 마리면"),("최대 팔백구십만 원.","최대 {890만 원}")]),
('a8',0,[("그런데 직접 막타를 친 건,","그런데 직접 막타를 친 건"),("열 마리 중 세 마리도 안 됩니다.","10마리 중 {3마리}도 안 됩니다"),("혼자 잡은 게 아니라는 뜻이죠.","{혼자} 잡은 게 아니라는 뜻이죠")]),
('a9',0,[("약 삼백팔십 시간을 잡았다면,","약 380시간을 잡았다면"),("파티가 시간당 백육십육 골드.","파티가 시간당 {166골드}"),("셋이 나누면,","셋이 나누면"),("한 사람에 오십오 골드.","한 사람에 {55골드}")]),
('b1',0,[("그럼 한 사람이 번 돈은,","그럼 한 사람이 번 돈은"),("한화로 얼마일까요?","한화로 얼마일까요?"),("약 이백구십칠만 원.","1인당 약 {297만 원}")]),
('a10',0,[("시급으로 약 칠천팔백 원.","시급으로 약 {7,800원}"),("최저임금보다 삼천 원쯤 적습니다.","최저임금보다 {3천 원}쯤 적습니다"),("어떤가요, 괜찮은 시급인가요?","어떤가요, 괜찮은 시급인가요?")])]
PRE={'a1':.35};POST={'a2':.35,'a5':.4,'a7':.6,'a8':.3,'a9':.5,'b1':1.0,'a10':1.8}
wt=lambda s:sum(3 if c==',' else 7 if c in'.?' else .4 if c==' ' else 1 for c in s)
def plan():
    o=[];t=0
    for i,(k,bg,p) in enumerate(SC):
        a=voice(J+('/voice/voice_b1.wav' if k=='b1' else f'/voice/voice_{int(k[1:]):02d}.wav'));v=len(a)/48000;pre=PRE.get(k,.1);n=sum(wt(x[0]) for x in p)-6.5;c=[];q=0
        for s,cap in p: c.append((pre+v*q/n,cap,s,v*wt(s)/n));q+=wt(s)
        D=round((pre+v+.15+POST.get(k,.08))*FPS)/FPS;o.append(dict(k=k,bg=bg,cap=c,a=a,pre=pre,v=v,D=D,t=t));t+=D
    return o
def at(e,w):
    for t,_,s,l in e['cap']:
        i=s.find(w)
        if i>=0: return t+l*wt(s[:i])/wt(s)
    raise KeyError(w)
def panel(im,y0,y1,x0=70,x1=950,r=40):
    """위쪽 얇은 정보 띠"""
    o=Image.new('L',(W//4,H//4),0);ImageDraw.Draw(o).rounded_rectangle((x0//4,y0//4+3,x1//4,y1//4+3),r//4,fill=90);o=o.filter(ImageFilter.GaussianBlur(5)).resize((W,H));im.paste((30,20,10),(0,0),o)
    m=Image.new('L',((x1-x0)*2,int(y1-y0)*2),0);ImageDraw.Draw(m).rounded_rectangle((0,0,m.width-1,m.height-1),r*2,fill=255);m=m.resize((x1-x0,int(y1-y0)),Image.LANCZOS);im.paste((255,255,255),(x0,int(y0)),m);return ImageDraw.Draw(im)
def tight(im,y,parts,f,w=880,x=CX,sh=1):
    """[(글자,색)] 자간을 좁혀 한 줄로"""
    L=lambda f:sum(F(f).getlength(c)-f*.035 for p,_ in parts for c in p)
    while L(f)>w: f-=2
    ft=ar.ImageFont.truetype(A+'/fonts/Pretendard-ExtraBold.otf',int(f));K=f*.035;n=sum(ft.getlength(c)-K for p,_ in parts for c in p)-0+K
    h=int(f*1.6);o=Image.new('RGBA',(int(n)+120,h+80),(0,0,0,0));d=ImageDraw.Draw(o);q=60;m=Image.new('L',o.size,0);e=ImageDraw.Draw(m)
    for p,c in parts:
        for g in p: d.text((q,o.height/2),g,font=ft,fill=c,anchor='lm');e.text((q,o.height/2+f*.045),g,font=ft,fill=255,anchor='lm');q+=ft.getlength(g)-K
    if sh:
        a=np.asarray(m).astype(np.float32);a=np.maximum(cv2.GaussianBlur(a,(0,0),max(2,f*.16))*1.25,cv2.GaussianBlur(a,(0,0),max(1,f*.035))*.7).clip(0,205);im.paste((44,18,92),(int(x-o.width/2),int(y-o.height/2)),Image.fromarray(a.astype(np.uint8)))
    im.paste(o,(int(x-o.width/2),int(y-o.height/2)),o)
def big(d,y,s,f,c='white',x=CX): tight(d._image,y,[(s,c)],f,x=x)
IC={}
def icon(im,n,x,y,s=104):
    if n not in IC: IC[n]=Image.open(f'{J}/img/kr_{n}_jpg.jpg').convert('RGB').resize((s,s),Image.LANCZOS)
    m=Image.new('L',(s,s),0);ImageDraw.Draw(m).rounded_rectangle((0,0,s-1,s-1),18,fill=255);im.paste(IC[n],(int(x-s/2),int(y-s/2)),m)
RANK=[('한국',160100),('한국',158619),('한국',154258),('유럽',151342),('한국',144500),('유럽',141377),('유럽',140708),('한국',136543),('한국',135622),('한국',135190)]
WH=(255,255,255);GR=(226,222,216);FD=(176,168,160)
@__import__('functools').lru_cache(900)
def glyph(s,f):
    """굵은 글자 한 줄: (글자 마스크, 그림자 마스크, 너비)"""
    ft=F2(f);k=f*.03;w=sum(ft.getlength(c)-k for c in s)+k;h=int(f*1.5);p=40;m=Image.new('L',(int(w)+2*p,h+2*p),0);d=ImageDraw.Draw(m);q=p
    for c in s: d.text((q,m.height/2),c,font=ft,fill=255,anchor='lm');q+=ft.getlength(c)-k
    b=np.asarray(m).astype(np.float32);z=np.maximum(cv2.GaussianBlur(b,(0,0),12)*1.25,cv2.GaussianBlur(b,(0,0),3.5)*1.1).clip(0,225);return m,Image.fromarray(z.astype(np.uint8)),w
def t_(im,x,y,s,f,c=WH,a='m',w=880):
    f=int(f)
    while glyph(s,f)[2]>w: f-=2
    m,z,n=glyph(s,f);X=x-(n/2 if a=='m' else n if a=='r' else 0)-40;Y=y-m.height/2
    im.paste((22,13,8),(int(X),int(Y+f*.03)),z);im.paste(c,(int(X),int(Y)),m)
def sh_(im,fn,c,al=255):
    """부드러운 그림자가 있는 도형. fn(draw, 배율)"""
    m=Image.new('L',(W*2,1400*2),0);fn(ImageDraw.Draw(m));m=m.resize((W,1400),Image.LANCZOS);z=m.resize((W//4,350)).filter(ImageFilter.GaussianBlur(4)).resize((W,1400)).point(lambda v:int(v*.5));im.paste((22,13,8),(0,6),z);im.paste(c,(0,0),m if al==255 else m.point(lambda v:v*al//255))
def rr(b,r=20): return lambda d:d.rounded_rectangle([v*2 for v in b],r*2,fill=255)
def bars(im,its,top,base,mx):
    n=len(its);bw=190 if n==3 else 230
    for i,(nm,v,lb,c,u) in enumerate(its):
        x=CX+(i-(n-1)/2)*(290 if n==3 else 400);h=(base-top)*v/mx*ease(u);t_(im,x,base+66,nm,70,GR)
        if u>0: sh_(im,rr((x-bw/2,base-max(h,24),x+bw/2,base),18),c);t_(im,x,base-h-62,lb,84,c,w=300 if n==3 else 400)
def scene(e,t,im):
    k=e['k'];g=lambda w,l=.3,b=0:min(1,max(0,(t-at(e,w)-b)/l))
    if k=='a1':
        t_(im,CX,300,'몬스터 처치 세계 톱10',82);h=g('일곱',.3)
        for i,(r,n) in enumerate(RANK):
            u=ease((t-i*.06)/.3)
            if u<=0: continue
            y=424+i*90;kr=r=='한국';on=kr and (h>0 or (i<3 and t>=at(e,'일 위')+i*.45));c=YEL if on else FD if h>0 else WH;dx=40*(1-u)
            t_(im,150+dx,y,str(i+1),66,c);t_(im,230+dx,y,r,66,c,'l');t_(im,930+dx,y,f'{n:,}',70,c,'r')
    if k=='a2': u=ease(t/.3);t_(im,CX,640,'왜 유독',150);t_(im,CX,850,'한국 서버?',170+30*u,YEL)
    if k=='a3': t_(im,CX,320,'1골드 시세',96);bars(im,[('유럽',76,'76원',GR,g('유럽',.5)),('미국',104,'104원',GR,g('미국',.5)),('한국',130,'약 130원',YEL,g('한국 약',.5))],590,1200,130)
    if k=='a4':
        if t<at(e,'일 위')-.1: u=ease(t/.3);t_(im,CX,640,'그럼 혹시',130);t_(im,CX,850,'골드 앵벌?',170+30*u,YEL)
        else: t_(im,CX,560,'1위가 잡은 몬스터',84);t_(im,CX,770,f"{int(160100*ease(g('일 위',.8,-.1))):,}",250,YEL);t_(im,CX,1000,'마리',100)
    if k=='a5':
        q=at(e,'가장')
        if t<q-.1:
            t_(im,CX,300,'1위의 던전 입장',76,GR);t_(im,CX,470,f'{int(986*ease((t-.1)/.8))}번',210);u=ease(g('열에',.7));b=[(CX-250)*2,700*2,(CX+250)*2,1200*2]
            if g('열에')>0: sh_(im,lambda d:d.arc(b,0,360,fill=255,width=130),GR,90);sh_(im,lambda d:d.arc(b,-90,-90+360*.737*u,fill=255,width=130),YEL);t_(im,CX,905,'언데드',76);t_(im,CX,1010,f'{int(round(73.7*u))}%',130,YEL)
        else:
            t_(im,CX,600,'가장 유력한 사냥터',84);v=g('스트라솔름')
            if v>0: t_(im,CX,800,'스트라솔름',170+34*ease(v),YEL);t_(im,CX,970,'1위의 기록으로 본 추정',56,GR)
    if k=='a6':
        a=t>=at(e,'정예')-.05;t_(im,CX,320,'정예 송장' if a else '해골 한 마리',100)
        its=[('essence','불사의 정수','1골드 80실버','정예'),('diamond','검은 다이아몬드','41골드','검은')] if a else [('coin','동전','3.6실버','해골'),('rune','룬무늬 옷감','3.4실버','해골'),('etc','녹템·물약','10실버','해골')]
        for i,(ic,n,v,c) in enumerate(its):
            if g(c,.2,0 if a else i*.2)<=0: continue
            y=520+i*(190 if a else 170)
            if ic=='etc': sh_(im,rr((90,y-64,218,y+64),22),(38,160,92));t_(im,154,y,'템',68)
            else: icon(im,ic,154,y,128)
            t_(im,250,y,n,64,WH,'l',360);t_(im,940,y,v,72,WH,'r',340)
        u=g('약 구십' if a else '십칠')
        if u>0: t_(im,CX,1040 if not a else 960,'약 90실버' if a else '약 17실버',150+20*ease(u),YEL);a and t_(im,CX,1110,'시세와 나올 확률로 계산한 평균',48,GR)
    if k=='a7':
        for y,a,b,w in((340,'한 마리 평균','43실버','평균'),(480,'잡은 언데드','147,131마리','언데드'),(620,'모은 골드','약 6만 3천 골드','칠천')):
            if g(w)>0: t_(im,90,y,a,64,GR,'l');t_(im,935,y,b,80,WH,'r',500)
        u=ease(g('최대',.7))
        if u>0: t_(im,CX,860,'최대',90);t_(im,CX,1040,f'약 {int(890*u)}만 원',200,YEL);t_(im,CX,1200,'아이템까지 모두 판 경우, 추정',50,GR)
    if k=='a8':
        t_(im,CX,320,'1위가 직접 막타',96);h=g('열 마리',.5)
        for al,c in((100,GR),(255,YEL)):
            def fn(d,al=al):
                for i in range(10):
                    x=CX+(i%5-2)*172;y=540+(i//5)*180;r=68;b=[(x-r)*2,(y-r)*2,(x+r)*2,(y+r)*2];f=min(1,2.83-i)*min(1,h*1.5)
                    if al==100: d.ellipse(b,fill=255)
                    elif i<3 and f>0: d.pieslice(b,-90,-90+360*f,fill=255)
            if al==100 or h>0: sh_(im,fn,c,al)
        if h>0: t_(im,CX,960,f'{int(round(28*ease(h)))}%',230,YEL);t_(im,CX,1140,'나머지 72%는 다른 사람이',68)
    if k=='a9':
        q=at(e,'셋이');z=ease((t-q)/.4)
        if g('시간당')<=0: t_(im,CX,620,'사냥한 시간',90);t_(im,CX,820,'약 380시간',190,YEL);t_(im,CX,980,'추정',60,GR)
        else:
            yy=int(230*(1-z));t_(im,CX,340+yy,'파티 시간당',84);t_(im,CX,510+yy,f"{int(166*ease(g('시간당',.5)))}골드",200,YEL if z<=0 else WH)
            if z>0:
                v=g('오십오',.2,-.15)
                def ppl(d):
                    for i in range(3):
                        x=(CX+(i-1)*250*z)*2;d.ellipse((x-76,1420,x+76,1572),fill=255);d.rounded_rectangle((x-130,1600,x+130,1840),110,fill=255);d.rectangle((x-130,1760,x+130,1840),fill=255)
                z>.8 and sh_(im,ppl,GR);t_(im,CX,1010,'한 사람에',70);t_(im,CX,1160,'55골드' if v>0 else '?',180,YEL)
    if k=='b1':
        v=g('약 이백',.6);t_(im,CX,420,'한 사람이 번 골드',80,GR);t_(im,CX,560,'약 2만 1천 골드',120)
        t_(im,CX,790,'한화로',96)
        if v<=0: t_(im,CX,990,'?',230,YEL)
        else: t_(im,CX,990,f'약 {int(round(297*ease(v)))}만 원',210,YEL);t_(im,CX,1160,'1인당, 수리비 제외 (추정)',56,GR)
    if k=='a10':
        q=at(e,'어떤가요')-.1
        if t<q: t_(im,CX,320,'시급으로 바꾸면 (추정)',80);bars(im,[('1위',7800,'약 7,800원',YEL,g('약 칠천',.5)),('최저임금',10700,'10,700원',GR,g('최저임금',.5))],590,1200,10700)
        else: u=ease((t-q)/.3);t_(im,CX,560,'시급 약 7,800원',120);t_(im,CX,760,'괜찮은',170,YEL);t_(im,CX,960,'시급인가요?',160+20*u,YEL)
    return im
def istext(e,t):
    k=e['k'];return k=='a2' or(k=='a4' and t<at(e,'일 위')-.1) or(k=='a5' and t>=at(e,'가장')-.1) or(k=='a10' and t>=at(e,'어떤가요')-.1)
def cap(im,s):
    p=[x for x in enumerate(s.replace('}','{').split('{')) if x[1]];f=68;K=lambda f:sum(F2(f).getlength(c)-f*.03 for _,x in p for c in x)
    while K(f)>820: f-=1
    ft=F2(f);w=K(f);m=Image.new('L',(W,220),0);a=ImageDraw.Draw(m);q=CX-w/2;pos=[]
    for i,x in p:
        for c in x: a.text((q,110),c,font=ft,fill=255,anchor='lm',stroke_width=4,stroke_fill=255);pos.append((q,c,i));q+=ft.getlength(c)-f*.03
    b=np.asarray(m).astype(np.float32);b=np.maximum(b*.92,cv2.GaussianBlur(b,(0,0),9)*1.0).clip(0,235);im.paste((24,16,14),(0,1400-110),Image.fromarray(b.astype(np.uint8)))
    d=ImageDraw.Draw(im)
    for q,c,i in pos: d.text((q,1400),c,font=ft,fill=(255,221,60) if i%2 else 'white',anchor='lm')
@__import__('functools').lru_cache(64)
def F2(f): return ar.ImageFont.truetype(A+'/fonts/Pretendard-ExtraBold.otf',int(f))
# 배경 영상: 장면별 (파일, 시작초, 이 장면에서 쓸 길이 비율)
C_='ICMpPrg77g0_hd.mp4';T1='dvueCoFTkCk_hd.mp4';T2='dg28HuLT2C0_hd.mp4';A_='aE3Ybx2I9w4_hd.mp4';G_='WtfmjucmzNk_hd.mp4'
# (파일, 시작초, 길이 비율, 가로 중심)
V={'a1':[(D_,863,.53,.5),(D_,901,.47,.5)],
'a2':[(T2,252.1,.5,.55),(T2,256.3,.5,.56)],
'a3':[(T2,203.4,.3,.7),(T2,121,.35,.35),(T1,73,.35,.5)],
'a4':[(D_,841.5,.45,.5),(T1,189.3,.55,.5)],
'a5':[(G_,89,.3,.5),(C_,48.2,.27,.6),(A_,97,.43,.5)],
'a6':[(C_,53.75,.26,.5),(A_,180,.37,.5),(C_,49.6,.37,.75)],
'a7':[(D_,886,.5,.5),(A_,145.5,.5,.5)],
'a8':[(A_,203,.5,.5),(T1,196.7,.5,.55)],
'a9':[(A_,190,.3,.5),(A_,238.5,.25,.5),(T2,266.4,.45,.5)],
'b1':[(G_,60,.57,.5),(T2,26.1,.43,.5)],
'a10':[(T1,185.5,.34,.5),(T2,244.7,.3,.4),(T1,26.8,.36,.4)]}
FX={D_:('crop=iw*.2658:ih*.84:iw*.392:0',"eq=saturation=1.1",.72),C_:('',"curves=all='0/0 0.1/0.16 0.4/0.52 1/1'",.84),T1:('','null',.74),T2:('','null',.74),A_:('',"curves=all='0/0 0.06/0.16 0.15/0.34 0.35/0.62 1/1',eq=saturation=1.05",.9),G_:('','null',.74)}
class Bg:
    def __init__(s,e): s.v=V[e['k']];s.D=e['D'];s.i=-1;s.pr=None
    def get(s,t):
        q=0
        for i,(f,ss,r,xc) in enumerate(s.v):
            if t<q+r*s.D-1e-6 or i==len(s.v)-1: break
            q+=r*s.D
        if i!=s.i:
            s.pr and s.pr.kill();s.i=i;c,x,s.m=FX[f];c=c or f'crop=ih*9/16:ih:iw*{xc}-ow/2:0';s.pr=subprocess.Popen(['ffmpeg','-loglevel','error','-ss',str(ss),'-t',str(r*s.D+1.5),'-i',CL+f,'-vf',f'{c},scale={W}:{H}:flags=lanczos,unsharp=5:5:.5,{x},fps=30','-f','rawvideo','-pix_fmt','rgb24','-'],stdout=subprocess.PIPE)
        b=s.pr.stdout.read(W*H*3)
        if len(b)==W*H*3: s.last=b
        return Image.frombytes('RGB',(W,H),s.last)
def frames(e,only=None):
    b=Bg(e)
    for i in range(round(e['D']*FPS)):
        t=i/FPS;im=b.get(t)
        if only is not None and i not in only: continue
        b_=cv2.resize(cv2.GaussianBlur(cv2.resize(np.asarray(im),(W//2,H//2),interpolation=cv2.INTER_AREA),(0,0),1.3),(W,H),interpolation=cv2.INTER_LINEAR);im=Image.fromarray((b_*b.m).astype(np.uint8))
        im=scene(e,t,im);c=[x for x in e['cap'] if x[0]<=t+.06];c and not istext(e,t) and cap(im,c[-1][1]);yield i,im
    b.pr.kill()
def seg(a):
    i,e=a;o=f'/tmp/kr/{i:02d}.mp4';p=subprocess.Popen(['ffmpeg','-y','-loglevel','error','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r','30','-i','-','-c:v','libx264','-preset','veryfast','-crf','19','-threads','1','-pix_fmt','yuv420p','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709',o+'.t.mp4'],stdin=subprocess.PIPE)
    th=J+'/thumb.jpg'
    for q,im in frames(e):
        if i==0 and q<12 and os.path.exists(th): im=Image.open(th).convert('RGB')
        p.stdin.write(im.tobytes())
    p.stdin.close();assert p.wait()==0;os.rename(o+'.t.mp4',o)
def thumb():
    a=cv2.cvtColor(cv2.imread(J+'/img/th_sack.jpg'),cv2.COLOR_BGR2RGB);h,w=a.shape[:2];k=1400/h;x=min(max(0,.68*w-540/k),w-1080/k)
    low=cv2.warpAffine(a,np.float32([[k,0,-x*k],[0,k,520]]),(W,H),flags=cv2.INTER_CUBIC,borderMode=cv2.BORDER_REFLECT)
    top=np.full_like(low,(112,76,104)).astype(np.float32);_y=np.arange(H,dtype=np.float32)[:,None,None];m=np.clip((_y-470)/170,0,1);b=(low*m+top*(1-m));b=np.clip(b*1.14+6,0,255).astype(np.uint8)
    im=Image.fromarray(b)
    for y,s,f,c,wd in((270,'사냥 앵벌',190,(255,255,255),900),(500,'시급 ?,???원',230,(255,222,40),980)):
        ly=Image.new('RGB',(W,H),(38,14,20));mk=Image.new('L',(W,H),0);F2=lambda z:ar.ImageFont.truetype(A+'/fonts/Pretendard-ExtraBold.otf',z)
        while F2(f).getlength(s)>wd: f-=2
        ImageDraw.Draw(mk).text((540,y+8),s,font=F2(f),fill=255,anchor='mm',stroke_width=15,stroke_fill=255);im.paste(ly,(0,0),mk);ImageDraw.Draw(im).text((540,y),s,font=F2(f),fill=c,anchor='mm')
    im.save(J+'/thumb.jpg',quality=95)
if __name__=='__main__':
    P=plan();tot=P[-1]['t']+P[-1]['D']
    if sys.argv[1]=='--thumb': thumb();sys.exit()
    if sys.argv[1]=='--check':
        ims=[]
        for e in P:
            if len(sys.argv)>3 and e['k'] not in sys.argv[3].split(','): continue
            n=round(e['D']*FPS)
            q=0;K=set()
            for v in V[e['k']]: K|={int((q+v[2]*.12)*n),int((q+v[2]*.9)*n)};q+=v[2]
            for i,im in frames(e,K): ims.append(im.resize((324,576)))
        c=7;g=Image.new('RGB',(324*c,576*-(-len(ims)//c)))
        for i,im in enumerate(ims): g.paste(im,(i%c*324,i//c*576))
        g.save(sys.argv[2],quality=86);print(tot,[(e['k'],round(e['D'],1)) for e in P]);sys.exit()
    os.makedirs('/tmp/kr',exist_ok=True)
    with Pool(2,maxtasksperchild=2) as p: list(p.imap_unordered(seg,list(enumerate(P))))
    a=np.zeros(int(tot*48000)+10,np.float32)
    for e in P: q=int((e['t']+e['pre'])*48000);a[q:q+len(e['a'])]+=e['a']
    a.tofile('/tmp/kr/v.f32');open('/tmp/kr/l.txt','w').write(''.join(f"file '/tmp/kr/{i:02d}.mp4'\n" for i in range(len(P))))
    subprocess.run(['ffmpeg','-y','-loglevel','error','-f','concat','-safe','0','-i','/tmp/kr/l.txt','-f','f32le','-ar','48000','-ac','1','-i','/tmp/kr/v.f32','-filter_complex','[1:a]loudnorm=I=-15:TP=-1.5,aresample=48000,alimiter=limit=0.84:level=false[x]','-map','0:v','-map','[x]','-t',f'{tot:.3f}','-c:v','copy','-c:a','aac','-b:a','192k','-movflags','+faststart',sys.argv[1]],check=True);print(sys.argv[1],tot)
