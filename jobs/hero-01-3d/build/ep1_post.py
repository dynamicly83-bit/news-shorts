"""각성 장면 마무리: 소리(목소리·효과음·음악) + 빛 번짐·번쩍임·자막. python3 ep1_post.py 출력.mp4 [확인할 프레임…]"""
import sys,os,subprocess,numpy as np,cv2,math
from PIL import Image,ImageDraw,ImageFont
from scipy.signal import butter,sosfilt,fftconvolve
H=os.path.dirname(os.path.abspath(__file__)); J=H+'/..'; R=H+'/../../..'; SR=48000; D=23.6; NS=int(D*SR); rng=np.random.RandomState(3)
def load(p,ch=1): return np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',p,'-ac',str(ch),'-ar',str(SR),'-f','f32le','-'],capture_output=True).stdout,np.float32).reshape(-1,ch).copy()
def band(x,lo,hi,o=2): return sosfilt(butter(o,[lo,hi],'band',fs=SR,output='sos'),x)
def low(x,f,o=2): return sosfilt(butter(o,f,fs=SR,output='sos'),x)
T=lambda d:np.arange(int(d*SR))/SR
mix=np.zeros((NS,2))
def put(x,t,g=1,pan=0):
    i=int(t*SR); x=x[:max(0,NS-i)]; mix[i:i+len(x),0]+=x*g*min(1,1-pan); mix[i:i+len(x),1]+=x*g*min(1,1+pan)
def boom(d=1.6,f0=95,f1=34,n=.5): t=T(d); f=f1+(f0-f1)*np.exp(-t*9); s=np.sin(2*np.pi*np.cumsum(f)/SR)*np.exp(-t*3.2); c=low(rng.randn(len(t)),1400)*np.exp(-t*9)*n*2.2; k=band(rng.randn(len(t)),1800,7000)*np.exp(-t*45)*.8; return np.tanh((s+c+k)*1.6)
def whoosh(d,lo=200,hi=2600,pk=.6): t=T(d)/d; e=np.where(t<pk,(t/pk)**2.2,((1-t)/(1-pk))**1.4); n=rng.randn(len(t)); a=band(n,lo,lo*3); b=band(n,hi*.45,hi); return (a*(1-t)+b*t)*e*1.4
def shimmer(d,up=True): t=T(d); s=sum(np.sin(2*np.pi*f*(1+(.06*t/d if up else 0))*t+i)*(.5+.5*np.sin(2*np.pi*(3+i*.7)*t+i)) for i,f in enumerate((1568,1976,2349,2637,3136,3951)))/6; return s*np.sin(np.pi*np.clip(t/d,0,1))**.7*.5
def riser(d): t=T(d); f=110*2**(2.6*(t/d)**1.6); p=2*np.pi*np.cumsum(f)/SR; s=sum(np.sin(p*k)/k for k in(1,2,3,4)); return (low(s,2600)*.35+band(rng.randn(len(t)),600,5000)*.35*(t/d))*(t/d)**2
def heart(): t=T(.42); return np.sin(2*np.pi*(44+42*np.exp(-t*22))*t)*np.exp(-t*9)*1.5
def crack(d=.35): t=T(d); return band(rng.randn(len(t))*(rng.rand(len(t))>.985)*7,1500,9000)*np.exp(-t*7)+band(rng.randn(len(t)),2500,9000)*np.exp(-t*60)
def tink(f): t=T(.5); return (np.sin(2*np.pi*f*t)+.6*np.sin(2*np.pi*f*2.76*t))*np.exp(-t*14)
wind=band(rng.randn(NS),180,900)*(.5+.5*np.sin(np.arange(NS)/SR*1.1))*.05; mix+=wind[:,None]
def zap(d,g=1):
    """파지직: 불규칙하게 끊기는 고음 잡음과 웅웅거림"""
    n=int(d*SR); k=np.repeat((rng.rand(n//240+1)>.45)*rng.uniform(.3,1,n//240+1),240)[:n]; k=np.convolve(k,np.ones(40)/40,'same'); im=np.zeros(n); im[rng.randint(0,n,int(d*420))]=rng.uniform(-1,1,int(d*420)); t=np.arange(n)/SR; b=np.sign(np.sin(2*np.pi*(118+30*np.sin(t*41))*t))*.18; return (band(rng.randn(n),2200,11000)*.7+band(im*9,1200,12000)+band(b+rng.randn(n)*.1,300,3000)*.6)*k*np.exp(-t/d*1.6)*g
def zaps(a,b,rate,g,dl=(.07,.28)):
    t=a
    while t<b: put(zap(rng.uniform(*dl)),t,g*rng.uniform(.5,1.1),rng.uniform(-.7,.7)); t+=rng.exponential(1/rate)
# 효과음
hum=T(9.0); hs=(np.sin(2*np.pi*52*hum)+.6*np.sin(2*np.pi*78.5*hum+np.sin(hum*3))+.3*np.sin(2*np.pi*157*hum))*np.clip(hum/3.2,.15,1)*.13*(.8+.2*np.sin(hum*13)); hs[int(8.7*SR):]*=np.linspace(1,0,len(hs)-int(8.7*SR)); put(hs,0)
put(boom(.7,130,50,.9),1.55,.55); put(whoosh(1.9,180,2600,.85),1.55,.9)
put(boom(2.6,120,30,1.0),3.40,1.15); put(crack(.5),3.42,.8); put(low(boom(3,60,24,.2),200),3.5,.7)
for i in range(9): put(tink(rng.uniform(1900,3600)),3.8+i*.52+rng.uniform(0,.3),.045,rng.uniform(-.7,.7))
put(zap(.7),3.42,1.0)
put(riser(2.2),6.8,.45)
for t in(7.95,8.28,8.62,8.92): put(heart(),t,1.0)
put(whoosh(.8,300,6000,.5),8.75,.8)
put(riser(2.75),9.55,.75); put(shimmer(2.8),9.5,.22)
for i in range(9): put(whoosh(.55,300,4200,.8),9.6+i*.29,.20+.035*i,(-1)**i*.5)
for t in(12.36,12.58): put(heart(),t,1.25)
put(boom(3.4,150,26,1.4),12.82,1.45); put(zap(1.2),12.82,1.5); put(zap(.9),12.95,1.0,.4); put(whoosh(1.5,150,5200,.10),12.82,1.1); put(boom(1.0,90,42,.4),16.34,.8); put(zap(.4),16.34,.8)
put(riser(1.2),16.65,.45); put(boom(3.2,120,26,1.3),17.82,1.25); put(zap(1.1),17.84,1.2); put(whoosh(1.4,140,3600,.12),17.84,.8); put(whoosh(.75,150,1800,.95),18.92,.8); put(boom(2.6,110,28,1.2),19.62,1.2); put(zap(.8),19.64,1.1); put(whoosh(1.6,120,900,.12),19.65,.7); 
import fx
def snap(g=1):
    """타닥: 아주 짧고 마른 스파크 한 번"""
    d=rng.uniform(.028,.060); t=T(d); n=len(t); c=np.zeros(n); c[:rng.randint(8,20)]=rng.uniform(-1,1,20)[:len(c[:rng.randint(8,20)])] if 0 else 0; c[0:12]=np.linspace(1,-.6,12); f=rng.uniform(900,2300); return (band(rng.randn(n),1800,12000)*np.exp(-t*rng.uniform(70,130))*1.5+band(rng.randn(n),500,1800)*np.exp(-t*90)*.9+np.sin(2*np.pi*f*np.exp(-t*22)*t)*np.exp(-t*85)*.55+c*.8)*g
G_=dict(arm=.45,hit=.75,charge=.85,power=.80,land=.80)
for key,L in fx.EV.items():
    for f0,n,i,kd in L:
        t0,pn=f0/30,rng.uniform(-.65,.65)
        for q in {'P':(0,.048),'T':(0,),'Z':(0,.035,.075,.120,.150,.205)}[kd]: put(snap(G_[key]*rng.uniform(.65,1.2)*(1.15 if kd=='T' else 1)),t0+q+rng.uniform(-.006,.006),1,pn)
        if kd=='Z': put(zap(.22),t0,.42*G_[key],pn)
for t in fx.FLASH: put(boom(.45,120,46,.35),t,.34); put(whoosh(.35,300,3000,.12),t,.22)
for a_,b_ in((12.9,17.4),(19.7,23.5)): aura=T(b_-a_); put((band(rng.randn(len(aura)),120,900)*(.7+.3*np.sin(aura*27)*np.sin(aura*5.3))+low(rng.randn(len(aura)),160)*1.2)*.20*np.clip(aura*4,0,1)*np.clip((b_-a_-aura)*3,0,1),a_)
# 울림
ir=rng.randn(int(1.4*SR),2)*np.exp(-T(1.4)*4.5)[:,None]; ir/=np.sqrt((ir**2).sum(0)); wet=np.stack([fftconvolve(mix[:,c],ir[:,c])[:NS] for c in(0,1)],1); mix=mix+wet*.22
# 목소리
VT=[.08,2.42,7.72,9.42,12.2]; TX=['저것도 결국, 한 대임.','으아아아!','셋.','팔 하나에, 다 안 들어감.','그래서, 넘쳤음.']; V=[]; vo=np.zeros(NS)
for i,t in enumerate(VT):
    a=load(f'{R}/jobs/hero-01-ep1/voice/voice_{i+1:02d}.wav')[:,0]
    if i==3: a=np.frombuffer(subprocess.run(['ffmpeg','-v','error','-f','f32le','-ar',str(SR),'-ac','1','-i','-','-af','atempo=1.13','-f','f32le','-'],input=a.tobytes(),capture_output=True).stdout,np.float32).copy()
    e=np.convolve(np.abs(a),np.ones(480)/480,'same'); q=np.where(e>.012*max(1,e.max()/.2))[0]; a=a[max(0,q[0]-900):q[-1]+2400]; a=a/np.abs(a).max()*(.62 if i==1 else .85); 
    if i==4:   # '넘쳤음'이 터지는 순간에 오도록
        e=np.convolve(np.abs(a),np.ones(1200)/1200,'same'); z=np.where(e[int(.3*SR):int(1.3*SR)]<.10*e.max())[0]; gp=(z.max()+int(.3*SR))/SR if len(z) else .75; t=12.90-gp; print('쉼',round(gp,2),'시작',round(t,2))
    V.append((t,min(len(a)/SR,1.05) if i==2 else len(a)/SR)); j=int(t*SR); vo[j:j+len(a)]+=a
print('목소리',[(TX[i],round(a,2),round(a+b,2)) for i,(a,b) in enumerate(V)])
m=load(R+'/music/heroic_age.mp3',2); e=np.sqrt(np.convolve((m**2).mean(1),np.ones(2400)/2400,'same')); s0,s1=int(51.0*SR),int(55.0*SR); g=np.array([e[k:k+9600].mean()/(e[k-24000:k].mean()+1e-4) for k in range(s0,s1,480)]); on=(s0+int(g.argmax())*480)/SR; print('터지는 지점',on); st=int((on-12.82)*SR); mu=m[st:st+NS].copy(); ti=np.arange(NS)/SR
le=np.sqrt(low((mu**2).mean(1),.6,1)+1e-6); gain=np.where(ti<12.78,np.clip(.085/np.maximum(le,.02),.5,2.6),1.0); gain=low(gain-gain[0],3,1)+gain[0]; gain=np.where(ti<12.78,gain,1.0); env=np.interp(ti,[0,.4,3.35,3.6,7.6,7.9,9.0,9.4,12.2,12.4,12.78,12.84,D-.9,D],[.4,1,1,.8,.75,.4,.4,.8,.9,.42,.42,1.15,1.15,0]); vd=np.convolve(np.abs(vo),np.ones(4800)/4800,'same'); duck=1-.42*np.clip(vd/.05,0,1); mu*=(gain*env*duck)[:,None]*.75
out=mix*.42*(1-.35*np.clip(vd/.05,0,1))[:,None]+mu+vo[:,None]*1.0; out=np.tanh(out*1.05); out[-int(.5*SR):]*=np.linspace(1,0,int(.5*SR))[:,None]
W='/home/claude/w/ep1.wav'; subprocess.run(['ffmpeg','-y','-v','error','-f','f32le','-ar',str(SR),'-ac','2','-i','-','-af','loudnorm=I=-14:TP=-2:LRA=11,volume=-1.3dB,alimiter=limit=0.74:level=false,aresample=48000',W],input=out.astype(np.float32).tobytes()); print('소리 크기(1초마다)',[round(20*np.log10(np.sqrt((out[i*SR:(i+1)*SR]**2).mean())+1e-6)) for i in range(23)])
if sys.argv[1]=='sound': sys.exit()
# ───────── 화면
import fx; from multiprocessing import Pool
F=lambda s:ImageFont.truetype(J+'/fonts/DoHyeon-Regular.ttf',s); PL='/home/claude/news-shorts/jobs/hero-01-3d/awake_plate2.mp4'; Z=np.load('/home/claude/w/meta.npz'); Z={k:Z[k] for k in Z}; only=[int(float(x)*30) for x in sys.argv[2:]]
def zoomblur(im,k,cx=960,cy=540):
    a=im.copy()
    for i in range(1,7): s=1+k*i/6; a+=cv2.warpAffine(im,np.float32([[s,0,cx*(1-s)],[0,s,cy*(1-s)]]),(1920,1080),borderMode=cv2.BORDER_REPLICATE)
    return a/7
def one(a):
    f,b=a; cv2.setNumThreads(1); t=f/30; im=cv2.imdecode(b,1); m=cv2.imread(f'/home/claude/w/mk/{f:05d}.png',-1)[...,3].astype(np.float32)/255; x=fx.run(f,im,m,Z).astype(np.float32)
    for t0,d,z,fl in((1.55,.22,.05,0),(3.40,.26,.12,90),(12.80,.34,.16,70),(16.32,.16,.05,50),(17.82,.34,.14,110),(19.62,.22,.10,35)):
        u=(t-t0)/d
        if 0<=u<1: x=zoomblur(x,z*(1-u)**1.5)+fl*(1-u)**2
    if 8.55<=t<9.0: x+=255*((t-8.55)/.45)**2
    if 9.0<=t<9.35: x[:]=255
    if 9.35<=t<9.75: x+=255*(1-(t-9.35)/.4)**1.5
    o=np.clip(x,0,255).astype(np.uint8)
    for i,(a,l) in enumerate(V):
        if a-.03<=t<min(a+l+.22,V[i+1][0]-.04 if i+1<len(V) else 99):
            s=(92,120,150,92,112)[i]; s=int(s*(1+.35*max(0,1-abs(t-12.92)/.12))) if i==4 else s; p=Image.fromarray(o[...,::-1]); d=ImageDraw.Draw(p); d.text((960,960),TX[i],font=F(s),fill=(255,255,255) if i in(1,2) else (255,240,176),anchor='mm',stroke_width=11,stroke_fill=(18,16,26)); o=np.asarray(p)[...,::-1].copy()
    return f,cv2.imencode('.jpg',o,[1,97])[1]
def src():
    cap=cv2.VideoCapture(PL); f=0
    while True:
        ok,im=cap.read()
        if not ok: return
        fr=f'/home/claude/w/fixr/{f:05d}.jpg'
        if os.path.exists(fr): im=cv2.imread(fr)
        if not only or f in only: yield f,cv2.imencode('.jpg',im,[1,98])[1]
        f+=1
if __name__=='__main__':
    P=None if only else subprocess.Popen(['ffmpeg','-y','-v','error','-f','image2pipe','-c:v','mjpeg','-framerate','30','-i','-','-i',W,'-map','0:v','-map','1:a','-c:v','libx264','-crf','15','-preset','fast','-pix_fmt','yuv420p','-color_range','tv','-vf','scale=in_range=pc:out_range=tv','-c:a','aac','-b:a','192k','-movflags','+faststart','-shortest',sys.argv[1]],stdin=subprocess.PIPE); n=0
    with Pool(2) as pool:
        for f,b in pool.imap(one,src(),chunksize=2):
            if only: open(f'/home/claude/w/p_{f:04d}.jpg','wb').write(b.tobytes())
            else: P.stdin.write(b.tobytes())
            n+=1
    if P: P.stdin.close(); print(n,P.wait())
