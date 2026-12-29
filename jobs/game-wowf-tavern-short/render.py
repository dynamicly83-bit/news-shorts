"""숨은 절벽 술집 풍경 쇼츠. python3 render.py pv | out <파일>. 직접 찍은 화면 위에 가상 카메라(훑기·밀기·기울이기·속도 변화)를 얹는다."""
import cv2,numpy as np,subprocess,os,math,sys,wave
from PIL import Image,ImageDraw,ImageFont
J=os.path.dirname(os.path.abspath(__file__)); D='/mnt/user-data/uploads/와우풍경/작업/'; W,H,F=1080,1920,30; MS=135.0; END=51.0; os.makedirs('/tmp/tv',exist_ok=True)
FN=lambda s,b='Black':ImageFont.truetype(f'/usr/share/fonts/opentype/noto/NotoSansCJK-{b}.ttc',s,index=1)
SF=lambda s:ImageFont.truetype('/usr/share/fonts/opentype/noto/NotoSerifCJK-Black.ttc',s,index=1)
WHT,GOLD=(255,255,255),(255,216,90)
CAP=["아제로스에서 풍경이|가장 좋은 곳, 어디일까요?","저는 여기입니다.|그런데, 지도에는 없습니다.","모단 호수에서|저습지로 가는 길.|두 번째 터널을 나오세요.","왼쪽, 오크들이 지키는|언덕을 타고 올라갑니다.","능선을 따라 쭉 가면,|절벽 끝에 불빛이 보입니다.","이름은, 술 취한 드워프.|버려진 전망대를 고쳐 만든|술집입니다.","메뉴판을 보면,|신선로에 배추김치까지 있습니다.","여관이라, 귀환 장소로도|정할 수 있죠.","진짜는 나무 위입니다.|사다리를 오르면,|해먹이 하나 걸려 있습니다.","낮에는 브런치,|밤에는 야경.|아무것도 안 하고,|그냥 누워 있고 싶은 곳.","여러분의 최애 풍경은|어디인가요?|댓글로 남겨 주세요."]
AT=[.5,3.95,7.0,10.75,13.7,20.5,25.05,28.45,31.25,36.4,43.3]
def pcm(f,ss=0): return np.frombuffer(subprocess.run(['ffmpeg','-nostdin','-v','error','-ss',str(ss),'-i',f,'-f','f32le','-ac','1','-ar','48000','-'],capture_output=True).stdout,np.float32)
def trim(a):
    h=480; e=np.array([np.sqrt((a[i:i+h]**2).mean()) for i in range(0,len(a)-h,h)]); k=np.where(e>10**(-46/20))[0]; b=a[max(0,(k[0]-6)*h):min(len(a),(k[-1]+15)*h)].copy(); b[:240]*=np.linspace(0,1,240); b[-1440:]*=np.linspace(1,0,1440); return b
V=[trim(pcm(f'{J}/voice/voice_{i:02d}.wav')) for i in range(1,12)]; DU=[len(v)/48000 for v in V]
def sil(a):
    h=480; e=np.array([np.sqrt((a[i:i+h]**2).mean()) for i in range(0,len(a)-h,h)])<10**(-38/20); out=[]; s=None
    for i,x in enumerate(e):
        if x and s is None: s=i
        if not x and s is not None:
            if i-s>=9 and s>5: out.append((s+i)/200)
            s=None
    return out
def parts(i):
    c=CAP[i].split('|'); a,d=AT[i],DU[i]; s=sil(V[i]); n=len(c); tot=sum(map(len,c)); cut=[]
    for k in range(1,n):
        w=d*sum(map(len,c[:k]))/tot; q=[x for x in s if abs(x-w)<.55 and x not in cut]; cut.append(min(q,key=lambda x:abs(x-w)) if q else w)
    b=[0]+sorted(cut)+[min(d+.25,AT[i+1]-a if i<10 else 99)]; return [(a+b[k],a+b[k+1],c[k]) for k in range(n)]
P=[parts(i) for i in range(11)]
OFF=dict(a=0,b=16,c=64,d=118,e=130,f=174)
# (시작, 끝, 원본 시작, 원본 끝, 속도 곡선, [(u, 중심x, 중심y, 배율, 기울기)], 이름 지우기, 밝기 목표)
SH=[(0,3.75,157.0,163.0,1,[(0,1130,330,2.1,5),(1,640,520,1.02,0)],1,.46),
 (3.75,6.85,210.0,213.2,1,[(0,860,520,1.04,-3),(1,980,520,1.75,3)],1,.40),
 (6.85,10.6,6.2,10.6,1.5,[(0,960,560,1.45,0),(.7,960,520,1.1,0),(1,960,540,1.06,-2)],1,.42),
 (10.6,13.55,19.0,29.0,1,[(0,900,520,1.12,-4),(.5,960,520,1.2,3),(1,1010,520,1.3,-1)],1,.46),
 (13.55,16.9,52.0,60.3,1,[(0,620,520,1.08,4),(1,960,480,1.22,-2)],1,.48),
 (16.9,20.0,60.6,65.9,1.6,[(0,900,520,1.08,-2),(1,830,470,1.6,0)],1,.46),
 (20.0,22.7,66.3,69.6,.7,[(0,560,560,1.55,-5),(1,1010,520,1.06,0)],1,.5),
 (22.7,24.95,70.2,73.6,1,[(0,1480,420,1.35,3),(1,960,470,1.75,-1)],1,.5),
 (24.95,28.3,69.6,72.6,1,[(0,900,520,1.3,0),(1,980,470,1.6,0)],1,.4),
 (28.3,31.1,140.2,142.8,1,[(0,560,480,1.3,0),(1,760,480,1.12,0)],1,.42),
 (31.1,33.4,179.6,184.4,1,[(0,960,820,1.5,-3),(1,960,430,1.3,2)],1,.48),
 (33.4,36.3,184.6,187.9,1.2,[(0,960,620,1.3,2),(1,1010,520,1.62,-2)],1,.46),
 (36.3,37.55,120.9,124.4,1,[(0,420,560,1.2,-3),(1,1480,560,1.12,3)],1,.52),
 (37.55,39.75,200.4,204.4,1,[(0,1420,680,1.5,4),(1,1080,560,1.12,0)],1,.4),
 (39.75,43.1,192.6,195.4,.9,[(0,1000,540,2.05,-5),(1,1100,560,1.08,2)],1,.46),
 (43.1,51.1,153.6,162.9,.75,[(0,560,330,2.1,-3),(.49,640,470,1.35,0),(.55,700,520,1.1,0),(1,1050,540,1.0,0)],1,.5)]
def es(x): x=min(1,max(0,x)); return x*x*(3-2*x)
class Src:
    c={}; pos={}; last={}
def frame_src(t):
    k=[k for k in OFF if OFF[k]<=t+1e-6][-1]; n=int(round((t-OFF[k])*30))
    if k not in Src.c: Src.c[k]=cv2.VideoCapture(D+f'c_{k}.mp4'); Src.pos[k]=-1
    if n<Src.pos[k]: Src.c[k].release(); Src.c[k]=cv2.VideoCapture(D+f'c_{k}.mp4'); Src.pos[k]=-1
    while Src.pos[k]<n-1: 
        if not Src.c[k].grab(): break
        Src.pos[k]+=1
    if Src.pos[k]<n:
        ok,f=Src.c[k].read()
        if ok: Src.last[k]=f
        Src.pos[k]+=1
    return Src.last[k]
CT=None
def clean(f):   # 마우스 커서와 캐릭터 이름표(초록 글자) 지우기
    global CT
    if CT is None: q=cv2.VideoCapture(D+'c_a.mp4'); q.set(cv2.CAP_PROP_POS_MSEC,8000); CT=cv2.cvtColor(q.read()[1],cv2.COLOR_BGR2GRAY)[672:694,1098:1122]
    r=cv2.matchTemplate(cv2.cvtColor(f[250:900,700:1300],cv2.COLOR_BGR2GRAY),CT,cv2.TM_CCOEFF_NORMED); _,v,_,(x,y)=cv2.minMaxLoc(r)
    if v>.72:
        x+=700;y+=250; f=f.copy(); m=np.zeros((60,60),np.uint8); m[9:47,8:50]=1; f[y-12:y+48,x-12:x+48]=cv2.inpaint(f[y-12:y+48,x-12:x+48],m,4,cv2.INPAINT_TELEA)
    y0,y1,x0,x1=300,570,740,1190; r=f[y0:y1,x0:x1].astype(np.int16); m=((r[...,1]>105)&(r[...,1]-r[...,0]>55)&(r[...,1]-r[...,2]>62)).astype(np.uint8)
    if m.sum()>25:
        n,l,st,_=cv2.connectedComponentsWithStats(cv2.dilate(m,np.ones((5,13),np.uint8))); k=np.zeros_like(m)
        for i in range(1,n):
            if st[i][3]<46 and st[i][2]>8: k[l==i]=1
        k=cv2.dilate(k,np.ones((5,7),np.uint8)); f=f.copy(); f[y0:y1,x0:x1]=cv2.inpaint(f[y0:y1,x0:x1],k,5,cv2.INPAINT_TELEA)
    return f
LG={}
def grade(o,i,tar):
    if i not in LG:
        q=cv2.resize(grade.full,(96,54)).mean(axis=2)/255; g=1.
        def cur(x,g): w=np.clip((x-.35)/.45,0,1); w=w*w*(3-2*w); return x**(1/g)*(1-w)+x**(1/(1+(g-1)*.35))*w
        while g<1.9 and cur(q,g).mean()<tar: g+=.04
        t=np.array([cur(x/255,g) for x in range(256)]); z=t[np.clip((q*255).astype(int),0,255)]; lo,hi=min(.10,np.percentile(z,3)*.6),max(.93,min(1,np.percentile(z,99)*1.25)); t=np.clip((t-lo)/(hi-lo),0,1); t=t*.75+.25*t*t*(3-2*t); LG[i]=(np.clip(255*t,0,255).astype(np.uint8),g)
    lut,g=LG[i]; o=cv2.LUT(o,lut); k=1.16+(g-1)*.12; gr=cv2.cvtColor(cv2.cvtColor(o,cv2.COLOR_BGR2GRAY),cv2.COLOR_GRAY2BGR); o=cv2.addWeighted(o,k,gr,1-k,0)
    s=cv2.resize(o,(W//6,H//6),interpolation=cv2.INTER_AREA); b=cv2.GaussianBlur(np.where(s>195,s,0).astype(np.uint8),(0,0),9); b=cv2.resize(b,(W,H)); return cv2.addWeighted(o,1,b,.2,0)
def cam(ks,u):
    for a,b in zip(ks,ks[1:]):
        if u<=b[0]+1e-9: k=es((u-a[0])/(b[0]-a[0])); return [a[j]+(b[j]-a[j])*k for j in range(1,5)]
    return list(ks[-1][1:])
def view(f,c,flat=False):
    cx,cy,z,r=c; s=H/1080*z; w,h=W/s,H/s; a=math.radians(r); hw=(w*abs(math.cos(a))+h*abs(math.sin(a)))/2; hh=(h*abs(math.cos(a))+w*abs(math.sin(a)))/2
    if hh>540: s*=hh/540; hw*=540/hh; hh=540
    cx=min(1920-hw,max(hw,cx)); cy=min(1080-hh,max(hh,cy)); M=cv2.getRotationMatrix2D((cx,cy),r,s); M[0,2]+=W/2-cx; M[1,2]+=H/2-cy
    return cv2.warpAffine(f,M,(W,H),flags=cv2.INTER_CUBIC,borderMode=cv2.BORDER_REFLECT),M
RNG=np.random.default_rng(5); DU_=[(RNG.uniform(0,W),RNG.uniform(0,H),RNG.uniform(8,34),RNG.uniform(1.5,4.5),RNG.uniform(0,6.28)) for _ in range(46)]
def dust(o,g):
    l=np.zeros((H//2,W//2),np.uint8)
    for x,y,v,r,p in DU_: cv2.circle(l,(int((x+40*math.sin(g*.5+p))%W/2),int((y-v*g*1.6)%H/2)),max(1,int(r/2)),int(150+100*math.sin(g*1.7+p)),-1)
    l=cv2.GaussianBlur(l,(0,0),1.6); l=cv2.resize(l,(W,H)).astype(np.float32)[...,None]/255*.75; return np.clip(o+l*np.array([120,205,255],np.float32),0,255).astype(np.uint8)
def shot(i,g):
    a,b,s0,s1,p,ks,cl,tar=SH[i]; u=min(1,max(0,(g-a)/(b-a))); q=u if i not in(2,5) else u**p*.6+u*.4
    st=s0+(s1-s0)*(q if p>=1 else u); f=frame_src(st)
    if (s1-s0)/(b-a)>2.2: f=cv2.addWeighted(f,.6,frame_src(min(s1,st+.045)),.4,0)
    if cl: f=clean(f)
    o,M=view(f,cam(ks,u)); 
    if i>7 and i<10: o=cv2.GaussianBlur(o,(0,0),9)
    else: o=cv2.addWeighted(o,1.45,cv2.GaussianBlur(o,(0,0),2.6),-.45,0)
    grade.full=f if i not in LG else None
    return grade(o,i,tar),M
def prep():   # 구간을 나눠 렌더해도 색이 같도록 장면마다 가운데 화면으로 색을 정해 둔다
    for i,x in enumerate(SH):
        t=(x[2]+x[3])/2; k=[k for k in OFF if OFF[k]<=t][-1]; q=cv2.VideoCapture(D+f'c_{k}.mp4'); q.set(cv2.CAP_PROP_POS_MSEC,(t-OFF[k])*1000); f=q.read()[1]; grade.full=f; grade(view(f,cam(x[5],.5))[0],i,x[7])
def zblur(o,k):   # 장면이 바뀔 때 밀려드는 잔상
    acc=np.zeros((H//2,W//2,3),np.float32); s=cv2.resize(o,(W//2,H//2)); n=7
    for j in range(n): M=cv2.getRotationMatrix2D((W/4,H/4),0,1+k*j/n); acc+=cv2.warpAffine(s,M,(W//2,H//2),borderMode=cv2.BORDER_REFLECT)
    return cv2.resize((acc/n).astype(np.uint8),(W,H))
def ease(x): x=min(1,max(0,x)); return 1-(1-x)**3
def fitf(s,size,w,fn=FN):
    while fn(size).getlength(s)>w: size-=4
    return fn(size)
def txt(d,x,y,s,f,c,st=10,al=255): d.text((x,y),s,font=f,fill=c+(al,),anchor='mm',stroke_width=st,stroke_fill=(12,12,20,al))
def card(im,f,box,cx,cy,w,g,t0,rim=GOLD):
    x0,y0,x1,y1=box; c=cv2.resize(f[y0:y1,x0:x1],None,fx=w/(x1-x0),fy=w/(x1-x0),interpolation=cv2.INTER_LANCZOS4); c=cv2.addWeighted(c,1.5,cv2.GaussianBlur(c,(0,0),2.5),-.5,0); c=cv2.convertScaleAbs(c,alpha=1.15,beta=10); k=ease((g-t0)/.3); k=.8+.2*k+.05*math.sin(min(1,(g-t0)/.35)*math.pi); q=Image.fromarray(cv2.cvtColor(c,cv2.COLOR_BGR2RGB)).resize((int(c.shape[1]*k),int(c.shape[0]*k)),Image.LANCZOS); d=ImageDraw.Draw(im); a,b=int(cx-q.width/2),int(cy-q.height/2); d.rounded_rectangle((a-9,b-9,a+q.width+8,b+q.height+8),14,fill=rim); im.paste(q,(a,b))
def over(im,g,M):
    if 24.95<=g<28.3:
        f=frame_src(79.45); q=P[6][1][0]
        if g<q: card(im,f,(6,98,322,440),540,900,750,g,24.95)
        else:
            card(im,f,(12,349,166,403),540,740,860,g,q)
            if g>q+.75: card(im,f,(166,349,320,403),540,1090,860,g,q+.75,(255,70,60))
    if 28.3<=g<31.1:
        f=frame_src(89.95); card(im,f,(8,98,326,330),540,830,860,g,28.3)
        if g>29.3: card(im,f,(18,248,226,272),540,1140,980,g,29.3,(255,70,60))
    l=Image.new('RGBA',(W,H),(0,0,0,0)); d=ImageDraw.Draw(l)
    def fade(a,b,i=.3,o=.25): return int(255*max(0,min(1,(g-a)/i,(b-g)/o)))
    def ttl(a,b,x1,x2,y=350):
        al=fade(a,b)
        if al>0: k=1-ease((g-a)/.5); txt(d,540,y+40*k,x1,fitf(x1,84,940,SF),WHT,9,al); txt(d,540,y+140+60*k,x2,fitf(x2,136,980,SF),GOLD,12,al)
    ttl(-.4,3.7,'와우포에버','최고의 풍경은?'); ttl(3.95,6.8,'그런데','지도에 없습니다')
    for n,(a,b,s) in enumerate(((7.0,10.5,'두 번째 터널을 나와서'),(10.8,13.5,'왼쪽 언덕으로'),(13.7,17.6,'능선을 따라 끝까지'))):
        al=fade(a,b)
        if al>0:
            f=fitf(s,72,700); w=f.getlength(s)+150; x=540-w/2-60*(1-ease((g-a)/.4)); d.rounded_rectangle((x,320,x+w,440),58,fill=(14,16,30,int(al*.82)),outline=GOLD+(al,),width=5); d.ellipse((x+14,334,x+106,426),fill=GOLD+(al,)); d.text((x+60,379),str(n+1),font=FN(66),fill=(30,20,5,al),anchor='mm'); d.text((x+126,379),s,font=f,fill=WHT+(al,),anchor='lm')
    a,b=20.15,24.9; al=fade(a,b,.5)
    if al>0:
        k=ease((g-a)/.8); d.line((540-330*k,300,540+330*k,300),fill=GOLD+(al,),width=5); txt(d,540,400,'술 취한 드워프',fitf('술 취한 드워프',150,960,SF),GOLD,12,al); txt(d,540,530,'저습지 53, 79',FN(64),WHT,8,al); d.line((540-330*k,605,540+330*k,605),fill=GOLD+(al,),width=5)
    if 24.95<=g<28.3:
        q=P[6][1][0]
        if g>q+.75: k=ease((g-q-.75)/.25); txt(d,540,370,'배추김치가 왜',FN(int(80+50*k)),GOLD,14); txt(d,540,500,'여기서 나와?',FN(int(70+40*k)),WHT,11)
        else: txt(d,540,370,'메뉴판에…',FN(120),WHT,12)
    if 28.3<=g<31.1: txt(d,540,380,'진짜 여관입니다',fitf('진짜 여관입니다',120,960),GOLD,12)
    ttl(31.3,34.3,'진짜는','나무 위'); 
    al=fade(36.4,37.5,.2,.12); 
    if al>0: txt(d,540,420,'낮엔 브런치',SF(140),WHT,12,al)
    al=fade(37.6,39.7,.2,.15)
    if al>0: txt(d,540,420,'밤엔 야경',SF(150),GOLD,12,al)
    al=fade(43.4,60,.4)
    if al>0: k=1-ease((g-43.4)/.6); txt(d,540,380+40*k,'여러분의',SF(110),WHT,10,al); txt(d,540,550+60*k,'최애 풍경은?',fitf('최애 풍경은?',170,980,SF),GOLD,14,al)
    if g>46.9: k=ease((g-46.9)/.4); al=int(255*k); d.rounded_rectangle((540-330*k,1330,540+330*k,1450),60,fill=(215,40,45,al)); d.text((540,1388),'댓글로 알려 주세요',font=FN(64),fill=WHT+(al,),anchor='mm')
    for i in range(11):
        for a,b,s in P[i]:
            if a<=g<b and not(i==10 and g>46.8): txt(d,520,1390,s,fitf(s,66,840),WHT,9)
    im.paste(l,(0,0),l); return im
CUTS=[s[0] for s in SH[1:]]; SOFT=(3.75,16.9,33.4,39.75,43.1)
def frame(g):
    i=max(k for k in range(len(SH)) if SH[k][0]<=g+1e-6); o,M=shot(i,g); c=min(CUTS,key=lambda c:abs(c-g)); x=g-c
    if c in SOFT:
        if 0<=x<.34 and i>0: 
            e,_=shot(i-1,c-.02) if frame.k!=i else (frame.e,0); frame.k=i; frame.e=e; o=cv2.addWeighted(o,x/.34,zblur(e,.12*x/.34),1-x/.34,0)
    elif abs(x)<.14: o=zblur(o,.34*(1-abs(x)/.14))
    if SH[i][0] in(0,3.75,20.0,22.7,39.75,43.1): o=dust(o,g)
    for t,w in ((20.0,.75),(47.0,.45)):
        if 0<=g-t<.5: k=w*(1-(g-t)/.5)**2; o=cv2.addWeighted(o,1-k,np.full_like(o,(215,240,255)),k,0)
    return over(Image.fromarray(cv2.cvtColor(o,cv2.COLOR_BGR2RGB)),g,M)
frame.k=-1
def fx():
    n=int(END*48000); x=np.zeros(n); r=np.random.default_rng(2)
    def nz(m,k): z=np.convolve(r.normal(size=m),np.ones(k)/k,'same'); return z/abs(z).max()
    t=np.arange(n)/48000; x+=nz(n,70)*.05*(.6+.4*np.sin(t*.9))*np.interp(t,[0,6.5,7.5,10,11,19.9,20.4,31,31.6,51],[1,1,.2,.2,1,1,.15,.15,1,1])
    for _ in range(170):
        s=r.uniform(20.2,31) if r.random()<.75 else r.uniform(36.3,39.7); i=int(s*48000); m=int(r.uniform(.002,.009)*48000); x[i:i+m]+=r.normal(size=m)*np.linspace(1,0,m)*r.uniform(.02,.07)
    def wh(c,g,d=.5):
        m=int(d*48000); i=int((c-d*.6)*48000); i=max(0,i); w=nz(m,16)*np.sin(np.pi*np.linspace(0,1,m))**2; x[i:i+m]+=w[:n-i]*g
    for c in CUTS: wh(c,.16)
    wh(20.0,.34,1.4); wh(47.0,.25,1.2)
    for c,g in ((20.0,.5),(47.0,.4)): m=int(1.1*48000); q=np.arange(m)/48000; i=int(c*48000); x[i:i+m]+=np.sin(6.283*np.cumsum(70*np.exp(-q*1.6)+28)/48000)*np.exp(-3.2*q)*g
    q=np.arange(int(.35*48000))/48000; i=int((P[6][1][0]+.75)*48000); x[i:i+len(q)]+=np.sin(6.283*1320*q)*np.exp(-9*q)*.14+np.sin(6.283*1980*q)*np.exp(-11*q)*.08
    return x
def wr(p,a,c=1): w=wave.open(p,'wb'); w.setnchannels(c); w.setsampwidth(2); w.setframerate(48000); w.writeframes((np.clip(a,-1,1)*32767).astype('<i2').tobytes()); w.close()
def thumb():
    f=clean(frame_src(212.0)); o,_=view(f,(880,540,1.0,0)); grade.full=f; im=Image.fromarray(cv2.cvtColor(grade(o,99,.42),cv2.COLOR_BGR2RGB)).convert('RGB'); d=ImageDraw.Draw(im,'RGBA'); txt(d,540,330,'지도에 없는',fitf('지도에 없는',170,960,SF),WHT,16); txt(d,540,540,'최고의 풍경',fitf('최고의 풍경',200,1000,SF),GOLD,18); im.save(J+'/thumb.jpg',quality=93)
def main(o):
    n=int(END*48000); vo=np.zeros(n)
    for a,v in zip(AT,V): k=int(a*48000); vo[k:k+len(v)]+=v[:n-k]
    wr('/tmp/tv/vo.wav',vo); wr('/tmp/tv/fx.wav',fx())
    # 말이 없는 곳에서는 음악을 키운다
    t=np.arange(int(END*100))/100; tk=np.zeros(len(t))
    for a,d in zip(AT,DU): tk[(t>a-.25)&(t<a+d+.15)]=1
    k=np.hanning(45); tk=np.convolve(tk,k/k.sum(),'same'); m=np.frombuffer(subprocess.run(['ffmpeg','-nostdin','-v','error','-ss',str(MS),'-t',str(END),'-i',J+'/../../music/majestic_hills.mp3','-af','loudnorm=I=-16:TP=-2:LRA=20','-f','f32le','-ac','2','-ar','48000','-'],capture_output=True).stdout,np.float32).reshape(-1,2)[:n]
    gain=10**(np.interp(np.arange(len(m))/48000,t,-1-9.5*tk)/20); gain*=np.minimum(1,np.arange(len(m))/48000/.8)*np.clip((END-np.arange(len(m))/48000)/1.2,0,1); wr('/tmp/tv/mu.wav',(m*gain[:,None]).reshape(-1),2)
    N=int(END*F); K=max(2,os.cpu_count()); ps=[subprocess.Popen([sys.executable,__file__,'seg',str(N*k//K),str(N*(k+1)//K),f'/tmp/tv/p{k}.mp4']) for k in range(K)]; [q.wait() for q in ps]; open('/tmp/tv/l.txt','w').write(''.join(f"file '/tmp/tv/p{k}.mp4'\n" for k in range(K)))
    p=subprocess.run(['ffmpeg','-nostdin','-v','error','-y','-f','concat','-safe','0','-i','/tmp/tv/l.txt','-i','/tmp/tv/vo.wav','-i','/tmp/tv/fx.wav','-i','/tmp/tv/mu.wav','-filter_complex','[1]loudnorm=I=-15:TP=-1.5,aresample=48000[v];[2]volume=0.9[f];[v][f][3]amix=inputs=3:normalize=0,alimiter=limit=0.93[a]','-map','0:v','-map','[a]','-c:v','copy','-c:a','aac','-b:a','224k','-t',str(END),'-movflags','+faststart',o],check=True)
def seg(a,b,o):
    cv2.setNumThreads(1); p=subprocess.Popen(['ffmpeg','-nostdin','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s','1080x1920','-r','30','-i','pipe:0','-c:v','libx264','-preset','fast','-crf','19','-pix_fmt','yuv420p','-threads','2',o],stdin=subprocess.PIPE)
    for k in range(a,b): p.stdin.write(frame(k/F).tobytes())
    p.stdin.close(); p.wait()
if __name__=='__main__':
    prep()
    print([(round(a,2),round(a+d,2)) for a,d in zip(AT,DU)])
    if sys.argv[1]=='pv':
        q=[.3,1.9,3.5,4.6,6.5,7.6,10.2,11.2,12.8,14.3,16.4,17.8,19.7,20.4,22.3,23.3,24.7,25.6,26.9,28.1,29.5,31.6,33.1,34.2,36.0,36.8,37.8,38.6,39.5,40.4,42.8,44,46,47.6,50.5]; im=Image.new('RGB',(9*200,4*356))
        for k,g in enumerate(q): im.paste(frame(g).resize((200,355)),(k%9*200,k//9*356))
        thumb(); im.paste(Image.open(J+'/thumb.jpg').resize((200,355)),(8*200,3*356)); im.save('/tmp/tv/pv.jpg',quality=88)
    elif sys.argv[1]=='seg': seg(int(sys.argv[2]),int(sys.argv[3]),sys.argv[4])
    else: thumb(); main(sys.argv[2])
