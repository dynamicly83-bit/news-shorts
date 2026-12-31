"""숨은 절벽 술집 풍경 쇼츠. python3 render.py pv | out <파일>. 직접 찍은 화면 위에 가상 카메라(훑기·밀기·기울이기·속도 변화)를 얹는다."""
import cv2,numpy as np,subprocess,os,math,sys,wave
from PIL import Image,ImageDraw,ImageFont
J=os.path.dirname(os.path.abspath(__file__)); D='/mnt/user-data/uploads/와우풍경/작업/'; W,H,F=1080,1920,30; MS=135.0; END=51.0; os.makedirs('/tmp/tv',exist_ok=True)
FN=lambda s,b='Black':ImageFont.truetype(f'/usr/share/fonts/opentype/noto/NotoSansCJK-{b}.ttc',s,index=1)
SF=lambda s:ImageFont.truetype('/usr/share/fonts/opentype/noto/NotoSerifCJK-Black.ttc',s,index=1)
WHT,GOLD=(255,255,255),(255,216,90)
CAP=["아제로스에서 풍경이|가장 좋은 곳, 어디일까요?","저는 여기입니다.|그런데, 지도에는 없습니다.","모단 호수에서|저습지로 가는 길.|두 번째 터널을 나오세요.","왼쪽, 오크들이 지키는|언덕을 타고 올라갑니다.","능선을 따라 쭉 가면,|절벽 끝에 불빛이 보입니다.","이름은, 술 취한 드워프.|버려진 전망대를 고쳐 만든|술집입니다.","메뉴판을 보면,|신선로에 배추김치까지 있습니다.","여관이라, 귀환 장소로도|정할 수 있죠.","진짜는 나무 위입니다.|사다리를 오르면,|해먹이 하나 걸려 있습니다.","낮에는 브런치,|해 질 녘에는 노을.|아무것도 안 하고,|그냥 머물고 싶은 곳.","여러분의 최애 풍경은|어디인가요?|댓글로 남겨 주세요."]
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
SH=[(0,3.75,('S',133.4),13.6,1,[(0,1050,900,1.06,0),(1,1480,900,1.06,0)],1,.42),
 (3.75,6.85,('S',192.4),4.4,1,[(0,1250,900,1.04,0),(1,1800,900,1.04,0)],1,.40),
 (6.85,10.6,6.2,10.6,1.5,[(0,960,560,1.45,0),(.7,960,520,1.1,0),(1,960,540,1.06,-2)],1,.42),
 (10.6,13.55,('N',53.5),(55.9,62.4),1,[(0,1480,690,1.304,0),(1,1480,690,1.304,0)],1,.42),
 (13.55,16.9,('N',53.5),(63.2,70.0),1,[(0,1480,690,1.304,0),(1,1480,690,1.304,0)],1,.42),
 (16.9,20.0,('N',53.5),(70.0,76.2),1,[(0,1480,690,1.304,0),(1,1480,690,1.304,0)],1,.42),
 (20.0,24.95,('N',133.4),(134.0,140.3),1,[(0,1440,900,1.06,0),(1,1500,900,1.0,0)],1,.42),
 (24.95,28.3,('N',129.5),(129.8,132.2),1,[(0,1440,900,1.2,0),(1,1500,900,1.3,0)],1,.38),
 (28.3,31.1,('N',163),(163.2,165.2),1,[(0,900,900,1.2,0),(1,1000,900,1.1,0)],1,.38),
 (31.1,33.3,('N',157.8),(158.3,160.2),1,[(0,1950,900,1.0,0),(1,1950,900,1.0,0)],1,.42),
 (33.3,36.3,186.5,186.5,1,[(0,960,600,1.22,0),(1,975,560,1.38,0)],1,.44),
 (36.3,37.55,124.2,124.2,1,[(0,1060,560,1.06,0),(1,1180,560,1.06,0)],1,.48),
 (37.55,39.9,('N',114.8),(116.75,118.2),1,[(0,1250,900,1.0,0),(1,1500,900,1.0,0)],1,.44),
 (39.9,43.1,('N',174.4),(185.7,188.4),1,[(0,1500,900,1.0,0),(1,1500,900,1.05,0)],1,.42),
 (43.1,51.1,('S',114.8),.8,1,[(0,1560,880,1.0,0),(1,1440,960,1.13,0)],1,.44)]
D2='/mnt/user-data/uploads/와우풍경/작업2/'
class New:   # 2880x1800, 프레임 간격이 들쭉날쭉한 새 녹화. 실제 시각을 읽어 사이 화면을 만들어 낸다
    def __init__(s,k): s.k=k; s.open()
    def open(s): s.c=cv2.VideoCapture(D2+f'm_{s.k}.mp4'); s.a=s.b=None; s.flow=None; s.rd(); s.rd()
    def rd(s):
        ok,f=s.c.read()
        if not ok: return False
        t=s.c.get(cv2.CAP_PROP_POS_MSEC)/1000; s.a=s.b; s.b=(t,clean2(f,s.k!=53.5)); s.flow=None; return True
    def get(s,t,rect):
        t-=s.k
        if s.a and t<s.a[0]-.2: s.open()
        while s.b[0]<t and s.rd(): pass
        x0,y0,x1,y1=rect; A=s.a[1][y0:y1,x0:x1]; B=s.b[1][y0:y1,x0:x1]; u=min(1,max(0,(t-s.a[0])/max(1e-3,s.b[0]-s.a[0])))
        if u<.04: return A
        if u>.96: return B
        q=4; g=[cv2.cvtColor(cv2.resize(z,None,fx=1/q,fy=1/q,interpolation=cv2.INTER_AREA),cv2.COLOR_BGR2GRAY) for z in (A,B)]; g=[cv2.convertScaleAbs(z,alpha=2.2) for z in g]
        d=cv2.DISOpticalFlow_create(cv2.DISOPTICAL_FLOW_PRESET_MEDIUM); fw=d.calc(g[0],g[1],None); bw=d.calc(g[1],g[0],None); h,w=A.shape[:2]; X,Y=np.meshgrid(np.arange(w,dtype=np.float32),np.arange(h,dtype=np.float32)); fw=cv2.resize(cv2.GaussianBlur(fw,(0,0),2),(w,h))*q; bw=cv2.resize(cv2.GaussianBlur(bw,(0,0),2),(w,h))*q
        P=cv2.remap(A,X-fw[...,0]*u,Y-fw[...,1]*u,cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE); Q=cv2.remap(B,X-bw[...,0]*(1-u),Y-bw[...,1]*(1-u),cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE); return cv2.addWeighted(P,1-u,Q,u,0)
HAND=None
def clean2(f,fix=True):
    global HAND
    if HAND is None: q=cv2.VideoCapture(D2+'m_174.4.mp4'); q.set(cv2.CAP_PROP_POS_MSEC,10000); HAND=cv2.cvtColor(q.read()[1],cv2.COLOR_BGR2GRAY)[1000:1064,1240:1300]
    f=f.copy(); g=cv2.cvtColor(f[300:1400,1000:2000],cv2.COLOR_BGR2GRAY); g2=cv2.resize(g,None,fx=.5,fy=.5,interpolation=cv2.INTER_AREA); h2=cv2.resize(HAND,None,fx=.5,fy=.5,interpolation=cv2.INTER_AREA); _,v,_,(x,y)=cv2.minMaxLoc(cv2.matchTemplate(g2,h2,cv2.TM_CCOEFF_NORMED)); bx=None
    if v>.7: bx=(1000+2*x-28,300+2*y-28)
    if fix: bx=(1210,970)   # 자동 촬영 동안 커서는 늘 같은 자리
    if bx:
        x,y=bx; p=40; r=cv2.resize(f[y-p:y+110+p,x-p:x+110+p],None,fx=.5,fy=.5,interpolation=cv2.INTER_AREA); m=np.zeros(r.shape[:2],np.uint8); m[p//2:p//2+54,p//2:p//2+54]=1; o=cv2.inpaint(r,m,5,cv2.INPAINT_TELEA); o=cv2.resize(o,(110+2*p,110+2*p),interpolation=cv2.INTER_CUBIC); M=np.zeros((110+2*p,110+2*p),np.float32); M[p-4:p+112,p-4:p+112]=1; M=cv2.GaussianBlur(M,(0,0),4)[...,None]; n=np.random.default_rng(3).normal(0,3.2,o.shape[:2])[...,None]; f[y-p:y+110+p,x-p:x+110+p]=np.clip(f[y-p:y+110+p,x-p:x+110+p]*(1-M)+(o+n)*M,0,255).astype(np.uint8)
    y0,y1,x0,x1=560,1000,1080,1880; r=f[y0:y1,x0:x1].astype(np.int16); m=((r[...,1]>105)&(r[...,1]-r[...,0]>55)&(r[...,1]-r[...,2]>62)).astype(np.uint8)
    if m.sum()>60:
        n,l,st,_=cv2.connectedComponentsWithStats(cv2.dilate(m,np.ones((9,25),np.uint8))); k=np.zeros_like(m)
        for i in range(1,n):
            if st[i][3]<90 and st[i][2]>40: k[l==i]=1
        if k.any(): k=cv2.dilate(k,np.ones((9,13),np.uint8)); f[y0:y1,x0:x1]=cv2.inpaint(f[y0:y1,x0:x1],k,5,cv2.INPAINT_TELEA)
    return f
NS={}
def newview(k,t,c):
    cx,cy,z,_=c; h=1800/z; w=h*9/16; x=min(2880-w,max(0,cx-w/2)); y=min(1800-h,max(0,cy-h/2)); m=30; r=(max(0,int(x)-m),max(0,int(y)-m),min(2880,int(x+w)+m),min(1800,int(y+h)+m))
    if k not in NS: NS[k]=New(k)
    f=NS[k].get(t,r); s_=W/w; M=np.float32([[s_,0,-(x-r[0])*s_],[0,s_,-(y-r[1])*s_]]); return cv2.warpAffine(f,M,(W,H),flags=cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE)
ST={}
def still(k,at,g,c):
    if (k,at) not in ST:
        q=cv2.VideoCapture(D2+f'm_{k}.mp4'); q.set(cv2.CAP_PROP_POS_MSEC,at*1000); f=clean2(q.read()[1]); a=f.astype(np.float32); m=np.clip((a[...,2]-a[...,0]-70)/90,0,1); m[:int(1800*.45)]=0; ST[k,at]=(f,cv2.GaussianBlur(m,(0,0),14)[...,None])
    f,m=ST[k,at]; cx,cy,z,_=c; h=1800/z; w=h*9/16; x=min(2880-w,max(0,cx-w/2)); y=min(1800-h,max(0,cy-h/2)); s_=W/w; M=np.float32([[s_,0,-x*s_],[0,s_,-y*s_]]); o=cv2.warpAffine(f,M,(W,H),flags=cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE); q=cv2.warpAffine(m,M,(W,H),flags=cv2.INTER_LINEAR)[...,None]; n=.10*math.sin(g*9.1)+.07*math.sin(g*14.7+1)+.05*math.sin(g*23+2); return np.clip(o*(1+q*n),0,255).astype(np.uint8)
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
RNG=np.random.default_rng(5); DU_=[(RNG.uniform(0,W),RNG.uniform(0,H),RNG.uniform(8,34),RNG.uniform(1.2,3.2),RNG.uniform(0,6.28)) for _ in range(26)]
def dust(o,g):
    l=np.zeros((H//2,W//2),np.uint8)
    for x,y,v,r,p in DU_: cv2.circle(l,(int((x+40*math.sin(g*.5+p))%W/2),int((y-v*g*1.6)%H/2)),max(1,int(r/2)),int(150+100*math.sin(g*1.7+p)),-1)
    l=cv2.GaussianBlur(l,(0,0),1.6); l=cv2.resize(l,(W,H)).astype(np.float32)[...,None]/255*.75; return np.clip(o+l*np.array([120,205,255],np.float32),0,255).astype(np.uint8)
def finish(o,i,tar):
    if i in(7,8): o=cv2.GaussianBlur(o,(0,0),11)
    elif isinstance(SH[i][2],tuple): o=cv2.addWeighted(o,1.3,cv2.GaussianBlur(o,(0,0),1.8),-.3,0)
    else: o=cv2.addWeighted(o,1.45,cv2.GaussianBlur(o,(0,0),2.6),-.45,0)
    o=grade(o,i,tar)
    if i==10:   # 낮에 찍은 해먹 장면을 노을빛에 맞춘다
        y=np.linspace(1,0,H,dtype=np.float32)[:,None,None]; l=(o.mean(axis=2,keepdims=True)/255)**1.2; o=np.clip(o*np.array([.76,.82,1.06],np.float32)+l*y*np.array([6,24,62],np.float32),0,255).astype(np.uint8)
    return o
def shot(i,g):
    a,b,s0,s1,p,ks,cl,tar=SH[i]; u=min(1,max(0,(g-a)/(b-a))); c=cam(ks,u)
    if isinstance(s0,tuple) and s0[0]=='S': c=[ks[0][j]+(ks[-1][j]-ks[0][j])*(u*.75+.25*math.sin(u*math.pi/2)) for j in range(1,5)]; return finish(still(s0[1],s1,g,c),i,tar),None
    if isinstance(s0,tuple): return finish(newview(s0[1],s1[0]+(s1[1]-s1[0])*u,c),i,tar),None
    q=u if i!=2 else u**p*.6+u*.4; st=s0+(s1-s0)*(q if p>=1 else u); f=frame_src(st)
    if (s1-s0)/(b-a)>2.2: f=cv2.addWeighted(f,.6,frame_src(min(s1,st+.045)),.4,0)
    if cl: f=clean(f)
    o,M=view(f,c); return finish(o,i,tar),M
def prep():   # 구간을 나눠 렌더해도 색이 같도록 장면마다 가운데 화면으로 색을 정해 둔다
    for i,x in enumerate(SH):
        if isinstance(x[2],tuple):
            k=x[2][1]; q=cv2.VideoCapture(D2+f'm_{k}.mp4'); fs=[]
            for w in (.2,.5,.8): q.set(cv2.CAP_PROP_POS_MSEC,x[3]*1000 if x[2][0]=='S' else (x[3][0]+(x[3][1]-x[3][0])*w-k)*1000); f=q.read()[1]; c=cam(x[5],w); h=1800/c[2]; v=h*9/16; X=int(min(2880-v,max(0,c[0]-v/2))); Y=int(min(1800-h,max(0,c[1]-h/2))); fs.append(cv2.resize(f[Y:Y+int(h),X:X+int(v)],(540,960)))
            grade.full=np.hstack(fs); grade(cv2.resize(fs[1],(W,H)),i,x[7]); continue
        t=(x[2]+x[3])/2; k=[k for k in OFF if OFF[k]<=t][-1]; q=cv2.VideoCapture(D+f'c_{k}.mp4'); q.set(cv2.CAP_PROP_POS_MSEC,(t-OFF[k])*1000); f=q.read()[1]; grade.full=f; grade(view(f,cam(x[5],.5))[0],i,x[7])
def zblur(o,k):   # 장면이 바뀔 때 밀려드는 잔상
    acc=np.zeros((H//2,W//2,3),np.float32); s=cv2.resize(o,(W//2,H//2)); n=7
    for j in range(n): M=cv2.getRotationMatrix2D((W/4,H/4),0,1+k*j/n); acc+=cv2.warpAffine(s,M,(W//2,H//2),borderMode=cv2.BORDER_REFLECT)
    return cv2.resize((acc/n).astype(np.uint8),(W,H))
def ease(x): x=min(1,max(0,x)); return 1-(1-x)**3
import functools
from PIL import ImageFilter
PT=lambda z,b='SemiBold':ImageFont.truetype(f'{J}/../../assets/fonts/Pretendard-{b}.otf',z)
SE=lambda z,b='SemiBold':ImageFont.truetype(f'/usr/share/fonts/opentype/noto/NotoSerifCJK-{b}.ttc',z,index=1)
CREAM=(255,236,208)
@functools.lru_cache(200)
def tile(s,kind,z,c,sp):   # 테두리 없이 부드러운 그림자만
    f=(SE if kind=='t' else PT)(z); w=sum(f.getlength(x)+sp for x in s)-sp; g=60; q=Image.new('L',(int(w)+g*2,int(z*1.5)+g*2),0); d=ImageDraw.Draw(q); x=g
    for ch in s: d.text((x,q.height/2),ch,font=f,fill=255,anchor='lm'); x+=f.getlength(ch)+sp
    o=Image.new('RGBA',q.size,(0,0,0,0))
    for r,k in ((18,1.5),(4,.75)): b=q.filter(ImageFilter.GaussianBlur(r)).point(lambda v,k=k:min(235,int(v*k))); l=Image.new('RGBA',q.size,(22,12,34,0)); l.putalpha(b); o.alpha_composite(l)
    l=Image.new('RGBA',q.size,c+(0,)); l.putalpha(q); o.alpha_composite(l); return o
def put(l,x,y,s,kind,z,c=WHT,al=255,sp=0,mx=900):
    if al<=0: return
    while (SE if kind=='t' else PT)(z).getlength(s)+sp*len(s)>mx: z-=2
    q=tile(s,kind,z,c,sp)
    if al<255: q=q.copy(); q.putalpha(q.getchannel('A').point(lambda v:v*al//255))
    l.alpha_composite(q,(max(0,int(x-q.width/2)),max(0,int(y-q.height/2))))
def card(im,f,box,cx,cy,w,g,t0,rim=GOLD):
    x0,y0,x1,y1=box; c=cv2.resize(f[y0:y1,x0:x1],None,fx=w/(x1-x0),fy=w/(x1-x0),interpolation=cv2.INTER_LANCZOS4); c=cv2.addWeighted(c,1.5,cv2.GaussianBlur(c,(0,0),2.5),-.5,0); c=cv2.convertScaleAbs(c,alpha=1.15,beta=10); k=ease((g-t0)/.3); k=.96+.04*k; q=Image.fromarray(cv2.cvtColor(c,cv2.COLOR_BGR2RGB)).resize((int(c.shape[1]*k),int(c.shape[0]*k)),Image.LANCZOS); d=ImageDraw.Draw(im); a,b=int(cx-q.width/2),int(cy-q.height/2); m=Image.new('L',q.size,0); ImageDraw.Draw(m).rounded_rectangle((0,0,q.width-1,q.height-1),18,fill=255); sh=Image.new('L',im.size,0); ImageDraw.Draw(sh).rounded_rectangle((a,b+10,a+q.width,b+10+q.height),18,fill=130); im.paste((16,8,26),(0,0),sh.filter(ImageFilter.GaussianBlur(22))); im.paste(q,(a,b),m)
def over(im,g,M):
    if 24.95<=g<28.3:
        f=frame_src(79.45); q=P[6][1][0]
        if g<q: card(im,f,(6,98,322,440),540,900,750,g,24.95)
        else:
            card(im,f,(12,349,166,403),540,740,860,g,q)
            if g>q+.75: card(im,f,(166,349,320,403),540,1090,860,g,q+.75)
    if 28.3<=g<31.1:
        f=frame_src(89.95); card(im,f,(8,98,326,330),540,830,860,g,28.3)
        if g>29.3: card(im,f,(18,248,226,272),540,1140,980,g,29.3)
    l=Image.new('RGBA',(W,H),(0,0,0,0)); d=ImageDraw.Draw(l)
    def fade(a,b,i=.6,o=.45): return int(255*es(max(0,min(1,(g-a)/i,(b-g)/o))))
    def ttl(a,b,x,z=92,y=400,sub=None):
        al=fade(a,b)
        if al>0:
            k=1-ease((g-a)/.9); put(l,540,y+22*k,x,'t',z,WHT,al,6,920)
            if sub: put(l,540,y+104+22*k,sub,'p',40,CREAM,al,5)
    ttl(-.7,3.6,'최고의 풍경은?',104); ttl(4.1,6.7,'지도에 없는 곳'); ttl(7.1,10.4,'두 번째 터널',80); ttl(10.8,13.4,'왼쪽 언덕',80,290); ttl(13.8,16.8,'능선 끝까지',80)
    ttl(20.15,24.8,'술 취한 드워프',112,400,'저습지 53, 79'); ttl(24.95,P[6][1][0],'메뉴판에는',84); ttl(P[6][1][0]+.6,28.3,'배추김치',104); ttl(28.35,31.1,'진짜 여관입니다',84); ttl(31.4,35.9,'진짜는 나무 위')
    ttl(43.4,60,'최애 풍경은?',108,430)
    al=fade(43.4,60); put(l,540,330,'여러분의','p',46,CREAM,al,8)
    if g>46.9: al=int(255*es((g-46.9)/.6)); put(l,540,1390,'댓글로 알려 주세요','p',54,WHT,al,1); w=int(150*ease((g-46.9)/.9)); d.line((540-w,1448,540+w,1448),fill=WHT+(int(al*.8),),width=3)
    for i in range(11):
        for a,b,s in P[i]:
            if a<=g<b and not(i==10 and g>46.8): put(l,540,1390,s,'p',56,WHT,255,0,850)
    im.paste(l,(0,0),l); return im
CUTS=[s[0] for s in SH[1:]]; SOFT=(3.75,16.9,33.3,37.55,39.9,43.1)
def frame(g):
    i=max(k for k in range(len(SH)) if SH[k][0]<=g+1e-6); o,M=shot(i,g); c=min(CUTS,key=lambda c:abs(c-g)); x=g-c
    if c in SOFT:
        if 0<=x<.34 and i>0: 
            e,_=shot(i-1,c-.02) if frame.k!=i else (frame.e,0); frame.k=i; frame.e=e; o=cv2.addWeighted(o,x/.34,zblur(e,.12*x/.34),1-x/.34,0)
    elif abs(x)<.14: o=zblur(o,.34*(1-abs(x)/.14))
    if SH[i][0] in(20.0,33.3,43.1): o=dust(o,g)
    for t,w in ((20.0,.75),(47.0,.45)):
        if 0<=g-t<.5: k=w*(1-(g-t)/.5)**2; o=cv2.addWeighted(o,1-k,np.full_like(o,(215,240,255)),k,0)
    return over(Image.fromarray(cv2.cvtColor(o,cv2.COLOR_BGR2RGB)),g,M)
frame.k=-1
def fx():
    n=int(END*48000); x=np.zeros(n); r=np.random.default_rng(2)
    def nz(m,k): z=np.convolve(r.normal(size=m),np.ones(k)/k,'same'); return z/abs(z).max()
    t=np.arange(n)/48000; x+=nz(n,70)*.05*(.6+.4*np.sin(t*.9))*np.interp(t,[0,6.5,7.5,10,11,19.9,20.4,31,31.6,51],[1,1,.2,.2,1,1,.5,.5,1,1])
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
    q=cv2.VideoCapture(D2+'m_133.4.mp4'); q.set(cv2.CAP_PROP_POS_MSEC,9900); f=clean2(q.read()[1]); o=f[0:1800,1130:2142]; o=cv2.resize(o,(W,H),interpolation=cv2.INTER_CUBIC); grade.full=o; LG.pop(99,None); im=Image.fromarray(cv2.cvtColor(grade(o,99,.44),cv2.COLOR_BGR2RGB)).convert('RGBA'); put(im,540,340,'지도에 없는','t',92,CREAM,255,10); put(im,540,500,'최고의 풍경','t',170,WHT,255,4,980); im.convert('RGB').save(J+'/thumb.jpg',quality=94)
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
        q=[1.2,3.4,5.5,8.5,12,22.4,26,27.8,29.8,34.2,38.5,41.5,45,50.4]; im=Image.new('RGB',(5*360,3*640))
        for k,g in enumerate(q): im.paste(frame(g).resize((360,640)),(k%5*360,k//5*640))
        thumb(); im.paste(Image.open(J+'/thumb.jpg').resize((360,640)),(4*360,2*640)); im.save('/tmp/tv/pv.jpg',quality=88)
    elif sys.argv[1]=='seg': seg(int(sys.argv[2]),int(sys.argv[3]),sys.argv[4])
    else: thumb(); main(sys.argv[2])
