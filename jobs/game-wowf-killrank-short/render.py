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
S='tsKwK6VoQFQ.mp4';M='hxoxyiN0zew.mp4'
EQ="curves=all='0/0 0.06/0.22 0.15/0.48 0.35/0.76 1/1',eq=saturation=1.05"
EM="curves=all='0/0 0.06/0.21 0.15/0.43 0.35/0.7 1/1',eq=saturation=1.0"
CS,CM=(.272,.86,.364,0),(.272,.86,.33,0)
# 장면: 키, 배경[(파일,시작)], [(말, 자막)]
SC=[('a1',[(M,287)],[("세계에서 몬스터를 가장 많이","세계에서 몬스터를 가장 많이"),(" 잡은 캐릭터, 톱텐.","잡은 캐릭터 {톱10}"),("일 위, 이 위, 삼 위를 포함해","1위, 2위, 3위를 포함해"),("일곱 자리가 한국 서버입니다.","{7자리}가 한국 서버입니다")]),
('a2',[(M,300)],[("왜 유독 한국 서버에서,","왜 유독 한국 서버에서"),("이렇게 많이 잡았을까요?","이렇게 많이 잡았을까요?")]),
('a3',[(M,312)],[("서버별 골드 시세를 보니,","서버별 골드 시세를 보니"),("유럽 칠십육 원, 미국 백사 원,","유럽 76원, 미국 104원"),("한국 약 백삼십 원.","한국 약 {130원}"),("셋 중 한국이 가장 비쌉니다.","{한국}이 가장 비쌉니다")]),
('a4',[(M,322)],[("그럼, 골드 앵벌일까요?","그럼, 골드 앵벌일까요?"),("일 위의 기록을 뜯어봤습니다.","{1위}의 기록을 뜯어봤습니다")]),
('a5',[(S,1354),(S,1486)],[("던전 입장 구백팔십육 번.","던전 입장 {986번}"),("잡은 몬스터 열에 일곱은 언데드.","열에 일곱은 {언데드}"),("가장 유력한 사냥터는, 스트라솔름입니다.","가장 유력한 사냥터는, 스트라솔름입니다")]),
('a6',[(S,588),(S,1038)],[("해골은 한 마리에 약 십칠 실버.","해골 한 마리에 약 {17실버}"),("정예 송장은 불사의 정수에","정예 송장은 불사의 정수에"),("검은 다이아몬드까지, 약 구십 실버.","검은 다이아몬드까지 {90실버}")]),
('a7',[(S,1638)],[("평균 사십삼 실버.","평균 {43실버}"),("언데드 십사만 칠천 마리면,","언데드 14만 7천 마리면"),("최대 팔백구십만 원.","최대 {890만 원}")]),
('a8',[(S,1366)],[("그런데 직접 막타를 친 건,","그런데 직접 막타를 친 건"),("열 마리 중 세 마리도 안 됩니다.","10마리 중 {3마리}도 안 됩니다"),("혼자 잡은 게 아니라는 뜻이죠.","{혼자} 잡은 게 아니라는 뜻이죠")]),
('a9',[(S,1689)],[("약 삼백팔십 시간을 잡았다면,","약 380시간을 잡았다면"),("파티가 시간당 백육십육 골드.","파티가 시간당 {166골드}"),("셋이 나누면,","셋이 나누면"),("한 사람에 오십오 골드.","한 사람에 {55골드}")]),
('a10',[(M,290),(M,330)],[("시급으로 약 칠천팔백 원.","시급으로 약 {7,800원}"),("최저임금보다 삼천 원쯤 적습니다.","최저임금보다 {3천 원}쯤 적습니다"),("어떤가요, 괜찮은 시급인가요?","어떤가요, 괜찮은 시급인가요?")])]
PRE={'a1':.35};POST={'a2':.35,'a5':.4,'a7':.6,'a8':.3,'a9':.6,'a10':1.8}
wt=lambda s:sum(3 if c==',' else 7 if c in'.?' else .4 if c==' ' else 1 for c in s)
def plan():
    o=[];t=0
    for i,(k,bg,p) in enumerate(SC):
        a=voice(J+f'/voice/voice_{i+1:02d}.wav');v=len(a)/48000;pre=PRE.get(k,.1);n=sum(wt(x[0]) for x in p)-6.5;c=[];q=0
        for s,cap in p: c.append((pre+v*q/n,cap,s,v*wt(s)/n));q+=wt(s)
        D=round((pre+v+.15+POST.get(k,.08))*FPS)/FPS;o.append(dict(k=k,bg=bg,cap=c,a=a,pre=pre,v=v,D=D,t=t));t+=D
    return o
def at(e,w):
    for t,_,s,l in e['cap']:
        i=s.find(w)
        if i>=0: return t+l*wt(s[:i])/wt(s)
    raise KeyError(w)
def panel(im,x0,y0,x1,y1,al=250,r=48):
    o=Image.new('L',(W,H),0);ImageDraw.Draw(o).rounded_rectangle((x0,y0+10,x1,y1+10),r,fill=80);s=(x0-60,y0-50,x1+60,y1+70);q=o.crop(s).resize(((s[2]-s[0])//4,(s[3]-s[1])//4)).filter(ImageFilter.GaussianBlur(5)).resize((s[2]-s[0],s[3]-s[1]));im.paste((20,28,50),s[:2],q)
    m=Image.new('L',(W,H),0);ImageDraw.Draw(m).rounded_rectangle((x0,y0,x1,y1),r,fill=al);im.paste((255,255,255),(0,0),m);return ImageDraw.Draw(im)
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
def card(im,src,y0,y1,x0=70,x1=950):
    w,h=x1-x0,y1-y0;m=Image.new('L',(w*2,h*2),0);ImageDraw.Draw(m).rounded_rectangle((0,0,w*2-1,h*2-1),96,fill=255);m=m.resize((w,h),Image.LANCZOS)
    panel(im,x0,y0,x1,y1);im.paste(src.resize((w,h),Image.LANCZOS),(x0,y0),m);return ImageDraw.Draw(im)
IC={}
def icon(im,n,x,y,s=104):
    if n not in IC: IC[n]=Image.open(f'{J}/img/kr_{n}_jpg.jpg').convert('RGB').resize((s,s),Image.LANCZOS)
    m=Image.new('L',(s,s),0);ImageDraw.Draw(m).rounded_rectangle((0,0,s-1,s-1),18,fill=255);im.paste(IC[n],(int(x-s/2),int(y-s/2)),m)
RANK=[('한국',160100),('한국',158619),('한국',154258),('유럽',151342),('한국',144500),('유럽',141377),('유럽',140708),('한국',136543),('한국',135622),('한국',135190)]
est=lambda d,y,s='추정':tx(d,CX,y,s,32,SUB)
def scene(e,t,im):
    k=e['k'];g=lambda w,l=.4,b=0:min(1,max(0,(t-at(e,w)-b)/l));d=ImageDraw.Draw(im)
    if k=='a1':
        d=panel(im,70,250,950,1300);tx(d,CX,318,'몬스터 처치 순위 톱10',54,INK);h=g('일곱',.3)
        for i,(r,n) in enumerate(RANK):
            u=ease((t-.05-i*.07)/.35)
            if u<=0: continue
            y=418+i*86;kr=r=='한국';on=kr and (h>0 or (i<3 and t>=at(e,'일 위')+i*.45))
            if on: d.rounded_rectangle((98,y-38,922,y+38),18,fill=ACC)
            c='white' if on else INK if not h or kr else MUT;dx=40*(1-u)
            tx(d,150+dx,y,str(i+1),50,c);tx(d,220+dx,y,r+' 서버',48,c,'lm');tx(d,890+dx,y,f'{n:,}',48,c,'rm')
        tx(d,CX,1268,'미국·유럽·한국·대만 집계, 1월 1일',30,SUB)
    if k=='a2':
        u=ease(t/.35);big(d,430,'왜 유독',130);big(d,620,'한국 서버?',int(170+40*u),YEL)
    if k=='a3':
        d=panel(im,70,300,950,1330);tx(d,CX,378,'1골드 시세',60,INK);tx(d,CX,444,'판매 등록가, 12월 31일~1월 1일',34,SUB);yb=1200;d.line((130,yb,890,yb),fill=LINE,width=4)
        for i,(n,v,w,lb) in enumerate((('유럽',76,'유럽','76원'),('미국',104,'미국','104원'),('한국',130,'한국 약','약 130원'))):
            u=ease(g(w,.55));x=255+i*255;hh=560*v/130*u;c=ACC if n=='한국' else MUT
            if u>0: d.rounded_rectangle((x-80,yb-hh,x+80,yb),16,fill=c);d.rectangle((x-80,yb-min(hh,20),x+80,yb),fill=c);tx(d,x,yb-hh-46,lb,60 if n!='한국' else 62,INK if n!='한국' else ACC)
            tx(d,x,yb+56,n,52,INK)
    if k=='a4':
        if t<at(e,'일 위')-.1: u=ease(t/.35);big(d,430,'그럼 혹시',120);big(d,615,'골드 앵벌?',int(170+40*u),YEL)
        else:
            u=ease(g('일 위',.9,-.1));d=panel(im,110,560,910,960);tx(d,CX,640,'1위가 잡은 몬스터',50,SUB);tx(d,CX,762,f'{int(160100*u):,}',160,ACC);tx(d,CX,898,'마리',48,INK)
    if k=='a5':
        q=at(e,'가장');
        if t<q-.1:
            d=panel(im,70,420,950,1240);u=ease((t-.1)/.9);tx(d,290,520,'5인 던전 입장',44,SUB);tx(d,290,800,f'{int(986*u)}',180,INK);tx(d,290,930,'번',50,INK);d.line((CX,500,CX,1160),fill=LINE,width=4)
            u=ease(g('열에',.7));bx=(570,640,890,960);tx(d,730,520,'잡은 몬스터',44,SUB);im2=Image.new('RGBA',(960,960),(0,0,0,0));z=ImageDraw.Draw(im2);z.arc((30,30,930,930),0,360,LINE,110);u>0 and z.arc((30,30,930,930),-90,-90+360*.737*u,ACC,110);im2=im2.resize((320,320),Image.LANCZOS);im.paste(im2,bx[:2],im2);d=ImageDraw.Draw(im)
            tx(d,730,800,f'{int(round(73.7*u))}%',84,ACC);tx(d,730,1040,'언데드',56,INK);tx(d,CX-220,1040,'1위의 기록',40,SUB)
        else:
            d=card(im,load(t-q),640,1060);big(d,350,'가장 유력한 사냥터',78);v=ease(g('스트라솔름',.35))
            if v>0: big(d,500,'스트라솔름',int(150+40*v),YEL)
            tx(d,CX,1120,'1위의 기록으로 본 추정',40,'white',sc='shadow')
    if k=='a6':
        for y,hp,n,s,its,w,w2 in((560,270,'해골','약 17실버',(('coin','동전 평균','3.6실버','해골'),('rune','룬무늬 옷감 평균','3.4실버','해골'),('etc','녹템·물약 등 평균','10실버','한 마리')),'해골','십칠'),(1095,215,'정예 송장','약 90실버',(('essence','불사의 정수 시세','1골드 80실버','불사의'),('diamond','검은 다이아몬드 시세','41골드','검은')),'정예','약 구십')):
            u=ease(g(w,.35))
            if u<=0: continue
            y+=int(40*(1-u));d=panel(im,70,y-hp,950,y+hp);top=y-hp+66;tx(d,120,top,n,60,INK,'lm')
            v=g(w2,.25);v>0 and tx(d,900,top,s,76,ACC if n!='해골' else INK,'rm');d.line((120,top+60,900,top+60),fill=LINE,width=3)
            for i,(ic,lb,pr,cue) in enumerate(its):
                yy=top+134+i*124
                if g(cue,.25,i*.18 if n=='해골' else 0)>0:
                    if ic=='etc': d.rounded_rectangle((126,yy-52,230,yy+52),18,fill=(38,160,92));tx(d,178,yy,'템',56,'white')
                    else: icon(im,ic,178,yy);d=ImageDraw.Draw(im)
                    tx(d,258,yy,lb,42,SUB,'lm');tx(d,900,yy,pr,48,INK,'rm')
    if k=='a7':
        d=panel(im,110,380,910,1290);tx(d,CX,456,'1위 파티의 영수증',54,INK);d.line((160,510,860,510),fill=LINE,width=4)
        for y,a,b,w in((590,'한 마리 평균','43실버','평균'),(700,'잡은 언데드','147,131마리','언데드'),(810,'모은 골드','약 6만 3천 골드','칠천'),(920,'1골드 시세','142원','칠천')):
            u=g(w,.25,.35 if y==920 else 0)
            if u>0: tx(d,160,y,a,44,SUB,'lm');tx(d,860,y,b,50,INK,'rm')
        u=ease(g('최대',.7))
        if u>0: d.line((160,990,860,990),fill=INK,width=5);tx(d,CX,1044,'최대',46,SUB);tx(d,CX,1144,f'약 {int(890*u)}만 원',120,RED);est(d,1246,'아이템을 모두 판 경우 추정')
    if k=='a8':
        d=panel(im,70,420,950,1240);tx(d,CX,500,'1위가 막타를 친 몬스터',54,INK);h=g('열 마리',.5)
        for i in range(10):
            x=190+(i%5)*160;y=670+(i//5)*190;u=ease((t-i*.04)/.3);r=int(62*u);on=h>0 and i<3;c=MUT
            if r>0:
                f=min(1,2.83-i) if on else 0;d.ellipse((x-r,y-r,x+r,y+r),fill=LINE);f>0 and d.pieslice((x-r,y-r,x+r,y+r),-90,-90+360*f*min(1,h*1.5),fill=ACC)
        if h>0: tx(d,CX,1050,f'{int(round(28*ease(h)))}%',130,ACC);tx(d,CX,1160,'나머지 72%는 다른 사람이',46,SUB)
    if k=='a9':
        q=at(e,'셋이');d=panel(im,70,380,950,1290);u=ease(g('시간당',.6));tx(d,CX,460,'시간당 수입',56,INK);tx(d,CX,526,'약 380시간 사냥 기준 추정',34,SUB);z=ease((t-q)/.5)
        if u<=0: tx(d,CX,770,'사냥한 시간',48,SUB);tx(d,CX,900,'약 380시간',130,INK)
        if u>0: yy=int(130*(1-z));tx(d,CX,650+yy,'파티 전체',44,SUB);tx(d,CX,764+yy,f'{int(166*u)}골드',int(150-30*z),INK)
        if z>0:
            for i in range(3):
                x=CX+(i-1)*272*z;y=1010;d.rounded_rectangle((x-124,y-120,x+124,y+120),28,fill=ACC if i==1 else (236,238,247));c='white' if i==1 else INK;tx(d,x,y-62,'한 사람',36,c if i==1 else SUB);v=g('오십오',.3,-.2);tx(d,x,y+22,'55골드' if v>0 else '?',66,c)
            g('오십오',.3)>0 and tx(d,CX,1210,'한 사람 총 약 295만 원',48,INK)
    if k=='a10':
        q=at(e,'어떤가요')-.1
        if t<q:
            d=panel(im,70,360,950,1310);tx(d,CX,440,'시급으로 바꾸면',58,INK);tx(d,CX,504,'추정',34,SUB);yb=1180;d.line((130,yb,890,yb),fill=LINE,width=4)
            for x,n,v,w,c in((320,'1위',7800,'약 칠천',ACC),(700,'최저임금',10700,'최저임금',MUT)):
                u=ease(g(w,.5));hh=500*v/10700*u
                if u>0: d.rounded_rectangle((x-110,yb-hh,x+110,yb),18,fill=c);d.rectangle((x-110,yb-min(hh,20),x+110,yb),fill=c);tx(d,x,yb-hh-50,('약 ' if v==7800 else '')+f'{int(v*u):,}원',66,ACC if v==7800 else INK)
                tx(d,x,yb+60,n,52,INK)
        else:
            u=ease((t-q)/.35);big(d,380,'시급 약 7,800원',int(110+14*u));big(d,560,'괜찮나요?',int(170+40*u),YEL)
            if t>q+1.2: d.rounded_rectangle((250,690,770,790),50,fill='white');tx(d,CX,740,'댓글로 알려 주세요',46,INK)
    return im
def cap(im,s):
    p=s.replace('}','{').split('{');tight(im,1420,[(x,YEL if i%2 else (255,255,255)) for i,x in enumerate(p) if x],74,830)
def istext(e,t):
    k=e['k'];return k=='a2' or(k=='a4' and t<at(e,'일 위')-.1) or(k=='a5' and t>=at(e,'가장')-.1) or(k=='a10' and t>=at(e,'어떤가요')-.1)
ART={}
def art(n):
    if n not in ART: ART[n]=cv2.cvtColor(cv2.imread(f'{J}/img/kt_{n}.jpg'),cv2.COLOR_BGR2RGB)
    return ART[n]
def load(t):
    a=art('load');h,w=a.shape[:2];ch=h*(.97-.012*min(t,5));cw=ch*880/420;x=(w-cw)*.5;y=(h-ch)*.75
    return Image.fromarray(cv2.warpAffine(a,np.float32([[880/cw,0,-x*880/cw],[0,420/ch,-y*420/ch]]),(880,420),flags=cv2.INTER_CUBIC))
def view(n,cx,cy,z):
    """그림을 세로 화면에 맞춰 자름. z=1이면 높이 전체"""
    a=art(n);h,w=a.shape[:2];ch=h/z;cw=ch*W/H;x=min(max(0,cx*w-cw/2),w-cw);y=min(max(0,cy*h-ch/2),h-ch);k=H/ch
    return cv2.warpAffine(a,np.float32([[k,0,-x*k],[0,k,-y*k]]),(W,H),flags=cv2.INTER_AREA if k<1 else cv2.INTER_CUBIC)
def blur(a):
    b=cv2.GaussianBlur(cv2.resize(a,(W//8,H//8),interpolation=cv2.INTER_AREA),(0,0),9);b=cv2.resize(b,(W,H),interpolation=cv2.INTER_CUBIC).astype(np.float32);return (b*.86+np.float32([104,72,190])*.14).clip(0,255).astype(np.uint8)
BGA={k:('army',.42,.5) for k in('a5','a6','a8','a9')}
def back(e,t):
    k=e['k'];n,cx,cy=BGA.get(k,('army',.6,.5))
    if istext(e,t) and k=='a4': return Image.fromarray(view('army',.3,.3,1.45+.03*t))
    if istext(e,t) and k in('a2','a10'): return Image.fromarray(view('army',.6,.5,1+.02*t))
    return Image.fromarray(blur(view(n,cx+.02*t,cy,1.05)))
def frames(e,only=None):
    for i in range(round(e['D']*FPS)):
        t=i/FPS
        if only is not None and i not in only: continue
        im=scene(e,t,back(e,t));c=[x for x in e['cap'] if x[0]<=t+.06];c and not istext(e,t) and cap(im,c[-1][1]);yield i,im
def seg(a):
    i,e=a;o=f'/tmp/kr/{i:02d}.mp4';p=subprocess.Popen(['ffmpeg','-y','-loglevel','error','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r','30','-i','-','-c:v','libx264','-preset','veryfast','-crf','19','-threads','1','-pix_fmt','yuv420p','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709',o+'.t.mp4'],stdin=subprocess.PIPE)
    th=J+'/thumb.jpg'
    for q,im in frames(e):
        if i==0 and q<12 and os.path.exists(th): im=Image.open(th).convert('RGB')
        p.stdin.write(im.tobytes())
    p.stdin.close();assert p.wait()==0;os.rename(o+'.t.mp4',o)
def thumb():
    im=Image.fromarray(view('army',.6,.5,1));tight(im,340,[('세계 몹 사냥 톱10',(255,255,255))],112,x=540);tight(im,512,[('7자리가',(255,255,255))],200,x=540);tight(im,735,[('한국 서버?',YEL)],236,960,x=540);im.save(J+'/thumb.jpg',quality=95)
if __name__=='__main__':
    P=plan();tot=P[-1]['t']+P[-1]['D']
    if sys.argv[1]=='--thumb': thumb();sys.exit()
    if sys.argv[1]=='--check':
        ims=[]
        for e in P:
            if len(sys.argv)>3 and e['k'] not in sys.argv[3].split(','): continue
            n=round(e['D']*FPS)
            for i,im in frames(e,{int(n*.42),int(n*.93)}): ims.append(im.resize((324,576)))
        c=7;g=Image.new('RGB',(324*c,576*-(-len(ims)//c)))
        for i,im in enumerate(ims): g.paste(im,(i%c*324,i//c*576))
        g.save(sys.argv[2],quality=86);print(tot,[(e['k'],round(e['D'],1)) for e in P]);sys.exit()
    os.makedirs('/tmp/kr',exist_ok=True)
    with Pool(2,maxtasksperchild=2) as p: list(p.imap_unordered(seg,list(enumerate(P))))
    a=np.zeros(int(tot*48000)+10,np.float32)
    for e in P: q=int((e['t']+e['pre'])*48000);a[q:q+len(e['a'])]+=e['a']
    a.tofile('/tmp/kr/v.f32');open('/tmp/kr/l.txt','w').write(''.join(f"file '/tmp/kr/{i:02d}.mp4'\n" for i in range(len(P))))
    subprocess.run(['ffmpeg','-y','-loglevel','error','-f','concat','-safe','0','-i','/tmp/kr/l.txt','-f','f32le','-ar','48000','-ac','1','-i','/tmp/kr/v.f32','-stream_loop','-1','-i',J+'/../../music/volatile_reaction.mp3','-filter_complex',f'[1:a]loudnorm=I=-15:TP=-1.5,aresample=48000[a];[2:a]loudnorm=I=-29:TP=-6,aresample=48000,afade=t=in:d=0.6,afade=t=out:st={tot-2:.2f}:d=2[m];[a][m]amix=inputs=2:duration=first:normalize=0,alimiter=limit=0.8:level=false[x]','-map','0:v','-map','[x]','-t',f'{tot:.3f}','-c:v','copy','-c:a','aac','-b:a','192k','-movflags','+faststart',sys.argv[1]],check=True);print(sys.argv[1],tot)
