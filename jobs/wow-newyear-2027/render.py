import cv2,numpy as np,subprocess,math,sys,os,wave
from PIL import Image,ImageDraw,ImageFont
J=os.path.dirname(os.path.abspath(__file__)); D='/tmp/ny/'; C='/mnt/user-data/uploads/뉴스쇼츠/클립/'; W,H,F=1080,1920,30
FN=lambda s:ImageFont.truetype('/usr/share/fonts/opentype/noto/NotoSansCJK-Black.ttc',s,index=1)
WHT,YEL,RED=(255,255,255),(255,220,60),(235,50,35)
CUT=[0,4.6,9.4,13.0,17.8,24.0,30.4,34.8]; END=CUT[-1]
class Lay:
    def __init__(s,n): s.c=cv2.VideoCapture(f'{D}L{n}.mp4'); s.n=0; s.f=None
    def get(s,t):
        while s.n<=max(0,t)*30:
            ok,f=s.c.read()
            if not ok: break
            s.f=f; s.n+=1
        f=s.f.copy(); box=f[1092:1146,268:314]; cv2.UMat
        ring=np.concatenate([box[0],box[-1],box[:,0],box[:,-1]]).astype(int); m=np.array([250,46,255])
        if (abs(ring-f[4,540].astype(int)).sum(1)<60).mean()>.9: box[:]=f[4,540]
        else:
            k=np.zeros((54,46),np.uint8); cv2.ellipse(k,(23,27),(17,21),0,0,360,255,-1); box[:]=cv2.inpaint(box,k,4,cv2.INPAINT_TELEA)
        f[-14:,:14]=f[4,540]; f[-14:,-14:]=f[4,540]; f[:14,:14]=f[4,540]; f[:14,-14:]=f[4,540]
        M=f[4,540].astype(np.float32); x=f.astype(np.float32); d=np.minimum(x[...,0],x[...,2])-x[...,1]; dm=min(M[0],M[2])-M[1]
        a=1-np.clip((d-62)/(dm-24-62),0,1); fg=(x-(1-a[...,None])*M)/np.maximum(a[...,None],.08); fg=np.clip(fg,0,255)
        e=(a>.02)&(a<.98); g=fg[...,1]; 
        for ch in (0,2): fg[...,ch]=np.where(e,np.minimum(fg[...,ch],np.maximum(g*1.25+20,0)),fg[...,ch])
        return fg,a
def rd(n): return cv2.imread(C+n)
_d=rd('ny_dark_jpg.jpg'); sea=cv2.resize(_d[0:2160,2590:3805],(W,H),interpolation=cv2.INTER_AREA)
_l=rd('ny_camp_jpg.jpg')[700:925,250:900]; _s=np.vstack([_l,_l[::-1]]); sand=cv2.resize(np.hstack([_s,_s[:,::-1]]),(W,1000),interpolation=cv2.INTER_CUBIC); sand=np.clip(sand.astype(np.float32)*1.0,0,255).astype(np.uint8)
HZ=872; rng=np.random.default_rng(5); yy,xx=np.mgrid[0:H,0:W].astype(np.float32)
def bg(t,ys,sun=0,gold=0,dawn=0,red=0):  # ys=모래 시작 높이, sun=해 높이(0 없음), dawn/gold/red=색감
    im=sea.copy(); w=im[HZ:,:]; k=np.arange(H-HZ,dtype=np.float32)
    mx=xx[:H-HZ]+np.sin(k[:,None]*.16-t*2.2)*(1.2+k[:,None]*.006); my=yy[:H-HZ]+np.sin(k[:,None]*.09-t*1.7+xx[:H-HZ]*.01)*1.6; im[HZ:]=cv2.remap(w,mx,my,cv2.INTER_LINEAR,borderMode=cv2.BORDER_REFLECT)
    f=im.astype(np.float32)*1.12+8
    if dawn: f=f*(1-dawn)+(f*np.array([1.25,.86,.62],np.float32)*.86+np.array([26,10,4]))*dawn
    if gold: f=f*(1-gold)+np.clip(f*np.array([.98,1.12,1.10],np.float32)+np.array([14,22,22]),0,255)*gold
    if red: f=f*(1-red*.5)+np.clip(f*np.array([.45,.62,1.35],np.float32)+np.array([0,8,40]),0,255)*red*.5
    if sun:
        cx,cy=540,HZ+140-sun*420; r=np.sqrt((xx-cx)**2+(yy-cy)**2); an=np.arctan2(yy-cy,xx-cx); ray=.5+.5*np.sin(an*14+t*.5); up=(yy<HZ+2)
        g=np.exp(-r/210)*.62+np.exp(-r/760)*.26*(.45+.55*ray); f+=g[...,None]*np.array([70,170,255])*np.where(up,1,.55)[...,None]
        rim=np.clip((158-r)/5,0,1)*up; f=f*(1-rim[...,None]*.9)+np.array([40,190,255])*rim[...,None]*.9; dsk=np.clip((135-r)/5,0,1)*up; f=f*(1-dsk[...,None])+np.array([205,250,255])*dsk[...,None]
        gl=np.exp(-((xx-cx)/(60+(yy-HZ)*.35))**2)*(yy>HZ)*(np.sin(yy*.30-t*5+np.sin(xx*.03)*3)>.25); f+=gl[...,None]*np.array([60,130,190])
    # 모래사장
    if ys<H:
        edge=ys+18*np.sin(xx[0]*.006+1)+10*np.sin(xx[0]*.017+t*.9)+8*math.sin(t*1.3); s=np.zeros_like(f); y0=int(min(edge)); h=min(1000,H-y0); s[y0:y0+h]=sand[:h]; sh=np.clip((yy-edge)/3,0,1)[...,None]
        if dawn: s=s*(1-dawn)+s*np.array([1.05,.78,.66],np.float32)*dawn
        if red: s=s*(1-red*.4)+s*np.array([.55,.7,1.12],np.float32)*red*.4
        f=f*(1-sh)+s*sh; fo=np.exp(-((yy-edge+4)/9)**2)[...,None]*.8; f=f*(1-fo)+245*fo; wet=np.exp(-np.maximum(0,yy-edge)/38)[...,None]*sh*.22; f=f*(1-wet)
    return np.clip(f,0,255)
def put(f,L,dx=0,dy=0,s=1,clip=None,sh=.34,top=None):
    fg,a=L
    if s!=1 or dx or dy:
        M=np.float32([[s,0,540*(1-s)+dx],[0,s,dy]]); fg=cv2.warpAffine(fg,M,(W,H),flags=cv2.INTER_AREA if s<1 else cv2.INTER_LINEAR); a=cv2.warpAffine(a,M,(W,H))
    if clip is not None: a=a*np.clip((clip+4*np.sin(xx*.05)-yy)/3,0,1)
    if sh:
        q=cv2.resize(a,(W//4,H//4)); q=cv2.warpAffine(q,np.float32([[1,0,3],[0,1,7]]),(W//4,H//4)); q=cv2.resize(cv2.GaussianBlur(q,(0,0),4),(W,H)); f*=(1-sh*q)[...,None]
    a=a[...,None]; return f*(1-a)+fg*a
def ease(x): x=min(1,max(0,x)); return 1-(1-x)**3
FW=[(24.3,230,330,(80,200,255)),(24.9,860,280,(255,120,200)),(25.5,540,230,(120,255,160)),(26.1,160,470,(255,200,90)),(26.6,920,480,(90,140,255)),(27.3,330,250,(200,110,255)),(27.9,780,300,(110,230,255)),(28.6,180,300,(130,255,190)),(29.1,900,260,(80,170,255)),(31.4,250,330,(90,210,255)),(32.2,830,300,(255,140,210)),(33.0,540,260,(150,255,170))]
def fire(f,g):
    l=np.zeros((H//2,W//2,3),np.float32)
    for t0,x,y,c in FW:
        u=g-t0
        if -.5<u<0: yv=int(y+(-u/.5)*600); cv2.line(l,(x//2,yv//2),(x//2,yv//2+20),(160,220,255),2)
        if 0<=u<1.3:
            r=190*ease(u/.8); al=max(0,1-u/1.3)
            for k in range(26):
                an=k*6.283/26; 
                for q in (1,.66,.36): px,py=x+math.cos(an+q)*r*q,y+math.sin(an+q)*r*q+90*u*u; cv2.circle(l,(int(px/2),int(py/2)),3 if q==1 else 2,tuple(float(v*al*1.3) for v in c),-1)
    l=l+cv2.GaussianBlur(l,(0,0),5)*1.6; return f+cv2.resize(l,(W,H))
STEP=[780,937,1112,1361,1585]
def stage(f):
    for i,y in enumerate(STEP):
        y0=y-46; y1=(STEP[i+1]-46) if i<4 else H; b=cv2.resize(sand,(W,y1-y0)).astype(np.float32); top=62
        b[top:]*=np.array([.62,.66,.74]); b[top:top+8]*=.8; b[:4]=b[:4]*.4+150
        if y1-y0>top+10:
            for x in range(0,W,180): cv2.line(b,(x+(i%2)*90,top),(x+(i%2)*90,y1-y0),(70,96,124),4)
        f[y0:y1]=b
    return f
def tx(d,x,y,s,f,c,st=12,sc=(20,12,20)): d.text((x,y),s,font=f,fill=c,anchor='mm',stroke_width=st,stroke_fill=sc)
def fit(s,z,w):
    while FN(z).getlength(s)>w: z-=4
    return FN(z)
def text(im,g):
    d=ImageDraw.Draw(im,'RGBA')
    if g<13: tx(d,540,235,'새해 해돋이 보러',fit('새해 해돋이 보러',104,960),WHT); tx(d,540,370,'바다에 갔더니…',fit('바다에 갔더니…',124,980),YEL,14)
    def cap(a,b,s,z=92,c=WHT,y=1610,sub=None):
        if a<=g<b:
            k=ease((g-a)/.15); f=fit(s,int(z*(.75+.25*k)),980); tx(d,540,y,s,f,c,12)
            if sub: tx(d,540,y+100,sub,fit(sub,56,900),WHT,8)
    cap(1.85,4.6,'아옳옳옳옳옳!!',120,(170,255,90),1560,'(새해 복 많이 받으세요!)')
    cap(5.2,7.4,'해 뜬다! 빨리 와!!',104); cap(7.4,9.4,'자리 맡았어?!',104,YEL)
    cap(9.7,11.3,'오…',120); cap(11.3,13.0,'해다! 해 뜬다!!',112,YEL)
    if 14.2<=g<17.8:
        k=1+.5*(1-ease((g-14.2)/.18)); j=int(5*math.sin(g*70)) if g<15.8 else 0; tx(d,540+j,1330,'너무 일찍',FN(int(150*k)),WHT,17,(120,10,0)); tx(d,540-j,1510,'깨웠잖아!!!',FN(int(180*k)),(255,190,40),20,(120,10,0))
    if 13.2<=g<14.2: tx(d,540,1590,'…어?',FN(130),WHT,14)
    if 17.9<g<21.6: tx(d,540,235,'(진짜 해가 떴습니다)',fit('(진짜 해가 떴습니다)',84,960),WHT)
    if 21.6<=g<24: k=ease((g-21.6)/.25); tx(d,540,235,'새해 복 많이',FN(int(130*(.7+.3*k))),WHT,15); tx(d,540,395,'받으세요!',FN(int(160*(.7+.3*k))),YEL,17)
    if 24.2<=g<30.4: k=ease((g-24.2)/.3); tx(d,540,140,'2027',FN(int(190*k)+2),YEL,18,(150,30,10)); 
    if 27.6<=g<30.4: k=ease((g-27.6)/.25); d.rounded_rectangle((50,1640,1030,1800),46,fill=(205,30,30,240),outline=YEL+(255,),width=7); d.text((540,1716),'새해 복 많이 받으세요!',font=fit('새해 복 많이 받으세요!',int(92*(.8+.2*k)),900),fill=WHT,anchor='mm')
    if g>=30.9: tx(d,540,150,'2027년은',FN(110),WHT,13); tx(d,540,290,'양의 해니까요',fit('양의 해니까요',150,980),YEL,17)
    return im
PUFF=[(rng.uniform(40,1040),rng.uniform(300,1620),rng.uniform(90,210),rng.uniform(0,.25)) for _ in range(70)]
def smoke(f,u):
    if u<-.12 or u>1.1: return f
    l=np.zeros((H//4,W//4),np.float32)
    for x,y,r,d in PUFF:
        v=u+.12-d*.5
        if v>0: cv2.circle(l,(int(x/4),int((y-60*v)/4)),int(r*(.4+ease(v/.3)*.8)/4),float(min(1,max(0,1.25-v*1.25))),-1)
    l=cv2.resize(cv2.GaussianBlur(l,(0,0),7),(W,H))[...,None]*.96; return f*(1-l)+np.array([255,236,250])*l
def flash(f,u,c=(255,255,255)): 
    if 0<=u<.22: k=(1-u/.22)*.75; f=f*(1-k)+np.array(c)*k
    return f
LS={}
def L(n,t,key=None):
    k=(n,key)
    if k not in LS: LS[k]=Lay(n)
    return LS[k].get(t)
def frame(g):
    i=max(k for k in range(7) if CUT[k]<=g+1e-6); t=g-CUT[i]
    if i==0:
        f=bg(g,1430,dawn=.6); lt=t+1.35; wl=1300 if lt<2.9 else None
        f=put(f,L(1,lt),0,250,.78,1352 if wl else None,sh=.3 if lt>2.9 else 0)
        if 1:
            for q in range(3): r=int(110+q*46+18*math.sin(g*5+q)); cv2.ellipse(f,(540,1352),(r,int(r*.2)),0,0,360,(250,250,250),5,cv2.LINE_AA)
    elif i==1: f=bg(g,1120,dawn=.55-.2*t/4.8,red=.0); f=put(f,L(2,t+.55),0,70)
    elif i==2: f=bg(g,1120,dawn=.3*(1-t/3.6),red=.9*min(1,t/3)); r=np.exp(-(((xx-540)/420)**2+((yy-HZ)/ (150+90*t))**2)); f+=r[...,None]*np.array([20,120,255])*min(1,t/2.5); f=np.clip(f,0,255); f=put(f,L(3,t),0,70)
    elif i==3:
        f=bg(g,1120,red=1); r=np.exp(-(((xx-540)/460)**2+((yy-HZ)/420)**2)); f=np.clip(f+r[...,None]*np.array([20,120,255]),0,255)
        dy=-50+1050*(1-ease(t/1.15)); f=put(f,L(4,.3+t*1.05),0,dy,.8,952,sh=0)
        gl=np.exp(-((xx-540)/300)**2)*np.exp(-np.maximum(0,yy-950)/130)*(yy>950)*(yy<1130); f+=gl[...,None]*np.array([10,100,235]); f=np.clip(f,0,255)
        for q in range(4): rr=int(230+q*60+14*math.sin(g*6+q)); cv2.ellipse(f,(540,955),(rr,int(rr*.09)),0,0,360,(170,225,255),5,cv2.LINE_AA)
        f=put(f,L(3,3.6+t),0,70)
        a=14 if .0<t<1.1 else 20 if 1.2<t<2.4 else 0
        if a: f=cv2.warpAffine(f.astype(np.float32),np.float32([[1.03,0,-16+a*math.sin(g*61)],[0,1.03,-28+a*math.cos(g*53)]]),(W,H))
        f=flash(f,t-1.2,(60,150,255))
    elif i==4: f=bg(g,1090,sun=ease(t/4.5)*.95+.05,gold=.3+.45*min(1,t/3)); f=put(f,L(5,t+.2),0,120)
    else:
        f=bg(g,H+50,sun=1.0,gold=.7)
        if i==5: f=put(f,L(4,(t+1.8)%9.2,'b'),0,200+420*(1-ease((t-.8)/.8)),.42,730,sh=0)
        f=stage(f)
        f=put(f,L(6,t) if i==5 else L(7,t+.2),0,-110); f=fire(np.clip(f,0,255),g)
        f=smoke(np.clip(f,0,255),g-CUT[6]); 
    if i in(4,5): f=flash(f,t)
    f=np.clip(f,0,255).astype(np.uint8); return text(Image.fromarray(cv2.cvtColor(f,cv2.COLOR_BGR2RGB)),g)
SR=48000
def snd():
    n=int(END*SR); x=np.zeros(n); r=np.random.default_rng(3)
    def add(t,s,g=1):
        i=int(t*SR); 
        if i<n: s=s[:n-i]; x[i:i+len(s)]+=s*g
    T=lambda d:np.arange(int(d*SR))/SR
    def env(t,d,a=.01,p=3): return np.minimum(1,t/a)*np.exp(-p*t/d)
    def band(z,lo,hi): f=np.fft.rfft(z); q=np.fft.rfftfreq(len(z),1/SR); f*=1/(1+(lo/np.maximum(q,1))**6)/(1+(q/hi)**6); o=np.fft.irfft(f,len(z)); return o/(abs(o).max()+1e-9)
    def murloc(d,f0,seed=0):  # 꾸르륵 아옳옳옳
        t=T(d); q=np.random.default_rng(seed); tr=22+4*np.sin(6.283*1.5*t); ph=np.cumsum(tr)/SR; f=f0*(1+.25*np.sin(6.283*2.2*t+seed))*(1-.25*t/d)*(1+.10*np.sign(np.sin(6.283*ph))); s=2*((np.cumsum(f)/SR)%1)-1; am=.35+.65*(np.sin(6.283*ph)>-.2); y=band(s*am,350,900)*.7+band(s*am,1100,2300)*.6+band(q.normal(size=len(t))*am,500,1800)*.25; return y*np.minimum(1,t/.03)*np.minimum(1,(d-t)/.12)
    def baa(d,f0): t=T(d); f=f0*(1+.05*np.sin(6.283*9*t)); s=2*((np.cumsum(f)/SR)%1)-1; return band(s*(.6+.4*np.sin(6.283*9*t)),600,2100)*np.minimum(1,t/.05)*np.minimum(1,(d-t)/.15)
    def boom(d=.9,lo=45): t=T(d); return np.sin(6.283*np.cumsum(lo+90*np.exp(-t*18))/SR)*env(t,d,.004,4)+band(r.normal(size=len(t)),60,700)*env(t,d,.004,6)*.6
    def whis(d=.5): t=T(d); return np.sin(6.283*np.cumsum(700+1500*t/d)/SR)*np.minimum(1,t/.1)*(1-t/d)
    wv=band(r.normal(size=n),120,900); tt=np.arange(n)/SR; x+=wv*.035*(1+.7*np.sin(6.283*tt/5.5))
    t=T(.25); add(.15,np.sin(6.283*np.cumsum(300+900*t/.25)/SR)*env(t,.25),.25)
    add(1.5,band(r.normal(size=int(.35*SR)),500,4000)*env(T(.35),.35),.25); add(1.85,murloc(1.5,250,1),.55); add(3.5,murloc(.7,300,2),.4)
    for k in range(12): add(4.8+k*.19,band(r.normal(size=int(.08*SR)),100,900)*env(T(.08),.08),.16)
    for k,(a,f) in enumerate(((5.3,280),(6.0,330),(6.9,240),(7.8,300),(8.5,360))): add(a,murloc(.6,f,k+5),.3)
    t=T(3.5); add(9.5,sum(np.sin(6.283*f*t) for f in (196,294,392,494))*(t/3.5)**1.5*.25,.32)
    for k,a in enumerate((11.3,11.8,12.3)): add(a,murloc(.55,300+k*40,k+20),.3)
    t=T(1.6); add(12.9,band(r.normal(size=len(t)),30,260)*np.minimum(1,t/.5)*np.exp(-t),.7); add(13.0,boom(1.4,38),.8)
    t=T(2.3); f=78*(1+.12*np.sin(6.283*5*t))*(1.15-.3*t/2.3); s=np.tanh(3*(2*((np.cumsum(f)/SR)%1)-1)+1.2*r.normal(size=len(t))); add(14.15,band(s,70,1100)*np.minimum(1,t/.06)*np.minimum(1,(2.3-t)/.6),.75); add(14.2,boom(1.2,40),.8)
    for k in range(4): add(14.5+k*.33,murloc(.4,420+k*30,k+30),.28)
    t=T(2.2); add(17.8,sum(np.sin(6.283*f*t)*np.exp(-t*1.4)/(i+1)**.4 for i,f in enumerate((523,659,784,1047))),.12)
    for t0,*_ in FW: add(t0-.5,whis(),.06); add(t0,boom(.7,60),.32); add(t0+.08,band(r.normal(size=int(.6*SR)),3000,9000)*env(T(.6),.6,.02,3)*(r.random(int(.6*SR))>.6),.10)
    for k in range(16): add(24.2+r.random()*2.4,murloc(.4,r.uniform(230,380),k+50),.10)
    t=T(.5); add(30.3,band(r.normal(size=len(t)),300,5000)*env(t,.5,.01,4),.6); add(30.32,np.sin(6.283*np.cumsum(1400*np.exp(-t*5)+200)/SR)*env(t,.5),.25)
    for a,f in ((31.0,330),(31.5,260),(32.1,390),(32.7,300),(33.4,230),(33.8,350)): add(a,baa(.75,f),.33)
    return np.tanh(x*.95)
def pcm(p): return np.frombuffer(subprocess.run(['ffmpeg','-nostdin','-v','error','-i',p,'-af','loudnorm=I=-14:TP=-1.5,aresample=48000','-f','f32le','-ac','1','-ar','48000','-'],capture_output=True).stdout,np.float32)
def wr(p,a): w=wave.open(p,'wb'); w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((np.clip(a,-1,1)*32767).astype('<i2').tobytes()); w.close()
if __name__=='__main__':
    if sys.argv[1]=='pv':
        q=[0,.7,1.4,1.9,2.6,3.2,4.2,9.5,12.9,14.0,15.4,16.2,18.6,20.5,22.6,24.8,28.0,28.9,30.6,32.4]; im=Image.new('RGB',(10*189,2*337))
        for k,g in enumerate(q): im.paste(frame(g).resize((188,335)),(k%10*189,k//10*337))
        im.save(D+'pv.jpg',quality=90)
        if len(sys.argv)>2: frame(28.9)
    else:
        v=np.zeros(int(END*SR)); 
        for a,p in ((27.65,1),(31.0,2)):
            z=pcm(f'{J}/voice/voice_{p:02d}.wav'); k=int(a*SR); z=z[:len(v)-k]; v[k:k+len(z)]+=z
        wr(D+'vo.wav',v*.95); wr(D+'fx.wav',snd()); n=int(END*F)
        p=subprocess.Popen(['ffmpeg','-nostdin','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s','1080x1920','-r','30','-i','pipe:0','-i',D+'vo.wav','-i',D+'fx.wav','-ss','3','-i',J+'/../../music/heroic_age.mp3','-filter_complex',f'[1]volume=1[v];[2]volume=0.85[f];[3]loudnorm=I=-22:TP=-4,aresample=48000,afade=t=in:d=0.6,afade=t=out:st={END-1.6}:d=1.6[m];[v][f][m]amix=inputs=3:normalize=0,alimiter=limit=0.93[a]','-map','0:v','-map','[a]','-t',str(n/F),'-c:v','libx264','-crf','18','-preset','veryfast','-pix_fmt','yuv420p','-c:a','aac','-b:a','192k','-ar','48000','-movflags','+faststart',sys.argv[2]],stdin=subprocess.PIPE)
        for k in range(n):
            im=frame(k/F)
            if k==int(29.0*F): im.save(J+'/thumb_raw.jpg',quality=95)
            p.stdin.write(im.tobytes())
        p.stdin.close(); p.wait()
