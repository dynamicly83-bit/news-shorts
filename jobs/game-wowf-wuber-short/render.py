import cv2,numpy as np,subprocess,os,glob,math,sys
from PIL import Image,ImageDraw,ImageFont
J=os.path.dirname(os.path.abspath(__file__)); C='/mnt/user-data/uploads/뉴스쇼츠/클립/'; REC=glob.glob('/mnt/user-data/uploads/화면_기록_2026-12-28*')[0]; W,H,F=1080,1920,30
FN=lambda s,b='Black':ImageFont.truetype(f'/usr/share/fonts/opentype/noto/NotoSansCJK-{b}.ttc',s,index=1)
WHT,YEL,RED,BLU=(255,255,255),(255,214,40),(225,40,45),(35,110,235)
CAP=["개발진은, 만남의 돌 소환을|일부러 뺐습니다.","순간이동이 쉬우면,|세계가 좁아진다는 이유였죠.","그런데 유저들이,|게임 안에 우버를 만들어 버렸습니다.","벌써, 70만 다운로드입니다.","목적지를 누르면,|흑마법사 기사가 잡힙니다.","요금은 기사마다,|시간마다 달라지고,|별점까지 매깁니다.|진짜 우버죠.","물빵을 배달하는,|우버이츠라는 것도 있대요.","그래서 게시판은 벌써,|찬성과 반대로 뜨겁습니다.","한쪽에서는,|이러면 세계가 다시 좁아지고,|작업장만 좋아진다며|금지하자고 합니다.","다른 쪽에서는,|소환은 원래 있던 건데,|골드 내고 부르는 게|왜 문제냐고 합니다.","걷는 낭만일까요,|부르는 편리함일까요.|여러분은 어느 쪽인가요?|댓글로 남겨 주세요."]
def pcm(f): return np.frombuffer(subprocess.run(['ffmpeg','-nostdin','-v','error','-i',f,'-f','f32le','-ac','1','-ar','48000','-'],capture_output=True).stdout,np.float32)
def trim(a):
    h=480; e=np.array([np.sqrt((a[i:i+h]**2).mean()) for i in range(0,len(a)-h,h)]); k=np.where(e>10**(-46/20))[0]; b=a[max(0,(k[0]-6)*h):min(len(a),(k[-1]+15)*h)].copy(); b[:240]*=np.linspace(0,1,240); b[-1440:]*=np.linspace(1,0,1440); return b
V=[trim(pcm(f'{J}/voice/voice_{i:02d}.wav')) for i in range(1,12)]
def sil(a):  # 문장 안 쉼표 위치(초)
    h=480; e=np.array([np.sqrt((a[i:i+h]**2).mean()) for i in range(0,len(a)-h,h)])<10**(-38/20); out=[]; s=None
    for i,x in enumerate(e):
        if x and s is None: s=i
        if not x and s is not None:
            if i-s>=9 and s>5: out.append((s+i)/200)
            s=None
    return out
T=[];t=.1
for i,v in enumerate(V): T.append((t,len(v)/48000)); t+=len(v)/48000+(.16 if i in(8,) else .24)
END=t+1.1
S=[a-.1 if i else 0 for i,(a,_) in enumerate(T)]+[END]
def parts(i):
    c=CAP[i].split('|'); a,d=T[i]; s=sil(V[i]); n=len(c)
    if len(s)>=n-1 and n>1:
        tot=sum(map(len,c)); want=[d*sum(map(len,c[:k]))/tot for k in range(1,n)]; cut=[]
        for w in want: x=min((q for q in s if q not in cut),key=lambda q:abs(q-w)); cut.append(x)
        cut=sorted(cut)
    else: tot=sum(map(len,c)); cut=[d*sum(map(len,c[:k]))/tot for k in range(1,n)]
    b=[0]+cut+[d+.2]; return [(a+b[k],a+b[k+1],c[k]) for k in range(n)]
P=[parts(i) for i in range(11)]
def grade(im,tar=.46,mx=2.4):
    m=cv2.resize(im,(48,48)).mean(axis=2)/255; g=1.
    while g<mx and (m**(1/g)).mean()<tar: g+=.05
    lut=np.array([min(255,255*(i/255)**(1/g)) for i in range(256)],np.uint8); return lut,g
def applyg(im,lg):
    o=cv2.LUT(im,lg[0]); k=1.1+(lg[1]-1)*.3; gr=cv2.cvtColor(cv2.cvtColor(o,cv2.COLOR_BGR2GRAY),cv2.COLOR_GRAY2BGR); o=cv2.addWeighted(o,k,gr,1-k,0); c=1.03+(lg[1]-1)*.18; return cv2.convertScaleAbs(o,alpha=c,beta=128*(1-c)+4) if c>1 else o
def cut(f,ss,d=9):
    import hashlib
    o='/tmp/ub/seg_'+hashlib.md5(f'{f}{ss}{d}'.encode()).hexdigest()[:10]+'.mp4'
    if not os.path.exists(o): subprocess.run(['ffmpeg','-nostdin','-v','error','-y','-ss',str(ss),'-t',str(d),'-i',f,'-an','-vf','scale=1920:1080:flags=lanczos,fps=30','-c:v','libx264','-crf','12','-preset','veryfast','-pix_fmt','yuv420p',o],check=True)
    return o
class Clip:
    def __init__(s,f,ss,crop,blur=(),w=W,h=H,tar=.46,sp=1,bt=99): s.tar,s.sp,s.bt=tar,sp,bt; s.c=cv2.VideoCapture(cut(f,ss)); s.t0=0; s.n=0; s.crop=crop; s.last=None; s.lg=None; s.blur=blur; s.w,s.h=w,h
    def get(s,t):
        t=t*s.sp
        while s.last is None or s.n/30<=t:
            ok,f=s.c.read()
            if not ok: break
            s.last=f; s.n+=1
        x,y,w,h=s.crop; f=s.last.copy()
        for a,b,c,d in (s.blur if t<s.bt else ()): f[b:b+d,a:a+c]=cv2.GaussianBlur(f[b:b+d,a:a+c],(0,0),9)
        f=cv2.resize(f[y:y+h,x:x+w],(s.w,s.h),interpolation=cv2.INTER_CUBIC)
        if s.lg is None: s.lg=grade(f,s.tar)
        return applyg(f,s.lg)
class Still:
    def __init__(s,im,z=(1,1.1),c=(.5,.5),w=W,h=H,g=True,dur=4,tar=.46):
        k=max(w/im.shape[1],h/im.shape[0])*max(z)*1.0; s.im=cv2.resize(im,None,fx=k,fy=k,interpolation=cv2.INTER_LANCZOS4); s.z,s.c,s.w,s.h,s.d=z,c,w,h,dur
        if g: s.im=applyg(s.im,grade(s.im,tar))
    def get(s,t):
        u=min(1,t/s.d); z=s.z[0]+(s.z[1]-s.z[0])*u; r=max(s.z)/z; w,h=s.w*r,s.h*r; hh,ww=s.im.shape[:2]; w=min(w,ww);h=min(h,hh); x=(ww-w)*s.c[0]; y=(hh-h)*s.c[1]
        return cv2.warpAffine(s.im,np.float32([[s.w/w,0,-x*s.w/w],[0,s.h/h,-y*s.h/h]]),(s.w,s.h),flags=cv2.INTER_LINEAR)
def recf(ss):
    return cv2.VideoCapture(cut(REC,ss,1)).read()[1]
def rd(n): return cv2.imread(C+n)
NAMES=[(862,498,122,27),(862,582,130,27),(862,698,90,27)]
ph=recf(48.0)
for a,b,c,d in NAMES: ph[b:b+d,a:a+c]=cv2.GaussianBlur(ph[b:b+d,a:a+c],(0,0),9)
PC=(750,160,420,747); MY=[(840,480,250,40)]
def cr(im,x,y,w,h): return im[y:y+h,x:x+w]
U=C+'oyJAice-iZU.mp4'; vc=(656,0,608,1080)
half=(806,0,304,1080)
def tcenter(u): return (656,60,540,960)
B={0:[(0,Still(rd('wb_stone_jpg.jpg'),(1.0,1.22),(.5,.45),dur=3.2))],
 1:[(0,Clip(U,709.3,(690,110,540,960)))],
 2:[(0,Clip(REC,4.55,PC,MY,tar=.3,bt=1.85))],
 3:[(0,Clip(U,79.0,(500,0,608,1080)))],
 4:[(0,Clip(REC,7.0,PC,tar=.27)),(1.35,Still(cr(ph,*PC),(1.0,1.12),(.5,.62),dur=2,tar=.27))],
 5:[(0,Still(cr(ph,*PC),(1.18,1.36),(.62,.5),dur=5,tar=.27))],
 6:[(0,Clip(C+'23DdPYi_Ydk.mp4',9.0,(656,60,540,960)))],
 7:[(0,Clip(U,660.5,(656,40,560,996)))],
 8:[(0,Clip(U,700.3,(690,90,540,960)))],
 9:[(0,Still(rd('wb_ritual_c_jpg.jpg'),(1.0,1.2),(.5,.4),dur=6))],
 10:[(0,None)]}
L10=Clip(U,709.3,(825,110,270,960),w=540,sp=.62); R10=Still(rd('wb_ritual_c_jpg.jpg'),(1.1,1.3),(.5,.4),w=540,dur=6)
def ease(x): x=min(1,max(0,x)); return 1-(1-x)**3
def txt(d,x,y,s,f,c,st=10,sc=(10,10,16)): d.text((x,y),s,font=f,fill=c,anchor='mm',stroke_width=st,stroke_fill=sc)
def fitf(s,size,w):
    while FN(size).getlength(s)>w: size-=4
    return FN(size)
def pill(d,x,y,s,f,bg,fg=WHT,px=44,py=26):
    w=f.getlength(s)/2+px; h=f.size*.62+py; d.rounded_rectangle((x-w,y-h,x+w,y+h),int(h*.6),fill=bg+(245,)); d.text((x,y),s,font=f,fill=fg,anchor='mm')
def icon(n,s,b=(240,205,110)):
    i=Image.open(C+n).convert('RGB').resize((s,s),Image.LANCZOS); o=Image.new('RGB',(s+16,s+16),b); o.paste(i,(8,8)); return o
IW,IB,IG=icon('wb_water_jpg.jpg',270),icon('wb_bread_jpg.jpg',270),icon('wb_gold_jpg.jpg',120)
def pop(im,x,y,t):  # 뿅 나타나는 아이콘
    if t<=0: return None
    k=ease(t/.25)*1.0+(.12*math.sin(min(1,t/.35)*math.pi)); s=max(2,int(im.width*k)); q=im.resize((s,s),Image.LANCZOS); return q,(int(x-s/2),int(y-s/2))
def star(d,x,y,r,c): d.polygon([(x+(r if k%2==0 else r*.45)*math.sin(k*math.pi/5),y-(r if k%2==0 else r*.45)*math.cos(k*math.pi/5)) for k in range(10)],fill=c,outline=(20,16,10),width=5)
def hdr(d,a,b,c1=WHT,c2=YEL,y=330): txt(d,540,y,a,fitf(a,92,960),c1,11); txt(d,540,y+130,b,fitf(b,124,980),c2,13)
def over(im,i,t,g):
    d=ImageDraw.Draw(im,'RGBA'); p=[x[0]-S[i] for x in P[i]]
    if i==0:
        hdr(d,'개발진이','일부러 뺀 기능')
        if t>1.5:
            u=t-1.5; k=1+1.2*(1-ease(u/.16)); f=FN(int(150*k)); l=Image.new('RGBA',(900,320),(0,0,0,0)); e=ImageDraw.Draw(l); e.rounded_rectangle((20,30,880,290),30,outline=RED+(255,),width=18); e.text((450,158),'소환 불가',font=FN(150),fill=RED+(255,),anchor='mm',stroke_width=8,stroke_fill=(255,255,255,255)); l=l.resize((int(900*k),int(320*k))).rotate(12,expand=True,resample=Image.BICUBIC); im.paste(l,(540-l.width//2,980-l.height//2),l)
    if i==1: hdr(d,'이유는 단 하나','세계가 좁아진다')
    if i==2:
        if t<1.75: hdr(d,'그런데 유저들이…','???')
        else: pill(d,540,120+110,'게임 안에 우버가 생겼다',FN(68),(122,60,220))
    if i==3:
        n=int(700000*ease(t/1.3)); txt(d,540,760,f'{n:,}',fitf('700,000',240,1000),YEL,18); txt(d,540,940,'다운로드',FN(120),WHT,13); hdr(d,'나온 지 얼마 안 됐는데','벌써')
    if i==4: pill(d,540,230,'목적지 선택' if t<1.35 else '흑마법사 기사 배정',FN(72),(122,60,220))
    if i==5:
        pill(d,540,230,'요금은 기사 마음대로',FN(72),(122,60,220))
        if t<p[2]-.05:
            q=['50실버','3골드','1골드','67실버','2골드','5골드'][int(t/.33)%6]; d.rounded_rectangle((200,820,880,1080),44,fill=(16,16,30,235),outline=YEL+(255,),width=8); im.paste(IG,(245,882)); d.text((620,950),q,font=FN(120),fill=YEL,anchor='mm')
        else:
            u=t-p[2]; d.rounded_rectangle((120,820,960,1080),44,fill=(16,16,30,235),outline=YEL+(255,),width=8)
            for k in range(5): star(d,220+k*160,950,68,YEL if u>k*.13 else (80,80,95))
        if t>p[3]: 
            k=ease((t-p[3])/.2); pill(d,540,640,'진짜 우버잖아?',FN(int(60+50*k)),RED)
    if i==6:
        hdr(d,'물빵도 배달?','우버이츠')
        for ic,x,a in ((IW,350,.25),(IB,730,.5)):
            q=pop(ic,x,860,t-a)
            if q: im.paste(*q)
    if i in(7,):
        k=ease(t/.5); l=Image.new('RGBA',(W,H),(0,0,0,0)); e=ImageDraw.Draw(l); s=int(1200*(1-k)); e.polygon([(-s,0),(620-s,0),(460-s,H),(-s,H)],fill=RED+(135,)); e.polygon([(620+s,0),(W+s,0),(W+s,H),(460+s,H)],fill=BLU+(135,)); im.paste(l,(0,0),l); d=ImageDraw.Draw(im,'RGBA'); txt(d,265-s,820,'반대',FN(190),WHT,16); txt(d,815+s,820,'찬성',FN(190),WHT,16); txt(d,540,1010,'VS',FN(130),YEL,16); pill(d,540,330,'게시판이 갈라졌다',FN(84),(20,20,34))
    if i==8:
        d.rectangle((0,0,W,H),fill=RED+(46,)); pill(d,540,250,'반대',FN(92),RED); 
        if t>p[1]: txt(d,540,480,'세계가 다시 좁아진다',fitf('세계가 다시 좁아진다',104,990),WHT,12)
        if t>p[2]: txt(d,540,630,'작업장만 좋아진다',fitf('작업장만 좋아진다',104,990),WHT,12)
        if t>p[3]: k=ease((t-p[3])/.18); txt(d,540,880,'금지하자!',FN(int(110+90*k)),YEL,16)
    if i==9:
        d.rectangle((0,0,W,H),fill=BLU+(40,)); pill(d,540,250,'찬성',FN(92),BLU)
        if t>p[1]: txt(d,540,480,'소환은 원래 있었다',fitf('소환은 원래 있었다',104,990),WHT,12)
        if t>p[2]: txt(d,540,630,'골드 내고 부르는 건데',fitf('골드 내고 부르는 건데',104,990),WHT,12)
        if t>p[3]: k=ease((t-p[3])/.18); txt(d,540,880,'뭐가 문제?',FN(int(110+90*k)),YEL,16)
    if i==10:
        d.rectangle((536,0,544,H),fill=(255,255,255,255)); txt(d,270,360,'걷는',FN(110),WHT,12); txt(d,270,500,'낭만',FN(150),YEL,14)
        if t>p[1]-.1: txt(d,810,360,'부르는',FN(110),WHT,12); txt(d,810,500,'편리함',FN(140),YEL,14)
        if t>p[2]:
            k=ease((t-p[2])/.3); y=int(960+500*(1-k)); d.rounded_rectangle((70,y-190,1010,y+200),46,fill=(255,255,255,250)); d.text((540,y-110),'여러분은 어느 쪽?',font=FN(84),fill=(20,20,34),anchor='mm'); d.rounded_rectangle((110,y-30,525,y+160),34,fill=RED+(255,)); d.rounded_rectangle((555,y-30,970,y+160),34,fill=BLU+(255,)); d.text((317,y+62),'반대',font=FN(110),fill=WHT,anchor='mm'); d.text((762,y+62),'찬성',font=FN(110),fill=WHT,anchor='mm')
    for a,b,s in P[i]:
        if a<=g<b:
            f=fitf(s,66,840); d.text((520,1385),s,font=f,fill=WHT,anchor='mm',stroke_width=9,stroke_fill=(8,8,14))
def frame(g):
    i=max(k for k in range(11) if S[k]<=g+1e-6); t=g-S[i]
    if i==10: f=np.hstack([L10.get(t),R10.get(t)])
    else:
        a,c=[x for x in B[i] if x[0]<=t+1e-6][-1]; f=c.get(t-a)
    im=Image.fromarray(cv2.cvtColor(f,cv2.COLOR_BGR2RGB)); over(im,i,t,g); return im
def thumb():
    f=Clip(REC,7.2,PC,tar=.27).get(0); im=Image.fromarray(cv2.cvtColor(f,cv2.COLOR_BGR2RGB)); s=Still(rd('wb_stone_jpg.jpg'),(1,1)).get(0)
    d=ImageDraw.Draw(im,'RGBA'); d.rectangle((0,0,W,H),fill=(0,0,0,40)); pill(d,540,420,'개발진이 일부러 뺀 기능',FN(80),RED); t='유저들이'; txt(d,540,640,t,FN(190),WHT,18); txt(d,540,870,'뚫었다',FN(270),YEL,22); pill(d,540,1110,'낭만 vs 편의, 당신은?',FN(80),(255,214,40),(20,20,30)); im.save(J+'/thumb.jpg',quality=93)
def sfx():
    n=int(END*48000); x=np.zeros(n); r=np.random.default_rng(1)
    def add(t,s,g): i=int(t*48000); s=s[:max(0,n-i)]; x[i:i+len(s)]+=s*g
    def sw(a,b,d,p=3): t=np.arange(int(d*48000))/48000; return np.sin(6.283*np.cumsum(a*(b/a)**(t/d))/48000)*np.exp(-p*t/d)*np.minimum(1,t/.004)
    def wh(d=.35): t=np.arange(int(d*48000))/48000; z=np.convolve(r.normal(size=len(t)),np.ones(14)/14,'same'); return z/abs(z).max()*np.sin(np.pi*t/d)**2
    add(1.5,sw(170,45,.35),.55)
    for k in range(1,11): add(max(0,S[k]-.12),wh(),.13)
    add(S[2]+1.8,sw(700,1300,.18),.22)
    for k in range(9): add(S[3]+k*.14,sw(900+k*50,1000+k*50,.05),.09)
    add(S[3]+1.3,sw(1050,1580,.5),.2); add(S[4]+1.35,sw(800,1250,.2),.2)
    for k in range(5): add(P[5][2][0]+k*.13,sw(900+k*130,950+k*130,.12),.14)
    add(S[6]+.25,sw(500,900,.14),.2); add(S[6]+.5,sw(600,1050,.14),.2)
    add(S[7]+.4,sw(150,40,.4),.5); add(P[8][3][0],sw(160,45,.3),.45); add(P[9][3][0],sw(160,45,.3),.45); add(P[10][2][0],sw(700,1200,.2),.2)
    return x
def main(o):
    n=int(END*F); vo=np.zeros(int(END*48000))
    for (a,_),v in zip(T,V): k=int(a*48000); vo[k:k+len(v)]+=v
    import wave
    def wr(p,a): w=wave.open(p,'wb'); w.setnchannels(1); w.setsampwidth(2); w.setframerate(48000); w.writeframes((np.clip(a,-1,1)*32767).astype('<i2').tobytes()); w.close()
    wr('/tmp/ub/vo.wav',vo); wr('/tmp/ub/fx.wav',sfx())
    p=subprocess.Popen(['ffmpeg','-nostdin','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s','1080x1920','-r','30','-i','pipe:0','-i','/tmp/ub/vo.wav','-i','/tmp/ub/fx.wav','-ss','8','-i',J+'/../../music/'+MUS,'-filter_complex',f"[1]loudnorm=I=-15:TP=-1.5,aresample=48000[v];[2]volume=0.8[f];[3]loudnorm=I=-29:TP=-6,aresample=48000,afade=t=in:d=0.4,afade=t=out:st={END-1.4}:d=1.4[m];[v][f][m]amix=inputs=3:normalize=0,alimiter=limit=0.93[a]",'-map','0:v','-map','[a]','-t',f'{n/F:.3f}','-c:v','libx264','-crf','18','-preset','veryfast','-pix_fmt','yuv420p','-c:a','aac','-b:a','192k','-ar','48000','-movflags','+faststart',o],stdin=subprocess.PIPE)
    for k in range(n): p.stdin.write(frame(k/F).tobytes())
    p.stdin.close(); p.wait()
MUS='crossing_the_chasm.mp3'
if __name__=='__main__':
    print([round(s,2) for s in S]); 
    if sys.argv[1]=='pv':
        im=Image.new('RGB',(9*210,3*374)); q=[S[0]+.1,S[0]+2.3,S[1]+1.5,S[2]+1,S[2]+2.6,S[3]+1.5,S[4]+.9,S[4]+2.2,S[5]+1.2,P[5][2][0]+.9,P[5][3][0]+.5,S[6]+1.4,S[7]+1.5,P[8][2][0]+.4,P[8][3][0]+.6,P[9][1][0]+.3,P[9][3][0]+.6,S[10]+.6,P[10][1][0]+.4,P[10][2][0]+.7,END-.3]
        for k,g in enumerate(q): im.paste(frame(g).resize((210,373)),(k%9*210,k//9*374))
        thumb(); im.paste(Image.open(J+'/thumb.jpg').resize((210,373)),(8*210,2*374)); im.save('/tmp/ub/pv.jpg',quality=90)
    else: thumb(); main(sys.argv[2])
